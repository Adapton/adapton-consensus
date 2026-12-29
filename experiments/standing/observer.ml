open Adapton
module S = Standing

let replay input =
  let flags = Array.to_list Sys.argv in
  let spans = Stdlib.List.mem "--spans" flags in
  set_mode (if Stdlib.List.mem "--counts" flags then Performance else History);
  reset_stats ();
  let name = Symbol.text in
  let branch = cell (name "branch") true in
  let x = cell (name "left-input") 2 in
  let y = cell (name "right-input") 2 in
  let diamond = Stdlib.List.mem "--diamond" flags in
  let select =
    if diamond then (
      let a = thunk (name "x-arm") (fun () -> get x + 1) () in
      let b = thunk (name "y-arm") (fun () -> get y * 2) () in
      fun () -> force (if get branch then a else b))
    else fun () -> get (if get branch then x else y) in
  let pick = thunk (name "pick-input") select () in
  let left = thunk (name "left-root") (fun () -> force pick + 1) () in
  let right = thunk (name "right-root") (fun () -> 2 * force pick) () in
  let traps = Hashtbl.create 2 in
  if diamond then (
    let join = thunk (name "join") (fun () ->
      let a = force left in a + force right) () in
    Hashtbl.add traps "join" join);
  let root = function "pick-input" -> pick | "left-root" -> left | "right-root" -> right | r -> Hashtbl.find traps r in
  let g = S.group () and h = S.group () in
  let group = function "g" -> g | "h" -> h | _ -> assert false in
  let observers = Hashtbl.create 4 in
  let run = function
    | ["traps"] ->
        Stdlib.List.iter (fun (r,input) ->
          let t = thunk (name r) (fun () ->
            if get branch then 1 else force (thunk_at (name input))) () in
          Hashtbl.add traps r t)
          ["trap-left","left-input";"trap-right","right-input"]
    | ["put";"branch";v] -> put branch (bool_of_string v)
    | ["put";"left-input";v] -> put x (int_of_string v)
    | ["put";"right-input";v] -> put y (int_of_string v)
    | ["observe";grp;id;r] -> Hashtbl.add observers id (S.observe (group grp) (root r))
    | ["checkpoint";r] -> checkpoint (root r)
    | ["stabilize";grp] ->
        if spans then time_begin grp;
        S.stabilize (group grp);
        if spans then time_end grp
    | ["release";id] -> S.release (Hashtbl.find observers id)
    | ["value";id] ->
        let o = Hashtbl.find observers id in
        (match S.value o with
         | v -> Printf.printf "%d " v
         | exception Invalid_argument msg when msg="Standing: released observer" ->
             print_string "released ")
    | ["force";r] -> Printf.printf "%d " (force (root r))
    | _ -> failwith "bad command" in
  (try while true do run (String.split_on_char ' ' (input_line input)) done
   with End_of_file -> ());
  print_newline ();
  print_endline (String.concat " " (Array.to_list (Array.map string_of_int (count_vector_v8 ()))));
  print_endline (History.to_json (history ()))

let () =
  match Array.to_list Sys.argv with
  | [_; "--recover"; path] ->
      (match replay stdin with
       | () -> failwith "expected failed session"
       | exception (Failure msg | Invalid_argument msg) -> prerr_endline msg);
      let ic = open_in path in
      Fun.protect ~finally:(fun () -> close_in ic) (fun () -> replay ic)
  | _ -> replay stdin
