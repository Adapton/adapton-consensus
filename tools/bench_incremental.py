#!/usr/bin/env python3
"""The standard's two experiments in Jane Street's Incremental (drivers/incremental), timed beside adapton-rs and
adapton-ml (ms and MB). Not part of the consensus: Incremental keeps no history in the standard's format. The same
configurations, inputs, edits and seeds as tools/bench.py, and the same method: one process per implementation and
configuration, all of them alternating within each round, on one machine.

  python3 tools/bench_incremental.py --rust drivers/rust/target/release --ocaml drivers/ocaml/_build/default \
      --incremental drivers/incremental/_build/default --rounds 15 --out out/bench-incremental

  mergesort  Incremental in two modes: bind (the merge tree rebuilt inside a bind when the list of chunks changes)
             and memo (the same, its nodes made by Incremental's memoize_fun_by_key, keyed by the run of chunks).
  typecheck  Incremental in two modes: direct (each check's edges go to the type nodes of the variables it uses) and
             context (a persistent map threaded through the definitions, each check reading the whole map before it).

Each Incremental driver checks its outputs after every step against a computation from scratch (untimed) and exits 2
on a mismatch; this script also checks that every implementation's output lengths (mergesort) agree.

Writes bench.jsonl, machine.json and report.md (medians, as tools/bench.py's)."""
import argparse, json, os, platform, random, statistics as st, subprocess, sys, time

ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
ap.add_argument("--rust", required=True)
ap.add_argument("--ocaml", required=True)
ap.add_argument("--incremental", required=True)
ap.add_argument("--rounds", type=int, default=15)
ap.add_argument("--quick", action="store_true")
ap.add_argument("--ocaml-extra", action="append", default=[], metavar="NAME=DIR",
                help="(bench-ml-perf) another build of the OCaml driver, against another adapton-ml commit: impl ml-NAME")
ap.add_argument("--out", default="out/bench-incremental")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)

MS_NS = [1000, 10000] if a.quick else [1000, 10000, 100000]
MS_KS = [3, 6]
TC_NS = [50, 500] if a.quick else [50, 500, 2500]
TC_SHAPES = ["small", "large"]
SEED, STICKY_ABOVE, REMOVALS = 10, 3, 20
IMPLS = {"mergesort": ["rust", "ocaml", "inc-memo", "inc-bind"], "typecheck": ["rust", "ocaml", "inc-direct", "inc-context"]}
EXTRA = dict(x.split("=", 1) for x in a.ocaml_extra)
for name in EXTRA:
    for v in IMPLS.values(): v.insert(2, "ml-" + name)


def removals(n):
    return random.Random(92).sample(range(n), REMOVALS)


def cmd(impl, exp, cfg):
    if exp == "mergesort":
        n, k = cfg
        args = ["bench", str(n), str(k), str(STICKY_ABOVE), str(SEED), ",".join(map(str, removals(n)))]
        if impl == "rust": return [os.path.join(a.rust, "consensus"), *args]
        if impl == "ocaml": return [os.path.join(a.ocaml, "consensus.exe"), *args]
        if impl.startswith("ml-"): return [os.path.join(EXTRA[impl[3:]], "consensus.exe"), *args]
        return [os.path.join(a.incremental, "mergesort.exe"), *args, impl[4:]]
    shape, n = cfg
    args = ["bench", shape, str(n), "0"]
    if impl == "rust": return [os.path.join(a.rust, "typecheck"), *args]
    if impl == "ocaml": return [os.path.join(a.ocaml, "typecheck.exe"), *args]
    if impl.startswith("ml-"): return [os.path.join(EXTRA[impl[3:]], "typecheck.exe"), *args]
    return [os.path.join(a.incremental, "typecheck.exe"), *args, impl[4:]]


def run_rusage(c):
    mem = os.path.join(a.out, ".maxrss")
    r = subprocess.run(["/usr/bin/time", "-f", "%M", "-o", mem, *c], capture_output=True, text=True, timeout=1800)
    if r.returncode != 0:
        sys.exit(f"failed ({r.returncode}): {' '.join(c[:5])}\n{r.stderr[-2000:]}\n{r.stdout[-2000:]}")
    return r.stdout, int(open(mem).read().split()[-1])


CONFIGS = [("mergesort", (n, k)) for n in MS_NS for k in MS_KS] + [("typecheck", (s, n)) for s in TC_SHAPES for n in TC_NS]
rows = []
t_start = time.time()
for rnd in range(a.rounds):
    for exp, cfg in CONFIGS:
        impls = IMPLS[exp][:]
        if rnd % 2: impls.reverse()  # (alternate who goes first)
        for impl in impls:
            t = time.time()
            out, kb = run_rusage(cmd(impl, exp, cfg))
            for l in out.splitlines():
                if not l.startswith("{"): continue
                x = json.loads(l); x.update(impl=impl, exp=exp, round=rnd, maxrss_kb=kb)
                rows.append(x)
            print(f"round {rnd} {exp} {cfg} {impl}: {time.time() - t:.1f} s, {kb / 1024:.1f} MB", flush=True)

os.remove(os.path.join(a.out, ".maxrss"))
with open(os.path.join(a.out, "bench.jsonl"), "w") as f:
    for x in rows: f.write(json.dumps(x) + "\n")

