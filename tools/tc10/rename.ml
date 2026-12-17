let _ = direct_step,shadow,program,edit_exp
let () =
  set_mode Performance;
  let k=int_of_string Sys.argv.(2) in
  let rows=String.split_on_char ',' Sys.argv.(3) |> Array.of_list in
  let n=Array.length rows in
  let slot i=Symbol.text ("slot"^string_of_int i) in
  let name i="x"^string_of_int i in
  let names=Array.init n (fun i->i+1) in
  let source j =
    let rhs=match rows.(j) with
      | "I" -> Int 0 | "F" -> Float 1.5
      | term ->
        let use s=Var (name names.(int_of_string s)) in
        match String.split_on_char '.' term with
        | [a;b] -> Bin ("+",use a,use b) | _ -> invalid_arg term
    in name names.(j),rhs in
  let defs=Array.init n source in
  let t=Unix.gettimeofday () in
  let starts=Array.of_list (Stdlib.List.filter (fun i->i=0 || Symbol.whole_level (slot i)>=k) (Stdlib.List.init n Fun.id)) in
  let m=Array.length starts in
  let part i=Array.sub defs starts.(i) ((if i+1=m then n else starts.(i+1))-starts.(i)) in
  let lp=Loop.make ~name:(Symbol.text "rename") ~k:0
    ~init:(H.empty ~name:(Symbol.text "ctx") ~depth:(H.depth_for n))
    (Array.mapi (fun i a->slot a,part i) starts) batch in
  let observe t=
    ignore (Loop.run lp);
    let elapsed=Unix.gettimeofday () -. t in
    let codes=Array.map (fun a->get (output (slot a))) starts |> Array.to_list |> Array.concat in
    assert (codes=fresh defs);
    Printf.printf "TIME 0 %.0f 0 %d\n" (elapsed*.1e9) !checks;
    Printf.printf "OUT [%s]\n" (String.concat "," (Array.to_list (Array.map string_of_int codes)))
  in observe t;
  String.split_on_char ',' Sys.argv.(4) |> Stdlib.List.iteri (fun j a->
    names.(int_of_string a)<-n+j+1;
    let next=Array.init n source in
    let changed=Array.init m (fun _->false) in
    Array.iteri (fun g i->
      let stop=if g+1=m then n else starts.(g+1) in
      for h=i to stop-1 do if defs.(h)<>next.(h) then (changed.(g)<-true;defs.(h)<-next.(h)) done) starts;
    checks:=0;
    let t=Unix.gettimeofday () in
    Array.iteri (fun i b->if b then Loop.replace lp i (part i)) changed;
    observe t)
