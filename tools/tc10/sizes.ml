open Adapton
let () =
  let n=4096 in
  print_endline "k,start,length,edited";
  Stdlib.List.iter (fun k ->
    let start=ref 0 in
    let finish i =
      let count=ref 0 in
      for g=0 to 9 do
        let pos=2*((g*7919+17) mod (n/2)) in
        if !start<=pos && pos<i then incr count
      done;
      Printf.printf "%d,%d,%d,%d\n" k !start (i- !start) !count;start:=i in
    for i=1 to n-1 do
      let s=Symbol.text (Printf.sprintf "def-%s%d" (if i mod 2=0 then "a" else "b") (i/2)) in
      if Symbol.whole_level s >= k then finish i
    done;
    finish n) [0;3;4;5;6;7;8;9;10]
