(* The type-checking experiment (experiments.json's "typecheck") in Jane Street's Incremental, for comparison only:
   Incremental keeps no history in the standard's format, so this driver takes no part in the consensus. It measures
   the experiment's outputs and costs.

   The language, its checking rules, the programs and the edits are adapton-ml/experiments/typecheck.ml's, copied here
   unchanged (the checker, vars_of, b_body, program, edit_exp, scratch). What differs is the incremental program
   around the checker. adapton-ml's keeps the context as a hash trie with a version per definition, and each
   definition's check is a thunk that reads, by projected gets, only the trie entries for the variables it uses.
   Incremental has no projected reads: a node depends on another node's whole value. Two faithful versions:

     direct   each definition's check depends on the type nodes of exactly the variables it uses, found by name when
              the check is built: [bind (watch expression)] resolves the expression's variables to the earlier
              definitions' type nodes, then maps the checker over them. The context is not a data structure at all;
              Incremental's own edges are the lookups. This is how one would write it in Incremental, and it gets
              the precision adapton-ml's projections get.
     context  the context threaded as a value, as the experiment describes it: a persistent map (OCaml's Map) per
              definition, [ctx_j = add x_j t_j ctx_(j-1)], and each check a node over its expression and the whole
              map before it. Without projections, a change to one type changes every later map, and every later
              check runs again (cut off only where a map is unchanged).

     typecheck.exe out SHAPE N K EDITS [MODE]     prints "OUT [...]" after the first run and each edit, as adapton-ml's
                                                  history mode does (tools/typecheck_ref.py makes the same from scratch)
     typecheck.exe bench SHAPE N K [MODE]         one JSON line per edit, as adapton-ml's bench prints (K is ignored:
                                                  Incremental has no chunking of the definitions to choose)

   After each step, untimed, the outputs are checked against the statics from scratch; a mismatch exits 2. *)

module Inc = Incremental.Make ()

type ty = TInt | TFloat | TBool | TUnknown
type exp = Int of int | Float of float | Var of string | Bin of string * exp * exp | Gt of exp * exp | If of exp * exp * exp

let ty_code = function TInt -> 0 | TFloat -> 1 | TBool -> 2 | TUnknown -> 3

(* ---- the checker, the programs and the edits: adapton-ml/experiments/typecheck.ml's *)

let rec check (look : string -> ty option) (e : exp) : ty * int =
  let arith t = match t with TFloat | TBool -> 1 | TInt | TUnknown -> 0 in
  match e with
  | Int _ -> (TInt, 0)
  | Float _ -> (TFloat, 0)
  | Var x -> ( match look x with Some t -> (t, 0) | None -> (TUnknown, 1))
  | Bin (_, a, b) ->
      let ta, ea = check look a in
      let tb, eb = check look b in
      (TInt, ea + eb + arith ta + arith tb)
  | Gt (a, b) ->
      let ta, ea = check look a in
      let tb, eb = check look b in
      (TBool, ea + eb + arith ta + arith tb)
  | If (c, a, b) ->
      let tc, ec = check look c in
      let ta, ea = check look a in
      let tb, eb = check look b in
      let ecnd = match tc with TInt | TFloat -> 1 | TBool | TUnknown -> 0 in
      let ebr = if ta <> tb && ta <> TUnknown && tb <> TUnknown then 1 else 0 in
      ((if ta = TUnknown then tb else ta), ec + ea + eb + ecnd + ebr)

let vars_of e =
  let rec go acc = function
    | Int _ | Float _ -> acc
    | Var x -> if List.mem x acc then acc else x :: acc
    | Bin (_, a, b) | Gt (a, b) -> go (go acc a) b
    | If (c, a, b) -> go (go (go acc c) a) b
  in
  List.rev (go [] e)

let b_body large i =
  let a = Var (Printf.sprintf "a%d" i) and prev = if i = 0 then Int 0 else Var (Printf.sprintf "b%d" (i - 1)) in
  if not large then Bin ("+", a, prev)
  else
    let term j = If (Gt (a, Int j), Bin ("-", Bin ("*", a, Int (j + 2)), prev), Bin ("+", prev, Int j)) in
    List.fold_left (fun acc j -> Bin ("+", acc, term j)) (term 0) [ 1; 2; 3; 4; 5 ]

let program large n =
  Array.init (2 * n) (fun j ->
      let i = j / 2 in
      if j mod 2 = 0 then (Printf.sprintf "a%d" i, Int i) else (Printf.sprintf "b%d" i, b_body large i))

let edit_exp i = function
  | "same" -> Bin ("+", Int i, Int 1000)
  | "new" -> Float 1.5
  | "orig" -> Int i
  | k -> failwith ("typecheck: no edit kind " ^ k)

let scratch defs =
  Array.fold_left
    (fun (ctx, errs) (x, e) ->
      let t, er = check (fun y -> List.assoc_opt y ctx) e in
      ((x, t) :: ctx, errs + er))
    ([], 0) defs

(* ---- the incremental programs *)

let checks = ref 0

module SMap = Map.Make (String)

type run = { exps : exp Inc.Var.t array; res : (ty * int) Inc.Observer.t array }

let setup mode (defs : (string * exp) array) =
  let n = Array.length defs in
  (* heights grow with the chain of definitions (b_i reads b_(i-1)); the default limit is 128 *)
  Inc.State.set_max_height_allowed Inc.State.t ((8 * n) + 256);
  let exps = Array.map (fun (_, e) -> Inc.Var.create e) defs in
  let res =
    match mode with
    | "direct" ->
        let pos = Hashtbl.create n in
        Array.iteri (fun j (x, _) -> if not (Hashtbl.mem pos x) then Hashtbl.add pos x j) defs;
        let tys = Array.make n (Inc.const TUnknown) in
        Array.mapi
          (fun j _ ->
            let r =
              Inc.bind (Inc.Var.watch exps.(j)) ~f:(fun e ->
                  let deps =
                    List.filter_map
                      (fun x -> match Hashtbl.find_opt pos x with Some p when p < j -> Some (Inc.map tys.(p) ~f:(fun t -> (x, t))) | _ -> None)
                      (vars_of e)
                  in
                  Inc.map (Inc.all deps) ~f:(fun found ->
                      incr checks;
                      check (fun x -> List.assoc_opt x found) e))
            in
            tys.(j) <- Inc.map r ~f:fst;
            r)
          defs
    | "context" ->
        let ctx = ref (Inc.const SMap.empty) in
        Array.mapi
          (fun j (x, _) ->
            let before = !ctx in
            let r =
              Inc.map2 (Inc.Var.watch exps.(j)) before ~f:(fun e c ->
                  incr checks;
                  check (fun y -> SMap.find_opt y c) e)
            in
            let t = Inc.map r ~f:fst in
            ctx := Inc.map2 before t ~f:(fun c t -> SMap.add x t c);
            r)
          defs
    | m -> failwith ("typecheck: no mode " ^ m)
  in
  let res = Array.map Inc.observe res in
  Inc.stabilize ();
  { exps; res }

let edit r j e =
  Inc.Var.set r.exps.(j) e;
  Inc.stabilize ()

let outputs r = Array.map (fun o -> let t, errs = Inc.Observer.value_exn o in (100 * ty_code t) + errs) r.res

(* the statics from scratch, for the check: each definition sees the ones before it *)
let statics defs =
  let ctx = Hashtbl.create 64 in
  Array.map
    (fun (x, e) ->
      let t, errs = check (Hashtbl.find_opt ctx) e in
      Hashtbl.replace ctx x t;
      (100 * ty_code t) + errs)
    defs

let verify r defs =
  if outputs r <> statics defs then begin
    prerr_endline "typecheck (incremental): the outputs differ from the statics from scratch";
    exit 2
  end

let parse_edits s =
  List.filter_map
    (fun p -> match String.split_on_char ':' p with [ i; kind ] -> Some (int_of_string i, kind) | _ -> None)
    (String.split_on_char ',' s)

let () =
  let a = Sys.argv in
  match a.(1) with
  | "out" ->
      let large = a.(2) = "large" and n = int_of_string a.(3) in
      let mode = if Array.length a > 6 then a.(6) else "direct" in
      let defs = program large n in
      let r = setup mode defs in
      let print () =
        verify r defs;
        print_endline ("OUT [" ^ String.concat ", " (Array.to_list (Array.map string_of_int (outputs r))) ^ "]")
      in
      print ();
      List.iter
        (fun (i, kind) ->
          defs.(2 * i) <- (fst defs.(2 * i), edit_exp i kind);
          edit r (2 * i) (snd defs.(2 * i));
          print ())
        (parse_edits a.(5))
  | "bench" ->
      let shape = a.(2) and n = int_of_string a.(3) and k = int_of_string a.(4) in
      let mode = if Array.length a > 5 then a.(5) else "direct" in
      let defs = program (shape = "large") n in
      let t0 = Unix.gettimeofday () in
      let r = setup mode (Array.copy defs) in
      let build = Unix.gettimeofday () -. t0 in
      verify r defs;
      let us s = int_of_float (s *. 1e6) in
      List.iter
        (fun (i, kind) ->
          checks := 0;
          defs.(2 * i) <- (fst defs.(2 * i), edit_exp i kind);
          let t0 = Unix.gettimeofday () in
          edit r (2 * i) (snd defs.(2 * i));
          let repair = Unix.gettimeofday () -. t0 in
          let rechecked = !checks in
          let t0 = Unix.gettimeofday () in
          ignore (Sys.opaque_identity (scratch defs));
          let scr = Unix.gettimeofday () -. t0 in
          verify r defs;
          Printf.printf
            "{\"shape\": \"%s\", \"mode\": \"%s\", \"defs\": %d, \"k\": %d, \"edit\": \"%d:%s\", \"build_us\": %d, \"rechecked\": %d, \"repair_us\": %d, \"scratch_us\": %d}\n%!"
            shape mode (2 * n) k i kind (us build) rechecked (us repair) (us scr))
        (List.concat_map (fun i -> [ (i, "same"); (i, "new"); (i, "orig") ]) [ 0; n / 2; n - 1 ])
  | m -> failwith ("typecheck: no mode " ^ m)
