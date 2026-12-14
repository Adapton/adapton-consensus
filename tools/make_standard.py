#!/usr/bin/env python3
"""Write the standard from a run in which all three implementations agreed (WORKFLOW.md): for each experiment, its
history normalized as tools/compare.py normalizes it (identities and shapes; value and thunk-body text dropped; edge
status left out, as Fumola's IntoJSON leaves it out), one item per line, in standard/NAME.json, and the version in
standard/VERSION.

  python3 tools/make_standard.py out VERSION        # out: tools/run.py's output, every experiment agreeing
  python3 tools/make_standard.py out VERSION --proposal NAME
      # a proposed standard for one new experiment (WORKFLOW.md's situation 2, step 1): made from the proposer's own
      # output, the only implementation yet to run it; the other experiments' standards are left as they are"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import compare

out, version = sys.argv[1], int(sys.argv[2])
proposal = sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == "--proposal" else None
summary = json.load(open(os.path.join(out, "summary.json")))
if proposal:
    summary["experiments"] = [e for e in summary["experiments"] if e["experiment"] == proposal]
    if not summary["experiments"] or not all(summary["experiments"][0]["outputs"].values()):
        raise SystemExit(f"make_standard: no run of {proposal} with every output right")
elif not summary["agree"] or any(len(e["present"]) < 3 for e in summary["experiments"]):
    raise SystemExit("make_standard: this run is not three implementations agreeing")
os.makedirs(os.path.join(ROOT, "standard"), exist_ok=True)
for e in summary["experiments"]:
    parts = compare.normalized(os.path.join(out, e["experiment"], f"{e['present'][0]}.json"))
    with open(os.path.join(ROOT, "standard", f"{e['experiment']}.json"), "w") as f:
        f.write('{"version": %d, "experiment": %s,\n' % (version, json.dumps(e["experiment"])))
        for i, part in enumerate(("events", "nodes", "edges")):
            f.write(f'"{part}": [\n' + ",\n".join(json.dumps(x) for x in parts[part]) + "\n]" + (",\n" if i < 2 else "\n"))
        f.write("}\n")
    print(f"standard/{e['experiment']}.json: " + ", ".join(f"{len(parts[p]):,} {p}" for p in ("events", "nodes", "edges")))
if not proposal:
    open(os.path.join(ROOT, "standard", "VERSION"), "w").write(f"{version}\n")
