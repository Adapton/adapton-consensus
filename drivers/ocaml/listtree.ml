(* The list-tree experiment in adapton-ml: a list of named cells becomes a chunked level tree, and the tree a list
   again, each by a DCG (adapton-ml's List_tree), across edits to one element at a time. The precursor to the merge
   sort's input tree: with it, a program can edit its input as a tree, knowing the list the tree stands for.

   Two ways to edit, one experiment each:
     - list: the edits go to the input list: the cell before the element is put, found by the driver's own record of
       the list's order (no walk); the tree and the output list are repaired.
     - tree: the input list is only read once, to build the tree; the edits go to the tree (List_tree.remove and
       List_tree.replace, which descend from its root), as removing or replacing on the list and building the tree
       again from scratch would leave it; the output list is repaired.

   The program, in both:
     inputHead := the list (space inputList, the cell after each element named by its symbol)
     InTree := thunk { within space inputTree { List_tree.from_list K (inputHead) } }
     (tree only) treeRoot := force InTree
     OutList := thunk { within space outputList { List_tree.to_list (force InTree, or get treeRoot) } }
   The demand is OutList forced: the output list made (first run) or repaired (each edit), nothing more. After each
   force, prints "OUT [...]": the output's values, read with peek (outside the semantics: no edge, no demand).

     listtree.exe history NAME MODE N K SEED EDITS history.json      (MODE list or tree; EDITS p:remove or p:VALUE, ...)
     listtree.exe bench MODE N K SEED EDITS
         Performance mode, no history: one JSON line for the first run and one per edit (the edit, then the output
         forced again). *)

open Adapton
module LT = List_tree

let in_space = Symbol.text "inputTree"
let in_tree (k, head) = within_space in_space (fun () -> LT.from_list k head)
let out_list t = within_space (Symbol.text "outputList") (fun () -> LT.to_list (force t))
let out_list_root root = within_space (Symbol.text "outputList") (fun () -> LT.to_list (get root))

let parse_edits s =
  Stdlib.List.filter_map
    (fun e ->
      match String.split_on_char ':' e with
      | [ p; "remove" ] -> Some (int_of_string p, None)
      | [ p; v ] -> Some (int_of_string p, Some (int_of_string v))
      | _ -> None)
    (String.split_on_char ',' s)

(* the experiment's program; [after] is called after the first run and after each edit, with the output forced *)
let program ~tree_mode n k seed edits ~(first : (unit -> unit) -> (unit -> int array) -> unit) ~(after : int -> int -> int -> (unit -> unit) -> (unit -> int array) -> unit) =
  let raw = Array.map (fun (i, x) -> (Symbol.nat i, x)) (Random.generate_random_input seed n) in
  let head = within_space (Symbol.text "inputList") (fun () -> cell (Symbol.text "inputHead") (List.of_array raw)) in
  let tree = thunk (Symbol.text "InTree") in_tree (k, head) in
  let root = if tree_mode then Some (cell (Symbol.text "treeRoot") (force tree)) else None in
  let out =
    match root with Some r -> thunk (Symbol.text "OutList") out_list_root r | None -> thunk (Symbol.text "OutList") out_list tree
  in
  (* (forcing OutList makes or repairs the output, which is all the experiment demands; its values are read back with peek, outside the semantics, recording no edge) *)
  let vals () = LT.peek_vals (force out) in
  let force_out () = ignore (force out) in
  first force_out vals;
  (* the driver's record of the list: each position's neighbour before it, and its position, by symbol *)
  let pos_tbl = Hashtbl.create n in
  Array.iteri (fun i (s, _) -> Hashtbl.replace pos_tbl s i) raw;
  let pos s = Hashtbl.find pos_tbl s in
  let prev = Array.init n (fun i -> i - 1) and next = Array.init n (fun i -> if i + 1 < n then i + 1 else -1) in
  let list_cell i = if i < 0 then head else cell_at (Symbol.call (Symbol.text "inputList") (fst raw.(i))) in
  Stdlib.List.iteri
    (fun j (p, edit) ->
      let s = fst raw.(p) in
      let te = Unix.gettimeofday () in
      (match (edit, root) with
      | None, Some r -> LT.remove ~pos ~space:in_space r s
      | Some x, Some r -> LT.replace ~pos r s x
      | None, None -> put (list_cell prev.(p)) (get (list_cell p))
      | Some x, None -> put (list_cell prev.(p)) (Some { List.element = x; symbol = s; next = list_cell p }));
      (if edit = None then begin
         if prev.(p) >= 0 then next.(prev.(p)) <- next.(p);
         if next.(p) >= 0 then prev.(next.(p)) <- prev.(p)
       end);
      let edit_us = int_of_float ((Unix.gettimeofday () -. te) *. 1e6) in
      after j p edit_us force_out vals)
    edits

let print_out a = print_endline ("OUT [" ^ String.concat ", " (Array.to_list (Array.map string_of_int a)) ^ "]")

let () =
  let a = Sys.argv in
  let i j = int_of_string a.(j) in
  match a.(1) with
  | "history" ->
      let tree_mode = a.(3) = "tree" and n, k, seed = (i 4, i 5, i 6) in
      set_mode History;
      program ~tree_mode n k seed (parse_edits a.(7)) ~first:(fun _ v -> print_out (v ())) ~after:(fun _ _ _ _ v -> print_out (v ()));
      let oc = open_out a.(8) in
      output_string oc (History.to_json (history ()));
      close_out oc
  | "bench" ->
      let mode = a.(2) and n, k, seed = (i 3, i 4, i 5) in
      set_mode Performance;
      let us t0 = int_of_float ((Unix.gettimeofday () -. t0) *. 1e6) in
      let t0 = ref (Unix.gettimeofday ()) in
      program ~tree_mode:(mode = "tree") n k seed (parse_edits a.(6))
        ~first:(fun f v ->
          f ();
          let t = us !t0 and st = stats () in
          let len = Array.length (v ()) in
          Printf.printf "{\"exp\": \"listtree\", \"mode\": \"%s\", \"n\": %d, \"k\": %d, \"step\": \"first\", \"us\": %d, \"len\": %d, \"gets\": %d, \"reevals\": %d}\n%!"
            mode n k t len st.gets st.reevaluations;
          reset_stats ();
          t0 := Unix.gettimeofday ())
        ~after:(fun j p edit_us f v ->
          (* (the edit and the repair alone: the driver's own bookkeeping between edits is not timed) *)
          let tf = Unix.gettimeofday () in
          f ();
          let t = edit_us + us tf and st = stats () in
          let len = Array.length (v ()) in
          Printf.printf "{\"exp\": \"listtree\", \"mode\": \"%s\", \"n\": %d, \"k\": %d, \"step\": \"edit %d\", \"pos\": %d, \"us\": %d, \"edit_us\": %d, \"len\": %d, \"gets\": %d, \"reevals\": %d}\n%!"
            mode n k j p t edit_us len st.gets st.reevaluations;
          reset_stats ())
  | _ -> prerr_endline "listtree.exe history NAME MODE N K SEED EDITS out.json | bench MODE N K SEED EDITS"; exit 2
