#!/usr/bin/env python3
"""The three-way comparison: the histories (events, nodes, edges) each implementation logged for one experiment, and
the outputs it computed.

Agreement means: the same items, in the same order, with the same identities (node ids: space, time, meta-time; edge
ids; meta-times) and the same shape (event kinds and fields; a node's kind, trace, space and the meta-time of its
result; an edge's source, target, action kind and meta-times). What each language shows of a value or a thunk body is
set aside: each language has its own notion of functions and values. An edge's status is compared where both logs
have it. Fumola exports it starting with its v6 adapter.

The outputs: every implementation's sorted output after each force must equal the others', and a sort from scratch of
the input as edited so far (the input made again here, as randomInput makes it).

  python3 tools/compare.py experiments.json NAME out/NAME      # reads fumola.json, rust.json, ocaml.json and *.out
"""
import json, os, re, sys

IMPLS = ("fumola", "rust", "ocaml", "lean")


# ---- identities, as each language writes them

def name(s):
    """a node's space or time, written as text: Fumola's debug_show (`inputList(`inputHead), #space(...), ...) or a
    port's symbol text (inputList(inputHead)), made one canonical text"""
    s = str(s)
    for _ in range(3):  # (debug_show of debug_show: quotes and escapes, possibly nested)
        s = s.strip()
        if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
            try:
                s = json.loads(s)
            except Exception:
                s = s[1:-1]
    s = re.sub(r"[`\s]", "", s)
    s = re.sub(r"^#(space|time|Symbol|Space|Time)\((.*)\)$", r"\2", s)
    s = re.sub(r"^@adaptonSpace\((.*)\)$", r"\1", s)  # (Fumola: a thunk's space, @adaptonSpace (mergeSort))
    s = re.sub(r"#Nat\((\d+)\)", r"\1", s)
    s = re.sub(r"#Text\(\\?\"?([^()\"\\]*)\\?\"?\)", r"\1", s)
    s = re.sub(r"#(Nat|Symbol|Text)\(", "(", s)
    s = s.replace('"', "")
    return {"Here": "Here", "#Here": "Here", "@here": "Here", "Now": "Now", "#Now": "Now", "@now": "Now", "(Here)": "Here", "(Now)": "Now"}.get(s, s)


def num(s):
    m = re.search(r"\d+", str(s))
    return int(m.group(0)) if m else None


def mt(x):
    """a meta-time: a number, or Fumola's natural as written ([5], or "5")"""
    if isinstance(x, list):
        return mt(x[0]) if x else None
    return num(x)


def node_id(n):
    return (name(n[0]), name(n[1]), mt(n[2]))


def meta_times(m):
    """an edge's (begin, end): one meta-time when they are equal (5, or Fumola's [5]), else a pair ([3, 5], or [[3], [5]])"""
    if isinstance(m, list) and len(m) == 2:
        return (mt(m[0]), mt(m[1]))
    return (mt(m), mt(m))


# ---- the three parts, normalized

def event(e):
    t = e.get("type")
    out = [mt(e.get("metaTime")), t]
    if "nodeId" in e: out.append(node_id(e["nodeId"]))
    if "edgeId" in e: out.append(num(e["edgeId"]))
    if t == "forceBegin": out.append(("hit", mt(e["cacheHit"])) if "cacheHit" in e else ("miss",))
    if "outcome" in e: out.append(e["outcome"])
    # (a timed span's begin or end: its label, so where each span begins and ends is part of the standard)
    if "span" in e: out.append(e["span"])
    # (a span's end: what the engine counted within it, puts, gets, forces, misses, re-evaluations, reuses; the
    # standard's third part)
    if "counts" in e: out.append(tuple(e["counts"]))
    return tuple(out)


def result_meta(r):
    if r is None: return None
    if isinstance(r, list) and r: return mt(r[0])
    return mt(r)


def node(n):
    x = n["node"]
    out = [mt(n.get("metaTime")), node_id(n["nodeId"]), x.get("type")]
    if x.get("type") == "thunk":
        out += [tuple(num(t) for t in x.get("trace", [])), name(x.get("space")), result_meta(x.get("result"))]
    return tuple(out)


