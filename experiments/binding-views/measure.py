"""Run from the experiment directory. Output one record per process."""
import json
import random
import subprocess
import sys
from check import level


def program(n):
    # Edit the second x, observe its two readers, then restore it.
    rng = random.Random(37)
    blocks = [n // 8] + [rng.randrange(n // 4) for _ in range(255)]
    lines = [f'{n} {n//2+3} 6 512']
    lengths = []
    start = 0
    for i in range(1, n+1):
        k = level(i) // 262144
        lines.append(f'{(1, 2, 12, 13)[(i-1)%4]} {k}')
        if k >= 6 or i == n:
            lengths.append(i - start)
            start = i
    for b in blocks:
        lines.extend([f'{4*b+2} 10', f'{4*b+2} 2'])
    return '\n'.join(lines)+'\n', blocks, lengths


def run(binary, mode, tape, blocks, n):
    output = subprocess.check_output([binary, mode], input=tape, text=True)
    times = []
    for j, line in enumerate(output.splitlines()):
        *got, ns = map(int, line.split())
        changed = j % 2
        local = int(changed and blocks[j//2] == n//8)
        want = [3*changed, n, 0, 12, n//2+2, local, 0, 2*local]
        if got != want or ns <= 0:
            raise ValueError((binary, mode, n, j, got, want, ns))
        times.append(ns)
    if len(times) != 513:
        raise ValueError('incomplete trace')
    return times


if __name__ == '__main__':
    ml, rs = sys.argv[1:]
    ports = [('OCaml', ml), ('Rust', rs)]
    sizes = [32, 128, 512, 1024, 2048, 4096, 8192, 16384, 32768, 65536, 131072]
    inputs = {n: program(n) for n in sizes}
    for trial in range(6):
        random.Random(37+trial).shuffle(sizes)
        for n in sizes:
            tape, blocks, lengths = inputs[n]
            for port, binary in ports[::(-1)**trial]:
                for mode in ['fresh', 'inc'][::(-1)**trial]:
                    times = run(binary, mode, tape, blocks, n)
                    print(json.dumps(dict(port=port, n=n, trial=trial, mode=mode,
                                          chunks=len(lengths), longest=max(lengths),
                                          ns=times)), flush=True)
