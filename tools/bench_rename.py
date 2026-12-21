"""From the consensus root: python3 tools/bench_rename.py > tools/rename.csv"""
import csv
import json
import subprocess
import sys
from rename_ref import generate, expected


def run():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("port defs seed k edit target uses clients rewrite_ns graph_ns fresh_ns checks".split())
    for n in (100, 400, 1000, 5000):
        for seed in (27, 2026, 98765):
            ex = dict(n=n, seed=seed, renames=9)
            terms, edits = generate(ex)
            reference = expected(ex)
            inputs = [list(map(int,t.split("."))) for t in terms if "." in t]
            for k in (0, 2, 4):
                for port, binary in (("OCaml","impl/adapton-ml/_build/default/experiments/typecheck.exe"),
                                     ("Rust","impl/adapton-rs/experiments/target/release/typecheck")):
                    cmd = [binary,"rename",",".join(terms),str(k),",".join(map(str,edits)),"-"]
                    lines = subprocess.check_output(cmd, text=True).splitlines()
                    assert len(lines) == 2 * len(reference)
                    for j, want in enumerate(reference):
                        label, rewrite, graph, fresh, checks = lines[2*j].split()
                        assert label == "TIME" and lines[2*j+1].startswith("OUT ")
                        assert json.loads(lines[2*j+1][4:]) == want, (port,n,seed,k,j)
                        target = edits[j-1] if j else -1
                        uses = sum(xs.count(target) for xs in inputs)
                        clients = sum(target in xs for xs in inputs)
                        assert int(checks) == (clients if j else n), (port,n,seed,k,j,checks,clients)
                        writer.writerow([port,n,seed,k,j,target,uses,clients,rewrite,graph,fresh,checks])


if __name__ == "__main__":
    run()