lscpu = subprocess.run(["lscpu"], capture_output=True, text=True).stdout if platform.system() == "Linux" else ""
cpu = next((l.split(":", 1)[1].strip() for l in lscpu.splitlines() if l.startswith("Model name")), platform.processor())
machine = {"cpu": cpu, "cpus": os.cpu_count(), "platform": platform.platform(), "rounds": a.rounds,
           "run_id": os.environ.get("GITHUB_RUN_ID"), "runner": os.environ.get("RUNNER_NAME"),
           "seconds": round(time.time() - t_start)}
json.dump(machine, open(os.path.join(a.out, "machine.json"), "w"), indent=1)


def med(xs): return st.median(xs) if xs else float("nan")
def ms(us): return f"{us / 1000:.3f}" if us < 1000 else f"{us / 1000:.1f}" if us >= 100000 else f"{us / 1000:.2f}"
def mb(kb): return f"{kb / 1024:.1f}"


lines = ["# Benchmarks: Jane Street's Incremental beside adapton-rs and adapton-ml\n",
         f"Machine: {cpu}, {os.cpu_count()} CPUs ({machine['platform']}). {a.rounds} rounds, all implementations alternating, "
         f"one process per configuration. Run {machine['run_id'] or '(local)'}.\n",
         "Times in ms, medians: the first run over the rounds; the repair over every edit of every round; the slowest repair of each round, its median over the rounds. Memory: max RSS "
         "(/usr/bin/time -f %M), MB, median over the rounds. Every Incremental output was checked against a run from scratch.\n",
         "## mergesort: 20 removals, each repaired\n",
         "| N | K | impl | first run (ms) | repair (ms) | repair, slowest (ms) | first ÷ repair | memory (MB) | lengths agree |", "|---|---|---|---|---|---|---|---|---|"]
for n in MS_NS:
    for k in MS_KS:
        g0 = {impl: [x["len"] for x in rows if x["exp"] == "mergesort" and x["impl"] == impl and x["n"] == n and x["k"] == k and x["round"] == 0]
              for impl in IMPLS["mergesort"]}
        agree = "yes" if all(v == g0["ocaml"] for v in g0.values()) else "NO"
        for impl in IMPLS["mergesort"]:
            g = [x for x in rows if x["exp"] == "mergesort" and x["impl"] == impl and x["n"] == n and x["k"] == k]
            first = med([x["us"] for x in g if x["step"] == "first"])
            rep = med([x["us"] for x in g if x["step"] != "first"])
            worst = med([max(x["us"] for x in g if x["step"] != "first" and x["round"] == r) for r in range(a.rounds)])
            mem = med([x["maxrss_kb"] for x in g if x["step"] == "first"])
            lines.append(f"| {n:,} | {k} | {impl} | {ms(first)} | {ms(rep)} | {ms(worst)} | {first / max(rep, 1):.0f}× | {mb(mem)} | {agree} |")
lines += ["\n## typecheck: nine edits to one definition, each repaired (K = 0 for the Adapton drivers)\n",
          "| shape | definitions | impl | first run (ms) | repair (ms) | repair, slowest (ms) | from scratch (ms) | from scratch ÷ repair | memory (MB) | re-checked (max) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
for shape in TC_SHAPES:
    for n in TC_NS:
        for impl in IMPLS["typecheck"]:
            g = [x for x in rows if x["exp"] == "typecheck" and x["impl"] == impl and x["shape"] == shape and x["defs"] == 2 * n]
            first = med([st.median(x["build_us"] for x in g if x["round"] == r) for r in range(a.rounds)])
            rep, scr = med([x["repair_us"] for x in g]), med([x["scratch_us"] for x in g])
            worst = med([max(x["repair_us"] for x in g if x["round"] == r) for r in range(a.rounds)])
            mem = med([st.median(x["maxrss_kb"] for x in g if x["round"] == r) for r in range(a.rounds)])
            rc = max((x["rechecked"] for x in g), default=0)
            lines.append(f"| {shape} | {2 * n:,} | {impl} | {ms(first)} | {ms(rep)} | {ms(worst)} | {ms(scr)} | {scr / max(rep, 1):.2f}× | {mb(mem)} | {rc} |")
# (bench-ml-perf) counts per step, medians: allocation (words) and graph operations, where a driver reports them
lines += ["\n## mergesort: counts per step (medians; repair = the force after the edit; edit = the removal itself)\n",
          "| N | K | impl | step | minor words | major words | gets | forces | puts | misses | re-evals | reuses | Inc. recomputed | Inc. created | edit gets | edit minor words |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for n in MS_NS:
    for k in MS_KS:
        for impl in IMPLS["mergesort"]:
            for step in ("first", "repair"):
                g = [x for x in rows if x["exp"] == "mergesort" and x["impl"] == impl and x["n"] == n and x["k"] == k and (x["step"] == "first") == (step == "first")]
                if not g or "minor_w" not in g[0]: continue
                def m(key, sub=None):
                    v = [(x[sub] if sub else x).get(key) for x in g if (x.get(sub) if sub else x) is not None]
                    v = [y for y in v if y is not None]
                    return f"{st.median(v):,.0f}" if v else ""
                lines.append(f"| {n:,} | {k} | {impl} | {step} | {m('minor_w')} | {m('major_w')} | {m('gets')} | {m('forces')} | {m('puts')} | {m('misses')} | {m('reevals')} | {m('reuses')} | {m('recomputed')} | {m('created')} | {m('gets', 'edit')} | {m('minor_w', 'edit')} |")
open(os.path.join(a.out, "report.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
