"""Small K × B semantic oracle. No timing or graph-history claims."""
import json
import sys
from pathlib import Path

from scope_ref import expected, source
from typecheck_ref import check

ROOT = Path(__file__).resolve().parents[1]
LEVELS = (3, 0, 1, 0, 2, 0)
ROUTES = {'x': 0, 'y': 1, 'z': 2, 'u': 3}


def model(state, k, b):
    # Fixed-depth trie represented by its leaves. Pending writes belong to one chunk.
    leaves = [{} for _ in range(4 >> b)]
    starts = [i for i, level in enumerate(LEVELS) if level >= k]
    row = []
    for start, end in zip(starts, starts[1:] + [len(state)]):
        pending = {}
        for tag in state[start:end]:
            if tag == '0':
                row.extend([0] * 4)
                continue
            uid, name, expr, count = source[tag]
            target = pending.get('x') or leaves[ROUTES['x'] >> b].get('x')
            ty, errors = check({'x': target[1]} if target else {}, expr)
            binder = target[0] if target else 0
            row.extend([int(tag), binder if count else 0, binder if count == 2 else 0,
                        100 * ty + errors])
            pending[name] = (uid, ty)
        for name, binding in pending.items():
            leaves[ROUTES[name] >> b][name] = binding
    return row


def validate(records, ex):
    oracle = expected(ex)
    if not isinstance(records, list) or len(records) != 9 * len(oracle):
        raise ValueError('expected a complete 3 × 3 scope matrix')
    for i, record in enumerate(records):
        pair, demand = divmod(i, len(oracle))
        k, b = divmod(pair, 3)
        at = f'K{k} B{b} demand {demand}'
        # Strict integer checks exclude JSON booleans and floating-point values.
        if (not isinstance(record, dict) or set(record) != {'k','b','demand','slots'}
                or any(type(record[key]) is not int or record[key] != value
                       for key, value in [('k',k), ('b',b), ('demand',demand)])):
            raise ValueError(f'{at}: wrong configuration or order')
        row = record['slots']
        if not isinstance(row, list) or len(row) != 24:
            raise ValueError(f'{at}: expected six four-field slots')
        for j, (got, want) in enumerate(zip(row, oracle[demand], strict=True)):
            if type(got) is not int or got != want:
                raise ValueError(f'{at} slot {j // 4} field {j % 4}: expected {want}, got {got!r}')


if __name__ == '__main__':
    experiments = json.loads((ROOT/'experiments.json').read_text())
    ex = next(e for e in experiments if e['name'] == 'typecheck-scope')
    if len(sys.argv) > 2:
        sys.exit('usage: check_general.py [port.json]')
    if len(sys.argv) == 2:
        validate(json.loads(Path(sys.argv[1]).read_text()), ex)
        print('All 99 port observations match the scope oracle.')
    else:
        records = [dict(k=k, b=b, demand=i, slots=model(state, k, b))
                   for k in range(3) for b in range(3)
                   for i, state in enumerate(ex['states'])]
        validate(records, ex)
        records[1]['slots'][9] = 1
        try:
            validate(records, ex)
        except ValueError as error:
            if 'slot 2 field 1' not in str(error):
                raise
        else:
            raise AssertionError('accepted stale target')
        print('All 99 model observations agree. The stale target was rejected.')
