import AdaptonLean.Core.Engine
open Adapton

def bindNode (n : String) (body rest : Exp) : Exp :=
  .lett n (.put (.sym (.text n)) body) rest

def setupRoots (rest : Exp) : Exp :=
  bindNode "branch" (.bool true) <|
  bindNode "left-input" (.nat 2) <|
  bindNode "right-input" (.nat 2) <|
  bindNode "pick-input" (.thunk (.ite (.get (.var "branch"))
    (.get (.var "left-input")) (.get (.var "right-input")))) <|
  bindNode "left-root" (.thunk (.prim .add (.force (.var "pick-input")) (.nat 1))) <|
  bindNode "right-root" (.thunk (.prim .mul (.force (.var "pick-input")) (.nat 2))) rest

abbrev Live := List (String × String × String)

def demand (r : String) (rest : Exp) : Exp := .lett "_" (.force (.var r)) rest

def compileSteps (live : Live) : List (List String) → Exp
  | [] => .nil
  | cmd :: rest =>
    match cmd with
    | ["traps"] =>
      let trap := fun (n : String) => Exp.thunk (.ite (.get (.var "branch")) (.nat 1) (.force (.var n)))
      bindNode "trap-left" (trap "left-input") <|
        bindNode "trap-right" (trap "right-input") (compileSteps live rest)
    | ["put", n, v] =>
      let e : Exp := if n == "branch" then .bool (v == "true") else .nat v.toNat!
      .lett "_" (.put (.var n) e) (compileSteps live rest)
    | ["observe", g, i, r] => demand r (compileSteps (live ++ [(g,i,r)]) rest)
    | ["stabilize", g] =>
      live.foldr (fun t acc => if t.1 == g then demand t.2.2 acc else acc) (compileSteps live rest)
    | ["release", i] => compileSteps (live.filter (fun t => t.2.1 != i)) rest
    | ["force", r] => .cons (.force (.var r)) (compileSteps live rest)
    | ["value", i] =>
      let result : Exp := match live.find? (fun t => t.2.1 == i) with
        | some t => .force (.var t.2.2)
        | none => .unit
      .cons result (compileSteps live rest)
    | _ => panic! "bad command"

def showReads : Value → List String
  | .nil => []
  | .cons (.nat n) t => toString n :: showReads t
  | .cons .unit t => "released" :: showReads t
  | _ => panic! "bad result"

def main (args : List String) : IO Unit := do
  for file in args do
    let lines := (← IO.FS.readFile file).splitOn "\n"
    let cmds := (lines.filter (fun l => l != "")).map (fun l => l.splitOn " ")
    match runWith ListGraph 10000000 (setupRoots (compileSteps [] cmds)) with
    | .error msg => throw (IO.userError msg)
    | .ok (v,s) =>
      IO.FS.writeFile (file ++ ".lean") (String.intercalate " " (showReads v) ++ "\n" ++ s.history.json)
