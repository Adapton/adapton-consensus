(* From-scratch specification. Independent of either driver's compact environment. *)
module Names = Map.Make (String)

type ty = Int | Float | Bool | Unknown

type expr =
  | Number of int
  | Decimal of float
  | Name of string
  | Plus of expr * expr
  | Greater of expr * expr
  | If of expr * expr * expr

type diagnostic =
  | Unbound of string
  | ExpectedInt
  | ExpectedBool
  | BranchMismatch

let code = function Int -> 0 | Float -> 1 | Bool -> 2 | Unknown -> 3
let x = Name "x"
let y = Name "y"

let definition = function
  | 10 -> ("x", Decimal 1.5)
  | 11 -> ("y", Number 1)
  | 12 -> ("z", Plus (x, x))
  | 13 -> ("x", Plus (x, Number 1))
  | 14 -> ("y", If (Greater (x, Number 0), Plus (x, Number 1), Number 0))
  | 15 -> ("z", If (Greater (y, Number 0), Plus (y, x), y))
  | 16 -> ("x", Plus (Name "z", Number 1))
  | 17 -> ("y", Greater (x, Number 0))
  | 18 -> ("z", If (y, x, Number 0))
  | n when n >= 1 && n <= 9 -> ("x", Number n)
  | _ -> invalid_arg "definition"

let visible env name =
  Option.value (Names.find_opt name env) ~default:(0, Unknown)

let infer env expr =
  let diagnostics = ref [] in
  let report d = diagnostics := d :: !diagnostics in
  let rec visit = function
    | Number _ -> Int
    | Decimal _ -> Float
    | Name v -> (
        match Names.find_opt v env with
        | Some (_, t) -> t
        | None ->
            report (Unbound v);
            Unknown)
    | Plus (l, r) ->
        operand l;
        operand r;
        Int
    | Greater (l, r) ->
        operand l;
        operand r;
        Bool
    | If (c, l, r) -> (
        (match visit c with Int | Float -> report ExpectedBool | _ -> ());
        let a = visit l in
        let b = visit r in
        match (a, b) with
        | Unknown, t | t, Unknown -> t
        | _ when a = b -> a
        | _ ->
            report BranchMismatch;
            a)
  and operand e =
    match visit e with
    | Float | Bool -> report ExpectedInt
    | Int | Unknown -> ()
  in
  let t = visit expr in
  (t, List.rev !diagnostics)

let check program watch =
  let env = ref Names.empty and errors = ref 0 and point = ref [] in
  Array.iteri
    (fun j tag ->
      let name, expr = definition tag in
      let t, ds = infer !env expr in
      let count = List.length ds in
      (if j + 1 = watch then
         let slot, prior = visible !env "x" in
         point := [ tag; slot; code prior; code t; count ]);
      errors := !errors + count;
      env := Names.add name (j + 1, t) !env)
    program;
  let slot, t = visible !env "x" in
  print_endline
    (String.concat " "
       (List.map string_of_int (!errors :: slot :: code t :: !point)))

let read () = Scanf.scanf " %d" Fun.id

let () =
  let n = read () in
  let watch = read () in
  ignore (read ());
  let count = read () in
  let program =
    Array.init n (fun _ ->
        let tag = read () in
        ignore (read ());
        tag)
  in
  check program watch;
  for _ = 1 to count do
    let slot = read () in
    let tag = read () in
    program.(slot - 1) <- tag;
    check program watch
  done
