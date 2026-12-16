"""Validate grid coverage, locality and counters. Use the same medians as report 002."""
import csv
import sys
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "tc2"))
from analyze import summarize, sizes, levels


def read_grid(filename):
    variants = ["direct", "shared"] if filename == "sharing" else ["trie", "shallow", "direct"]
    cases = {v: {} for v in variants}
    with (here / (filename+".csv")).open() as stream:
        rows = csv.DictReader(stream)
        for sweep in range(4):
            for n in (sizes if sweep else [100]):
                for b, shape in enumerate(["small", "large"]):
                    for k in levels:
                        offset = (sweep+k) % len(variants)
                        chunks = set()
                        for v in variants[offset:]+variants[:offset]:
                            samples = []
                            edits = [(-1, "build", n)] + [
                                (i, op, count) for i in (0, n//4, n//2-1)
                                for op, count in [("same",1), ("new",2), ("orig",2)]]
                            for index, op, count in edits:
                                r = next(rows)
                                assert (int(r["sweep"]), r["variant"], r["shape"],
                                        int(r["defs"]), int(r["k"])) == (sweep,v,shape,n,k)
                                assert (int(r["index"]),r["edit"],int(r["checks"])) == (index,op,count)
                                chunks.add(int(r["chunks"]))
                                t = (int(r["graph_ns"])/1e6, int(r["fresh_ns"])/1e6)
                                assert min(t)>0
                                samples.append(t)
                            if sweep:
                                build, initial = samples[0]
                                repair, fresh = map(median,zip(*samples[1:]))
                                cases[v].setdefault((b,n,k), []).append((build,repair,initial,fresh))
                        assert len(chunks)==1
        assert next(rows,None) is None
    return {v:summarize(grid) for v,grid in cases.items()}
