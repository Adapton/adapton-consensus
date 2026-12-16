"""Seeded rename inputs and an independent, spelling-based oracle."""
from typecheck_ref import statics


def generate(ex):
    # Specify the PRNG here, keeping all drivers independent of host RNGs.
    state = ex["seed"]
    def pick(bound):
        nonlocal state
        state = (1664525*state + 1013904223) % 2**32
        return (state * bound) >> 32

    terms, used = [], set()
    for j in range(ex["n"]):
        if j == 0 or (j > 1 and pick(4) == 0):
            terms.append("F" if pick(3) == 0 else "I")
        else:
            a,b = pick(j),pick(j)
            terms.append(f"{a}.{b}")
            used.update((a,b))
    targets = sorted(used)
    return terms, [targets[pick(len(targets))] for _ in range(ex["renames"])]


def expected(ex):
    terms, edits = generate(ex)
    names = list(range(1, len(terms)+1))
    rows = []
    for turn, j in enumerate([None]+edits):
        if turn:
            names[j] = len(names)+turn
        # Re-render from immutable binding edges, then resolve text from scratch.
        defs, witnesses = [], []
        for name, term in zip(names,terms):
            a = b = 0
            if term in ("I","F"):
                body = ("int",0) if term == "I" else ("float",1.5)
            else:
                a,b = (names[int(x)] for x in term.split("."))
                body = ("bin","+",("var",f"x{a}"),("var",f"x{b}"))
            defs.append((f"x{name}",body))
            witnesses.append([name,a,b])
        codes = statics(defs)
        if rows and codes != rows[0][3::4]:
            raise ValueError("rename changed the statics")
        rows.append([x for w,c in zip(witnesses,codes) for x in w+[c]])
    return rows
