#!/usr/bin/env python3
"""The standard's two experiments timed in the performance-oriented implementations, adapton-rs (Rust) and adapton-ml
(OCaml): milliseconds and megabytes. Not part of the consensus, which compares histories: here each driver runs in
performance mode (no history), at sizes larger than the standard's, on the same inputs, edits and seeds in both.

  python3 tools/bench.py --rust drivers/rust/target/release --ocaml drivers/ocaml/_build/default --rounds 15 --out out/bench

  mergesort  report 92's lazy incremental merge sort (consensus bench): N elements (seed 10), chunk level K, sticky
             level K + 3; the first run (building the input and forcing the whole sorted output), then 20 removals at
             positions drawn once per N (Python's random, seed 92) and passed to both drivers, each removal repaired.
  typecheck  the toy checker (typecheck bench): 2N definitions, small or large, K = 0; the first run, then nine edits
             (a_i made same, new, then orig, at the start, middle and end), each repaired, and after each the whole
             edited program checked from scratch without Adapton.

Each configuration is one process per implementation; the two run alternately, Rust then OCaml, in each of ROUNDS
rounds, on one machine. Peak memory is the process's maximum resident set size, as GNU time measures it
(/usr/bin/time -f %M), in MB (2^20 bytes).

Writes bench.jsonl (one line per timed step, with its round, implementation and the process's peak memory),
machine.json (the CPU, from lscpu) and report.md (medians: the first run over the rounds, the repair over every edit
of every round, from scratch likewise, the memory over the rounds)."""
import argparse, json, os, platform, random, statistics as st, subprocess, sys, time

ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
ap.add_argument("--rust", required=True, help="the Rust driver's release directory (consensus and typecheck)")
ap.add_argument("--ocaml", required=True, help="the OCaml driver's build directory (consensus.exe and typecheck.exe)")
ap.add_argument("--rust-before", help="(bench-rs-perf) a second Rust driver, built against adapton-rs before the change")
ap.add_argument("--rounds", type=int, default=15)
ap.add_argument("--quick", action="store_true", help="small sizes only, to check the script")
ap.add_argument("--out", default="out/bench")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
IMPLS = (["rust-before"] if a.rust_before else []) + ["rust", "ocaml"]

MS_NS = [1000, 10000] if a.quick else [1000, 10000, 100000]
MS_KS = [3, 6]  # the standard's K, and one larger
TC_NS = [50, 500] if a.quick else [50, 500, 2500]  # pairs: 100, 1,000 and 5,000 definitions
TC_SHAPES = ["small", "large"]
SEED, STICKY_ABOVE, REMOVALS = 10, 3, 20


def removals(n):
    return random.Random(92).sample(range(n), REMOVALS)


def cmd(impl, exp, cfg):
    d = {"rust": a.rust, "rust-before": a.rust_before, "ocaml": a.ocaml}[impl]
    rs = impl.startswith("rust")
    if exp == "mergesort":
        n, k = cfg
        exe = os.path.join(d, "consensus" if rs else "consensus.exe")
        return [exe, "bench", str(n), str(k), str(STICKY_ABOVE), str(SEED), ",".join(map(str, removals(n)))]
    shape, n = cfg
    exe = os.path.join(d, "typecheck" if rs else "typecheck.exe")
    return [exe, "bench", shape, str(n), "0"]


def run_rusage(c):
    """the process's stdout, and its peak memory in KB, from GNU time's %M (the child's ru_maxrss). (Not os.wait4 on a
    child forked from Python: a forked child's ru_maxrss counts the Python image it held before its exec, about 15 MB,
    which would floor every small configuration; GNU time's own image is about 2 MB.)"""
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
        for impl in IMPLS:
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


lines = ["# Benchmarks: adapton-rs and adapton-ml, performance mode\n",
         f"Machine: {cpu}, {os.cpu_count()} CPUs ({machine['platform']}). {a.rounds} rounds, Rust and OCaml alternating, one "
         f"process per configuration. Run {machine['run_id'] or '(local)'}.\n",
         "Times in ms, medians: the first run over the rounds; the repair over every edit of every round. Memory: the "
         "process's peak resident set (max RSS, /usr/bin/time -f %M), MB, median over the rounds.\n",
         "## mergesort: 20 removals, each repaired\n",
         "| N | K | impl | first run (ms) | repair (ms) | first ÷ repair | memory (MB) | outputs agree |", "|---|---|---|---|---|---|---|---|"]
for n in MS_NS:
    for k in MS_KS:
        lens = {}
        for impl in IMPLS:
            g = [x for x in rows if x["exp"] == "mergesort" and x["impl"] == impl and x["n"] == n and x["k"] == k]
            lens[impl] = [x["len"] for x in g if x["round"] == 0]
        agree = "yes" if all(lens[i] == lens["ocaml"] for i in IMPLS) else "NO"
        for impl in IMPLS:
            g = [x for x in rows if x["exp"] == "mergesort" and x["impl"] == impl and x["n"] == n and x["k"] == k]
            first = med([x["us"] for x in g if x["step"] == "first"])
            rep = med([x["us"] for x in g if x["step"] != "first"])
            mem = med([x["maxrss_kb"] for x in g if x["step"] == "first"])
            lines.append(f"| {n:,} | {k} | {impl} | {ms(first)} | {ms(rep)} | {first / max(rep, 1):.0f}× | {mb(mem)} | {agree} |")
lines += ["\n## typecheck: nine edits to one definition, each repaired (K = 0)\n",
          "From scratch: the whole edited program checked in one pass without Adapton (an association list as the context).\n",
          "| shape | definitions | impl | first run (ms) | repair (ms) | from scratch (ms) | from scratch ÷ repair | memory (MB) | re-checked agree |",
          "|---|---|---|---|---|---|---|---|---|"]
for shape in TC_SHAPES:
    for n in TC_NS:
        rc = {}
        for impl in IMPLS:
            rc[impl] = [x["rechecked"] for x in rows if x["exp"] == "typecheck" and x["impl"] == impl and x["shape"] == shape and x["defs"] == 2 * n and x["round"] == 0]
        agree = "yes" if all(rc[i] == rc["ocaml"] for i in IMPLS) else "NO"
        for impl in IMPLS:
            g = [x for x in rows if x["exp"] == "typecheck" and x["impl"] == impl and x["shape"] == shape and x["defs"] == 2 * n]
            first = med([st.median(x["build_us"] for x in g if x["round"] == r) for r in range(a.rounds)])
            rep, scr = med([x["repair_us"] for x in g]), med([x["scratch_us"] for x in g])
            mem = med([st.median(x["maxrss_kb"] for x in g if x["round"] == r) for r in range(a.rounds)])
            lines.append(f"| {shape} | {2 * n:,} | {impl} | {ms(first)} | {ms(rep)} | {ms(scr)} | {scr / max(rep, 1):.2f}× | {mb(mem)} | {agree} |")
open(os.path.join(a.out, "report.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
