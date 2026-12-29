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

This experiment adapts [Report 37](https://adapton.github.io/adapton-reports/037/) to a small fixed sequence with three names and a point query on x. It extends the examples in [SCOPE.md](../../SCOPE.md) with a point query and a program aggregate. The [v10 agreement replay](../../standard/release-v10.md) checks small cases separately from performance.

## Choose what to maintain

[![A ladybird sits below a canopy of branches reaching for sunlight.](art-canopy.webp)](art-canopy.webp)

**A place in the sun.** A tree spends wood to reach more light. The checker spends initial time and space to make parts of the program independently reusable. A smaller chunk saves scanning on a local edit but creates more boundaries. Measure both costs.

1. Give each source slot a stable identity independent of its spelling. Build a direct handle from slot to chunk at startup. For insertion or movement, use durable syntax IDs and test order changes separately.
2. Store the exact facts a reader can observe. Here the projected environment is the nearest binder and type for each of x, y and z. Missing x is an observable answer. A general checker also needs the namespace, lookup kind and relevant scope version. Track failed lookups so a new definition wakes an old reader.
3. Separate what flows forward from what flows up. Send the visible environment to the next chunk. Send errors and the watched answer up a balanced tree. Compare the outgoing environment by value. Equality permits reuse downstream even if a local diagnostic changed.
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

From this directory, on 64-bit Linux with a C compiler, Python 3.10+, dune, ocamlopt and Cargo installed, use the two library checkouts pinned in [versions.json](../../versions.json). Give the build a dedicated output directory. Paths are relative to the calling directory.

    out=$(mktemp -d)
    bash build.sh /path/to/adapton-ml /path/to/adapton-rs "$out"
    python3 check.py "$out/oracle" "$out/ml" "$out/target/release/views"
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
| 14 | y = if x > 0 then x + 1 else 0 |
| 15 | z = if y > 0 then y + x else y |
| 16 | x = z + 1 |
| 17 | y = x > 0 |
| 18 | z = if y then x else 0 |

[The standalone OCaml oracle](oracle.ml) rebuilds a string-keyed map on every demand. Missing names produce Unknown and one diagnostic. Addition and comparison expect Int operands and flag each Float or Bool. They return Int and Bool respectively. A conditional checks both branches, flags a known non-Bool condition and reports mismatched known branch types. It uses the first branch type unless unknown, then the second. Bool has code 2.

 Each driver accepts fresh or inc. Print one line initially and after each edit. The eight fields are total errors, final x slot and type, watched tag, incoming x slot and type at the watch, watched RHS type and local error count. Missing uses slot 0 and type 3. Int is 0 and Float is 1. Append elapsed nanoseconds as a ninth field. Compare the first eight fields to [shadow.out](shadow.out) for [shadow.in](shadow.in). The small suite also cross-checks the OCaml specification against the independent Python checker. Both drivers print retained answers after all edits.

## When does repair pay?

Repeat this four-definition program. At 256 seeded sites, change the first x from 2 to 1.5 and undo it. The first edit targets the watched block. Each edit changes the program error count.

```
x = 2
y = if x > 0 then x + 1 else 0
z = if y > 0 then y + x else y
x = z + 1
```

The Float creates two errors in y and one in z. Addition returns Int even after an error. The final x therefore restores the original visible environment. The watched result reports the incoming x and the inferred type and errors of y. This is a favorable workload for reuse. Distant readers, longer propagation and growing namespaces need separate experiments.

Fresh traverses all 20 expression occurrences per block, resolves variables and checks both branches of each conditional. Adapton runs the identical recursive checker on the chunks it re-evaluates. The tag selects a shared immutable syntax tree. Neither timed driver caches the tree's inferred type. The inputs reuse just a few trees, so this experiment says little about cache locality on diverse syntax.

[All sizes and both thresholds](results.md) show why two plots matter. Speedup asks when a typical repair becomes cheaper. Crossover asks when that saving pays for the graph.

### OCaml

![OCaml median repair speedup reaches 330.46× at 131,072 definitions.](ocaml-speedup.png)

At 32 slots the median ratio is 1.40× but the full trace including startup gives only 0.91×. At 128 the median falls to 0.87×. From 512 onward every sampled size favors repair on both measures. At 131,072 the direct scan takes 2,148.81 µs per edit and repair takes 6.50 µs.

![OCaml cumulative costs at 131,072 definitions. Adapton leads from edit 6.](ocaml-crossover.png)

At zero edits Adapton costs 13.18 ms against 2.07 ms. The model and the observed median cumulative curve both favor Adapton from edit 6. Including startup the speedup at edit 512 is 63.88×.

### Rust

![Rust median speedup grows from 0.51× at 32 definitions to 345.79× at 131,072.](rust-speedup.png)

At 128 definitions Rust still favors Fresh. At 512 the median ratio reaches 2.72×. At 131,072 Fresh takes 1,724.18 µs per edit and repair takes 4.99 µs.

![Rust cumulative costs at 131,072 definitions. The first modeled lead is edit 3.](rust-crossover.png)

The model nearly ties at edit 2 and first favors Adapton at edit 3. The actual cumulative medians favor Adapton from edit 2 through 512. Including startup the final speedup is 112.60×.

### Two useful chunk sizes

[The separate sweep](tuning.md) varies K from 5 to 12. At 131,072 definitions, K = 10 gives a modeled lead by edit 2 in OCaml and edit 1 in Rust. K = 7 takes 4 and 2 edits respectively, yet has the smallest observed 512-edit total in each port. OCaml drops from 26.66 to 13.28 ms and Rust from 18.20 to 6.84 ms. At 8,192 slots the lowest total shifts to K = 5 in both. These are minima among tested settings on one machine.

K controls the loop only. K = 7 creates 1,011 chunks at the largest size against 120 at K = 10. More chunks cost more up front but shorten the typical rescan. Three interned names fit in a fixed array. No hash trie is involved. Compare trie representations separately with a growing set of live names.

The old shortcut treated whole expressions as tags with precomputed rules. At K = 6 the new checker does more work per definition, so skipping unchanged definitions saves more. The program and context changed too. This is a plausible explanation for the earlier crossover. A controlled attribution would require identical inputs. Hazel also measures different editor work.


### Measurement and replay

Fresh writes one tag and directly scans all slots without a DCG. Adapton writes the tag, signals one chunk and forces one root. Both use the same scan within each port. Initial timing begins after input parsing and engine mode selection and includes the first result and all incremental graph setup. Each subsequent timer covers submission through answer production. Monotonic clocks run per operation, with no timer subtraction or warmup. Treat very short intervals cautiously. Printing and answer checks occur outside the timers. The runner verifies all eight fields against the known outcomes of this workload.

Six trials per size use separate processes, alternating mode and port order with shuffled sizes. K stays at 6. For each mode, B is median initial time and A is the median of six within-run median edit times. Crossover lines show B + A × edits for the largest size, zoomed to 16 edits. Dots show the median of six actual cumulative sums at every integer edit. Speedup divides Fresh A by Adapton A. The band shows the range of paired median ratios. Sum ratios include every edit and exclude startup. Cumulative 512 divides median total Fresh time by median total Adapton time including startup.

Recorded on AC, balanced profile, i7-1165G7, CPU 2, 64-bit Linux. OCaml 5.4.1 with ocamlopt and dune release, rustc 1.91.1 with Cargo release. Library pins are in versions.json at consensus f7d8dcc. Use the build above, then run from this directory. Python 3.12 with NumPy 2.6.0 and Matplotlib 3.11.2 can redraw the checked-in data with plots.py and tuning.py alone.

    taskset -c 2 python3 measure.py "$out/oracle" "$out/ml" "$out/target/release/views" > new.jsonl
    gzip -nc new.jsonl > runs.jsonl.gz
    python3 plots.py
    taskset -c 2 python3 sweep.py "$out/oracle" "$out/ml" "$out/target/release/views" > sweep.jsonl
    gzip -nc sweep.jsonl > sweep.jsonl.gz
    python3 tuning.py > tuning.md

[Raw timings](runs.jsonl.gz) record nanoseconds, chunk count and maximum chunk length per process. [Sweep timings](sweep.jsonl.gz) list size, K, trial, port, mode and nanoseconds. The recorded runs checked the known outcomes directly. The OCaml oracle then independently verified all 513 outcomes at each size. Replay verifies those outcomes before measuring. Keep the original archive when comparing machines.

## What would qualify as polished?

[![A red strand runs through the branching roots above a sleeping mouse.](art-roots.webp)](art-roots.webp)

**Let the mouse sleep.** When does the rest of the tree actually stay quiet? Compare a literal edit, a rename exposing the same type, a type change with a nearby shadow and a change with readers all the way to the end. Include undo and a moving edit site. Record tiny dependency histories and count reevaluations and signals separately from timing.

The general correctness checks cover K of 0, 3 and 6. Before grading, inspect the actual graph, check timer sensitivity with batches and record chunk distributions. Check whether earliest crossover and lowest long-run total favor different K values. Apply the [polish criteria](../../README.md#what-makes-a-polished-example) separately per port and workload.

A full diagnostics export, arbitrary cursor queries, persistent program versions and growing namespaces need their own checks and baselines. A memo for deep scope searches should key on immutable context and name, preserve negative reads, and release dead contexts. Verify that cached hits still register dependencies. This experiment passes the three bindings directly.

All four AI-generated prints are unchanged copies from [Report 37, Artwork](https://github.com/Adapton/adapton-reports/tree/bd7ba05509a4e54c56a51670fa569e031536974a/reports/037) under Apache-2.0. They illustrate the design. The recorded graph linked above comes from a separate Hazel run.
