open Adapton

external now : unit -> int = "monotonic_ns" [@@noalloc]
let read () = Scanf.scanf " %d" Fun.id
let n = read ()
let watch = read ()
let k = read ()
let edits = read ()
let tags = Array.make (n + 1) 0
let levels = Array.copy tags

let () =
  for i = 1 to n do
    tags.(i) <- read ();
    levels.(i) <- read ()
  done

let trace =
  Array.init edits (fun _ ->
      let i = read () in
      (i, read ()))

let scan lo hi (id, ty) =
  let a = [| 0; id; ty; 0; 0; 0; 0; 0 |] in
  for i = lo to hi do
    let t = tags.(i) in
    let e =
      if a.(2) = 0 then 0 else if t = 12 then 2 else if t = 13 then 1 else 0
    in
    let rhs = if t = 10 then 1 else 0 in
    if i = watch then (
      a.(3) <- t;
      a.(4) <- a.(1);
      a.(5) <- a.(2);
      a.(6) <- rhs;
      a.(7) <- e);
    a.(0) <- a.(0) + e;
    if t <> 11 && t <> 12 then (
      a.(1) <- i;
      a.(2) <- rhs)
  done;
  a

let leaf (lo, hi, rev, before, after) =
  ignore (get rev);
  let a = scan lo hi (get before) in
  put after (a.(1), a.(2));
  a

let join (l, r) =
  let a = force l in
  let b = Array.copy (force r) in
  b.(0) <- a.(0) + b.(0);
  if a.(3) <> 0 then Array.blit a 3 b 3 5;
  b

let build () =
  let cuts = ref [] in
  for i = 1 to n do
    if levels.(i) >= k || i = n then cuts := i :: !cuts
  done;
  let origin = cell (Symbol.nat 0) (0, 3) in
  let handles = Array.make (n + 1) None in
  let prev = ref origin and start = ref 1 in
  let nodes =
    Array.map
      (fun hi ->
        let lo = !start in
        let rev = cell (Symbol.nat (4 * hi)) 0 in
        for i = lo to hi do
          handles.(i) <- Some rev
        done;
        let after = cell (Symbol.nat ((4 * hi) + 1)) (0, 3) in
        let t =
          thunk (Symbol.nat ((4 * hi) + 2)) leaf (lo, hi, rev, !prev, after)
        in
        prev := after;
        start := hi + 1;
        t)
      (Array.of_list (Stdlib.List.rev !cuts))
  in
  let rec tree l r =
    if l = r then nodes.(l)
    else
      let m = (l + r) / 2 in
      let left = tree l m in
      let right = tree (m + 1) r in
      thunk (Symbol.nat ((4 * m) + 3)) join (left, right)
  in
  let root = tree 0 (Array.length nodes - 1) in
  fun i j ->
    if i <> 0 then put (Option.get handles.(i)) j;
    force root

let () =
  set_mode Timing;
  if Sys.int_size < 63 || now () < 0 then failwith "need 64-bit monotonic clock";
  let inc = Sys.argv.(1) = "inc" in
  let f = ref (fun _ _ -> scan 1 n (0, 3)) in
  let rows =
    Array.init (edits + 1) (fun j ->
        let i, t = if j = 0 then (0, 0) else trace.(j - 1) in
        let t0 = now () in
        if j = 0 && inc then f := build ();
        tags.(i) <- t;
        let a = !f i j in
        (a, now () - t0))
  in
  Array.iter
    (fun (a, t) ->
      Array.iter (Printf.printf "%d ") a;
      Printf.printf "%d\n" t)
    rows
