# Where does a binding edit stop?

[![One red path follows a vein to a cell in a green hazel leaf.](art-leaf.webp)](art-leaf.webp)

**One cell changes.** Follow the red line. Imagine editing the second definition in this program. Which readers need a new answer?

| Slot | Before | After |
|---|---|---|
| 1 | x = 1 | x = 1 |
| 2 | x = 2 | y = 1 |
| 3, watched | z = x + x | z = x + x |
| 4 | x = x + 1 | x = x + 1 |

Both uses in slot 3 still have type Int. They now refer to slot 1. A checker that cached just the type could pass every type test while sending “go to definition” to the wrong line. Slot 4 reads the older x too, then publishes its own Int binding. Beyond slot 4 the visible binding agrees again. A diagnostic or the watched answer can still change at the root.

This experiment adapts [Report 37](https://adapton.github.io/adapton-reports/037/) to a small fixed sequence with one queried name. It extends the examples in [SCOPE.md](../../SCOPE.md) with a point query and a program aggregate. It is a candidate for benchmarking. The versioned agreement suite stays unchanged.

## Choose what to maintain

[![A ladybird sits below a canopy of branches reaching for sunlight.](art-canopy.webp)](art-canopy.webp)

**A place in the sun.** A tree spends wood to reach more light. The checker spends initial time and space to make parts of the program independently reusable. A smaller chunk saves scanning on a local edit but creates more boundaries. Measure both costs.

1. Give each source slot a stable identity independent of its spelling. Build a direct handle from slot to chunk at startup. For insertion or movement, use durable syntax IDs and test order changes separately.
2. Store the exact facts a reader can observe. Here the projected environment is the nearest preceding x and its type. Missing x is an observable answer. A general checker also needs the namespace, lookup kind and relevant scope version. Track failed lookups so a new definition wakes an old reader.
3. Separate what flows forward from what flows up. Send the visible binding to the next chunk. Send errors and the watched answer up a balanced tree. Compare the outgoing binding by value. Equality permits reuse downstream even if a local diagnostic changed.
4. Keep the edit transaction small. These single-threaded drivers write one tag and put a fresh revision in its chunk cell before forcing the root. Every leaf reads its revision before touching the mutable array. Bypassing that write protocol can silently reuse stale data. Old answers are values, never pointers into the mutable source.

## Demand once

[![Two sheets of cells with branching trees above them and a gold strand below.](art-sections.webp)](art-sections.webp)

**A loop under the microscope.** The two bands borrow their shape from an [earlier Hazel graph](https://adapton.github.io/adapton-reports/037/graphs.html#nametrie-0-0). In this prototype, read the rows below as two relationships over the same chunks.

```text
                   root answer
                   /         \
            summary           summary
             /   \             /   \
missing -> [ A ] -> [ B ] -> [ C ] -> [ D ] -> final x
                      ^
                edit handle
```

The client forces one stable root. Each join demands left before right so a reader sees the updated export of its predecessor. The driver never walks a suffix to discover the next change. A change in A can still reach D if all the intervening chunks pass x through. Check engine traces before claiming how much traversal was saved.

## Replay in another language

From this directory, with Python 3.10+, dune, ocamlopt and Cargo installed, use the two library checkouts pinned in [versions.json](../../versions.json). Give the build a dedicated output directory. The script resolves paths relative to this directory.

    out=$(mktemp -d)
    bash build.sh /path/to/adapton-ml /path/to/adapton-rs "$out"
    python3 check.py "$out/ml" "$out/target/release/views"
    "$out/ml" inc < shadow.in
    "$out/target/release/views" fresh < shadow.in

The trusted whitespace input starts with N, watched slot, K and edit count. N pairs give tag and whole level, followed by edit pairs of one-based slot and replacement tag. A chunk ends after a slot of level at least K or at the end. The generator derives whole levels from portable.level(slot) divided by 2^18 with integer division. Replay the supplied levels verbatim. Both drivers start with the same prepared input. Incremental setup includes locating cuts and allocating handles and graph nodes.

| Tag | Nonrecursive definition |
|---|---|
| 1 through 9 | x = that integer |
| 10 | x = 1.5 |
| 11 | y = 1 |
| 12 | z = x + x |
| 13 | x = x + 1 |

Addition returns Int and counts one error per missing or Float operand. Each driver accepts fresh or inc. Print one line initially and after each edit. The eight fields are total errors, final x slot and type, watched tag, incoming x slot and type at the watch, watched RHS type and local error count. Missing uses slot 0 and type 3. Int is 0 and Float is 1. Append elapsed nanoseconds as a ninth field. Compare the first eight fields to [shadow.out](shadow.out) for [shadow.in](shadow.in). The Python oracle calls the existing type checker on every definition. Both drivers print retained answers after all edits.

## What would qualify as polished?

[![A red strand runs through the branching roots above a sleeping mouse.](art-roots.webp)](art-roots.webp)

**Let the mouse sleep.** When does the rest of the tree actually stay quiet? Compare a literal edit, a rename exposing the same type, a type change with a nearby shadow and a change with readers all the way to the end. Include undo and a moving edit site. Record tiny dependency histories and count reevaluations and signals separately from timing.

The current checks cover K of 0, 3 and 6 and up to 10,000 slots. Times are diagnostic only. OCaml uses a coarse wall clock and Rust uses Instant. Before grading, use comparable monotonic batch timers, separate validation and timing, sweep sizes and record realized chunk distributions, machine conditions and repeated paired runs. Report initial cost, median and summed repair speedups, measured cumulative crossover and sustained lead against each port’s direct scan. Check whether earliest crossover and lowest long-run total favor different K values. Apply the [polish criteria](../../README.md#what-makes-a-polished-example) separately per port and workload.

A full diagnostics export, arbitrary cursor queries, persistent program versions and multiple names need their own checks and baselines. A memo for deep scope searches should key on immutable context and name, preserve negative reads, and release dead contexts. Verify that cached hits still register dependencies. This one-name experiment passes the binding directly.

All four AI-generated prints are unchanged copies from [Report 37, Artwork](https://github.com/Adapton/adapton-reports/tree/bd7ba05509a4e54c56a51670fa569e031536974a/reports/037) under Apache-2.0. They illustrate the design. The recorded graph linked above comes from a separate Hazel run.
