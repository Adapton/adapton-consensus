# Experiments behind Reports 007–009

These are external Hazel experiments. The [candidate scope trace](candidate.md) uses the toy language separately. The [optional DCG drawing guide](../../standard/README.md) is independent of both.

## Rebuild the reports from the recorded data

From this directory use Python 3.12 and the standard library.

```sh
python3 scope_candidate.py --check
python3 report7.py
python3 report8.py
python3 report9.py
cd ../..
python3 tools/dcg_figures.py
python3 tools/make_report_site.py _site
```

The generators load the measurements saved in this directory. They share the theme from Report 006. The series index shows the first SVG on each page. The report generators for 004–006 use the same reusable drawings. For future DCG figures, see the [visual vocabulary and author examples](../../standard/README.md#drawing-a-demanded-computation-graph).

## Build the checker

Use [Hazel a82e5ef5f8](https://github.com/hazelgrove/hazel/tree/a82e5ef5f87b23b824fd944e07eab3e08d86fad9) in a disposable checkout. This branch is experimental and the report repository does not ship a prebuilt JavaScript runtime. [The successful build](https://github.com/hazelgrove/hazel/actions/runs/49969920682) uses the repository's setup-hazel-toolchain action. The compiler entry point depends on the test modules. As in that workflow, replace the test runner only in the disposable checkout, keeping its source modules intact.

```sh
cp experiments/driver.re.txt test/haz3ltest.re
dune build test/haz3ltest.bc.js --profile dev
export HAZEL_BUNDLE="$PWD/_build/default/test/haz3ltest.bc.js"
```

The study.js artifact used for these measurements had SHA-256 `4348492671f3ee597c8226438ab7f098ade964a2717cec29bac9b9a181643ebb`. The JS bridge exports Hazel functions as Study. Node and Chromium use the same bytes. The setup, tree scheduling, patch delivery, observation and timers run in JavaScript. The expression representation, type checker, memoized analyses, summaries, lexical cells and sparse loop are compiled Hazel code. The setup invokes no external services.

## Repeat the measurements

Use a fresh checkout of the report repository. The matrix and curve scripts skip existing output files. Run them in a temporary copy that has only scripts, then compare its results with this archive. From tools/tc789 in the copy, with HAZEL_BUNDLE exported, use Node 24.24.0 and Python with Playwright. CHROME is the path to a local Chromium executable. The measured browser was headless Chromium 131.0.6778.0.

```sh
python3 matrix.py 128 512
python3 curve.py
python3 corpus.py /path/to/hazeljs-examples
OUTPUT=final-browser.json python3 browser.py
CASES=functions.json OUTPUT=functions-results.json python3 browser.py Functions 'Functions wrapped'
python3 keys.py
```

The [project checkout](https://github.com/matthewhammer/hazeljs-examples/tree/dc4751e10b580e98f58d5226b8d3071190a434c1) needs Git history, including the parents used by corpus.py. Input text is regenerated from public source revisions. No user's keystroke log is needed. The Playwright replay is a controlled recording of 80 scripted keypresses. The source history is a different dataset. It includes five sequential states of the steer function in world/step/LevelWalk.hz and individual changes in the flight and lighting code. The project examples run in isolation without imports.

## Reading the data

- raw/N-B-T-C.json records initial size, large body flag, trial and capacity. Zero means the sparse baseline with global rebuild on overflow. The other capacities are editable leaves of a counted AVL tree. Each file contains 168 rows. Their columns in order are phase, rank, inserted flag, global rebuild flag, syntax ms, DCG ms, warm DefStatics ms, block repair ms, backward pass ms, optional suffix query ms, range joins, changed handle assignments, splits, merges, backward summaries, analysis count delta and heap bytes. The optional query is excluded from DCG time. The block counters do not apply on the sparse path, whose graph reset can also reset the analysis counter. Peak is process-wide maxRSS in KiB. Setup heap is measured after forced GC. The browser and some independent Node processes ran concurrently on a shared Xeon Platinum 8573C worker. Execution order across processes can differ from the serial reproduction.
- curve/N-T.json records 24 replacements in a process. Root includes the local splice. Suffix is one query in addition to that repair. Eager is the subsequent full backward pass. The separately timed suffix query runs before materialization. The count of joins excludes attaching the trailing item and querying the suffix. The analysis count is for item analysis misses.
- Browser records contain milliseconds per edit and bytes before and after forced collection. Parse includes segment reconstruction or token editing plus term conversion. Warm and cold are paired DefStatics measurements. A null DCG time indicates that a top-level module was tested in its original representation. The wrapped cases use the same extra let on both paths. The capture fixture has a shadow but changes a literal. It is not a timed capture attempt. Keytrace records the second frame callback after keydown, not a physical screen measurement.

The runners throw on disagreement. Every timed block edit also checks the live order, lexical targets and per-item observations against cold DefStatics. For the block matrix and curve the driver additionally compares the aggregate and one suffix with cold diagnostics. In the browser, full summary checks cover the syntactic root, diagnostic IDs, free names, hole flags and overlay keys. These are finite samples. This experiment does not establish full parity of annotations, nested lexical histories or arbitrary Hazel syntax.

For optional offline rendering checks set CHROME, install Python Playwright and run `python3 tools/tc789/verify.py` after building the site. This checks small and large viewports, SVG marker references, the block-trace inspector and the summary scale selector.
