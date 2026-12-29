"""Run from the experiment directory. Output one record per process."""
import json
import random
import subprocess
import sys
from check import level, oracle


def program(n):
    # Edit the first x, check both branches, then restore it.
    rng = random.Random(37)
    blocks = [n // 8] + [rng.randrange(n // 4) for _ in range(255)]
    lines = [f'{n} {n//2+2} 6 512']
    lengths = []
    start = 0
    for i in range(1, n+1):
        k = level(i) // 262144
        lines.append(f'{(2, 14, 15, 16)[(i-1)%4]} {k}')
        if k >= 6 or i == n:
            lengths.append(i - start)
            start = i
    for b in blocks:
        lines.extend([f'{4*b+1} 10', f'{4*b+1} 2'])
    return '\n'.join(lines)+'\n', blocks, lengths


def reference(binary, tape, blocks, n):
    answers = oracle(binary, tape)
    if len(answers) != 513:
        raise ValueError('incomplete oracle trace')
    for j, row in enumerate(answers):
        if row != known_answer(blocks, n, j):
            raise ValueError(('workload invariant', n, j, row))
    return answers


def known_answer(blocks, n, j):
    changed = j % 2
    local = int(changed and blocks[j//2] == n//8)
    return [3*changed, n, 0, 14, n//2+1, local, 0, 2*local]


def run(binary, mode, tape, answers, n):
    output = subprocess.check_output([binary, mode], input=tape, text=True)
    times = []
    for j, line in enumerate(output.splitlines()):
        *got, ns = map(int, line.split())
        want = answers[j]
        if got != want or ns <= 0:
            raise ValueError((binary, mode, n, j, got, want, ns))
        times.append(ns)
    if len(times) != 513:
        raise ValueError('incomplete trace')
    return times


if __name__ == '__main__':
    spec, ml, rs = sys.argv[1:]
    ports = [('OCaml', ml), ('Rust', rs)]
    sizes = [32, 128, 512, 1024, 2048, 4096, 8192, 16384, 32768, 65536, 131072]
    inputs = {n: program(n) for n in sizes}
    expected = {n: reference(spec, tape, blocks, n) for n, (tape, blocks, _) in inputs.items()}
    for trial in range(6):
        random.Random(37+trial).shuffle(sizes)
        for n in sizes:
            tape, blocks, lengths = inputs[n]
            for port, binary in ports[::(-1)**trial]:
                for mode in ['fresh', 'inc'][::(-1)**trial]:
                    times = run(binary, mode, tape, expected[n], n)
                    print(json.dumps(dict(port=port, n=n, trial=trial, mode=mode,
                                          chunks=len(lengths), longest=max(lengths),
                                          ns=times)), flush=True)
