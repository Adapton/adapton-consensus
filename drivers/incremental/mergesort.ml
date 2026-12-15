(* The merge-sort experiment (report 92's, experiments.json's "mergesort") in Jane Street's Incremental, for comparison
   only: Incremental keeps no history in the standard's format, so this driver takes no part in the consensus. It
   measures the experiment's outputs and costs.

   The same input as adapton-ml's driver (drivers/ocaml/consensus.ml): the same N elements from the same generator
   and seed, the same symbols, sticky placeholders at level K + STICKY_ABOVE and chunks cut at whole level K, all
   computed by adapton-ml's own pure Symbol and Random modules (no Adapton engine is run here), so every chunk boundary
   is bit for bit the one the Adapton drivers cut. The same divide: report 88's balanced cut over the list of chunks
   (the highest-level gap in the middle third of each run). The same leaves: each chunk sorted stably. The same edits:
   the same removals, each made as adapton-ml's Level_tree.chunk_remove makes it (out of its chunk; a chunk whose
   first element goes joins the chunk before unless that is a placeholder's, or is renamed for its next element).

   What differs is what Incremental is. Its graph is eager: [stabilize] brings every observed node up to date, so the
   whole sorted output is computed at each step, as in the standard's experiment (which demands all of it). The lazy,
   chunk-at-a-time merge stream of report 92 has no counterpart worth building here: a node's value is computed whole
   when it is stale and necessary, so each merge node holds its whole merged array. The input's list structure
   changes when a removal joins or renames a chunk; Incremental expresses a graph whose shape depends on data with
   [bind], and a bind's right-hand side is rebuilt when its left-hand side changes. Two modes:

     bind   the tree of merge nodes built inside [bind (watch structure)]: a change of structure rebuilds every node
            (Incremental invalidates all the nodes the old right-hand side created).
     memo   the same, with each node made by Incremental's own [memoize_fun_by_key], keyed by the run of chunks it
            covers (its first and last chunks' ids and its count): the nodes are created in
            the scope [memoize_fun_by_key] was called in, outside the bind, so a rebuild finds and reuses the nodes for
            unchanged runs. This is the programmer naming nodes by hand; the table keeps every node it ever made.

     mergesort.exe out N K STICKY_ABOVE SEED p,q,... [MODE]      prints "OUT [...]" after the first run and each removal
     mergesort.exe bench N K STICKY_ABOVE SEED p,q,... [MODE]    one JSON line per step, as adapton-ml's bench prints

   In both, after each step and untimed, the output is checked against a stable sort from scratch of the elements
   then in the input; a mismatch exits 2. *)

module Symbol = Adapton.Symbol
module Inc = Incremental.Make ()

let ( >>| ) t f = Inc.map t ~f

(* ---- the input, as adapton-ml's Level_tree makes it (pure functions of the symbols) *)

let sticky_at = ref max_int
let is_sticky s = Symbol.level s >= !sticky_at

let sticky_symbol s =
  if not (is_sticky s) then s
  else
    let rec go k =
      let d = Symbol.call s (Symbol.nat k) in
      if is_sticky d then go (k + 1) else d
    in
    go 1

let sticky_input a =
  Array.of_list
    (Array.fold_right (fun (s, x) acc -> if is_sticky s then (s, x) :: (sticky_symbol s, x) :: acc else (s, x) :: acc) a [])

let chunk_boundary s k = Symbol.level s >= k * Symbol.level_unit

let chunk_input a k =
  let n = Array.length a in
  let out = ref [] and i = ref 0 in
  while !i < n do
    let s = fst a.(!i) in
    if is_sticky s then begin
      out := (s, [||]) :: !out;
      incr i
    end
    else begin
      let start = !i in
      incr i;
      while !i < n && (not (chunk_boundary (fst a.(!i)) k)) && not (is_sticky (fst a.(!i))) do
        incr i
      done;
      out := (s, Array.sub a start (!i - start)) :: !out
    end
  done;
  Array.of_list (List.rev !out)

(* ---- the incremental program *)

(* a chunk of the input: its symbol, an id minted when it is made, its elements in a variable. A run of chunks
   [first .. last] of [count] chunks names the same chunks for as long as it exists, since a removal only ever takes
   a chunk out of the list (a renamed chunk keeps its id) *)
type chunk = { mutable sym : Symbol.t; id : int; elems : (Symbol.t * int) array Inc.Var.t }

let next_id = ref 0

let new_chunk sym elems =
  incr next_id;
  { sym; id = !next_id; elems = Inc.Var.create elems }

(* stable, as Level_tree's sort_by_le and chunk_merge_by: equal elements keep their order, the left side first *)
let leaf_sort elems =
  let keyed = Array.map (fun (s, x) -> (x, s)) elems in
  Array.stable_sort (fun (x, _) (y, _) -> compare (x : int) y) keyed;
  keyed

let merge a b =
  let na = Array.length a and nb = Array.length b in
  if na = 0 then b
  else if nb = 0 then a
  else begin
    let out = Array.make (na + nb) a.(0) in
    let i = ref 0 and j = ref 0 in
    for o = 0 to na + nb - 1 do
      if !j >= nb || (!i < na && fst a.(!i) <= fst b.(!j)) then begin
        out.(o) <- a.(!i);
        incr i
      end
      else begin
        out.(o) <- b.(!j);
        incr j
      end
    done;
    out
  end

(* Level_tree.balanced_cut over an array of chunks: the run [start, start + n), n >= 2; the highest symbol level among
   positions n/3 to n - n/3 (relative), ties to the later *)
let balanced_cut (cs : chunk array) start n =
  let t = n / 3 in
  let lo = if t < 1 then 1 else t and hi = if t < 1 then n - 1 else n - t in
  let best = ref (-1) and bl = ref min_int in
  for i = lo to hi do
    let l = Symbol.level cs.(start + i).sym in
    if l >= !bl then begin
      best := i;
      bl := l
    end
  done;
  if !best < 0 then lo else !best

let empty = Inc.const [||]

type run = { cs : chunk array; start : int; n : int }

let memo = ref false
let memo_run : (run -> (int * Symbol.t) array Inc.t) ref = ref (fun _ -> assert false)

let rec run (r : run) =
  if r.n <= 1 then Inc.Var.watch r.cs.(r.start).elems >>| leaf_sort
  else
    let b = balanced_cut r.cs r.start r.n in
    let sub r = if !memo then !memo_run r else run r in
    let left = sub { r with n = b } and right = sub { r with start = r.start + b; n = r.n - b } in
    Inc.map2 left right ~f:merge

module Key = struct
  type t = int * int * int

  let compare = compare
  let hash = Hashtbl.hash
  let sexp_of_t (a, b, c) = Sexplib0.Sexp.List [ Sexplib0.Sexp.Atom (string_of_int a); Sexplib0.Sexp.Atom (string_of_int b); Sexplib0.Sexp.Atom (string_of_int c) ]
end

let key_of r = (r.cs.(r.start).id, r.cs.(r.start + r.n - 1).id, r.n)

let sorted_of structure =
  Inc.bind (Inc.Var.watch structure) ~f:(fun cs ->
      let n = Array.length cs in
      if n = 0 then empty else if !memo then !memo_run { cs; start = 0; n } else run { cs; start = 0; n })

(* ---- the edit (Level_tree.chunk_remove, over the array) *)

let remove structure s =
  let cs : chunk array = Inc.Var.value structure in
  let n = Array.length cs in
  let without i = Array.append (Array.sub cs 0 i) (Array.sub cs (i + 1) (n - i - 1)) in
  let rec go i =
    if i < n then begin
      let c = cs.(i) in
      let el = Inc.Var.value c.elems in
      if Symbol.equal c.sym s then begin
        let len = Array.length el in
        let rest = if len = 0 then [||] else Array.sub el 1 (len - 1) in
        if i > 0 && not (is_sticky cs.(i - 1).sym) then begin
          let p = cs.(i - 1) in
          Inc.Var.set p.elems (Array.append (Inc.Var.value p.elems) rest);
          Inc.Var.set structure (without i)
        end
        else if Array.length rest = 0 then Inc.Var.set structure (without i)
        else begin
          (* renamed for its next element: the same chunk (its id and variable) under the new symbol, so that ids
             are only ever removed from the list, never inserted, and a run of chunks is known by its first and last
             ids and its count; the structure is set anew, since the cut reads the chunk's symbol *)
          c.sym <- fst rest.(0);
          Inc.Var.set c.elems rest;
          Inc.Var.set structure (Array.copy cs)
        end
      end
      else if Array.exists (fun (t, _) -> Symbol.equal t s) el then
        Inc.Var.set c.elems (Array.of_list (List.filter (fun (t, _) -> not (Symbol.equal t s)) (Array.to_list el)))
      else go (i + 1)
    end
  in
  go 0

(* ---- from scratch, for the check: every element now in the input, sorted stably *)

let from_scratch structure =
  let all = Array.concat (Array.to_list (Array.map (fun c -> Inc.Var.value c.elems) (Inc.Var.value structure))) in
  Array.map fst (leaf_sort all)

let check structure out =
  let want = from_scratch structure and got = Array.map fst out in
  if want <> got then begin
    prerr_endline "mergesort (incremental): the output differs from a sort from scratch";
    exit 2
  end

(* (bench-ml-perf) allocation and Incremental's own counts since the last call, as JSON fields *)
let counts =
  let module S = Inc.State in
  let snap () = (Gc.minor_words (), (Gc.quick_stat ()).major_words, S.num_nodes_created S.t, S.num_nodes_recomputed S.t, S.num_nodes_changed S.t, S.num_nodes_invalidated S.t) in
  let last = ref (snap ()) in
  fun () ->
    let (w, m, cr, rc, ch, inv) = snap () and (w0, m0, cr0, rc0, ch0, inv0) = !last in
    last := snap ();
    Printf.sprintf ", \"minor_w\": %.0f, \"major_w\": %.0f, \"created\": %d, \"recomputed\": %d, \"changed\": %d, \"invalidated\": %d" (w -. w0) (m -. m0) (cr - cr0) (rc - rc0) (ch - ch0) (inv - inv0)

let () =
  let a = Sys.argv in
  let i j = int_of_string a.(j) in
  let mode_name = a.(1) in
  let n, k, s, seed = (i 2, i 3, i 4, i 5) in
  let removals = List.filter_map int_of_string_opt (String.split_on_char ',' a.(6)) in
  let mode = if Array.length a > 7 then a.(7) else "memo" in
  memo := mode = "memo";
  if !memo then
    memo_run := Base.Staged.unstage (Inc.memoize_fun_by_key ~initial_size:1024 (module Key) key_of (fun r -> run r));
  let us t0 = int_of_float ((Unix.gettimeofday () -. t0) *. 1e6) in
  let print_out o = print_endline ("OUT [" ^ String.concat ", " (Array.to_list (Array.map (fun (x, _) -> string_of_int x) o)) ^ "]") in
  ignore (counts ());
  let t0 = Unix.gettimeofday () in
  sticky_at := (k + s) * Symbol.level_unit;
  let raw = Array.map (fun (i, x) -> (Symbol.nat i, x)) (Adapton.Random.generate_random_input seed n) in
  let structure = Inc.Var.create (Array.map (fun (sym, el) -> new_chunk sym el) (chunk_input (sticky_input raw) k)) in
  let obs = Inc.observe (sorted_of structure) in
  Inc.stabilize ();
  let o = Inc.Observer.value_exn obs in
  let first = us t0 in
  let c = counts () in
  check structure o;
  if mode_name = "bench" then
    Printf.printf "{\"exp\": \"mergesort\", \"mode\": \"%s\", \"n\": %d, \"k\": %d, \"step\": \"first\", \"us\": %d, \"len\": %d%s}\n%!" mode n k
      first (Array.length o) c
  else print_out o;
  List.iteri
    (fun j p ->
      ignore (counts ());
      let t0 = Unix.gettimeofday () in
      remove structure (sticky_symbol (fst raw.(p)));
      Inc.stabilize ();
      let o = Inc.Observer.value_exn obs in
      let r = us t0 in
      let c = counts () in
      check structure o;
      if mode_name = "bench" then
        Printf.printf "{\"exp\": \"mergesort\", \"mode\": \"%s\", \"n\": %d, \"k\": %d, \"step\": \"remove %d\", \"pos\": %d, \"us\": %d, \"len\": %d%s}\n%!"
          mode n k j p r (Array.length o) c
      else print_out o)
    removals
