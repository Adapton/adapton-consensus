"""Resolve uses by scanning backwards and type-check the live program from scratch."""
from typecheck_ref import statics

x = ('var', 'x')
integer = ('int', 1)
# (identity, spelling, expression, number of reads of x)
source = {
    '1': (1, 'x', integer, 0),
    '2': (2, 'x', ('int', 2), 0),
    '3': (2, 'x', ('float', 1.5), 0),
    '4': (4, 'y', ('bin', '+', x, x), 2),
    '5': (3, 'x', ('bin', '+', x, integer), 1),
    '6': (5, 'z', x, 1),
    '7': (1, 'u', integer, 0),
}


def expected(ex):
    rows = []
    for state in ex['states']:
        live = [source[t] for t in state if t != '0']
        if len(state) != 6 or len({d[0] for d in live}) != len(live):
            raise ValueError('invalid scope state')
        codes = iter(statics([(name, rhs) for _, name, rhs, _ in live]))
        row = []
        for i, tag in enumerate(state):
            if tag == '0':
                row.extend([0]*4)
                continue
            target = next((source[t][0] for t in reversed(state[:i])
                           if t != '0' and source[t][1] == 'x'), 0)
            reads = source[tag][3]
            row.extend([int(tag), target if reads else 0, target if reads == 2 else 0, next(codes)])
        rows.append(row)
    return rows
