#!/usr/bin/env python3
"""The type-checking experiment from scratch: the outputs every implementation's incremental run must print, one per
force of the program's statics (after the first run, then after each edit), made here without Adapton.

The language, its checking rules, the programs and the edits are adapton-ml/experiments/typecheck.ml's, as described there and in
the experiment's entry in experiments.json. An output lists, for each definition in order, its type's code times 100
plus its errors (Int 0, Float 1, Bool 2, Unknown 3).

  python3 tools/typecheck_ref.py experiments.json NAME        # prints the OUT lines"""
import json, sys

INT, FLOAT, BOOL, UNKNOWN = 0, 1, 2, 3


def check(ctx, e):
    tag = e[0]
    arith = lambda t: 1 if t in (FLOAT, BOOL) else 0
    if tag == "int": return INT, 0
    if tag == "float": return FLOAT, 0
    if tag == "var": return (ctx[e[1]], 0) if e[1] in ctx else (UNKNOWN, 1)
    if tag in ("bin", "gt"):
        (ta, ea), (tb, eb) = check(ctx, e[2] if tag == "bin" else e[1]), check(ctx, e[3] if tag == "bin" else e[2])
        return (INT if tag == "bin" else BOOL), ea + eb + arith(ta) + arith(tb)
    if tag == "if":
        (tc, ec), (ta, ea), (tb, eb) = check(ctx, e[1]), check(ctx, e[2]), check(ctx, e[3])
        ecnd = 1 if tc in (INT, FLOAT) else 0
        ebr = 1 if ta != tb and UNKNOWN not in (ta, tb) else 0
        return (tb if ta == UNKNOWN else ta), ec + ea + eb + ecnd + ebr
    raise ValueError(tag)


def b_body(large, i):
    a, prev = ("var", f"a{i}"), (("int", 0) if i == 0 else ("var", f"b{i - 1}"))
    if not large: return ("bin", "+", a, prev)
    term = lambda j: ("if", ("gt", a, ("int", j)), ("bin", "-", ("bin", "*", a, ("int", j + 2)), prev), ("bin", "+", prev, ("int", j)))
    acc = term(0)
    for j in range(1, 6): acc = ("bin", "+", acc, term(j))
    return acc


def program(large, n):
    return [(f"a{j // 2}", ("int", j // 2)) if j % 2 == 0 else (f"b{j // 2}", b_body(large, j // 2)) for j in range(2 * n)]


def edit_exp(i, kind):
    return {"same": ("bin", "+", ("int", i), ("int", 1000)), "new": ("float", 1.5), "orig": ("int", i)}[kind]


def statics(defs):
    ctx, out = {}, []
    for x, e in defs:
        t, errs = check(ctx, e)
        ctx[x] = t
        out.append(100 * t + errs)
    return out


def expected(ex):
    defs = program(ex["shape"] == "large", ex["n"])
    want = [statics(defs)]
    for i, kind in ex["edits"]:
        defs[2 * i] = (defs[2 * i][0], edit_exp(i, kind))
        want.append(statics(defs))
    return want


if __name__ == "__main__":
    ex = next(e for e in json.load(open(sys.argv[1])) if e["name"] == sys.argv[2])
    for o in expected(ex): print("OUT " + json.dumps(o))