def edge(e, with_status):
    x = e["edge"]
    out = [mt(e.get("metaTime")), num(e["edgeId"]), node_id(x["source"]), node_id(x["target"]), x["action"]["type"], meta_times(x["metaTimes"])]
    if with_status: out.append(x.get("status"))
    return tuple(out)


def load_history(path):
    text = open(path).read()
    return json.loads(text[text.find("{"):])

def normalized(path):
    """one history, normalized as the standard keeps it: the three parts as JSON values (lists), edge status left out"""
    h = load_history(path)
    lists = lambda xs: json.loads(json.dumps(xs))
    return {"events": lists([event(e) for e in h["events"]]), "nodes": lists([node(n) for n in h["nodes"]]),
            "edges": lists([edge(e, False) for e in h["edges"]])}


def against_standard(ex, d, standard_dir):
    """each implementation present in d against the standard for this experiment, and its outputs against a sort from
    scratch: (ok, report text, summary)"""
    path = os.path.join(standard_dir, f"{ex['name']}.json")
    std = json.load(open(path))
    want = expected(ex)
    report, ok, summary = [f"### {ex['name']} against standard version {std['version']}\n"], True, {}
    for m in IMPLS:
        if not os.path.exists(os.path.join(d, f"{m}.out")): continue
        if not os.path.exists(os.path.join(d, f"{m}.json")):
            ok = False; summary[m] = "no history"
            report.append(f"- **{m}: ran but logged no history.**"); continue
        got = normalized(os.path.join(d, f"{m}.json"))
        outs_ok = outputs(os.path.join(d, f"{m}.out")) == want
        diffs = {p: first_diff(got[p], std[p]) for p in ("events", "nodes", "edges")}
        good = outs_ok and all(k is None for k in diffs.values())
        ok &= good
        summary[m] = "agrees" if good else {"outputs_right": outs_ok, **{p: (None if k is None else k) for p, k in diffs.items()}}
        report.append(f"- **{m}: {'agrees' if good else 'DOES NOT AGREE'}**" + ("" if outs_ok else "; its outputs are WRONG")
                      + "".join(f"; {p} differ first at item {k} ({len(got[p]):,} items, the standard {len(std[p]):,})" for p, k in diffs.items() if k is not None))
        for p, k in diffs.items():
            if k is not None:
                report.append(f"\n  {m}, {p}:\n{ctx(got[p], k)}\n  the standard:\n{ctx(std[p], k)}\n")
    return ok, "\n".join(report) + "\n", summary


def outputs(path):
    return [json.loads(l[4:]) for l in open(path) if l.startswith("OUT ")]


# ---- the input made again, and the sort from scratch after each removal

def random_input(seed, size):
    state, out = seed, []
    for i in range(size):
        state = ((state * 48271) & 0xFFFFFFFF) % 0x7FFFFFFF
        out.append((i + 1, state % (size * 137)))
    return out


def expected(ex):
    if ex.get("kind") == "scope":
        import scope_ref
        return scope_ref.expected(ex)
    if ex.get("kind") == "rename":
        import rename_ref
        return rename_ref.expected(ex)
    if ex.get("kind") == "typecheck":
        import typecheck_ref
        return typecheck_ref.expected(ex)
    if ex.get("kind") == "listtree":
        # (the edited list's values, in order, after the first run and after each edit)
        vals = {i: x for i, (_, x) in enumerate(random_input(ex["seed"], ex["n"]))}
        want = [list(vals.values())]
        for p, v in ex["edits"]:
            if v == "remove": del vals[p]
            else: vals[p] = v
            want.append(list(vals.values()))
        # (the merge sort's modes: the edited list sorted)
        return [sorted(w) for w in want] if ex["mode"].startswith("sort-") else want
    raw = random_input(ex["seed"], ex["n"])
    removed, want = set(), [sorted(x for _, x in raw)]
    for p in ex["removals"]:
        removed.add(p)
        want.append(sorted(x for i, (_, x) in enumerate(raw) if i not in removed))
    return want


