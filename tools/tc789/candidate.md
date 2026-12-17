# A candidate scope experiment for a future standard

This is a discussion draft outside the experiment manifest. The current standard remains v5. No port is graded against this file.

## Why another experiment?

V5 already tests capture-free rename with unique names and fixed slots. If a new declaration shadows an old one with the same type, a checker can report the correct type and still navigate to a deleted or hidden declaration. A second observable catches that bug.

## One demand per patch

The [trace](scope-candidate.json) specifies complete ordered programs after each patch. A row contains a stable binder ID, spelling and right-hand side. Interpret the steps in order and keep the same graph across demands. A move preserves the binder ID. An occurrence resolves to the nearest **preceding** declaration with its spelling. Resolve the right-hand side before extending the environment. Use the toy checker's existing rules for types and errors.

Emit an observation for every live item in source order. Each observation contains the stable ID, name, a list of [spelling, binder ID or null] pairs in left-to-right syntactic order, then the existing type code times 100 plus error count. Preserve duplicate reads in that list even if they share one graph cell. A deleted binder cannot appear as a live target. An unresolved read has no target.

| Demand | Change | Observation that matters |
|---|---|---|
| 0 | Start with A binding x, Y reading x twice and Z reading x once | All three reads target A |
| 1 | Insert B binding the same integer type before Y | Targets switch to B even though the codes agree |
| 2 | Move B past Y | Y reads A, Z reads B |
| 3 | Change B to a float | Z has code 100 |
| 4 | Insert C binding x to x + 1 before Z | C reads B and has one arithmetic error. Z reads C |
| 5 | Delete B | C reads A and its error disappears |
| 6 | Delete A | Y has two missing reads and C has one. Z still reads C |
| 7–8 | Restore A and delete C | Return to the initial observations |
| 9–10 | Rename only A's binding site and restore it | Z goes through code 301 and recovers |

Run `python3 tools/tc789/scope_candidate.py --check` from the repository root. The Python oracle checks its forward environment against a backward scan. This only establishes candidate outputs. It cannot establish agreement on graph actions.

## What adoption still requires

Specify the graph operations, stable names, action order, demand boundaries and normalized trace before adding a manifest entry. Implement the same experiment in OCaml, Rust and Lean. Follow [the consensus workflow](../../WORKFLOW.md) to require matching histories and correct outputs. Keep block capacity, storage policy, memory, wall time and diagrams outside this contract. A later selective-demand proposal could ask for a root, one suffix and then all summaries after the same patch.
