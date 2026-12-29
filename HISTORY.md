# History

Each time the experiment is redone: the versions pinned, what was compared, and what happened. Newest first.

## 27. 2026-12-29 · [Standard v10](standard/release-v10.md) adds binding views

[Consensus #60](https://github.com/Adapton/adapton-consensus/pull/60) keeps the v9 [pins](versions.json) for OCaml f92386f7, Rust 260621e8 and Lean 05725a6d. Local replay matched the independent OCaml specification on 37 answers. All three produced the same 3,551 normalized events, 669 node versions and 1,364 edges. The five new traces exercise scope propagation and reuse after shadowing. No engine semantics, inherited fixtures or secondary versions change.

## 26. 2026-12-26 · [Standard v9](standard/release-v9.md) adds Standing Demand

[Consensus #54](https://github.com/Adapton/adapton-consensus/pull/54) pins the Core sources from [OCaml #85](https://github.com/Adapton/adapton-ml/pull/85), [Rust #26](https://github.com/Adapton/adapton-rs/pull/26) and [Lean #15](https://github.com/Adapton/adapton-lean/pull/15). An observer operation expands to ordinary forces in registration order. The command script retains operations with no graph events. No v8 history, time span, checkpoint format or counter changes.

The [initial agreement run](https://github.com/Adapton/adapton-consensus/actions/runs/52004196949) compared 72 command boundaries, 36 settled checkpoints, 18 spans, failure handling and two checker inputs under five schedules. The proposal repeats both the Standing replay and the inherited consensus checks with the [release pins](versions.json). Secondary members keep their previous versions. The fixed-region performance experiments remain outside v9.

## 25. 2026-12-21 · OCaml repair optimizations

[adapton-ml #24](https://github.com/Adapton/adapton-ml/pull/24) merged as [3478627001](https://github.com/Adapton/adapton-ml/commit/3478627001c165b2e32435f6dfe843520942afdf). Only the OCaml pin changes. The signaling rules and v8 fixtures stay the same.

[OCaml CI](https://github.com/Adapton/adapton-ml/actions/runs/50937167424) passed on 4.14 and 5.2. The candidate reproduced the eight manifest cases, 167 grid histories (4,831 demands) and the v8 checkpoint fingerprints. [Report 030](https://adapton.github.io/adapton-reports/030/) compares the original and optimized engines with Jane Street Incremental.

## 24. 2026-12-21 · Fumola reproduces v8

[Fumola #173](https://github.com/Adapton/fumola/pull/173) merged as [2a59872d38](https://github.com/Adapton/fumola/commit/2a59872d38884a33809851ee805001f3815cbeaa). The registry records Fumola as a Secondary member at v8 and the evaluator pin now uses this revision.

The [conformance run](https://github.com/Adapton/fumola/actions/runs/50889511021) checked the six counter windows in all three modes and matched the Core fingerprints for QuickHull, mergeSort and the alternating-root control. It also reproduced the eight inherited experiments and all 167 grid histories covering 4,831 demands. The standard and Core pins are unchanged.

## 23. 2026-12-21 · [Standard v8](standard/release-v8.md) adds direct counts and settled values

[Consensus #45](https://github.com/Adapton/adapton-consensus/pull/45) pins the merged revisions of [OCaml #18](https://github.com/Adapton/adapton-ml/pull/18), [Rust #11](https://github.com/Adapton/adapton-rs/pull/11) and [Lean #10](https://github.com/Adapton/adapton-lean/pull/10). All three passed the [six-window probe](standard/counts-v8.md) locally in all three modes. On the same source trees each port reproduced all eight manifest experiments and both bounded grids (167 histories and 4,831 demands per port). The tests preserve the six fields in timeEnd. No v7 history changed.

The [settled checkpoint tests](standard/settled-v8.md) now compare all named sites across Core. QuickHull (510 events), mergeSort (683) and an alternating-root control (59) agreed across 12 completed demands per port. The independently checked outputs, counter vectors and original three history lists also matched with capture disabled. The ten Secondary members remain at v7 pending independent checks.

## 22. 2026-12-18 · All thirteen members reproduce v7

The [v7 standard](https://github.com/Adapton/adapton-consensus/pull/43) covers eight manifest histories and 167 bounded grid histories, including 12 for [n-ary hash tries](standard/general-chunking.md#n-ary-hash-tries). The grid checks 4,831 demands per implementation. These results establish agreement on the prescribed workloads. The native [OCaml map API](https://github.com/Adapton/adapton-ml/pull/16) is a separate implementation choice.

| Implementation | Merged revision | Conformance check |
|---|---|---|
| [OCaml #16](https://github.com/Adapton/adapton-ml/pull/16) | [`6da5ea2088`](https://github.com/Adapton/adapton-ml/commit/6da5ea2088f623fa39d5be562fad0e7fc17f6d06) | [Passed](https://github.com/Adapton/adapton-ml/actions/runs/50349673938) |
| [Rust #10](https://github.com/Adapton/adapton-rs/pull/10) | [`09c9649a2d`](https://github.com/Adapton/adapton-rs/commit/09c9649a2de0822f3197c5cb7bb4ace02d815da8) | [Passed](https://github.com/Adapton/adapton-rs/actions/runs/50349241907) |
| [Lean 4 #9](https://github.com/Adapton/adapton-lean/pull/9) | [`ba15d5cd73`](https://github.com/Adapton/adapton-lean/commit/ba15d5cd734a679c44ac5dc74919dc0c075fb938) | [Passed](https://github.com/Adapton/adapton-lean/actions/runs/50349232203) |
| [Fumola (interpreter in Rust) #171](https://github.com/Adapton/fumola/pull/171) | [`22827a47f1`](https://github.com/Adapton/fumola/commit/22827a47f128ab297dac3bf4a40efe09394cae57) | [Passed](https://github.com/Adapton/fumola/actions/runs/50348069330) |
| [Haskell #7](https://github.com/Adapton/adapton-hs/pull/7) | [`29b0b32d24`](https://github.com/Adapton/adapton-hs/commit/29b0b32d24a7c32d26bf9cece2cdbd1163a834c6) | [Passed](https://github.com/Adapton/adapton-hs/actions/runs/50348042301) |
| [Racket #7](https://github.com/Adapton/adapton-rkt/pull/7) | [`42a828b9f6`](https://github.com/Adapton/adapton-rkt/commit/42a828b9f68d4b16579c21101e057d013c06d53f) | [Passed](https://github.com/Adapton/adapton-rkt/actions/runs/50348317992) |
| [Motoko #7](https://github.com/Adapton/adapton-mo/pull/7) | [`eeb6e4be8d`](https://github.com/Adapton/adapton-mo/commit/eeb6e4be8dfb071fb4ca88e7df1863dca3413ad0) | [Passed](https://github.com/Adapton/adapton-mo/actions/runs/50348206980) |
| [TypeScript #8](https://github.com/Adapton/adapton-ts/pull/8) | [`dd12010ffc`](https://github.com/Adapton/adapton-ts/commit/dd12010ffcb51251e9f62d9772086bae5a718d21) | [Passed](https://github.com/Adapton/adapton-ts/actions/runs/50348435085) |
| [Python #10](https://github.com/Adapton/adapton-py/pull/10) | [`b5806a1949`](https://github.com/Adapton/adapton-py/commit/b5806a19494b14e780e0a0822e0961e61e8393d1) | [Passed](https://github.com/Adapton/adapton-py/actions/runs/50348172553) |
| [Scala #6](https://github.com/Adapton/adapton-scala/pull/6) | [`9b4d0437a1`](https://github.com/Adapton/adapton-scala/commit/9b4d0437a1f94776273b80f42222eaafed78fd36) | [Passed](https://github.com/Adapton/adapton-scala/actions/runs/50348345367) |
| [Swift #6](https://github.com/Adapton/adapton-swift/pull/6) | [`1632f74c03`](https://github.com/Adapton/adapton-swift/commit/1632f74c036a41b5b0588b33caec46b857846a93) | [Passed](https://github.com/Adapton/adapton-swift/actions/runs/50348306257) |
| [Julia #8](https://github.com/Adapton/adapton-jl/pull/8) | [`8035a9abdf`](https://github.com/Adapton/adapton-jl/commit/8035a9abdf51dbb3a485e3cf3ce0455bcd40f28e) | [Passed](https://github.com/Adapton/adapton-jl/actions/runs/50348186106) |
| [Elixir #7](https://github.com/Adapton/adapton-ex/pull/7) | [`b12e7e39e6`](https://github.com/Adapton/adapton-ex/commit/b12e7e39e6679f351691c0c599a51cc829d6aa43) | [Passed](https://github.com/Adapton/adapton-ex/actions/runs/50348005757) |

## 21. 2026-12-18 · Version 7 · N-ary hash tries

[Report 017](https://adapton.github.io/adapton-reports/017/#continuum) motivates an independent choice of branch width. Traversing multiple bits inside one cell removes intermediate reads and publications. Histories can therefore differ between layouts. Each implementation must reproduce the same normalized events, nodes and edges for each specified layout and return the fresh result after every edit.

[Core run](https://github.com/Adapton/adapton-consensus/actions/runs/50343877327) compared OCaml, Rust and Lean on 12 new histories and 332 demands per engine. The 155 v6 tapes and eight manifest histories are unchanged. The two grids now total 167 histories and 4,831 demands. The compiler supplies branch layouts to each engine. Conformance makes no claim about a port’s native map API or its performance.

## 20. 2026-12-17 · All thirteen members reproduce v6

Each port passed the eight manifest experiments and 155 bounded histories
with 4,499 additional demands against the [v6 program adapter](https://github.com/Adapton/adapton-consensus/commit/bcd5405e61571df6f495ee2ecbed548d2344691e).
This update records membership only. The fixtures and Core pins are unchanged.

| Port | Merged revision | Conformance check |
|---|---|---|
| [Fumola (interpreter in Rust) #169](https://github.com/Adapton/fumola/pull/169) | [`daf6822fe8`](https://github.com/Adapton/fumola/commit/daf6822fe8d9c21b8d0194f995958f686c8e679d) | [Passed](https://github.com/Adapton/fumola/runs/154635433283) |
| [Racket #5](https://github.com/Adapton/adapton-rkt/pull/5) | [`61884599f9`](https://github.com/Adapton/adapton-rkt/commit/61884599f9f3b7bafa1fe6c83b5cb7146113b340) | [Passed](https://github.com/Adapton/adapton-rkt/runs/154634305084) |
| [Motoko #5](https://github.com/Adapton/adapton-mo/pull/5) | [`29e4a739fd`](https://github.com/Adapton/adapton-mo/commit/29e4a739fd5f6cd17c3cafec2f7713e929adffd6) | [Passed](https://github.com/Adapton/adapton-mo/runs/154634424573) |
| [Scala #4](https://github.com/Adapton/adapton-scala/pull/4) | [`47d0bb5bf9`](https://github.com/Adapton/adapton-scala/commit/47d0bb5bf99cc0b1716fa0060a85c32ae46a536a) | [Passed](https://github.com/Adapton/adapton-scala/runs/154634518554) |
| [Swift #4](https://github.com/Adapton/adapton-swift/pull/4) | [`89590c65ef`](https://github.com/Adapton/adapton-swift/commit/89590c65ef43e825faaca90f9b5e5f3c042427d8) | [Passed](https://github.com/Adapton/adapton-swift/runs/154634567004) |
| [Julia #6](https://github.com/Adapton/adapton-jl/pull/6) | [`f6621ec4a5`](https://github.com/Adapton/adapton-jl/commit/f6621ec4a5d26968c62e4ee20ac0458d0b97af3e) | [Passed](https://github.com/Adapton/adapton-jl/runs/154634513904) |
| [Elixir #5](https://github.com/Adapton/adapton-ex/pull/5) | [`b0e7884db0`](https://github.com/Adapton/adapton-ex/commit/b0e7884db06b6887f7d09f67c61e2db84048c8d5) | [Passed](https://github.com/Adapton/adapton-ex/runs/154634304210) |

## 19. 2026-12-17 · Secondary ports reproduce v6

Each port passed the eight manifest experiments and 155 bounded histories
with 4,499 additional demands against the [v6 adoption commit](https://github.com/Adapton/adapton-consensus/commit/18f0ceeab722a833f23fa77c73da06361e10d314).
This update records membership only. The fixtures and Core pins are unchanged.

| Port | Merged revision | Conformance check |
|---|---|---|
| [Haskell #5](https://github.com/Adapton/adapton-hs/pull/5) | [`1806fae557`](https://github.com/Adapton/adapton-hs/commit/1806fae5573d8afec6fb36de4dca9cb5d58a5dbd) | [Passed](https://github.com/Adapton/adapton-hs/runs/154602100829) |
| [TypeScript #5](https://github.com/Adapton/adapton-ts/pull/5) | [`3857e0c9b0`](https://github.com/Adapton/adapton-ts/commit/3857e0c9b06959f5050e0d40e6ee8dfe427eafaa) | [Passed](https://github.com/Adapton/adapton-ts/runs/154599121814) |
| [Python #5](https://github.com/Adapton/adapton-py/pull/5) | [`5e0de6e428`](https://github.com/Adapton/adapton-py/commit/5e0de6e428b1555f0ca40cef898199abb7bc7304) | [Passed](https://github.com/Adapton/adapton-py/runs/154599073778) |

## 18. 2026-12-17 · Version 6 adds lexical targets and bounded chunk histories

The three Core drivers at the unchanged [pins](versions.json) reproduced the seven
v5 histories and agreed on [typecheck-scope](SCOPE.md). Eleven demands produced
1,196 events, 156 node versions and 571 edges, including agreement on statuses.
Every output matched the independent oracle. Substituting a stale target for one
use in all three outputs failed comparison even with unchanged types and histories.
The prior fixtures and secondary members' versions are unchanged.

The three engines agreed on the [155 additional histories](standard/grid.json)
with 1,082,544 events, 84,495 node versions and 688,741 edges per port.
Every one of the 4,499 demands matched the independent oracle. The fixtures
bound the report workloads at 64 definitions and include a six-slot identity
matrix. [The specification](standard/general-chunking.md) describes the
shared input compiler and the comparison including edge status. Each full
Core run checks the fingerprints. Times remain outside consensus.

## 17. 2026-12-16 · Version 5 adds two rename histories

The unchanged [pins](versions.json) for OCaml `be22adc835`, Rust `0f490c5909` and Lean
`c1b763e9f8` reproduced the five existing histories and agreed on both [rename cases](RENAME.md).
The 8-definition case has 801 events, 124 node versions and 438 edges. The 17-definition
case has 867 events, 109 node versions and 556 edges. All three agreed on every output.
Names in the graph identify slots. A batch changes the spelling of a binder and all its uses
before one loop demand. The five v4 files are unchanged. Secondary members remain at v4.

## 16. 2026-12-15: Julia and Elixir join at version 4

[Julia](https://github.com/Adapton/adapton-jl/pull/1) at `d2345c0a10` and
[Elixir](https://github.com/Adapton/adapton-ex/pull/1) at `9e23ec8eb4` join as secondary members.
Each repository checks all five experiments against the v4 tag, including outputs, histories, spans
and operation counts. The registry now has three core and ten secondary members.

## 15. 2026-12-15: seven more secondary members at version 4

The [registry](members.json) now records eleven members at v4. Haskell, Racket, Motoko, TypeScript
and Python joined in [e614e17](https://github.com/Adapton/adapton-consensus/commit/e614e179b7f4d4edf37e560a84b1c883865a9498).
[Scala](https://github.com/Adapton/adapton-scala/pull/1) and [Swift](https://github.com/Adapton/adapton-swift/pull/1)
join at `407af1c91c` and `5f6ec2c014`. These seven repositories each run all five experiments against the
v4 tag in their own CI. The standard, the three core members and the four central build pins are unchanged.

## 14. 2026-12-15: every member pinned at its main, on standard version 4

**Pinned:** Fumola `0833eb2440` (Adapton/fumola#167, its sort on the list tree, and #166), adapton-rs `0f490c5909`
(Adapton/adapton-rs#7), adapton-ml `be22adc835` (Adapton/adapton-ml#6 and #7) and adapton-lean `c1b763e9f8`
(Adapton/adapton-lean#5 and #4). Each `consensus-ref` is `main` again.

**What changed in them since entry 13's adoption run:** no semantics. The four code reviews of 2026-12-15 (adapton-rs
and adapton-ml for speed, adapton-lean and Fumola for readability) and adapton-ml#7, which fixes live-heap growth
after the engine rework (a removed edge kept the value it had seen alive until its target's readers were compacted).
Each passed its own `consensus` check against version 4.

**Standing:** core three of three at version 4; Fumola, secondary, at version 4 too. adapton-hs and adapton-rkt have
open pull requests that reproduce version 3; adapton-mo is not started.

## 13. 2026-12-15: standard version 4 adopted: the merge sort on the list tree (core three of three; Fumola too)

**Adopted** under entry 12's rule: the three core members reproduce the two experiments drafted in entry 9,
`mergesort-tree` and `mergesort-list`, item for item, spans and counts included (33,624 and 35,831 events). adapton-ml's
histories are the standard; adapton-rs agreed from its list-tree port; adapton-lean from Adapton/adapton-lean#5, on its
first run. Fumola, a secondary member, reproduces them too (Adapton/fumola#167).

**The standard is version 4:** five experiments: `typecheck`, `listtree-list`, `listtree-tree`, `mergesort-tree` and
`mergesort-list`. The three older ones that stay are unchanged, and so are the three parts every member agrees on
(history, span placement, counts). **The `mergesort` experiment of versions 1 to 3 is removed** (Matthew, 2026-12-15:
"the mergesort that does the linear scans should be replaced with the one that uses trees to do edits and demands
quickly"): its edits walked the input list and its cuts re-read it. Each library keeps that sort, and the benches
still time it, but no member is held to its history any more.

**Pinned for the adoption run:** adapton-ml and adapton-rs at their `main`s (adapton-rs with Adapton/adapton-rs#7's
speed edits, histories unchanged), adapton-lean and Fumola at their `mergesort-tree` branches. Each is pinned at its
merge commit afterwards.

## 12. 2026-12-15: core and secondary members

**Decided by Matthew:** the members are in two groups from now on. **Core:** adapton-ml (OCaml), adapton-rs (Rust) and
adapton-lean (Lean). A new version of the standard is adopted when these three reproduce it. **Secondary:** Fumola,
adapton-hs (Haskell), adapton-rkt (Racket) and adapton-mo (Motoko). A secondary member follows when it can, records the
version it reproduces, and is lagging when that is behind the current one. Fumola would be core if its checks were
faster. adapton-rkt and adapton-mo are work in progress; adapton-hs reports all four version 3 experiments reproduced
(Adapton/adapton-hs#1) and is to be checked and included.

**Why:** with seven implementations, waiting for every one before a version moves would make the slowest one the
pace of all. The core group is the threshold; the others show how far behind they are.

**What changed here:** `members.json`; WORKFLOW.md and the README; `tools/run.py --secondary` (with the standard, the
core members are compared with each other and with the standard, and that decides the run; each secondary member is
compared with the standard on its own and reported as agreeing or lagging; an implementation run alone, as in its own
`consensus` check, is still held to the standard strictly); this repository's CI no longer stops when Fumola's build
fails. The standard itself is unchanged: version 3.

## 11. 2026-12-15: adapton-rs pinned at its engine rework (Adapton/adapton-rs#6)

**Pinned:** adapton-rs `5f2d10fa67`, `main` at Adapton/adapton-rs#6's merge: adapton-ml#4's engine rework (the ideas
taken from Incremental), ported to Rust. The other three pins are unchanged.

**What changed:** speed and memory only. #6's `consensus` check compared its histories, timed spans and counts with the
standard on `main` (version 3) and found them the same, so no standard file changes. On CI, the merge sort on the tree
at 100,000 elements: repair 3.3 -> 0.53 ms, peak memory 1,944 -> 296 MB.

## 10. 2026-12-15: standard version 3 adopted, four of four

**Merged together, as WORKFLOW.md's situation 2 says:** this repository's #9 (the list-tree experiments, their
proposed standards, timed spans and their counts, the four drivers), then Adapton/adapton-rs#5, Adapton/adapton-lean#3,
Adapton/adapton-ml#5 and Adapton/fumola#165, each with its `consensus-ref` back to `main` and its `consensus` check
green against the standard on `main`. The standard is version 3: the merge sort (unchanged), `typecheck`
(unchanged), `listtree-list` and `listtree-tree`.

**Pinned:** each implementation's `main` at its merge commit (versions.json).

**What the standard now holds every implementation to:** three parts, all read from the one history. The histories
agree; where each timed span begins and ends in them agrees (`timeBegin` and `timeEnd`, taking no meta-time); and the
engine's counts within each span agree (puts, gets, forces, misses, re-evaluations, reuses, on `timeEnd`). adapton-lean
defines the history and the counts from its derivation tree. The list-tree incremental isomorphism (the merge sort's
treeFromList preparation step) is in every member's library, its tree edits agreeing with editing the list and
building the tree again. Each performance-oriented member has three modes: Timing (no history, no counts), Performance
(counts) and History.

**Next:** the merge sort on the list tree (`mergesort-tree`, `mergesort-list`, drafted in #10, HISTORY entry 9), to
replace the `mergesort` experiment.

## 9. 2026-12-15: drafted, the merge sort on the list tree (on standard version 3; adapton-ml and adapton-rs)

**Drafted,** to follow entry 8 once it is settled: two experiments, `mergesort-tree` and `mergesort-list`, the merge
sort as Matthew's lazyMergeSort built it before 2026-09, with the output tree added since. The input list becomes a
chunked level tree by a DCG (the treeFromList preparation step, entry 8); `reduceUp` sorts each leaf's chunk
(`chunkSort(head)`) and merges each node's two sorted sides lazily within `cmerge(symbol)`, the merged stream re-cut
into chunks at whole level K; the sorted stream becomes the output level tree. It is entry 8's program with a merge
where that one appends. The same 24 edits as `listtree-*`, made to the tree (`mergesort-tree`) or to the list
(`mergesort-list`); the same spans; outputs checked against a sort of the edited list. These would replace the
`mergesort` experiment (standard versions 1 and 2), whose edits walk the list and whose cuts re-read it.

**Pinned:** adapton-ml's `list-tree` branch (`List_tree.sorted_stream`, `sort_tree`). The proposed standards are its
histories (33,624 and 35,831 events). On the laptop, 100,000 elements, K = 3: each repair 0.3 to 0.8 ms, against 17 to
25 ms for OCaml's stable sort of the edited input.

## 8. 2026-12-15: proposed, the list-tree incremental isomorphism, timed spans and their counts (4 of 4)

**Proposed** (WORKFLOW.md's situation 2), as the merge sort's treeFromList preparation step: two experiments, `listtree-list` and
`listtree-tree`, and a second part of the standard, timed spans.

**The program** (adapton-ml's `List_tree`), the merge sort's shape with an append where it merges:

- **list to tree** (`from_list`): the list cut into chunks before each element of whole level K or above; a leaf
  `head-leaf` per chunk; a node `head-binary` per later chunk, the highest level at the root, the earlier of equal
  levels above; the thunks `head-rec1` and `head-rec2`, as `Level_tree.from_list`'s, a chunk where it took an element;
- **tree to stream** (`stream`): `reduceUp` over the input tree, each leaf one cell of a chunk stream, each node
  lazily appending its left stream to its right one, within the space `append(symbol)` (as Matthew's lazyMergeSort's
  merges ran within `merge-symbol`), the rest after each chunk a thunk named by the chunk;
- **stream to tree** (`out_tree`): `Level_tree.chunk_stream_tree`, the merge sort's own output tree;
- **edits on the tree** (`remove`, `replace`): they descend from the root, comparing positions, and put exactly the
  cells that editing the list and building the tree again from scratch would hold. Removing a chunk's head joins the
  rest of its chunk to the chunk before, and joins the two sides of its node along their facing spines.

The two experiments run the same 24 edits (removals and replacements, the first element's removal included) on 300
elements at K = 2. In `listtree-list` the edits go to the input list (the cell before the element put, found without
a walk), and the DCG repairs the tree, then the output. In `listtree-tree` the list is read once, to build the tree,
and the edits go to the tree itself. The demand is the output tree. The drivers print its values with `peek` after
each repair; that is a correctness check only (the values are in the history anyway, and the standard drops them).

**Timed spans, the standard's second part.** The standard now holds two things: the histories agree, and where each
timed span begins and ends in them agrees. A span is two new history events, `timeBegin` and `timeEnd`, with its label,
taking no meta-time (adapton-ml: `Engine.time_begin`, `time_end`, `timed`). In performance mode no history is logged:
a span only reads the clock, at the place the history it could have logged would show. So every implementation times
the same spans. Here: `inputTree` (the input tree made) and `outputTree` (the output tree made) in the first run, then
`edit` and `repair` (the output tree forced again) for each edit; the merge sort's proposal will place the same ones.
`tools/compare.py` compares each span event's label with the rest of the event.

**Counts within each span, the standard's third part.** Each `timeEnd` event carries what the engine counted within
its span: puts, gets, forces, misses (bodies run for want of a result), re-evaluations and reuses, in that order, and
`tools/compare.py` compares them with the rest of the event. So the counts every implementation reports for a repair
are the same counts, defined once: adapton-lean will define them from its derivation tree, the graphical rules'
instances within each span, as it defines the history. adapton-ml now has three modes: Timing (no history, no counts:
for times alone), Performance (counts, no history) and History (both).

**Why:** the merge sort (standard version 2) finds its cuts by walking a list of chunks, and its edit walks the list
from the head: about 31,000 gets per repair at 100,000 elements, against 18 nodes recomputed by Jane Street's
Incremental. Matthew's merge sort from before this repository built its input level tree from the list by a DCG; the
next proposal does that again, on this isomorphism, with the output level tree added since. Having the isomorphism
apart lets its issues be settled before the merge sort's.

**Pinned:** adapton-ml's `list-tree` branch (unmerged: `main` with Adapton/adapton-ml#4, plus `List_tree` and the
spans). Its test checks list edits and tree edits against a build from scratch after every edit (240 runs, up to 300
elements, K from 0 to 3, a sixth in history mode). The proposed standards (`standard/listtree-*.json`, version 3) are
its histories; the merge sort and `typecheck` still agree with theirs. Performance mode, 100,000 elements, K = 3, on
the laptop: `inputTree` 120 to 141 ms, `outputTree` 344 to 358 ms; each `edit` 4 to 54 microseconds, each `repair` 53
to 190 microseconds (11 to 18 thunks re-run).

**The others follow:** adapton-rs (Adapton/adapton-rs#5) and adapton-lean (Adapton/adapton-lean#3) reproduce it, all
three parts: 3 of 4. adapton-lean adds spans to its calculus (`timed l e`, a `Span` rule whose premise is `e`'s
derivation) and defines each count from rule instances within the span: puts `Put-new` and `Put-match`, gets `E-get`
and `E-getAt`, forces the program's own `E-force` and `E-forceAt`, misses `Force-miss`, re-evaluations
`Repair-reevaluated`, reuses `Force-hit` and `Repair-aligned`. Then Fumola (Adapton/fumola#165:
`timeBegin`/`timeEnd` in its engine and `adapton.fumola`, `collections/listTree.fumola`, `drivers/fumola/gen.py`'s
program for both modes) reproduces it too, all three parts, every output right, the merge sort and `typecheck` still
agreeing: 4 of 4. Its counts are the engine's own: puts and gets as it counted them, forces the program's own (no
repair awaiting the edge), misses, re-evaluations, and reuses a clean hit or a repair that realigned every edge.

## 7. 2026-12-14: standard version 2 adopted, four of four

**Merged together, as WORKFLOW.md's situation 2 says:** this repository's #2 (the `typecheck` experiment, its proposed
standard, the four drivers), then Adapton/adapton-rs#4 and Adapton/adapton-lean#1, then Adapton/adapton-ml#3 and
Adapton/fumola#164, each with its `consensus-ref` back to `main` and its `consensus` check green against the standard
on `main`. The standard is version 2: the merge sort (unchanged) and `typecheck`.

**Pinned:** each implementation's `main` at its merge commit (versions.json). adapton-ml's own CI now builds the
typecheck driver too (its first check against `main` failed for want of `typecheck.exe`; fixed in #3 before it merged).

**What the standard now holds every implementation to:** projected gets and forces (an edge's projection recorded,
re-applied when signaling, compared on repair; a `"projection"` field in the history), the hash trie (cells named by
version and path, each node's size kept, built whole to a fixed depth, read only by projected gets), and the loop (a
level tree of thunks over steps, destination passing, chunks at whole level K).

## 6. 2026-12-14: proposed, a second experiment: type checking (4 of 4)

**Proposed** (WORKFLOW.md's situation 2): `typecheck`, a toy version of Hazel report 98's type-checking experiment
(hazelgrove/hazel#3248). A program of top-level definitions in a small language (integers, floats, variables,
arithmetic, a comparison and `if`) has its statics kept up to date across edits to one definition at a time. It uses
two structures the merge sort does not, which this proposal adds to what every member's library provides:

- **a hash trie** (adapton-ml's `Hash_trie`), the context: keys the variables, values their types, a persistent version
  per definition (`ctx-x`), its nodes cells named by version and path, read by projected gets (a branch's child, a
  leaf's value under a key), so a definition depends on the paths of the names it uses and nothing else;
- **a loop** (adapton-ml's `Loop`), the definitions: a level tree of thunks over them, chunked at whole level K, each
  step getting the version before it from a cell and putting its own (destination passing), so an edit is repaired
  along one path of the tree.

Each definition's check is a thunk of its own, `check-x`. The edits replace `a_i` with a term of the same type, a Float
(so `b_i` gets an error), and the original again, at the start, middle and end. The outputs, each definition's type and
errors after every repair, are checked against the statics from scratch (`tools/typecheck_ref.py`).

**Pinned:** adapton-ml `d400ca7` (Adapton/adapton-ml#3, unmerged), whose engine keeps its graph in hash tables and whose trie keeps each subtree's size in its node; the
merge sort's history at that pin still agrees with the standard, version 1.

**The proposed standard,** `standard/typecheck.json`, is adapton-ml's history (2,439 events, 290 node versions, 1,582
edges). adapton-rs (Adapton/adapton-rs#4, 0.2.0) and Fumola (Adapton/fumola#164: `getAt`, `hashTrie.fumola`, `loop.fumola`) then reproduced it item for item, outputs right, and the merge sort still agrees in both; then adapton-lean (Adapton/adapton-lean#1: projected gets and forces in its
calculus, engine and derivation rules, `HashTrie.lean`, `Loop.lean`, `Typecheck.lean`): four of four, statuses included,
checked together on the laptop with every output right. Per WORKFLOW.md, the proposal and the four implementation pull
requests merge together, and the standard becomes version 2. (Lean's trap: projections written as structural recursion
over its nested value type ran the kernel out of memory on the existing theorems; they recurse on fuel instead.)

**Timing** (`tools/bench_typecheck.py`, adapton-ml, performance mode; not part of the consensus): an edit whose type change
stops at its one user re-checks at most 2 definitions at every size; in the bench's chain shape, where a type change
reaches every later definition, it re-checks all of them, and costs more than checking from scratch. Against checking the whole program from scratch in one pass, the repair wins where a
definition costs more than the bookkeeping: with large definitions (about 60 nodes), 4.2× at 1,000 definitions and 21×
at 5,000 (K = 0); with one-line definitions, from scratch is faster at every size up to 5,000 (0.06× to 0.58×). Chunks
(K = 2, 4) cost more than they save here.

## 5. 2026-12-13: a fourth point, adapton-lean

**Pinned:** the same three as entry 4, and adapton-lean `0d3e95ba4a` (main).

**adapton-lean is a formalization, and an equal member** (Matthew: it counts as an equal member of the consensus group, so a new semantics is adopted at four of four): Adapton's graphical semantics in Lean 4, as Fumola's
graphical engine in history mode does it. A small core calculus has Adapton's primitives; its evaluator builds a
derivation tree, a tree of rule instances, and the history is read off that tree. The experiment is written in the
calculus (`AdaptonLean/MergeSort.lean`), following adapton-ml's port effect for effect.

**On the laptop, with adapton-ml:** both agree with the standard, and with each other on all three parts,
statuses included. That is 21,536 events, 2,772 node versions and 10,957 edges, with every output right, on Lean's
first full run. The run's derivation has 4.1 million rule instances. Its graphical part (puts, pokes, signals, forces,
repairs, evaluations) is 6,479 of them.

## 4. 2026-12-13: the three merged; the standard and the checks in place; Fumola writes valid JSON

**Pinned, every one a `main`:**
- Fumola `42a8aea704`: Adapton/fumola#162 and #163;
- adapton-rs `c5726d657f`: 0.1.5, on crates.io;
- adapton-ml `7deca73521`: `adapton` 0.1.0, submitted to opam as ocaml/opam-repository#31464.

**The standard, version 1** (`standard/`), is entry 3's agreed history. Each implementation's CI now has a `consensus` job that checks its own pull requests against it, and no implementation's CI builds another implementation (WORKFLOW.md). On the three merged `main` branches, each agrees with the standard, and all three agree.

**adapton-ml's library is now `adapton`.** Matthew's call: no `_ml` suffix; 8 of opam's 4,777 packages have one. The rename was the first use of `consensus-ref`: adapton-ml's pull request checked against a branch here whose OCaml driver linked the new name, and both merged together.

**Fumola writes valid JSON** (Adapton/fumola#163). Its text and character literals now turn their escapes (`\n`, `\"`, `\u{...}`, ...) into the characters they stand for; before, `IntoJSON` wrote `\"key\"`. Two consequences here:
- the comparator's workarounds are gone, and Fumola's history parses with plain `json.loads`;
- the runner now takes Fumola's history across lines, since a real newline in it ends a line.

## 3. 2026-12-13: consensus

**Run [49128370295](https://github.com/Adapton/adapton-consensus/actions/runs/49128370295): all three agree, item for item.**
- 21,536 events, 2,772 node versions and 10,957 edges in each.
- Every output is right in each.

**Pinned:**
- Fumola `30f359f20f`: Adapton/fumola#162;
- adapton-rs `af5ce01b50`: Adapton/adapton-rs#3;
- adapton-ml (Adapton/adapton-ml#1), at the commit `versions.json` names.

**What it took after entry 2:**
1. **Thunks capture what their body names (Fumola; Matthew's call: "free variables only").**
   - Fumola's interpreter captured a thunk's whole environment, so a thunk changed, and ran again, whenever any binding in scope changed.
   - Now it keeps only the bindings the body mentions: variables, punned record fields (`{ name }`), and unquoted names in quotations. Fumola's JIT already made its thunks this way.
   - The first try missed punned fields, and Fumola stopped on `UnboundIdentifier("name")`.
2. **The ports' thunks hold what Fumola's closures now hold.**
   - `CR` holds `n` and `best`, where it held `n - best`.
   - `orec1` holds the whole stream cell, where it held only its rest.

**Still open:**
- Fumola's `IntoJSON` output is not valid JSON (its string literals keep `\"` and `\n`); the comparator works around it.
- Whether Fumola lost an element under its old signaling rule (500 elements, K = 1, 42 kept removals) is unchecked: a second experiment.

## 2. 2026-12-13: Fumola in the comparison; agreement through item 3,644

**Pinned:**
- Fumola `bff785e9ad` (unchanged);
- adapton-rs `9613f79549`;
- adapton-ml `7a07d92659`.

**Getting Fumola to log at all (runs 49119719026, 49120365129, 49121201968):**
- **Run 1:** Fumola needs nightly Rust, and the workflow had set up stable.
- **Run 2:** the program stopped at once: the print primitive is `prim "print"`, not `"debugPrint"`. That run then wrongly reported agreement on the two ports alone. The comparator now fails when an implementation runs but logs no history.
- **Run 3:** Fumola ran (4.9 s) and logged 22,905 events, 3,074 node versions and 11,699 edges.
  - **Outputs:** all three implementations' outputs are right, and identical.
  - **Fumola's JSON is not valid JSON:** its string literals keep `\"` and `\n` as written, so `IntoJSON` writes each key as `\"key\"`. The comparator undoes this for now; it is a bug for Fumola to fix.

**What run 3's histories showed, and what changed in the ports to follow Fumola** (checked by comparing with run 3's Fumola log):
1. **The sticky level** lives in Fumola's cell `levelTree(stickyLevel)`, put once and read with `peek`. The ports kept it outside the graph.
2. **Nil sentinels** are named with Fumola's quoted symbols, `` `(nilList) `` and `` `(nilChunks) ``. The ports now use text that prints the same.
3. **Tags:** `levelTree.fumola`'s helper names are `` s-`tag `` (printed `s-tag`), a symbol form apart from a call `s(tag)`. Both ports now have a tag kind; `CL` and `CR` are calls in Fumola too.
4. **The output tree's `orec1` thunk** forces the rest of the stream inside its body, as Fumola's `chunkTreeRec` does. The ports forced it in the caller.

**The next difference (item 3,645, in the first repair): how a thunk is compared.**
- Fumola compares a thunk's closure with its whole environment (`closed()` clones `active.env()`), every binding in scope. The ports compare only the arguments the body uses.
- So when a cut's right side changes, Fumola's `CL` thunk is a new version even though its body never reads the right side, and it runs again. The ports reuse it.
- This is a design decision, not a bug: it waits on Matthew.

## 1. 2026-12-13: the first comparison

**Pinned:**
- Fumola `bff785e9ad`: Adapton/fumola#162, a `pokeNode` event, and signaling that counts a thunk's allocation;
- adapton-rs `6e3664a81d`: Adapton/adapton-rs#3, the history log, 0.1.5;
- adapton-ml `035a7c8d11`: Adapton/adapton-ml#1, the history log.

**Before this repository's first CI run, on the laptop (adapton-rs and adapton-ml only):**
- The first comparison found adapton-ml's history apart from adapton-rs's at event 291. Both had right outputs.
  - **Cause:** OCaml evaluates a function's arguments right to left. At a chunk boundary, adapton-ml made the rest's thunk before bumping the `chunkMerged` counter; Fumola's `chunkMerge` and adapton-rs bump first.
  - **Second difference,** at event 1,558, the same cause: `chunk_stream_tree` put its first leaf before forcing the rest.
- **Fixed in adapton-ml** (`035a7c8d11`). After the fix, adapton-rs and adapton-ml agree item for item: 20,677 events, 2,723 node versions and 10,587 edges, statuses included.

**Earlier, while building the history logs:**
- Fumola's rule that a put signals only when a get or a force reads the name made adapton-rs's sort lose an element.
  - **The case:** adapton-rs's `tests/repair_after_reallocation.rs`, 500 elements, K = 1, 42 kept removals.
  - **The cause:** a thunk's allocation edge must count as a reader too. That edge is the one ticket 1048's fix marks.
  - **Fixed in all three.** Whether Fumola itself lost an element on that sequence is not yet checked; a second experiment can run it.

**The three-way CI run:** see entry 2.
