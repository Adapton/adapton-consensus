"""Prepare v6 programs for native drivers and check their outputs and histories.

B id result ... defines a straight-line body. T name id installs a thunk.
I id runs initialization. D id ... concatenates output lists for one demand.
In addition to grid.Body operations, Q forces a named thunk and M memoizes
a body. Only source programs are sent to the native executable.
"""

import json
from pathlib import Path
import subprocess
import tempfile

import check_grid, compare, grid, rename_ref


class Program:
    def __init__(self):
        self.lines = []
        self.bodies = {}

    def body(self, code):
        if code not in self.bodies:
            i = len(self.bodies)
            self.bodies[code] = i
            self.lines.append(f"B {i} {code}")
        return self.bodies[code]

    def add(self, b, result):
        return self.body(" ".join([str(result), *b.code]))

    def install(self, name, key):
        self.lines.append(f"T {name} {key}")

    def text(self):
        return "\n".join(self.lines) + "\n"


def chunks(case):
    tape, expected = grid.compile_case(case)
    program = Program()
    for line in tape.splitlines():
        key, code = line.split(" ", 1)
        if key == "I":
            program.lines.append(f"I {program.body(code)}")
        elif key == "D":
            ids = [program.body(f"0 Q chunk{x}") for x in code.split()]
            program.lines.append("D " + " ".join(map(str, ids)))
        else:
            program.install("chunk" + key, program.body(code))
    return program.text(), expected


def level(i):
    h = grid._hash(f"slot{i}")

    def zeros(x):
        return (x & -x).bit_length() - 1 if x else 16

    return sum(zeros((h >> (16 * j)) & 65535) << (6 * j) for j in range(4))


def states(ex):
    if ex["kind"] == "scope":
        return [list(map(int, s)) for s in ex["states"]]
    terms, edits = rename_ref.generate(ex)
    names = list(range(1, len(terms) + 1))
    result = []
    for turn, target in enumerate([None] + edits):
        if turn:
            names[target] = len(names) + turn
        result.append(
            [
                (
                    names[i],
                    (
                        s
                        if s in ("I", "F")
                        else tuple((j, names[j]) for j in map(int, s.split(".")))
                    ),
                )
                for i, s in enumerate(terms)
            ]
        )
    return result


