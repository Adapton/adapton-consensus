(* A private lazy tree, one execution per chunk. Each child has exactly
   one parent in a fixed trie version. Cache by path without hashing. *)
type local = {
  ptr : ty H.node cell;
  mutable view : view option;
  mutable dirty : bool;
}
and view = Fork of int * local * local | Bucket of int * (Symbol.t * ty) list
let local ptr = {ptr; view=None; dirty=false}
let reads = ref 0
let writes = ref 0
let fetch t = match t.view with
  | Some v -> v
  | None ->
    incr reads;
    let v = match get t.ptr with
      | H.Branch (n,l,r) -> Fork (n,local l,local r)
      | H.Leaf (n,xs) -> Bucket (n,xs)
    in t.view <- Some v; v
let child key i l r = if H.bit key i = 0 then l else r
let rec find_local t i key = match fetch t with
  | Fork (_,l,r) -> find_local (child key i l r) (i+1) key
  | Bucket (_,xs) -> Stdlib.List.assoc_opt key xs
let rec apply t i key value =
  t.dirty <- true;
  match fetch t with
  | Fork (_,l,r) -> apply (child key i l r) (i+1) key value
  | Bucket (n,xs) -> t.view <- Some (Bucket (n,H.update key (H.Set value) xs))
let rec flush name path t =
  if not t.dirty then t.ptr,0 else
  let contents,diff = match fetch t with
    | Bucket (n,xs) ->
      let m = Stdlib.List.length xs in H.Leaf (m,xs),m-n
    | Fork (n,l,r) ->
      let a,x = flush name (path^"0") l in
      let b,y = flush name (path^"1") r in
      H.Branch(n+x+y,a,b),x+y
  in incr writes; cell (H.node_name name path) contents,diff

let mode = Sys.argv.(1)
let shadow = Sys.argv.(2)="shadow"
let refine = Sys.getenv_opt "REFINE" = Some "yes"
let output s = cell_at (Symbol.call (Symbol.text "errors") s)
let batch before s items =
  let base : ty H.t = get before in
  let root = local base.root in
  let aux = Hashtbl.create (Array.length items) in
  let lookup x = match Hashtbl.find_opt aux x with
    | Some t -> Some t
    | None ->
      let k = Symbol.text x in
      if mode="project" then H.find base k else find_local root 0 k
  in
  let codes = Array.map (fun (x,e) ->
    incr checks;
    let ty,err = check lookup e in
    Hashtbl.replace aux x ty;
    100 * ty_code ty + err) items in
  Hashtbl.iter (fun x ty -> apply root 0 (Symbol.text x) ty) aux;
  let name = Symbol.call (Symbol.text "batch") s in
  let ptr,_ = flush name "/" root in
  put (output s) codes;
  {base with name;root=ptr}

let build defs k =
  trie_depth := Option.map int_of_string (Sys.getenv_opt "TRIE_DEPTH");
  let n = Array.length defs in
  if mode="fine" then (
    let r = setup ~k:0 defs in
    let emit = if refine then (
      let cells = Array.map (fun (x,_) -> output (Symbol.text x)) defs in
      fun () -> Array.map get cells
    ) else (fun () -> Array.map (fun (x,_) -> (get (output (Symbol.text x)) : int)) defs) in
    n,edit r,emit,(fun () -> get (Loop.value_after r.lp (n-1)))
  ) else (
    let sym i = Symbol.text ("def-"^(if shadow then
      (if i mod 2=0 then "a" else "b")^string_of_int (i/2) else fst defs.(i))) in
    let cap = match mode with "cap8" -> 8 | "cap16" -> 16 | "cap32" -> 32 | _ -> max_int in
    let start = ref 0 in
    let cut i =
      let level = Symbol.whole_level (sym i) in
      if i=0 || level>=k || i - !start >= cap then (start:=i;true) else false in
    let starts = Array.of_list (Stdlib.List.filter cut (Stdlib.List.init n Fun.id)) in
    let m = Array.length starts in
    let owner = Array.make n 0 in
    let items = Array.mapi (fun j i ->
      let stop = if j+1=m then n else starts.(j+1) in
      Array.fill owner i (stop-i) j;
      sym i, Array.sub defs i (stop-i)) starts in
    let init = H.empty ~name:(Symbol.text "ctx") ~depth:(Option.value !trie_depth ~default:(H.depth_for n)) in
    let lp = Loop.make ~name:(Symbol.text "defs") ~k:0 items ~init batch in
    ignore (Loop.run lp);
    let patch i e =
      defs.(i) <- fst defs.(i),e;
      let j=owner.(i) in
      let chunk=Array.sub defs starts.(j) (Array.length (snd items.(j))) in
      Loop.replace lp j chunk;
      ignore (Loop.run lp)
    in
    let cells = if refine then Array.map (fun (s,_) -> output s) items else [||] in
    let emit () =
      let out=Array.make n 0 in
      Array.iteri (fun j (s,_) ->
        let row=get (if refine then cells.(j) else output s) in Array.blit row 0 out starts.(j) (Array.length row)) items;
      out in
    m,patch,emit,(fun () -> get (Loop.value_after lp (m-1)))
  )

let now = Unix.gettimeofday
let () =
  let shape=Sys.argv.(2) and n=int_of_string Sys.argv.(3) and k=int_of_string Sys.argv.(4) in
  chain := shape="chain";
  let defs=program (shape="large") (n/2) in
  if shadow then (
    assert (mode<>"fine");
    let key x=String.sub x 0 1 ^ string_of_int (int_of_string (String.sub x 1 (String.length x-1)) mod 4) in
    let rec rename = function
      | Var x -> Var (key x)
      | Bin (op,l,r) -> Bin (op,rename l,rename r)
      | Int i -> Int i
      | _ -> failwith "unexpected shadow input" in
    Array.iteri (fun i (x,e) -> defs.(i)<-key x,rename e) defs);
  let edits=Array.init 30 (fun j ->
    let i=if !chain then 0 else ((j/3)*7919+17) mod (n/2) in
    2*i,edit_exp i [|"same";"new";"orig"|].(j mod 3)) in
  let run validate =
    set_mode Performance; Gc.full_major ();
    let zero () = checks:=0; reads:=0; writes:=0 in
    zero ();
    let start=now () in
    let m,patch,emit,last=build defs k in
    let record j t =
      let t1=now () in
      let codes=emit () in
      let t2=now () in
      let plain=fresh defs in
      let t3=now () in
      if codes<>plain then failwith "output mismatch";
      if validate then (
        let trie=last () in
        assert (H.size trie=(if shadow then 8 else n));
        Array.iteri (fun i (x,_) ->
          if not shadow || i>=n-8 then assert (ty_code (Option.get (H.find trie (Symbol.text x))) = plain.(i)/100)) defs
      ) else Printf.printf "%s,%s,%d,%d,%d,%d,%.3f,%.3f,%.3f,%d,%d,%d\n"
          mode shape n k m j ((t1-.t)*.1e6) ((t2-.t1)*.1e6) ((t3-.t2)*.1e6) !checks !reads !writes
    in
    record (-1) start;
    Array.iteri (fun j (i,e) -> zero ();let t=now () in patch i e;record j t) edits
  in run false; if Array.length Sys.argv>5 then run true
