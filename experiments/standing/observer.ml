open Adapton
module S = Standing

let () =
  set_mode History;
  let name = Symbol.text in
  let branch = cell (name "branch") true in
  let x = cell (name "left-input") 2 in
  let y = cell (name "right-input") 2 in
  let pick = thunk (name "pick-input") (fun () -> get (if get branch then x else y)) () in
  let left = thunk (name "left-root") (fun () -> force pick + 1) () in
  let right = thunk (name "right-root") (fun () -> 2 * force pick) () in
  let traps = Hashtbl.create 2 in
  let root = function "left-root" -> left | "right-root" -> right | r -> Hashtbl.find traps r in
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
    | ["stabilize";grp] -> S.stabilize (group grp)
    | ["release";id] -> S.release (Hashtbl.find observers id)
    | ["value";id] ->
        let o = Hashtbl.find observers id in
        (match S.value o with
         | v -> Printf.printf "%d " v
         | exception Invalid_argument msg when msg="Standing: released observer" ->
             print_string "released ")
    | ["force";r] -> Printf.printf "%d " (force (root r))
    | _ -> failwith "bad command" in
  (try while true do run (String.split_on_char ' ' (read_line ())) done
   with End_of_file -> ());
  print_newline ();
  print_endline (History.to_json (history ()))
