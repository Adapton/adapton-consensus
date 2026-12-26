import AdaptonLean.Lib.Standing
import AdaptonLean.Experiments.Typecheck
open Adapton Adapton.Notation

def library (e : Exp) : Exp :=
  lets (Lists.fns ++ HashTrie.fns ++ Loop.fns ++ Typecheck.fns) e

def makeProgram (large : Bool) (size k : Nat) : Exp :=
  let defs := Typecheck.program large size
  let items := defs.foldr (fun (x,e) acc =>
    Exp.cons (.pair (txt ("def-" ++ x)) (.pair (txt x) e.toExp)) acc) .nil
  library <| lets [
    ("empty", ap (v "trieEmpty") [txt "ctx", n (HashTrie.depthFor defs.length)]),
    ("lp", ap (v "loopMake") [txt "defs", n k, items, v "empty", v "tcStep"]),
    ("root", .caseOpt (Loop.lpRoot (v "lp")) .unit "r" (v "r")),
    ("_", .put (txt "problems") (.thunk (.lett "_" (.force (v "root"))
        (ap (v "tcOut") [v "lp"]))))]
    (.pair (v "lp") (v "root"))

def codes : Value → List Nat
  | .nil => []
  | .cons (.nat x) tail => x :: codes tail
  | _ => panic! "bad diagnostics"

def csv (xs : List Nat) := String.intercalate "," (xs.map toString)

def recordCounts (xs : List Nat) : M ListGraph String := do
  let st ← get
  return csv st.direct.snapshot ++ "|" ++ csv xs

def checkSession (cmds : List (List String)) (tag : Type) :
    Standing.Editor ListGraph tag (List String) := do
  let [shape,size,k,mode] :: body := cmds | throw "header"
  let execute := fun (env : Env) (e : Exp) => eval (σ := ListGraph) 100000000 env e
  let .pair initial (.ptr root) ← liftM (execute [] (makeProgram (shape == "large") size.toNat! k.toNat!))
    | throw "missing root"
  let mut lp := initial
  let group ← Standing.group
  let mut handle : Option (Standing.Observer tag) := none
  let mut active := false
  let mut rows := [← liftM (recordCounts [])]
  for cmd in body do
    let mut answer := []
    match cmd with
    | ["observe"] =>
      if mode == "manual" then
        let _ ← liftM (execute [] (.force (.sym root)))
        pure ()
      else
        handle := some (← Standing.observe group root 100000000)
      active := true
      liftM (checkpoint (σ := ListGraph) root)
    | ["release"] =>
      if let some o := handle then Standing.release o
      active := false
    | ["edit", idx, kind] =>
      let i := idx.toNat!
      let some e := Typecheck.editExp i kind | throw "bad edit"
      let update := ap (v "loopReplace") [v "lp",n (2*i),.pair (txt s!"a{i}") e.toExp]
      lp ← liftM (execute [("lp",lp)] (library update))
    | ["batch"] =>
      if mode == "manual" then
        if active then
          let _ ← liftM (execute [] (.force (.sym root)))
          pure ()
      else
        Standing.stabilize group 100000000
      if active then liftM (checkpoint (σ := ListGraph) root)
    | ["panel"] =>
      answer := codes (← liftM (execute [] (.force (txt "problems"))))
      liftM (checkpoint (σ := ListGraph) (.text "problems"))
    | ["inspect"] =>
      answer := codes (← liftM (execute [("lp",lp)] (library (ap (v "tcOut") [v "lp"]))))
    | _ => throw "bad command"
    rows := (← liftM (recordCounts answer)) :: rows
  return rows.reverse

def main (args : List String) : IO Unit := do
  for file in args do
    let lines := (← IO.FS.readFile file).splitOn "\n"
    let cmds := (lines.filter (fun l => l != "")).map (fun l => l.splitOn " ")
    match (Standing.run (checkSession cmds)).run {} with
    | .error msg => throw (IO.userError msg)
    | .ok (rows,s) =>
      IO.FS.writeFile (file ++ ".lean") (String.intercalate "\n" rows ++ "\n" ++ s.history.json)