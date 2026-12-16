# Report 004 · Indexed renames

[Run A](https://github.com/hazelgrove/hazel/actions/runs/49931267134) and [run B](https://github.com/hazelgrove/hazel/actions/runs/49931624864) use the same sequence with the table and trie order reversed. The log filenames are RUN-JOB.log. Each contains the machine line, all IDX lines and one INDEX-PASS per completed size, extracted from the experiment step before the final grep.

To reproduce, check out hazelgrove/hazel at 5bcd93ffb4aa0a0cbd06d105733cc33a3d191832 and 68df0e1a62c46abad476dcd96c0acf5fd41ea05f. Use each checkout’s .github/actions/setup-hazel-toolchain and .github/workflows/statics-experiment.yml. The benchmark is index_trial in test/Test_StaticsAdapton.re. With the toolchain active in each checkout run

```bash
dune build test/haz3ltest.bc.js test/idb_stub.js --profile dev
ulimit -s unlimited
for BODY in small large; do
  for PAIRS in 50 200 500 1000 2500; do
    BODY="$BODY" PAIRS="$PAIRS" STATICS_EXPERIMENT=index node --max-old-space-size=8192 --stack-size=500000 --require ./_build/default/test/idb_stub.js ./_build/default/test/haz3ltest.bc.js test StaticsAdapton
  done
done
```

From the consensus root with Python 3.12, validate the supplied samples and rebuild the report and site.

```sh
python3 tools/tc4/measure.py --check
python3 tools/tc4/report.py
python3 tools/make_report_site.py _site
```

All durations are milliseconds. n counts definitions. pos is the zero-based binder position. index times finding uses, capture checks and directory updates for table and trie. edit includes rewriting uses and reconstructing the syntax spine. In full mode edit includes both scope scans, rewriting and discovering changes. route publishes resolution cells. direct includes graph repair and all summaries. ds is the paired incremental DefStatics call. setup, graph and base are one-time costs repeated on each line for convenience. Never sum them across steps. The generated HTML embeds the samples with the derived per-edit sums.

The unchanged consensus drivers do not depend on Hazel. This is an optional external study.
