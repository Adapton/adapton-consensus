# Report 006 · Sparse traversal for scope edits

The [experiment](https://github.com/hazelgrove/hazel/actions/runs/49959740793) uses Hazel at [46b8ce2738](https://github.com/hazelgrove/hazel/commit/46b8ce2738c3ee8d268252f95dd44352013855af). This external experiment does not change the consensus drivers, standard, pins or history protocol.

## Reproduce

Use Hazel's .github/actions/setup-hazel-toolchain and .github/workflows/statics-experiment.yml from that revision. The entry point is scope_trial in test/Test_StaticsAdapton.re. With the toolchain active, run from the Hazel checkout in Bash.

```bash
set -euo pipefail
dune build test/haz3ltest.bc.js test/idb_stub.js --profile dev
ulimit -s unlimited
for BODY in small large; do
  for TRIAL in 1 2; do
    for PAIRS in 50 200 500 1000 2500 12; do
      out="scope-$BODY-$TRIAL-$PAIRS.log"
      BODY="$BODY" TRIAL="$TRIAL" PAIRS="$PAIRS" STATICS_EXPERIMENT=scope \
        node --max-old-space-size=8192 --stack-size=500000 --require ./_build/default/test/idb_stub.js \
        ./_build/default/test/haz3ltest.bc.js test StaticsAdapton >"$out" 2>&1
      grep -q '^SCOPE-PASS' "$out"
      expected=27
      if [ "$PAIRS" = 12 ]; then expected=147; fi
      test "$(grep -c '^SCOPE .* ok=true dsok=true$' "$out")" = "$expected"
    done
  done
done
```

The checked-in RUN-JOB.log files preserve the STATICS-MACHINE line and SCOPE records for that job without CI timestamps or unrelated test output. Rebuild from the consensus repository root using Python 3.12.

```bash
python3 tools/tc6/measure.py --check
python3 tools/tc6/report.py
python3 tools/make_report_site.py _site
```

## Records

Times are milliseconds. Size is the initial count of definitions. Each PAIRS value starts an independent Node process. Trial selects the seed and reverses the checker order. Step is zero-based. The 24-definition inputs are for correctness only.

- syntax reconstructs the let chain from the patch.
- index maintains the per-spelling trees and publishes routes. touched counts read visits, puts counts route writes and checked counts definition analyses.
- direct covers loop, aggregates and eager summaries. layout is a subset covering local removal, successor search, registration and loop patching. ds is warm DefStatics.
- scan times an independent lexical audit outside the benchmark. It includes reading current route cells and checking answers, so it cannot stand in for the time to rebuild a production index.
- setup, graph and base repeat the one-time directory, additional DCG and initial DefStatics costs.
- cold marks scheduled cold checkpoints. ok compares graph summaries and root elaboration to the reference. dsok compares warm summaries with the reference, which is warm itself on non-checkpoint steps unless disagreement triggers a cold fallback. Each completed step also passed the lexical audit.

End-to-end totals include syntax in both checkers. On the graph path add index and direct once. Session totals also charge setup plus graph or base. A shape-changing patch is classified by live item identity at each edited position, including swaps.

## Cross-report comparison

The generator also loads ../tc5/measure.py and its archived records. It verifies per-trial correspondence of edit labels, order, structural flags, read visits and route writes. The sparse checker uses twice as many positions as initial definitions. It pays for setup in the session tables. Stress runs check retained overlay keys against cold summaries after every edit. The timed matrix compares per-item overlay keys, without a separate merged-key scan.
