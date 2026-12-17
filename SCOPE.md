# Does the same use still refer to the same binding?

Start with `let x = 1 in let y = x + x in let z = x in z`.
Insert `let x = 2` just before y. All three reads must switch to the
new x. Every type stays Int. Move that binding past y and only z
should keep reading it. The [illustrated example in Report 006](https://adapton.github.io/adapton-consensus/reports/006/#gap)
shows the same switch with one read.

## Source and observations

The eleven [states](experiments.json) encode six fixed slots in source order.
Each digit describes one complete source item. A slot names a graph position.
A binder ID follows the declaration across moves, retyping and spelling changes.

| Tag | ID | Source |
|---|---|---|
| 0 | — | Vacant |
| 1 | A = 1 | x = 1 |
| 2 | B = 2 | x = 2 |
| 3 | B = 2 | x = 1.5 |
| 4 | Y = 4 | y = x + x |
| 5 | C = 3 | x = x + 1 |
| 6 | Z = 5 | z = x |
| 7 | A = 1 | u = 1 |

Output four integers per slot in order. Emit the tag, the target IDs of
the first and second reads in syntactic order, then 100 times the type
code plus the error count. A vacant slot emits four zeros. Zero in a
read field means missing or unused, distinguished by the tag. Resolve
each use to the nearest preceding x, before extending the environment.
An unresolved x gives Unknown and one error. Each Float operand adds
one arithmetic error. Addition returns Int even with errors.

| Demand | Patch | Check |
|---|---|---|
| 0 | Initial | Y reads A twice and Z reads A |
| 1 | Insert B | Both Y reads and Z switch to B |
| 2 | Move B past Y | Y reads A twice and Z reads B |
| 3 | Make B a float | Z has code 100 |
| 4 | Insert C | C reads B and has code 1. Z reads C |
| 5 | Delete B | C reads A and has code 0 |
| 6 | Delete A | Y has two missing uses and C has one. Z still reads C |
| 7–8 | Restore A, then delete C | Recover the initial observations |
| 9–10 | Rename A alone, then restore it | Z has code 301, then 0 |

## Reproducing the graph

Make one loop named `scope` at K = 0 with inputs named `slot0` through
`slot5`. Start with an empty environment and zero observation. Each step
gets its predecessor once. Carry the visible x as (ID, type), encoding
absence, Int and Float as 0, 1 and 2 respectively. Only x is ever read,
so this projection suffices. Vacancies forward that pair. Return the
updated pair and the current observation together. Replace changed slots
in increasing order before each demand, including both ends of the move.
Run the loop once per state and get all six output cells in order.

This small conformance case fixes graph actions for a particular loop.
It measures neither the Hazel lookup index nor a chunking policy. The
[oracle](tools/scope_ref.py) scans backwards for each target and uses the
existing from-scratch type checker for codes. All three drivers run
against the existing library pins.

Run the usual three-core command in the [README](README.md) with
`--only typecheck-scope --standard --out out`. Then run
`python3 tools/check_scope.py out` to compare all eleven rows with the
[original proposal](tools/tc789/candidate.md) and inject one wrong target
into temporary copies of all three outputs. The comparator must reject
this shared mistake even with unchanged histories and types.
