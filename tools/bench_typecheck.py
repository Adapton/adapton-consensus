#!/usr/bin/env python3
"""The type-checking experiment's timing (not part of the consensus, which compares histories): each implementation's
repair after an edit to one definition, against checking the whole edited program from scratch without Adapton, over
programs of 100 to 5,000 definitions, small and large, at chunk levels K = 0, 2 and 4. adapton-ml only, for now.

  python3 tools/bench_typecheck.py --ocaml impl/adapton-ml/_build/default/experiments/typecheck.exe --out out/typecheck-bench
Writes bench.jsonl (one line per edit) and report.md (medians over the nine edits of each program)."""
import argparse, json, os, statistics as st, subprocess

ap = argparse.ArgumentParser(); ap.add_argument("--ocaml", required=True); ap.add_argument("--out", default="out/typecheck-bench")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
rows = []
for shape in ("small", "large"):
    for n in (50, 500, 2500):
        for k in (0, 2, 4):
            r = subprocess.run([a.ocaml, "bench", shape, str(n), str(k)], capture_output=True, text=True, check=True, timeout=600)
            rows += [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
with open(os.path.join(a.out, "bench.jsonl"), "w") as f:
    for x in rows: f.write(json.dumps(x) + "\n")
lines = ["## typecheck: time to repair after an edit (adapton-ml, performance mode)\n",
         "Medians over nine edits per program (a_i made same, new, then orig, at the start, middle and end). "
         "Re-checked: the most definitions whose check ran again after one edit. From scratch: one pass over the whole edited program, "
         "an association list as the context, no Adapton.\n",
         "| shape | definitions | K | chunks | first run | re-checked | repair | from scratch | from scratch ÷ repair |", "|---|---|---|---|---|---|---|---|---|"]
for shape in ("small", "large"):
    for defs in sorted({x["defs"] for x in rows}):
        for k in (0, 2, 4):
            g = [x for x in rows if x["shape"] == shape and x["defs"] == defs and x["k"] == k]
            if not g: continue
            rp, sc = st.median(x["repair_us"] for x in g), st.median(x["scratch_us"] for x in g)
            lines.append(f"| {shape} | {defs:,} | {k} | {g[0]['chunks']:,} | {g[0]['build_us'] / 1000:.1f} ms | {max(x['rechecked'] for x in g)} | "
                         f"{rp:.0f} µs | {sc:.0f} µs | {sc / max(rp, 1):.2f}× |")
open(os.path.join(a.out, "report.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
