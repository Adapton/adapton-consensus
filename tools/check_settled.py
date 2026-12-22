"""Cross-Core settled-history fixtures. Run from the consensus checkout."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import compare

ROOT = Path(__file__).resolve().parents[1]
STANDARD = ROOT / "standard"


def merge_sort():
    # Report 023. Low bits encode identity and stabilize ties.
    keys = [8,2,5,1,7,3,4,6,15,21,12,9,22,17,11,23,14,10,18,13,20,16,19]
    items = [32*k+i for i, k in enumerate(keys)]
    plan = [f"cell key{i} {x}" for i, x in enumerate(items)]

    def tree(lo, hi):
        name = f"sort-{lo}-{hi}"
        mid = (lo + hi) // 2
        body = f"leaf key{lo}" if hi == lo+1 else f"merge {tree(lo, mid)} {tree(mid, hi)}"
        plan.append(f"task {name} {body}")
        return name

    root = tree(0, len(keys))
    for name, lo, hi in [('DB',0,3), ('FG',3,5), ('C',5,8), ('rest',8,24)]:
        plan.append(f"task {name} range {root} {32*lo} {32*hi}")
    plan += ["task low join DB FG", "task high join C rest", "task sorted join low high"]
    outputs = []
    for i, b in enumerate([2,6,2]):
        items[1] = 32*b+1
        if i:
            plan.append(f"cell key1 {items[1]}")
        plan.append("demand sorted")
        outputs.append(sorted(items))
    return plan, outputs


def quick_hull():
    return _hull(endpoint=False)


def endpoint_hull():
    return _hull(endpoint=True)


def _hull(endpoint):
    # The original trace changes one pivot. Endpoint removal changes both chains.
    with (STANDARD / "quickhull-v8.csv").open() as f:
        points = {i:(x,y) for i,x,y in (map(int,row) for row in csv.reader(f))}
    plan = ["cell present 1"]

    def cross(a,b,c):
        x,y = points[a]
        u,v = points[b]
        w,z = points[c]
        return (u-x)*(z-y)-(v-y)*(w-x)

    def segment(a,b,ids, prefix=""):
        name = f"{prefix}solve-{a}-{b}"
        candidates = [i for i in ids if cross(a,b,i)>0]
        body = f"end {a}"
        if candidates:
            pivot = max(candidates, key=lambda i:(cross(a,b,i),-i))
            left = segment(a,pivot,candidates,prefix)
            right = segment(pivot,b,candidates,prefix)
            if not endpoint and pivot == 6:
                assert candidates == [6]
                body = f"gate {a} {left} {right}"
            else:
                body = f"join {left} {right}"
        plan.append(f"task {name} {body}")
        return name

    removed = 0 if endpoint else 6
    if endpoint:
        # Specialize the two possible partitions, force only the selected one.
        for label, ids in [('full', set(points)), ('reduced', set(points)-{removed})]:
            lo, hi = min(ids,key=points.get), max(ids,key=points.get)
            upper = segment(lo,hi,ids,label+'-')
            lower = segment(hi,lo,ids,label+'-')
            plan.append(f"task {label} join {upper} {lower}")
        plan.append("task hull choose full reduced")
    else:
        plan.append(f"task hull join {segment(0,23,points)} {segment(23,0,points)}")
    # join forces left before right. Its final item is the reader's answer.
    op = "join" if endpoint else "observe"
    plan += ["task publisher publish hull", "task first first", "task reader wrap first",
             f"task demand {op} publisher reader"]
    outputs = []
    for i, present in enumerate([1,0,1]):
        if i:
            plan.append(f"cell present {present}")
        plan.append("demand demand")
        # Independent clockwise monotone chain, starting at the leftmost point.
        ids = sorted((p for p in points if present or p != removed), key=points.get)
        def chain(order):
            out = []
            for p in order:
                while len(out)>=2 and cross(out[-2],out[-1],p)>=0:
                    out.pop()
                out.append(p)
            return out[:-1]
        hull = chain(ids)+chain(reversed(ids))
        outputs.append(hull + [ids[0]] if endpoint else hull)
    if endpoint:
        assert [xs[-1] for xs in outputs] == [0,18,0]
        assert outputs[0] == outputs[2]
    return plan, outputs


def long_value():
    def write(i):
        return "cell data " + "0 "*128 + str(i)
    plan = [write(1), "task lazy leaf missing", "task a leaf data", "task b leaf data",
            "demand a", "demand b", write(2), "demand a", write(3), write(2),
            "demand a", "demand b", "demand a"]
    return plan, [[0]*128+[x] for x in [1,1,2,2,2,2]]


def frames(case, h, roots):
    events = h["events"]
    baseline = {}
    frames = []
    # Derive boundaries independently of the exporter. These programs only
    # issue outer forces for demands, and each command advances meta-time.
    edges = {e["edgeId"]:e["edge"] for e in h["edges"]}
    ends = []
    for i, ev in enumerate(events):
        if ev["type"] == "forceEnd" and edges[ev["edgeId"]]["source"][0] == "Here":
            end = i+1
            if end < len(events) and events[end]["type"] == "updateEdge" and events[end]["edgeId"] == ev["edgeId"]:
                end += 1
            ends.append((end, edges[ev["edgeId"]]["target"][0]))
    assert [r for _,r in ends] == roots and len(h["checkpoints"]) == len(ends)
    for i, (cp, (end, root)) in enumerate(zip(h["checkpoints"], ends)):
        prev, old, prior_edges = baseline.get(root, (None, {}, {}))
        assert (cp["eventCount"], cp["previousEventCount"]) == (end, prev)
        window = events[prev or 0:end]
        mt = events[end-1]["metaTime"]
        nodes = {n["nodeId"][0]:n for n in h["nodes"] if n["metaTime"] <= mt}
        assert cp["root"] == nodes[root]["nodeId"]
        rows = {r["after"][0]:r for r in cp["comparisons"]}
        assert len(rows) == len(cp["comparisons"]) and rows.keys() == nodes.keys()
        for k, r in rows.items():
            assert r["before"] == old.get(k, {}).get("nodeId") and r["after"] == nodes[k]["nodeId"]
            node = nodes[k]["node"]
            assert r["kind"] == ("cell" if node["type"] == "nonThunk" else "result")
            if r["kind"] == "result" and node.get("result") is None:
                allowed = ("unevaluated",)
            elif k not in old:
                allowed = ("new",)
            elif r["kind"] == "result" and old[k]["node"].get("result") is None:
                allowed = ("unknown",)
            else:
                allowed = ("same","changed")
            assert r["relation"] in allowed, (k,r,allowed)

        start = events[prev-1]["metaTime"] if prev else -1
        active = {}
        signaled = set()
        for item in h["edges"]:
            t, eid, edge = item["metaTime"], item["edgeId"], item["edge"]
            if t <= mt:
                active[eid] = edge
                if t > start and edge["status"] == "signaled":
                    signaled.add(eid)
        visited = set()
        for ev in window:
            if "nodeId" in ev:
                visited.add(ev["nodeId"][0])
            if "edgeId" in ev:
                edge = active[ev["edgeId"]]
                visited.add(edge["source"][0])
                if ev["type"] != "removeEdge":
                    visited.add(edge["target"][0])
        visited.discard("Here")
        assert visited <= rows.keys()
        reachable, actions = set(), {}
        pending = [root]
        while pending:
            k = pending.pop()
            if k in reachable:
                continue
            reachable.add(k)
            for eid in nodes[k]["node"].get("trace", []):
                e = active[eid]
                target = e["target"][0]
                assert e["source"][0] == k
                label = ("new" if eid not in prior_edges else
                         "cleaned" if eid in signaled and e["status"] == "aligned" else "retained")
                actions[eid] = (k, target, e["action"]["type"], label)
                pending.append(target)
        baseline[root] = end, nodes, active
        frames.append(dict(root=cp["root"], end=end, previous=prev, rows=rows, actions=actions,
                           reachable=sorted(reachable), visited=sorted(visited)))

        def check(k, relation, version_changed):
            r = rows[k]
            assert r["relation"] == relation and (r["before"] != r["after"]) == version_changed, r

        if case == "mergeSort" and i:
            check("FG","same",True)
            check("C","changed",True)
            check("sort-11-23","same",False)
            assert "sort-11-23" in visited and "sort-11-17" not in visited
        if case == "QuickHull":
            assert ("solve-20-6" in reachable) == (i != 1)
            if i:
                check("solve-20-6","same",False)
                check("solve-20-21","changed",True)
                assert ("reader","first","force","cleaned") in actions.values()
                old_actions = frames[-2]["actions"]
                assert any(x[:3] == ("publisher","hull","force") and eid not in actions
                           for eid,x in old_actions.items())
                assert ("publisher","hull","force","new") in actions.values()
                repair = next(j for j,e in enumerate(window) if e["type"] == "repairBegin")
                assert any(e["type"] == "edgeSignaled" and active[e["edgeId"]]["target"][0] == "published"
                           for e in window[repair:])
        if case == "QuickHullEndpoint":
            assert ("full" in reachable, "reduced" in reachable) == (i != 1, i == 1)
            required = {("demand","publisher","force"), ("demand","reader","force"),
                        ("publisher","published","put"), ("reader","first","force"),
                        ("first","published","get")}
            assert required <= {a[:3] for a in actions.values()}
            if i:
                for name in ("hull","publisher","published","first","reader","demand"):
                    check(name,"changed",True)
        if case == "control":
            assert rows["lazy"]["relation"] == "unevaluated" and "missing" not in nodes
            if i >= 2:
                check("data", "changed" if i in (2,4) else "same", i != 5)
                assert rows[root]["relation"] == ("changed" if i in (2,4) else "same")
    return frames


def run(case, program, commands, folder):
    lines, expected = program()
    path = folder / case
    path.write_text("\n".join(lines)+"\n")
    roots = [line.split()[1] for line in lines if line.startswith("demand ")]
    reference = None
    for port, (cmd,cwd) in commands.items():
        output = folder / (port+".json")
        def invoke(mode):
            output.unlink(missing_ok=True)
            stdout = subprocess.check_output([*cmd,path,output,mode], cwd=cwd, text=True)
            return stdout, json.loads(output.read_text())
        plain, base = invoke("off")
        observed, h = invoke("on")
        assert plain == observed and "checkpoints" not in base
        assert {k:v for k,v in h.items() if k != "checkpoints"} == base
        answers = [json.loads(x[4:]) for x in plain.splitlines() if x.startswith("OUT ")]
        counts = [json.loads(x[7:]) for x in plain.splitlines() if x.startswith("COUNTS ")]
        if case == "QuickHullEndpoint":
            for step, (xs, want) in enumerate(zip(answers, expected)):
                assert xs[:-1] == want[:-1], (port, step, "hull", xs[:-1])
                assert xs[-1:] == want[-1:], (port, step, "reader", xs[-1:], want[-1:])
        assert answers == expected and len(counts) == len(roots), (case,port,answers)
        data = dict(events=list(map(compare.event,h["events"])), nodes=list(map(compare.node,h["nodes"])),
                    edges=[compare.edge(e,True) for e in h["edges"]], frames=frames(case,h,roots),
                    answers=answers, counts=counts)
        if reference is not None:
            for k in data:
                assert reference[k] == data[k], (case,port,k)
        reference = data
    print(case, len(roots), "demands,", len(data["events"]), "events, all Core ports agree")
    return {k:hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest() for k,v in data.items()}


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    p = argparse.ArgumentParser()
    p.add_argument("--ocaml", type=Path, default=ROOT/"drivers/ocaml/_build/default/checkpoints.exe")
    p.add_argument("--rust", type=Path, default=ROOT/"drivers/rust/target/release/checkpoints")
    p.add_argument("--lean", type=Path, default=ROOT/"impl/adapton-lean")
    p.add_argument("--record", action="store_true")
    args = p.parse_args()
    commands = {"ocaml":([args.ocaml.resolve()],ROOT), "rust":([args.rust.resolve()],ROOT),
                "lean":(["lake","env","lean","-s65536","--run",ROOT/"drivers/lean/Checkpoints.lean"],args.lean)}
    cases = {"QuickHull":quick_hull, "mergeSort":merge_sort, "control":long_value}
    with tempfile.TemporaryDirectory() as tmp:
        actual = {k:run(k,f,commands,Path(tmp)) for k,f in cases.items()}
        # Additional regression, separate from the frozen v8 fingerprints.
        run("QuickHullEndpoint", endpoint_hull, commands, Path(tmp))
    fixture = STANDARD / "checkpoints-v8.json"
    if args.record:
        fixture.write_text(json.dumps(actual,indent=2)+"\n")
    else:
        want = json.loads(fixture.read_text())
        assert actual == want, [(k,t) for k in actual for t,v in actual[k].items() if want[k][t]!=v]


if __name__ == "__main__":
    main()