def history(ex):
    p = Program()
    inputs = states(ex)
    current = inputs[0].copy()
    kind = ex["kind"]
    scope = kind == "scope"

    def name(i, role):
        return f"{kind}(slot{i}-{role})"

    def read(b, i):
        return b.op("G", b.op("R", name(i, "value") if i >= 0 else kind + "(init)"))

    b = grid.Body()
    zero = b.nat(0)
    init = b.op("P", zero, zero)
    if scope:
        init = b.op("P", init, b.seq([zero] * 4))
    p.lines.append(f'I {p.add(b,b.op("W",kind+"(init)",init))}')

    def check(rhs):
        b = grid.Body()
        if isinstance(rhs, str):
            return p.add(b, b.nat(100 if rhs == "F" else 0))

        def operand(use):
            i, spelling = use
            cell = read(b, i)
            is_float = b.op("C", b.op("S", cell), b.nat(100), b.nat(1), b.nat(0))
            return b.op("C", b.op("F", cell), b.nat(spelling), is_float, b.nat(999))

        return p.add(b, b.op("A", *map(operand, rhs)))

    def scoped(b, i, tag):
        op, n = b.op, b.nat
        env = op("F", read(b, i - 1))
        target, ty = op("F", env), op("S", env)
        err = op("C", ty, n(1), n(0), n(1))
        if tag in (1, 2, 3, 5):
            x, y = {1: (1, 1), 2: (2, 1), 3: (2, 2), 5: (3, 1)}[tag]
            env = op("P", n(x), n(y))
        code = {
            3: n(100),
            4: op("A", err, err),
            5: err,
            6: op("C", target, n(0), n(301), op("C", ty, n(1), n(0), n(100))),
        }.get(tag, n(0))
        return op(
            "P",
            env,
            b.seq(
                [
                    n(tag),
                    target if tag in (4, 5, 6) else n(0),
                    target if tag == 4 else n(0),
                    code,
                ]
            ),
        )

    def install(a, end):
        b = grid.Body()
        for i in range(a, end):
            if scope:
                value = scoped(b, i, current[i])
            else:
                spelling, rhs = current[i]
                value = b.op(
                    "P", b.nat(spelling), b.op("M", f"slot{i}-check", check(rhs))
                )
            b.op("W", name(i, "value"), value)
        p.install(name(a, "step"), p.add(b, b.nat(0)))

    def tree(items):
        if not items:
            return None
        i = max(items, key=level)
        pos = items.index(i)
        b = grid.Body()
        for child in [tree(items[:pos]), name(i, "step"), tree(items[pos + 1 :])]:
            if child:
                b.op("Q", child)
        p.install(name(i, "node"), p.add(b, b.nat(0)))
        return name(i, "node")

    cuts = [i for i in range(len(current)) if not i or level(i) >= ex["k"] * 262144]
    ranges = list(zip(cuts, cuts[1:] + [len(current)]))
    for pair in ranges:
        install(*pair)
    root = tree(cuts)
    for state in inputs:
        for i, item in enumerate(state):
            if current[i] != item:
                current[i] = item
                install(*next(r for r in ranges if r[0] <= i < r[1]))
        b = grid.Body()
        b.op("Q", root)
        read(b, len(current) - 1)
        row = []
        for i in range(len(current)):
            cell = read(b, i)
            if scope:
                fields = b.op("S", cell)
                for _ in range(4):
                    row.append(b.op("F", fields))
                    fields = b.op("S", fields)
            else:
                rhs = current[i][1]
                a, c = (0, 0) if isinstance(rhs, str) else (rhs[0][1], rhs[1][1])
                row.extend([b.op("F", cell), b.nat(a), b.nat(c), b.op("S", cell)])
        p.lines.append(f"D {p.add(b,b.seq(row))}")
    return p.text()


def verify(language, command, selected=(), batch=8):
    root = grid.ROOT
    compare.IMPLS = (language,)
    manifest = json.loads((root / "experiments.json").read_text())
    extra = {ex["name"]: ex for ex in manifest if ex["kind"] in ("scope", "rename")}
    if set(extra) != {"typecheck-scope", "typecheck-rename-8", "typecheck-rename-17"}:
        raise ValueError("incomplete manifest")
    cases = {case[0]: case for case in grid.cases()}
    fixtures = json.loads((root / "standard/grid.json").read_text())
    if len(cases) != 155 or cases.keys() != fixtures.keys():
        raise ValueError("incomplete matrix")
    todo = [x for x in extra if not selected or x in selected]
    if not selected:
        todo.extend(cases)
    demands = 0
    for start in range(0, len(todo), batch):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = []
            expected = {}
            for name in todo[start : start + batch]:
                d = Path(tmp) / name
                d.mkdir()
                dirs.append(d)
                if name in extra:
                    tape = history(extra[name])
                else:
                    tape, expected[name] = chunks(cases[name])
                (d / "program").write_text(tape)
            if callable(command):
                command(dirs)
            else:
                subprocess.run([*command, *dirs], check=True)
            for d in dirs:
                if d.name in extra:
                    ok, report, summary = compare.against_standard(
                        extra[d.name], d, root / "standard"
                    )
                    print(report, flush=True)
                    if not ok or summary.get(language) != "agrees":
                        raise ValueError(d.name)
                else:
                    rows = compare.outputs(d / (language + ".out"))
                    if rows != expected[d.name] or any(
                        type(x) != int for row in rows for x in row
                    ):
                        raise ValueError(d.name + " output mismatch")
                    if (
                        check_grid.fingerprint(d / (language + ".json"))
                        != fixtures[d.name]
                    ):
                        raise ValueError(d.name + " history mismatch")
                    demands += len(rows)
        if start and start % 32 == 0:
            print(f"{language} checked {demands} grid demands", flush=True)
    if not selected:
        if demands != 4499:
            raise ValueError("incomplete demands")
        print(f"{language} passed {len(cases)} histories and {demands} grid demands")
