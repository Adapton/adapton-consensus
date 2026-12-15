#!/usr/bin/env python3
"""The experiment as a Fumola program (for fumola-eval, run from the Fumola checkout's root, every .fumola file imported):
the same steps the Rust and OCaml drivers take, in the same order. It prints, with prim "print", one line per
force of the output ("OUT [..]", the sorted output's values) and last the history ("HISTORY {..}"), written by
adapton.fumola's IntoJSON.

  python3 drivers/fumola/gen.py experiments.json NAME > program.fumola"""
import json, sys

ex = next(e for e in json.load(open(sys.argv[1])) if e["name"] == sys.argv[2])
HISTORY = '  let h = A.peekHistory();\n  prim "print" ("HISTORY {{ \\"events\\": \\n" # A.IntoJSON.fromEvents(h.events) # "\\n,\\n\\"nodes\\": \\n" # A.IntoJSON.fromNodeHistoryItems(h.nodes) # "\\n,\\n\\"edges\\": \\n" # A.IntoJSON.fromEdgeHistoryItems(h.edges) # "\\n\\n}}");'

if ex.get("kind") == "listtree":
    # (not yet: Fumola's collections/listTree.fumola, the list-tree experiments' program, is to come)
    sys.exit(3)

if ex.get("kind") == "typecheck":
    # (the type-checking experiment: fumola/examples/typecheck/typecheck.fumola, a port of drivers/ocaml/typecheck.ml,
    # prints the OUT lines; its hash trie and loop are fumola/collections/hashTrie.fumola and loop.fumola)
    edits = ", ".join(f'({i}, "{kind}")' for i, kind in ex["edits"])
    print(f'''import A "fumola/system/adapton";
import T "fumola/examples/typecheck/typecheck";
do {{
  A.reset();
  T.run({"true" if ex["shape"] == "large" else "false"}, {ex["n"]}, {ex["k"]}, [{edits}]);
{HISTORY.format()}
  ()
}}''')
    sys.exit(0)

k, s, n, seed = ex["k"], ex["sticky_above"], ex["n"], ex["seed"]
out = 'prim "print" ("OUT " # debug_show (M.chunkTreeVals(force outTree, [])));'
removals = "\n".join(f"  M.chunkRemove(head, M.stickySymbol(raw[{p}].0));\n  {out}" for p in ex["removals"])
print(f'''import A "fumola/system/adapton";
import M "fumola/collections/levelTree";
import List "fumola/collections/List";
import R "fumola/collections/randomInput";
import MS "fumola/examples/mergeSort/mergeSort";
do {{
  A.reset();
  M.setStickyLevel({k + s});
  let raw = R.generateRandomInput({seed}, {n});
  let chunks = M.chunkInput(M.stickyInput(raw), {k});
  let head = do within space `inputList {{ `inputHead := List.fromIter(chunks.vals()) }};
  let sorted = do within space `mergeSort {{ M.balancedChunkSortBy_(head, {k}, MS.natLe) }};
  let outTree = `OutTree := thunk {{ do within space `outputTree {{ M.chunkStreamTree(force sorted) }} }};
  {out}
{removals}
  let h = A.peekHistory();
  prim "print" ("HISTORY {{ \\"events\\": \\n" # A.IntoJSON.fromEvents(h.events) # "\\n,\\n\\"nodes\\": \\n" # A.IntoJSON.fromNodeHistoryItems(h.nodes) # "\\n,\\n\\"edges\\": \\n" # A.IntoJSON.fromEdgeHistoryItems(h.edges) # "\\n\\n}}");
  ()
}}''')
