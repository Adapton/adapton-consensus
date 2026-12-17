# Report 010 · OCaml typing experiments

Rebuild the page with Python 3.12 from the checked-in CSVs.

```
python3 tools/tc10/report.py
python3 tools/make_report_site.py _site
```

For new measurements use a disposable checkout with OCaml 5.3.0, Dune 3.17.2
and the repository's pinned adapton-ml under drivers/ocaml/vendor/adapton-ml.
The build script temporarily adds a Dune target and restores the build file.
It copies the original definitions from typecheck.ml, including the program
generator, the type rules, the fine trie steps and the independent fresh
checker. One substitution changes the stored error count to the complete
type/error code, still one output cell per definition.

```
cd tools/tc10
sh build.sh
python3 run.py
python3 run.py --refine
python3 run.py --refine --shadow
python3 stats.py
python3 report.py
```

The first command after the build writes raw.csv, which takes precedence
over the five checked-in trial files. Those files split that same CSV by
trial, preserving order within trials. The two follow-ups write refined.csv
and shadow.csv. Recompute the numeric prose before publishing another run.
Use the checked-in CSVs to reproduce this revision's plots.

* Times are microseconds. Edit -1 is construction. Edits 0–29 are groups
  of three at pair index (7919 × group + 17) modulo the number of pairs.
  Chain edits use pair zero. The final edit in each group restores the input.
* Checks counts definitions. Gets and puts count trie node calls in the
  local-tree routines. Fine has no such counters. Projected body lookups
  bypass the local routines, so only write-back reads are counted for project.
* Each trial uses a new process per configuration. The first trial replays
  the full trace with extra checks of final trie size and types. Those replay
  timings are excluded. Each measured output array is checked directly.
* Fine and cache K0 both have one definition per traversal chunk. Cache uses
  a lazy tree plus a private table. The table is read before the next write,
  and never escapes. No closure snapshots or deletions are benchmarked.
* The two later experiments prebind result cell handles. Their fresh checker
  baselines are pooled separately. The shadow experiment retains the same
  symbols and depth as small but uses only eight distinct context keys.

The main sweep preceded the addition of the cap and shadow command-line
options. The source here combines the three runs. The reference data describe
one shared machine. Run-to-run differences, especially GC and scheduling,
can move crossovers. These drivers are outside the conformance manifest.
