"""Check one Core member or the three together, using the same normalized fixtures."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import compare
from check import case, oracle

STANDARD = ROOT / 'standard' / 'binding-views'


def cases():
    yield 'shadow', (HERE / 'shadow.in').read_text()
    edits = [(1, 10), (1, 2), (5, 10), (6, 17), (7, 18), (5, 2), (6, 14), (7, 15)]
    for k in (0, 1, 3):
        yield f'branches-k{k}', case([2, 14, 15, 16]*3, 6, edits, k)[0]
    yield 'suffix', case([1]+[12]*7, 8, [(1, 11), (1, 10), (1, 1)], 1)[0]


def execute(port, target, tape, folder):
    path = folder / (port+'.json')
    if port == 'lean':
        source = folder / 'program.in'
        source.write_text(tape)
        cmd = ['lake', 'env', 'lean', '--run', HERE/'Views.lean', source, path]
        output = subprocess.check_output(cmd, text=True, cwd=target)
    else:
        output = subprocess.check_output([target, 'history', path], input=tape, text=True)
    answers = [json.loads(line[4:]) for line in output.splitlines() if line.startswith('OUT ')]
    return dict(answers=answers, **compare.normalized(path))


def verify(name, port, got, expected):
    for part in ('answers', 'events', 'nodes', 'edges'):
        if got[part] != expected[part]:
            pos = compare.first_diff(got[part], expected[part])
            raise ValueError(f'{name} {port} differs at {part}[{pos}] '
                             f'{got[part][pos:pos+1]} vs {expected[part][pos:pos+1]}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for opt in ('ocaml', 'rust', 'lean', 'oracle', 'candidate'):
        parser.add_argument('--'+opt, type=Path)
    args = parser.parse_args()
    ports = {m: getattr(args, m) for m in ('ocaml', 'rust', 'lean') if getattr(args, m)}
    if not ports or (args.candidate and (len(ports) != 3 or not args.oracle)):
        parser.error('select a port, or all three and the OCaml oracle for a candidate')
    if args.candidate:
        args.candidate.mkdir()
    for name, tape in cases():
        with tempfile.TemporaryDirectory() as folder:
            rows = {port: execute(port, path.resolve(), tape, Path(folder))
                    for port, path in ports.items()}
        file = name+'.json'
        expected = rows['ocaml'] if args.candidate else json.loads((STANDARD/file).read_text())
        if args.oracle and expected['answers'] != oracle(args.oracle.resolve(), tape):
            raise ValueError(f'{name} disagrees with OCaml specification')
        for port, got in rows.items():
            verify(name, port, got, expected)
        if args.candidate:
            (args.candidate/file).write_text(json.dumps(expected, separators=(',', ':'))+'\n')
        print(name, ','.join(ports), {key: len(items) for key, items in expected.items()})


if __name__ == '__main__':
    main()
