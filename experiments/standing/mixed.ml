(* Appended to the standard typecheck driver after step. *)
module S = Standing
let diagnostics (last,keys) =
  let trie = get last in
  Array.map (fun x ->
    let key = Symbol.text x in
    let t = Option.value ~default:TUnknown (H.find trie key) in
    let errors : int = get (cell_at (Symbol.call (Symbol.text "errors") key)) in
    100 * ty_code t + errors) keys
let view (root,args) = force root; diagnostics args

let () =
  let line () = String.split_on_char ' ' (read_line ()) in
  let large,n,k,manual = match line () with
    | [shape;n;k;m] -> shape="large",int_of_string n,int_of_string k,m="manual"
    | _ -> failwith "header" in
  set_mode History; reset_stats ();
  let defs = program large n in
  let empty = H.empty ~name:(Symbol.text "ctx") ~depth:(H.depth_for (Array.length defs)) in
  let items = Array.map (fun (x,e) -> Symbol.text ("def-"^x),(x,e)) defs in
  let lp = Loop.make ~name:(Symbol.text "defs") ~k items ~init:empty step in
  let root = Option.get lp.root in
  let args = Loop.value_after lp (2*n-1), Array.map fst defs in
  let panel = thunk (Symbol.text "problems") view (root,args) in
  let group = S.group () and handle = ref None and active = ref false in
  let emit codes =
    let ints xs = String.concat "," (Array.to_list (Array.map string_of_int xs)) in
    Printf.printf "%s|%s\n" (ints (count_vector_v8 ())) (ints codes) in
  emit [||];
  let command = function
    | ["observe"] ->
        assert (not !active);
        if manual then force root else handle := Some (S.observe group root);
        active := true; checkpoint root; [||]
    | ["release"] ->
        if not manual then S.release (Option.get !handle);
        active := false; [||]
    | ["edit";i;kind] ->
        let j = int_of_string i in
        Loop.replace lp (2*j) (fst defs.(2*j),edit_exp j kind); [||]
    | ["batch"] ->
        (if manual then (if !active then force root) else S.stabilize group);
        if !active then checkpoint root;
        [||]
    | ["panel"] -> let codes = force panel in checkpoint panel; codes
    | ["inspect"] -> diagnostics args
    | _ -> failwith "command" in
  (try while true do emit (command (line ())) done with End_of_file -> ());
  print_endline (History.to_json (history ()))