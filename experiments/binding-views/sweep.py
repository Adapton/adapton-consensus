"""Sweep the whole-level cut while holding the program and trace fixed."""
import json
import random
import sys
from measure import program, reference, run


def sweep(spec, ml, rs):
    for n in (8192, 131072):
        tape, blocks, _ = program(n)
        answers = reference(spec, tape, blocks, n)
        for trial in range(6):
            ks = list(range(5, 13))
            random.Random(37+trial).shuffle(ks)
            for k in ks:
                text = tape.replace(' 6 512\n', f' {k} 512\n', 1)
                for port, binary in [('ml', ml), ('rs', rs)][::(-1)**trial]:
                    for mode in ['fresh', 'inc'][::(-1)**trial]:
                        times = run(binary, mode, text, answers, n)
                        print(json.dumps([n, k, trial, port, mode, times]), flush=True)


if __name__ == '__main__':
    sweep(*sys.argv[1:])
