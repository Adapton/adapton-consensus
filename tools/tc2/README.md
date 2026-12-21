# Report 002 · Toy type checking

Read the [report](https://adapton.github.io/adapton-consensus/reports/002/) or rebuild the tables with Python 3.12 from the repository root.

```sh
python3 tools/tc2/analyze.py > summary.csv
python3 tools/tc2/report.py
python3 tools/make_report_site.py _site
```

The generator uses the stylesheet from Report 001. The checked-in HTML stands alone. Timings are outside the consensus contract. No adapter should be used to generate consensus histories.

## Repeat one port

```sh
python3 tools/tc2/run.py py > /tmp/py.csv
```

This fetches the matching public revision in [pins](pins) into a temporary directory, applies a benchmark-only patch and runs the workload. Review the patch before executing. Install Git and the chosen toolchain first. Keep Python assertions enabled. Run one port at a time with ample free RAM, especially for the large WASI graph. Expect variation on shared machines. Node executes the TypeScript adapter with type stripping and no static check. Motoko needs the Motoko compiler named moc on PATH.

| Key | Toolchain used |
| --- | --- |
| hs | GHC 9.6.6, -O2 |
| rkt | Racket 8.16 |
| mo | Motoko 2.3.1, Python wasmtime 51.0.0, WASI |
| ts | Node 24.24.0 |
| py | CPython 3.12.16 |
| scala | Scala CLI 1.19.0, Scala 3.3.6, OpenJDK 21 |
| swift | Swift 6.0.3 release |
| jl | Julia 1.10.10 |
| ex | Elixir 1.18.3, OTP 27 |

## Data layout

Each headerless CSV in raw/ has 780 rows in grid.py order. Columns are port, large flag (0 small, 1 large), definition count, K, zero-based pair index (−1 for build), operation, graph nanoseconds, fresh nanoseconds. Racket values are rounded from monotonic milliseconds. The first 60 rows warm up the driver. Each subsequent sweep contains 24 ten-row sessions. For each case, build once and apply same, new and orig in that order at the beginning, middle and end. Grid input sizes count pairs. Output sizes count definitions. See [the reference](../typecheck_ref.py) and [the OCaml bench](https://github.com/Adapton/adapton-consensus/blob/v8/drivers/ocaml/typecheck.ml).

The fresh checker traverses the generated expressions and maintains a plain environment. All drivers compare the full incremental output against that local checker after each timed operation. Both paths share some typing logic. This checks incremental consistency and does not independently verify each rule. Timing of program preparation and expression representation varies by port. Do not use these numbers to rank languages.

Execution overlapped on a shared host. After a killed process, Elixir resumed at the last incomplete case with two schedulers and explicit garbage collection between trials. Motoko resumed with one Wasm instance per case. The runner uses these latter settings. Each Motoko case starts a new instance, so the warm-up mainly affects the host. The large-shape retry uses mo-unique.patch, which resolves repeated names once per definition in the graph. The baseline still hashes every occurrence. mo-original.csv contains all completed large-shape rows from the initial approach, omitting the failed 5,000-definition size. It includes the initial three warm-up sessions. The main analysis excludes those original large-shape rows.

For a new sweep, keep the output separate until validated. Call analyze.analyze with a pathlib.Path ending in the port key and .csv. The analyzer checks the grid and sequence and reports millisecond medians, strict projected edit counts (inf for no predicted win) and the number of sweeps with a faster median repair. The report counts actual session wins separately. Thresholds are estimates under a constant per-edit cost model.
