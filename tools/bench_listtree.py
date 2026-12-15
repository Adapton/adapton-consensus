#!/usr/bin/env python3
"""Time the list-tree program in the performance-oriented implementations: the treeFromList preparation step (list ->
chunked level tree -> stream -> output tree) and the merge sort on it, each with edits made to the list or to the tree.
Each implementation's listtree binary runs in performance mode and times the spans the standard places in the history
(inputTree and outputTree in the first run; edit and repair for each edit), and, for the merge sort, a native sort of
the edited input after each step. Rounds alternate between implementations, in one job on one runner.

  python3 tools/bench_listtree.py --ocaml drivers/ocaml/_build/default [--rust drivers/rust/target/release] \\
      [--sizes 10000,100000] [--k 3] [--edits 30] [--rounds 5] --out out/listtree-bench

Writes out/bench.jsonl (every line every binary printed, with impl, round and peak_kb added), report.md (medians, by
size, mode and implementation) and summary.json."""
import argparse, json, os, random, re, statistics, subprocess, sys

ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
ap.add_argument("--ocaml"); ap.add_argument("--rust")
ap.add_argument("--rust-before", help="(bench-rs-perf) a second Rust driver, built against adapton-rs before the change")
ap.add_argument("--sizes", default="10000,100000"); ap.add_argument("--k", type=int, default=3)
ap.add_argument("--edits", type=int, default=30); ap.add_argument("--rounds", type=int, default=5)
ap.add_argument("--modes", default="tree,list,sort-tree,sort-list"); ap.add_argument("--seed", type=int, default=10)
ap.add_argument("--out", default="out/listtree-bench")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

impls = []
if a.ocaml: impls.append(("ocaml", os.path.join(a.ocaml, "listtree.exe")))
if a.rust_before: impls.append(("rust-before", os.path.join(a.rust_before, "listtree")))
if a.rust and os.path.exists(os.path.join(a.rust, "listtree")): impls.append(("rust", os.path.join(a.rust, "listtree")))
TIME = "/usr/bin/time" if os.path.exists("/usr/bin/time") else None


def edits_for(n):
    """the edits for size n: the first element removed, then removals and replacements at positions drawn once
    (Python's random, seed 15 + n), each at an element still there"""
    rng = random.Random(15 + n)
    alive, out = list(range(1, n)), [(0, "remove")]
    while len(out) < a.edits:
        p = rng.choice(alive)
        if rng.random() < 0.3: out.append((p, str(rng.randrange(n * 137))))
        else: out.append((p, "remove")); alive.remove(p)
    return ",".join(f"{p}:{v}" for p, v in out)


def med(xs): return statistics.median(xs) if xs else None


def fmt_us(x):
    if x is None: return "-"
    return f"{x / 1000:.1f} ms" if x >= 1000 else f"{x:.0f} µs"


def write_report(sizes):
    report = [f"# The list-tree program: timed spans (K = {a.k}, {a.edits} edits, {a.rounds} rounds, medians)", "",
              "inputTree and outputTree: the first run. edit and repair: the median over every edit of every round. "
              "Native sort: the edited input sorted by the language's own stable sort after each step (the merge sort's "
              "modes only), the median over the same steps. Peak: the process's maximum resident memory.", ""]
    summary = []
    for n in sizes:
        report += [f"## {n:,} elements", "", "| mode | impl | inputTree | outputTree | edit | repair | re-evaluations | native sort | peak |",
                   "|---|---|---|---|---|---|---|---|---|"]
        for mode in a.modes.split(","):
            for impl, _ in impls:
                allsel = [d for d in rows if d["n"] == n and d["mode"] == mode and d["impl"] == impl]
                # (times and memory from the timing runs; counts from the counting run)
                sel = [d for d in allsel if d.get("run") == "bench"]
                first = [d for d in sel if d["step"] == "first"]
                eds = [d for d in sel if d["step"] != "first"]
                csel = [d for d in allsel if d.get("run") == "counts"]
                cfirst = [d for d in csel if d["step"] == "first"]
                ceds = [d for d in csel if d["step"] != "first"]
                s = dict(n=n, mode=mode, impl=impl,
                         inputTree_us=med([d["inputTree_us"] for d in first]), outputTree_us=med([d["outputTree_us"] for d in first]),
                         edit_us=med([d["edit_us"] for d in eds]), repair_us=med([d["repair_us"] for d in eds]),
                         reevals=med([d["reevals"] for d in ceds if "reevals" in d]),
                         counts={c: med([d[c] for d in ceds if c in d]) for c in ("puts", "gets", "forces", "misses", "reevals", "reuses")},
                         first_counts={c: med([d[c] for d in cfirst if c in d]) for c in ("puts", "gets", "forces", "misses", "reevals", "reuses")},
                         native_sort_us=med([d["native_sort_us"] for d in eds if "native_sort_us" in d]),
                         peak_mb=med([d["peak_kb"] / 1024 for d in first if d.get("peak_kb")]))
                summary.append(s)
                peak = "-" if s["peak_mb"] is None else f"{s['peak_mb']:.0f} MB"
                report.append(f"| {mode} | {impl} | {fmt_us(s['inputTree_us'])} | {fmt_us(s['outputTree_us'])} | {fmt_us(s['edit_us'])} | "
                              f"{fmt_us(s['repair_us'])} | {s['reevals'] if s['reevals'] is not None else '-'} | {fmt_us(s['native_sort_us'])} | "
                              f"{peak} |")
        report.append("")
    open(os.path.join(a.out, "report.md"), "w").write("\n".join(report) + "\n")
    json.dump(summary, open(os.path.join(a.out, "summary.json"), "w"), indent=1)
    print("\n".join(report))


rows = []
done = []
f = open(os.path.join(a.out, "bench.jsonl"), "w")
for n in map(int, a.sizes.split(",")):
    e = edits_for(n)
    for r in range(a.rounds):
        for mode in a.modes.split(","):
            # (the timing rounds run "bench", in Timing mode, nothing counted; one more run, "counts", in
            # Performance mode, gives the engine's counts, which do not vary between runs)
            for impl, binary in (impls if r % 2 == 0 else impls[::-1]):
                for what in (["bench", "counts"] if r == 0 else ["bench"]):
                    cmd = [binary, what, mode, str(n), str(a.k), str(a.seed), e]
                    if TIME: cmd = [TIME, "-v"] + cmd
                    p = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
                    if p.returncode:
                        print(f"{impl} {mode} {n} {what}: failed\n{p.stderr[-1500:]}", flush=True); continue
                    m = re.search(r"Maximum resident set size \(kbytes\): (\d+)", p.stderr)
                    for line in p.stdout.splitlines():
                        if not line.startswith("{"): continue
                        d = json.loads(line); d.update(impl=impl, round=r, run=what, peak_kb=int(m.group(1)) if m else None)
                        rows.append(d); f.write(json.dumps(d) + "\n")
                    f.flush()
                    print(f"n {n} round {r} {mode} {impl} {what}", flush=True)
    done.append(n)
    write_report(done)
