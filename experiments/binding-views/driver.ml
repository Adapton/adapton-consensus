open Adapton

external now : unit -> int = "monotonic_ns" [@@noalloc]

let read () = Scanf.scanf " %d" Fun.id
let n = read ()
let watch = read ()
let k = read ()
let edits = read ()
let tags = Array.make (n + 1) 0
let levels = Array.copy tags

let () =
  for i = 1 to n do
    tags.(i) <- read ();
    levels.(i) <- read ()
  done

let trace =
  Array.init edits (fun _ ->
      let i = read () in
      (i, read ()))

type expr =
  | Int of int
  | Float of float
  | Var of int
  | Add of expr * expr
  | Gt of expr * expr
  | If of expr * expr * expr

let x, y, z = (0, 1, 2)

let decode = function
  | 10 -> (x, Float 1.5)
  | 11 -> (y, Int 1)
  | 12 -> (z, Add (Var x, Var x))
  | 13 -> (x, Add (Var x, Int 1))
  | 14 -> (y, If (Gt (Var x, Int 0), Add (Var x, Int 1), Int 0))
  | 15 -> (z, If (Gt (Var y, Int 0), Add (Var y, Var x), Var y))
  | 16 -> (x, Add (Var z, Int 1))
  | 17 -> (y, Gt (Var x, Int 0))
  | 18 -> (z, If (Var y, Var x, Int 0))
  | t when t >= 1 && t <= 9 -> (x, Int t)
  | _ -> invalid_arg "definition"

let defs = Array.init 19 (fun t -> decode (max 1 t))
let empty = Array.make 3 (0, 3)
let arithmetic = function 1 | 2 -> 1 | _ -> 0

let rec check env = function
  | Int _ -> (0, 0)
  | Float _ -> (1, 0)
  | Var v ->
      let id, t = env.(v) in
      (t, Bool.to_int (id = 0))
  | (Add (l, r) | Gt (l, r)) as op ->
      let a, e = check env l in
      let b, f = check env r in
      ((match op with Gt _ -> 2 | _ -> 0), e + f + arithmetic a + arithmetic b)
  | If (c, l, r) ->
      let t, g = check env c in
      let a, e = check env l in
      let b, f = check env r in
      ( (if a = 3 then b else a),
        g + e + f
        + Bool.to_int (t = 0 || t = 1)
        + Bool.to_int (a <> b && a <> 3 && b <> 3) )

let scan lo hi before =
  let env = Array.copy before in
  let a = Array.make 8 0 in
  for i = lo to hi do
    let tag = tags.(i) in
    let name, rhs = defs.(tag) in
    let ty, e = check env rhs in
    if i = watch then (
      a.(3) <- tag;
      a.(4) <- fst env.(x);
      a.(5) <- snd env.(x);
      a.(6) <- ty;
      a.(7) <- e);
    a.(0) <- a.(0) + e;
    env.(name) <- (i, ty)
  done;
  a.(1) <- fst env.(x);
  a.(2) <- snd env.(x);
  (a, env)

let leaf (lo, hi, rev, before, after) =
  ignore (get rev);
  let a, env = scan lo hi (get before) in
  put after env;
  a

let join (l, r) =
  let a = force l in
  let b = Array.copy (force r) in
  b.(0) <- a.(0) + b.(0);
  if a.(3) <> 0 then Array.blit a 3 b 3 5;
  b

let build () =
  let cuts = ref [] in
  for i = 1 to n do
    if levels.(i) >= k || i = n then cuts := i :: !cuts
  done;
  let origin = cell (Symbol.nat 0) empty in
  let handles = Array.make (n + 1) None in
  let prev = ref origin and start = ref 1 in
  let nodes =
    Array.map
      (fun hi ->
        let lo = !start in
        let rev = cell (Symbol.nat (4 * hi)) 0 in
        for i = lo to hi do
          handles.(i) <- Some rev
        done;
        let after = cell (Symbol.nat ((4 * hi) + 1)) empty in
        let t =
          thunk (Symbol.nat ((4 * hi) + 2)) leaf (lo, hi, rev, !prev, after)
        in
        prev := after;
        start := hi + 1;
        t)
      (Array.of_list (Stdlib.List.rev !cuts))
  in
  let rec tree l r =
    if l = r then nodes.(l)
    else
      let m = (l + r) / 2 in
      let left = tree l m in
      let right = tree (m + 1) r in
      thunk (Symbol.nat ((4 * m) + 3)) join (left, right)
  in
  let root = tree 0 (Array.length nodes - 1) in
  fun i j ->
    if i <> 0 then put (Option.get handles.(i)) j;
    force root

let replay path =
  set_mode History;
  let report a =
    Printf.printf "OUT [%s]\n"
      (String.concat "," (Array.to_list (Array.map string_of_int a)))
  in
  let f, answer =
    timed "initial" (fun () ->
        let f = build () in
        (f, f 0 0))
  in
  report answer;
  Array.iteri
    (fun j (i, tag) ->
      report
        (timed "repair" (fun () ->
             tags.(i) <- tag;
             f i (j + 1))))
    trace;
  let out = open_out path in
  output_string out (History.to_json (history ()));
  close_out out

let () =
  if Sys.argv.(1) = "history" then (
    replay Sys.argv.(2);
    exit 0);
  set_mode Timing;
  if Sys.int_size < 63 || now () < 0 then failwith "need 64-bit monotonic clock";
  let inc = Sys.argv.(1) = "inc" in
  let f = ref (fun _ _ -> fst (scan 1 n empty)) in
  let rows =
    Array.init (edits + 1) (fun j ->
        let i, t = if j = 0 then (0, 0) else trace.(j - 1) in
        let t0 = now () in
        if j = 0 && inc then f := build ();
        tags.(i) <- t;
        let a = !f i j in
        (a, now () - t0))
  in
  Array.iter
    (fun (a, t) ->
      Array.iter (Printf.printf "%d ") a;
      Printf.printf "%d\n" t)
    rows
