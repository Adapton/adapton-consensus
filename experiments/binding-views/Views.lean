import AdaptonLean
open Adapton Adapton.Exp Adapton.Notation
open Adapton.Typecheck (E)

-- Compile source syntax, never the answers. The evaluator runs tcCheck.
def definition (tag : Nat) : Nat × E :=
  let x := E.var "x"
  let y := E.var "y"
  match tag with
  | 10 => (0, .float)
  | 11 => (1, .int 1)
  | 12 => (2, .bin "+" x x)
  | 13 => (0, .bin "+" x (.int 1))
  | 14 => (1, .ite (.gt x (.int 0)) (.bin "+" x (.int 1)) (.int 0))
  | 15 => (2, .ite (.gt y (.int 0)) (.bin "+" y x) y)
  | 16 => (0, .bin "+" (.var "z") (.int 1))
  | 17 => (1, .gt x (.int 0))
  | 18 => (2, .ite y x (.int 0))
  | t => (0, .int t)

def addr (i : Nat) := Exp.sym (.nat i)
def emptyEnv := tup (List.replicate 3 (pair (n 0) (n 3)))
def field (i : Nat) := tupAt (v "env") i 3
def found : Exp :=
  ["x","y","z"].zipIdx.foldr (fun (name,i) rest =>
    cons (pair (txt name) (ite (eq (fst (field i)) (n 0)) .none (.some (snd (field i))))) rest) nil

-- Each version of the mutable source array is represented by the latest
-- edits up to the revision signalled to this chunk.
def scan (first watch : Nat) (tags : List Nat) : Exp := Id.run do
  let mut binds := [("errors",n 0), ("point",tup (List.replicate 5 (n 0)))]
  for (tag,j) in tags.zipIdx do
    let (name,rhs) := definition tag
    let ty := fst (v "checked")
    let err := snd (v "checked")
    binds := binds ++ [("checked",ap (v "tcCheck") [found,rhs.toExp]),
      ("errors",add (v "errors") err)]
    if j+first == watch then
      binds := binds ++ [("point",tup [n tag, fst (field 0), snd (field 0), ty, err])]
    binds := binds ++ [("env",tup ((List.range 3).map fun i =>
      if i == name then pair (n (first+j)) ty else field i))]
  return lets binds (pair (v "env") (tup [v "errors", field 0, v "point"]))

def leaf (lo hi before watch : Nat) (initial : List Nat) (edits : List (Nat × Nat)) : Exp := Id.run do
  let mut tags := initial
  let body := fun (ts : List Nat) => scan lo watch ((ts.drop (lo-1)).take (hi+1-lo))
  let mut cases := body tags
  for ((i,t),j) in edits.zipIdx do
    if lo <= i && i <= hi then
      tags := tags.set (i-1) t
      cases := ite (eq (v "revision") (n (j+1))) (body tags) cases
  return lets [("revision",get (addr (4*hi))), ("env",get (addr before)), ("r",cases),
    ("_",put (addr (4*hi+1)) (fst (v "r")))] (snd (v "r"))

partial def tree (cuts : Array Nat) (l r : Nat) : List Exp × Nat :=
  if l == r then ([],4*cuts[l]!+2) else
  let m := (l+r)/2
  let (a,left) := tree cuts l m
  let (b,right) := tree cuts (m+1) r
  let k := 4*m+3
  let join := lets [("l",force (addr left)), ("r",force (addr right))]
    (tup [add (fst (v "l")) (fst (v "r")), fst (snd (v "r")),
      ite (eq (fst (snd (snd (v "l")))) (n 0)) (snd (snd (v "r"))) (snd (snd (v "l")))])
  (a ++ b ++ [put (addr k) (thunk join)], k)

def program (watch : Nat) (cuts tags : List Nat) (edits : List (Nat × Nat)) : Exp := Id.run do
  let mut ops := [put (addr 0) emptyEnv]
  let mut before := 0
  let mut lo := 1
  for hi in cuts do
    ops := ops ++ [put (addr (4*hi)) (n 0), put (addr (4*hi+1)) emptyEnv,
      put (addr (4*hi+2)) (thunk (leaf lo hi before watch tags edits))]
    lo := hi+1
    before := 4*hi+1
  let (joins,root) := tree cuts.toArray 0 (cuts.length-1)
  let demand := force (addr root)
  let init := lets ((ops ++ joins).map fun e => ("_",e)) demand
  let mut binds := Typecheck.fns.take 2 ++ [("out0",timed "initial" init)]
  let mut rows := [v "out0"]
  for ((i,_),j) in edits.zipIdx do
    let hi := (cuts.find? (fun h => i <= h)).get!
    let key := s!"out{j+1}"
    binds := binds ++ [(key,timed "repair" (lett "_" (put (addr (4*hi)) (n (j+1))) demand))]
    rows := v key :: rows
  return lets binds (rows.foldl (fun acc e => cons e acc) nil)

partial def flatten : Value → List Nat
  | .nat i => [i]
  | .pair a b => flatten a ++ flatten b
  | _ => panic! "malformed answer"

partial def emit : Value → IO Unit
  | .cons h t => do
    IO.println s!"OUT {flatten h}"
    emit t
  | .nil => pure ()
  | _ => throw (IO.userError "malformed answers")

def main (args : List String) : IO Unit := do
  let [file,path] := args | throw (IO.userError "input history")
  let lines := (← IO.FS.readFile file).trimAscii.toString.splitOn "\n"
  let [size,w,k,_] :: rest := lines.map (fun l => (l.splitOn " ").map String.toNat!)
    | throw (IO.userError "header")
  let slots := rest.take size
  let cuts := slots.zipIdx.filterMap (fun (s,j) =>
    if s[1]! >= k || j+1 == size then some (j+1) else none)
  let edits := (rest.drop size).map fun a => (a[0]!,a[1]!)
  let p := program w cuts (slots.map fun a => a[0]!) edits
  match runWith TreeGraph 1000000000 p with
  | .error msg => throw (IO.userError msg)
  | .ok (rows,s) =>
    emit rows
    IO.FS.writeFile path s.history.json
