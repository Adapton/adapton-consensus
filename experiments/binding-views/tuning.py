import gzip
import json
from statistics import median
from check import level

records = {}
with gzip.open('sweep.jsonl.gz', 'rt') as src:
    for line in src:
        n, k, trial, port, mode, times = json.loads(line)
        assert len(times) == 513
        records[n, k, trial, port, mode] = times
assert len(records) == 384


def summary(mode):
    runs = [records[n, k, r, port, mode] for r in range(6)]
    start = median(t[0] for t in runs)
    slope = median(median(t[1:]) for t in runs)
    return start, slope, median(sum(t) for t in runs)


print('# Chunk sweep')
print('\nEach row uses six new pairs. Lead is the first modeled integer edit with lower cumulative cost. Total is median observed Adapton time including startup and all 512 edits.')
for n in (8192, 131072):
    levels = [level(i) // 262144 for i in range(1, n)]
    for port in ('ml', 'rs'):
        print(f'\n## {"Rust" if port == "rs" else "OCaml"} at {n:,} definitions')
        print('\n| K | Chunks | Longest | Fresh start µs | DCG start µs | Fresh edit µs | Repair µs | Lead | Total ms |')
        print('|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
        for k in range(5, 13):
            cuts = [0]+[i for i, v in enumerate(levels, 1) if v >= k]+[n]
            longest = max(b-a for a, b in zip(cuts, cuts[1:]))
            b, a, _ = summary('fresh')
            d, c, total = summary('inc')
            lead = next((j for j in range(513) if d+c*j < b+a*j), '–')
            print(f'| {k} | {len(cuts)-1} | {longest} | {b/1e3:.2f} | {d/1e3:.2f} | {a/1e3:.2f} | {c/1e3:.2f} | {lead} | {total/1e6:.2f} |')
