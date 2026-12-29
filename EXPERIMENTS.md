# Experiment design and reuse

Start here before reusing a driver. This is a research guide for [Report 022](https://adapton.github.io/adapton-reports/022/), separate from the versioned agreement tests. The [README](README.md#what-makes-a-polished-example) defines polish. Keep these decisions in the repository so a collaborator can pick up an experiment without reconstructing a conversation.

See [Where does a binding edit stop?](experiments/binding-views/) for a candidate three-name type-checking experiment with an OCaml driver, a Rust driver and a shared oracle.

## Classify the client first

Record role separately from evidence and crossover. A whole benchmark exposes one named edit location and one stable root for the complete requested answer. Verify O(1) submission and demand separately. Look through a wrapper for searches, multiple puts, output drains or delta discovery. The outer driver may loop freely over edits and check answers in a separate run.

Keep active components with their current consumers. An isolated queue, conversion or priority update can be useful without a standalone polish score. Mark stale components with the superseded client and point to its successor. Archive retired complete clients separately. Never transfer a component crossover to its consumer.

For every sequence, inspect the physical input chunks, intermediate tree leaves, producer streams and final output chunks. Verify local symbol cuts in both directions. Report the number and sizes of simultaneously active chunks. Include per-item storage, references and builders when estimating the cache footprint. Sweep K around promising levels for each workload. A nominal 512 or 1,024 items does not prescribe a fixed length or establish a hardware cache effect.

## Before spending time on a sweep

Write a short workload card in the study directory. Inspect the actual source and one untimed example. Use the latest explicit instructions to resolve conflicts. If the card and code disagree, adapt the driver or mark the run as a separate diagnostic. Never silently substitute an earlier workload. No user sign-off is needed for routine checks.

|Record|Check against the code|
|---|---|
|Identity|Port, revision, driver, compiler, mode, generator, seed, size, distribution, tie rules and output size|
|Edit|Two consecutive concrete actions, stable IDs, what may change, how the position is found and whether an edit is undone|
|Demand|Exactly what is ready at zero and after **each** action, root handle, any deferred work and export cost|
|Plain control|Same data, edits, outputs and stopping rules. Include a competitive fresh implementation. Label explicit maintenance separately.|
|Chunking|Local symbol, level rule, K sweep, observed lengths, named cells and thunks on both input and output|
|Measurement|Setup charged to each side, horizon, repetitions, aggregation, correctness and count runs, known limitations|

Check the first few edits mechanically where possible. For a paired trace assert the same ID, restored state, unchanged coordinates and two demands per pair. For distinct-board traces assert uniqueness instead. Check timings actually cover the initial answer, edit submission, signaling, repair and demand. Recheck after changing a generator or baseline.

## Current workload decisions

- **QuickHull.** At each seed shuffle Gaussian, area-uniform disk and circle inputs. Use the same IDs on both sides. At 10K choose 64 distinct random nonendpoint IDs. Remove one, demand the complete ordered hull, restore the same point at the same position, demand again. Repeat. Odd steps are removals and even steps are insertions. Keep both directional costs. The one-absent-ID representation only supports this paired protocol. Track output length, chain entries processed and worst repair as well as DCG counts. Compare with ordinary fresh QuickHull. Coordinate nudges, replacements and new extremes belong to the older comparison-edge investigation.
  - **Output contract.** Follow [CEAL quickhull_rec](https://github.com/matthewhammer/ceal/blob/cc67ef1ad336649b2362c39faaccdd08ba59d728/src/apps/common/geom2d_point_list_quickhull.c#L122-L159). Use the input level tree’s existing splits for partitioning. A selected pivot reserves exactly one output position before descending left. The left side ends at that pivot, and the right side owns its tail. Publish one ordered list, chunked by emitted symbols. Demand the complete level-tree build over that list through one root. Check both the producer and the consumer in the source. A full rewalk on every demand, concatenating subhulls or merging arrays of local hulls changes the experiment. Label those studies separately and do not transfer their polish ratings.
  - **Pivot sensitivity.** Count per-edit signals, evaluations, misses, readers and candidate visits. Report how often random deletions actually change the boundary. Separately challenge an early pivot with removal and reinsertion. Keep those stress counts out of the random distribution. Verify ordered output independently on large inputs, including that every active circle point survives rounding.
- **Sorting and list/tree conversion.** Record list versus tree edits, replacement versus kept removal, partial versus full demand and whether values are exported. For sorting use a fresh native sort including equivalent preparation. Retire array copy as a polishing target. Keep forward conversion as a structural component check. For [list reversal](https://adapton.github.io/adapton-reports/022/#reverse), compare to producing a fresh reversed chunked list. Remove a random occurrence, demand, restore it at the same position and demand again. Keep input, intermediate tree and output chunked. Disclose any extra demand index and match its construction if it is part of the requested result. Keep full-output and prefix experiments separate.
- **Type checking.** Identify body shape, dependencies, scope, binding identity and demanded diagnostics. Separate changing an expression from renaming every use. Charge rewriting and measure fan-out. Tiny agreement fixtures test semantics. Measure realistic sizes separately. Compare general and direct bindings on identical traces.
- **FIFO, BFS and A*.** Distinguish a command edit from a changed board. Record both open ends of the FIFO, batched visited writes and search boundaries. Separate repeated boards, never-repeated boulder moves and game trajectories. Use matched fresh search per plot. Compare the two fresh searches separately. Identify fixed-count controls explicitly.
- **Shortest paths.** Distinguish synthetic weighted edge deletion/restoration from game movement, cost changes and shared multi-agent queries. Sample edges across the graph. Report distances and next-hop demands separately. Include any external index work. An ordered edge prefix is a pilot.
- **Spatial queries.** Identify distributions, query result size, ties, change to the probe and whether a named delta arrives for free. Show scan, rebuild and explicit maintenance separately. Include delta discovery if the actual input is a new snapshot.

## Speedup and crossover

Use the same initial data, changes in the same order, and equivalent answers for the two clients. For comparisons across languages verify the actual edited positions and replacement values. Identical seeds can drive different generators. Give each implementation its own assessment against its native plain from-scratch baseline.

Let `F₀` and `I₀` measure setup through the first complete answer for the fresh and incremental clients. For each edit `i ≥ 1`, measure `Fᵢ` from submission through a fresh answer and `Iᵢ` from submission through the repaired answer. Include signaling, re-demand and any output materialization required by the contract. Keep correctness checks outside both intervals.

| Quantity | Definition | Question |
| --- | --- | --- |
| Startup overhead | `I₀ / F₀` | How expensive is the first answer? |
| Per-edit speedup | `median(F₁ … Fₙ) / median(I₁ … Iₙ)` | How much faster is a typical update? |
| Cumulative speedup at edit t | `sum(F₀ … Fₜ) / sum(I₀ … Iₜ)` | Has this session repaid its initial investment? |

For both speedups, values above 1 favor incremental execution. The per-edit statistic takes the two medians separately. A median of paired ratios answers a different question. If only means are available, label the ratio of means explicitly. Report unavailable for an empty edit sample or a denominator below timer resolution. Include slower repairs and show tails separately.

For example, a fresh client takes 2 ms each time. An incremental client takes 10 ms initially and 0.5 ms per repair. Per-edit speedup is 4×. After five edits cumulative speedup is only 12 / 12.5 = 0.96×. After six it is 14 / 13 ≈ 1.08×. With those costs the first sustained lead occurs at six.

- Retain each run’s individual durations or difference consecutive cumulative timestamps **within that run** before aggregation. Differences of pointwise medians can mix different runs. For a balanced sweep, pool all measured edits across equal-length runs, seeds and repetitions for a single setting. State the horizon, clock, sample size and aggregation. Report separate edit directions where they differ.
- Build cumulative curves by summing within each run first. Describe how repetitions and seeds are combined at each point. Show seed variation. Never reconstruct a crossover by multiplying the median edit time by the edit count.
- The first crossing is the first strict cumulative lead. The sustained crossing is the earliest edit from which the lead holds at **every** measured edit through the end. Include zero, count ties as breaks, and distinguish a missing sustained lead from missing observations. Use the sustained crossing for polish. A favorable typical update can coexist with a late crossing or none at all.

## Evidence for the dashboard

1. Start with performance without counts. Use stable local symbol levels for boundaries, including output and auxiliary structures. Sweep levels and record the actual lengths. Never choose cuts by absolute position as a default. Avoid a linear output walk on re-demand. A constant-time root request can still trigger expensive repair.
2. Record cumulative time for each client at zero and after every edit. Compute the first strict lead and the earliest edit after which every observed point through the end is strictly ahead. A tie breaks a lead. Show seed spread and horizon. The goal is one edit and ideally fewer than ten. A lead after dozens needs work. Show initial overhead, median per-edit speedup and cumulative speedup at multiple prefixes. Endpoint totals, sampled checkpoints and fitted curves cannot certify an exact sustained crossover.
3. Rerun in performance mode with direct counters, without a history. Separate directions, medians, tails and worst edit IDs for signals, readers scanned, checks, evaluations, misses, allocations and workload-specific work. Inspect worst edits even when time looks good.
4. Run output checks independently, including large sizes. Use focused history mode for actual graph comparisons. Keep full history, counts and output traversal outside the timing pass. Record missing evidence explicitly.
5. Update the [dashboard](https://adapton.github.io/adapton-reports/022/) and the source study. Explain every plotted line and the reason for each baseline. Keep the original reproduction path intact. Track port availability separately from the polish grade in each language.

Use 10K, 50K, 100K and 1M where the domain supports them. Start small and explain exceptions. See the [reuse audit](https://github.com/Adapton/adapton-reports/blob/main/reports/022/study/README.md) for concrete drivers.
