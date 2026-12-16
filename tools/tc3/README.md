# Report 003 · Core type-checking experiments

These are optional performance experiments in the consensus drivers. The existing history and bench commands still run the original algorithms. Direct mode assumes the generated small and large programs, with unique names and closed replacements. It does not handle changes to name resolution.

For the measured pins, see [versions.json](../../versions.json). Follow the [CI build](../../.github/workflows/consensus.yml) for adapton-ml and adapton-rs. Use native OCaml and a release Rust binary. From the repository root, with Python 3.12 and assertions enabled, run the following commands. Use a clean checkout if you want to keep the published measurements.

```sh
python3 tools/tc3/run.py ml tools/tc3/ml.csv
python3 tools/tc3/run.py rs tools/tc3/rs.csv
python3 tools/tc3/run.py rs tools/tc3/sharing.csv sharing
python3 tools/tc3/run.py replay tools/tc3/replay.csv
```

Each stage runs the selected driver against the full v4 suite before and after timing. The local checks cover the selected language. CI compares the Core histories together. A disagreement exits the runner. Per observation the benchmark emits graph time, plain time, check count, chunk count and comma-separated result codes. The runner checks those codes against the reference before writing the CSV. In OCaml elapsed wall time is converted to nanoseconds from Unix.gettimeofday and has microsecond resolution. Rust uses Instant. Times exclude process startup and validation. Each grid tests a preliminary 100-definition pass followed by three sweeps. The replay uses 5,000 large definitions and K = 2 in three sessions per variant, each with one build and ten repetitions of nine edits. Every cycle restores the input. The fresh checker has its own timer after every graph operation.

The following commands validate and render the checked-in measurements without running the benchmarks. Report 002 uses only the unmodified trie algorithm for its Core rows. Its original nine-port totals exclude these rows.

```sh
python3 tools/tc3/report.py
python3 tools/tc2/report.py
python3 tools/make_report_site.py _site
```

The numerical discussion in Report 003 refers to the published CSVs. Revisit the prose when replacing measurements. The 90-edit graph and tables are generated from data.
