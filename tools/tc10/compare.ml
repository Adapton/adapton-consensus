(* Fixed-order controls. A slot's identity is independent of its spelling. *)
let n=int_of_string Sys.argv.(3)
let k=int_of_string Sys.argv.(4)
let shape=Sys.argv.(2)
let adversary=Stdlib.List.mem shape ["fan";"gap";"flip"]
let scoped=adversary || shape="scope"
let label i = Symbol.text ("def-"^(if i mod 2=0 then "a" else "b")^string_of_int (i/2))
let groups limit =
  let start = ref 0 in
  let cut i =
    let level=Symbol.whole_level (label i) in
    if i=0 || level>=k || i - !start >= limit then (start:=i;true) else false in
  let starts=Array.of_list (Stdlib.List.filter cut (Stdlib.List.init n Fun.id)) in
  let owner=Array.make n 0 in
  let bounds=Array.mapi (fun j a ->
    let len=(if j+1=Array.length starts then n else starts.(j+1))-a in
    Array.fill owner a len j; a,len) starts in
  bounds,owner

let direct defs =
  let items=Array.mapi (fun i d -> label i,d) defs in
  let lp=Loop.make ~name:(Symbol.text "defs") ~k items ~init:TUnknown direct_step in
  ignore (Loop.run lp);
  let cells=Array.map (fun (x,_) -> output (Symbol.text x)) defs in
  Loop.chunk_count lp,(fun i -> Loop.replace lp i defs.(i); ignore (Loop.run lp)),
  (fun () -> Array.map get cells)

(* The slot plan resolves each use to an earlier group and offset. *)
let plan bounds defs =
  let env=Hashtbl.create n in
  Array.mapi (fun j (a,len) ->
    let s=label a in
    Array.init len (fun off ->
      let x,e=defs.(a+off) in
      let refs=Stdlib.List.map (fun y -> y,Hashtbl.find_opt env y) (vars_of e) in
      Hashtbl.replace env x (j,s,off);
      e,refs)) bounds
let slots _ s (j,items) =
  let codes=Array.make (Array.length items) 0 in
  let local=Array.make (Array.length items) TUnknown in
  let external_reads=Hashtbl.create 4 in
  Array.iteri (fun i (e,links) ->
    incr checks;
    let found=Stdlib.List.map (fun (x,target) ->
      x,Option.map (fun (g,key,pos) ->
        if g=j then local.(pos) else
        let types=match Hashtbl.find_opt external_reads g with
        | Some a -> a
        | None -> let a=get (cell_at (Symbol.tag key "types")) in
                    Hashtbl.add external_reads g a; a
        in types.(pos)) target) links in
    let t,err=check (fun x -> Stdlib.List.assoc x found) e in
    codes.(i)<-100 * ty_code t+err;local.(i)<-t) items;
  put (output s) codes;
  put (cell_at (Symbol.tag s "types")) local

let previous=ref ""
let grouped defs =
  let bounds,owner=groups (if mode="cap16" || mode="slots16" || mode="local16" then 16 else max_int) in
  let items f=Array.mapi (fun j (a,len) -> label a,f j a len) bounds in
  let initial,patch =
    if mode="slots" || mode="slots16" || (mode="local16" || mode="local") then (
      let plans=plan bounds defs in
      let used=Hashtbl.create 8 in
      if (mode="local16" || mode="local") then Array.iter (fun (_,e) ->
        Stdlib.List.iter (fun x -> Hashtbl.replace used x ()) (vars_of e)) defs;
      let lp=Loop.make ~name:(Symbol.text "defs") ~k:0
        (items (fun j _ _ -> j,plans.(j))) ~init:() slots in
      (fun () -> Loop.run lp),(fun i ->
        if scoped && (mode="local16" || mode="local") then (
          (* Only the binding site changes. Re-resolve references to either
             spelling until its next writer. No bound on shadow distance. *)
          let pending=Hashtbl.create 4 in
          let replace pos =
            let g=owner.(pos) in
            let a=match Hashtbl.find_opt pending g with
              | Some a -> a
              | None -> let a=Array.copy plans.(g) in Hashtbl.add pending g a;a in
            let e=snd defs.(pos) in
            let rec seek x h =
              if h<0 then None else if fst defs.(h)=x then
                let r=owner.(h) in Some (r,label (fst bounds.(r)),h-fst bounds.(r))
              else seek x (h-1) in
            a.(pos-fst bounds.(g))<-(e,Stdlib.List.map (fun x -> x,seek x (pos-1)) (vars_of e))
          in
          replace i;
          let old= !previous and current=fst defs.(i) in
          if old<>current then Stdlib.List.iter (fun x ->
            (* A spelling absent from all RHSs cannot have readers. *)
            if Hashtbl.mem used x then (
              let j=ref (i+1) in
              while !j<n do
                let name,rhs=defs.(!j) in
                if Stdlib.List.mem x (vars_of rhs) then replace !j;
                if name=x then j:=n else incr j
              done)) [old;current];
          Hashtbl.to_seq_keys pending |> Stdlib.List.of_seq |> Stdlib.List.sort Int.compare
          |> Stdlib.List.iter (fun g -> let a=Hashtbl.find pending g in
               if a<>plans.(g) then (plans.(g)<-a;Loop.replace lp g (g,a)))
        ) else if scoped then (
          let next=plan bounds defs in
          Array.iteri (fun j a -> if a<>plans.(j) then (
            plans.(j)<-a;Loop.replace lp j (j,a))) next
        ) else (
          let j=owner.(i) in
          let a=Array.copy plans.(j) in
          (* Only a closed RHS changes, so its list of uses stays empty. *)
          a.(i-fst bounds.(j))<-(snd defs.(i),[]);
          plans.(j)<-a;Loop.replace lp j (j,a));
        Loop.run lp)
    ) else (
      let init=H.empty ~name:(Symbol.text "ctx") ~depth:(match Sys.getenv_opt "TRIE_DEPTH" with None -> H.depth_for n | Some d -> int_of_string d) in
      let lp=Loop.make ~name:(Symbol.text "defs") ~k:0
        (items (fun _ a len -> Array.sub defs a len)) ~init batch in
      (fun () -> ignore (Loop.run lp)),(fun i ->
        let j=owner.(i) in let a,len=bounds.(j) in
        Loop.replace lp j (Array.sub defs a len);ignore (Loop.run lp))
    ) in
  initial ();
  let cells=items (fun _ a _ -> output (label a)) in
  let emit () =
    let out=Array.make n 0 in
    Array.iteri (fun j (_,c) -> let a,len=bounds.(j) in
      Array.blit (get c) 0 out a len) cells;out in
  Array.length bounds,patch,emit

let () =
  chain:=shape="chain";
  let defs=program (shape="large") (n/2) in
  if adversary then Array.iteri (fun i _ -> defs.(i)<-
    match i with
    | 0 -> "x",Int 0 | 1 -> "u",Int 0
    | 2 -> "x",(if shape="flip" then Float 1.5 else Int 1)
    | _ -> "y",(if shape="gap" && i<n-1 then Int 0 else Var "x")) defs
  else if scoped || shadow then (
    assert (mode<>"direct");
    let key x=String.sub x 0 1 ^ string_of_int (int_of_string (String.sub x 1 (String.length x-1)) mod 4) in
    let rec rename = function
      | Var x -> Var (key x)
      | Bin (op,l,r) -> Bin (op,rename l,rename r)
      | Int i -> Int i
      | _ -> failwith "unexpected shadow input" in
    Array.iteri (fun i (x,e) -> defs.(i)<-key x,rename e) defs);
  let edits=Array.init 30 (fun j ->
    if adversary then 2,((if j mod 2=0 then "u" else "x"),snd defs.(2)) else
    let i=if !chain then 0 else ((j/3)*7919+17) mod (n/2) in
    let x,e=defs.(2*i) in
    let d=if scoped then (match j mod 3 with
      | 0 -> ("hidden",e)
      | 1 -> (x,Float 1.5)
      | _ -> x,e)
    else x,edit_exp i [|"same";"new";"orig"|].(j mod 3) in 2*i,d) in
  set_mode Performance;Gc.full_major ();
  let start=Unix.gettimeofday () in
  let m,patch,emit=if mode="direct" then direct defs else grouped defs in
  let record j t =
    let t1=Unix.gettimeofday () in
    let codes=emit () in
    let t2=Unix.gettimeofday () in
    let plain=fresh defs in
    let t3=Unix.gettimeofday () in
    if codes<>plain then failwith "output mismatch";
    Printf.printf "%s,%s,%d,%d,%d,%d,%.3f,%.3f,%.3f,%d,%d,%d\n"
      mode shape n k m j ((t1-.t)*.1e6) ((t2-.t1)*.1e6) ((t3-.t2)*.1e6) !checks !reads !writes
  in record (-1) start;
  Array.iteri (fun j (i,d) ->
    checks:=0;reads:=0;writes:=0;
    let t=Unix.gettimeofday () in previous:=fst defs.(i);defs.(i)<-d;patch i;record j t) edits
