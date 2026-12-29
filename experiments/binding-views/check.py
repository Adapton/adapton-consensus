"""Produce one concrete input per case and check every retained answer."""
from pathlib import Path
import subprocess
import sys
import random

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from portable import level
from typecheck_ref import check, UNKNOWN

x, y, z = [('var', v) for v in 'xyz']
zero, one = ('int', 0), ('int', 1)
rhs = {10: ('float', 1.5), 11: ('int', 1), 12: ('bin', '+', x, x),
       13: ('bin', '+', x, one),
       14: ('if', ('gt', x, zero), ('bin', '+', x, one), zero),
       15: ('if', ('gt', y, zero), ('bin', '+', y, x), y),
       16: ('bin', '+', z, one), 17: ('gt', x, zero),
       18: ('if', y, x, zero)}


def answer(tags, watch):
    ctx = {}
    binder = total = 0
    for i, t in enumerate(tags, 1):
        ty, errors = check(ctx, rhs.get(t, ('int', t)))
        total += errors
        if i == watch:
            point = [t, binder, ctx.get('x', UNKNOWN), ty, errors]
        if t in (11, 14, 17):
            ctx['y'] = ty
        elif t in (12, 15, 18):
            ctx['z'] = ty
        else:
            binder = i
            ctx['x'] = ty
    return [total, binder, ctx.get('x', UNKNOWN)] + point


def case(tags, watch, edits, k):
    lines = [f'{len(tags)} {watch} {k} {len(edits)}']
    lines.extend(f'{t} {level(i) // 262144}' for i, t in enumerate(tags, 1))
    expected = [answer(tags, watch)]
    for i, t in edits:
        lines.append(f'{i} {t}')
        tags[i-1] = t
        expected.append(answer(tags, watch))
    return '\n'.join(lines)+'\n', expected


def cases():
    for k in (0, 3, 6):
        yield case([1, 2, 12, 13], 3, [(2, 11), (1, 11), (2, 10),
                                      (2, 2), (1, 1)], k)
        yield case([2, 14, 15, 16]*32, 3, [(1, 10), (2, 17), (3, 18),
                                          (1, 11), (1, 2), (2, 14), (3, 15)], k)
        rng = random.Random(37)
        for n in (1, 37, 257, 10000):
            tags = [rng.choice([1, 2, 10, 11, 12, 13]) for _ in range(n)]
            edits = [(rng.randint(1, n), rng.randint(1, 18)) for _ in range(100)]
            yield case(tags, 1+n//2, edits, k)
        yield case([1]+[12]*256, 257, [(1, 10), (1, 11), (1, 2)], k)


def oracle(binary, tape):
    text = subprocess.check_output([binary], input=tape, text=True)
    return [list(map(int, row.split())) for row in text.splitlines()]


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit('usage: python3 check.py ORACLE ML_BINARY RUST_BINARY')
    folder = Path(__file__).parent
    tape, rows = next(cases())
    golden = [list(map(int, line.split())) for line in (folder / "shadow.out").read_text().splitlines()]
    if tape != (folder / "shadow.in").read_text() or rows != golden:
        sys.exit("shadow fixture disagrees with reference")
    count = 0
    for index, (tape, secondary) in enumerate(cases()):
        expected = oracle(sys.argv[1], tape)
        if expected != secondary:
            raise ValueError(('OCaml and Python disagree', index))
        for binary in sys.argv[2:]:
            for mode in ('fresh', 'inc'):
                out = subprocess.check_output([binary, mode], input=tape, text=True)
                for j, (line, want) in enumerate(zip(out.splitlines(), expected, strict=True)):
                    *got, ns = map(int, line.split())
                    if got != want or ns < 0:
                        raise ValueError((binary, mode, index, j, got, want))
        count += len(expected)
    print(f'{count} answers per driver and mode verified')