# ---- comparing

def first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y: return i
    return None if len(a) == len(b) else min(len(a), len(b))


def ctx(items, i, w=3):
    return "\n".join(f"    {j}: {items[j]}" for j in range(max(0, i - w), min(len(items), i + w + 1)))


def compare(ex, d):
    present = [m for m in IMPLS if os.path.exists(os.path.join(d, f"{m}.json"))]
    expected_impls = [m for m in IMPLS if os.path.exists(os.path.join(d, f"{m}.out"))]
    missing = [m for m in expected_impls if m not in present]
    parts, report, ok = {}, [], not missing
    for m in present:
        h = load_history(os.path.join(d, f"{m}.json"))
        parts[m] = {"events": [event(e) for e in h["events"]], "nodes": [node(n) for n in h["nodes"]],
                    "edges": h["edges"], "outs": outputs(os.path.join(d, f"{m}.out"))}
    want = expected(ex)
    summary = {"experiment": ex["name"], "present": present, "missing": missing, "outputs": {}, "pairs": {}}
    report.append(f"## {ex['name']}\n\n{ex.get('about', '')}\n")
    for m in missing:
        report.append(f"**{m} ran but logged no history: NO CONSENSUS.** See its output in the run's log.\n")
    report.append("| | " + " | ".join(present) + " |\n|---|" + "---|" * len(present))
    for part in ("events", "nodes", "edges"):
        report.append(f"| {part} | " + " | ".join(f"{len(parts[m][part]):,}" for m in present) + " |")
    report.append("")
    for m in present:
        good = parts[m]["outs"] == want
        summary["outputs"][m] = good
        ok &= good
        report.append(f"- **{m}'s outputs:** " + (({"scope": "every slot, binding target and static result right", "rename": "every spelling, use and static result right", "typecheck": "every one right (the statics from scratch of the program as edited so far)", "listtree": "every one right (the sort of the list as edited so far)" if ex.get("mode", "").startswith("sort-") else "every one right (the list as edited so far)"}.get(ex.get("kind"), "every one right (the sort from scratch of the input as edited so far)")) if good else
                      f"**WRONG**: {sum(1 for a, b in zip(parts[m]['outs'], want) if a != b)} of {len(want)} differ, or the count differs ({len(parts[m]['outs'])} of {len(want)})"))
    report.append("")
    for i, a in enumerate(present):
        for b in present[i + 1:]:
            with_status = "fumola" not in (a, b) or any(
                "status" in item["edge"] for item in parts["fumola"]["edges"]
            )
            pair = {}
            for part in ("events", "nodes", "edges"):
                xa = parts[a][part] if part != "edges" else [edge(e, with_status) for e in parts[a][part]]
                xb = parts[b][part] if part != "edges" else [edge(e, with_status) for e in parts[b][part]]
                k = first_diff(xa, xb)
                pair[part] = "agree" if k is None else f"differ at {k}"
                if k is not None:
                    ok = False
                    report.append(f"**{a} and {b}, {part}: first difference at item {k}** ({len(xa):,} and {len(xb):,} items)\n")
                    report.append(f"  {a}:\n{ctx(xa, k)}\n  {b}:\n{ctx(xb, k)}\n")
            summary["pairs"][f"{a}-{b}"] = pair
            if all(v == "agree" for v in pair.values()):
                report.append(f"- **{a} and {b} agree** on all three parts" + (", statuses included" if with_status else "") + ".")
    report.append("")
    summary["agree"] = ok
    return ok, "\n".join(report), summary


if __name__ == "__main__":
    exs = json.load(open(sys.argv[1]))
    ex = next(e for e in exs if e["name"] == sys.argv[2])
    ok, text, summary = compare(ex, sys.argv[3])
    open(os.path.join(sys.argv[3], "report.md"), "w").write(text + "\n")
    json.dump(summary, open(os.path.join(sys.argv[3], "summary.json"), "w"), indent=1)
    print(text)
    sys.exit(0 if ok else 1)
