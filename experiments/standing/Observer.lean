import AdaptonLean.Lib.Standing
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

def setupDiamond (rest : Exp) : Exp :=
  bindNode "branch" (.bool true) <|
  bindNode "left-input" (.nat 2) <|
  bindNode "right-input" (.nat 2) <|
  bindNode "x-arm" (.thunk (.prim .add (.get (.var "left-input")) (.nat 1))) <|
  bindNode "y-arm" (.thunk (.prim .mul (.get (.var "right-input")) (.nat 2))) <|
  bindNode "pick-input" (.thunk (.ite (.get (.var "branch"))
    (.force (.var "x-arm")) (.force (.var "y-arm")))) <|
  bindNode "left-root" (.thunk (.prim .add (.force (.var "pick-input")) (.nat 1))) <|
  bindNode "right-root" (.thunk (.prim .mul (.force (.var "pick-input")) (.nat 2))) <|
  bindNode "join" (.thunk (.prim .add (.force (.var "left-root")) (.force (.var "right-root")))) rest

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

def runEditor (setup : Exp → Exp) (spans : Bool) (cmds : List (List String)) (tag : Type) : Standing.Editor ListGraph tag Value := do
  let g ← Standing.group
  let h ← Standing.group
  let groupFor := fun (n : String) => if n == "g" then g else h
  let execute := fun (e : Exp) => eval (σ := ListGraph) 10000000 [] e
  let _ ← liftM (execute (setup .unit))
  let mut handles : List (String × Standing.Observer tag) := []
  let mut answers : List Value := []
  for cmd in cmds do
    match cmd with
    | ["traps"] =>
      let trap := fun (n : String) => Exp.thunk (.ite (.get (.sym (.text "branch"))) (.nat 1) (.force (.sym (.text n))))
      let _ ← liftM (execute (bindNode "trap-left" (trap "left-input")
        (bindNode "trap-right" (trap "right-input") .unit)))
      pure ()
    | ["put", n, v] =>
      let e : Exp := if n == "branch" then .bool (v == "true") else .nat v.toNat!
      let _ ← liftM (execute (.put (.sym (.text n)) e))
      pure ()
    | ["observe", grp, i, r] =>
      let o ← Standing.observe (groupFor grp) (.text r)
      handles := (i,o) :: handles
    | ["checkpoint", r] => liftM (checkpoint (σ := ListGraph) (.text r))
    | ["stabilize", grp] =>
      let batch : Standing.Editor ListGraph tag Unit := Standing.stabilize (groupFor grp)
      if spans then
        (fun state => withSpan grp (batch.run state) : Standing.Editor ListGraph tag Unit)
      else batch
    | ["release", i] =>
      let some (_, o) := handles.find? (fun p => p.1 == i) | throw "missing handle"
      Standing.release o
    | ["force", r] =>
      let v ← liftM (execute (.force (.sym (.text r))))
      answers := v :: answers
    | ["value", i] =>
      let some (_, o) := handles.find? (fun p => p.1 == i) | throw "missing handle"
      let v ← Standing.value o
      answers := v.getD .unit :: answers
    | _ => throw "bad command"
  return answers.foldl (fun acc v => .cons v acc) .nil

def main (args : List String) : IO Unit := do
  let setup := if args.contains "--diamond" then setupDiamond else setupRoots
  let native := args.head? == some "--native"
  let spans := args.contains "--spans"
  let counts := args.contains "--counts"
  let mut failing := args.contains "--recover"
  for file in args.filter (fun x => !(x.startsWith "--")) do
    let lines := (← IO.FS.readFile file).splitOn "\n"
    let cmds := (lines.filter (fun l => l != "")).map (fun l => l.splitOn " ")
    let init : State ListGraph := {mode := if counts then .performance else .history}
    let result :=
      if native then (Standing.run (runEditor setup spans cmds)).run init
      else runWith ListGraph 10000000 (setup (compileSteps [] cmds))
    match result with
    | .error msg =>
      unless failing do throw (IO.userError msg)
      IO.eprintln msg
      failing := false
    | .ok (v,s) =>
      if failing then throw (IO.userError "expected failed session")
      let suffix := if native then ".nativelean" else ".lean"
      let counters := String.intercalate " " (s.direct.snapshot.map toString)
      IO.FS.writeFile (file ++ suffix)
        (String.intercalate " " (showReads v) ++ "\n" ++ counters ++ "\n" ++ s.history.json)
