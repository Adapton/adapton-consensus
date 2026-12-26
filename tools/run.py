#!/usr/bin/env python3
"""Run every experiment in each implementation that is given, then compare them (tools/compare.py).

  python3 tools/run.py --fumola impl/fumola --rust drivers/rust/target/release/consensus \\
      --ocaml drivers/ocaml/_build/default/consensus.exe --out out

  --fumola DIR   a Fumola checkout with target/release/fumola-eval built (the program runs from its root, every
                 .fumola file under fumola/ imported)
  --rust BIN     the Rust driver (drivers/rust), built against adapton-rs
  --ocaml BIN    the OCaml driver (drivers/ocaml), built against adapton-ml

  --lean BIN     adapton-lean's executable
  --secondary L  the secondary members among them, comma separated (default: fumola; see members.json and WORKFLOW.md).
                 With --standard, the core members are compared with each other and with the standard, and that alone
                 decides the exit status; each secondary member is compared with the standard on its own and reported
                 as agreeing or lagging.

Any of them may be left out (a partial comparison of the others). Writes out/NAME/{fumola,rust,ocaml}.json (the
histories), .out (their outputs), report.md and summary.json, and out/report.md and out/summary.json over all
experiments. Exits 1 if any experiment disagrees or any output is wrong."""
import argparse, glob, json, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import compare

ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
ap.add_argument("--fumola"); ap.add_argument("--rust"); ap.add_argument("--ocaml"); ap.add_argument("--lean")
ap.add_argument("--only"); ap.add_argument("--out", default="out")
ap.add_argument("--secondary", default="fumola")
ap.add_argument("--standard", nargs="?", const=os.path.join(ROOT, "standard"),
                help="check each implementation given against the standard (default: this repository's standard/), as an "
                     "implementation's own consensus check does, instead of only against the others")
ap.add_argument("--experiments", default=os.path.join(ROOT, "experiments.json"))
a = ap.parse_args()
EXS = [e for e in json.load(open(a.experiments)) if not a.only or e["name"] == a.only]
SECONDARY = [m for m in a.secondary.split(",") if m]
# (an implementation's own consensus check runs it alone: with no core member given, the ones given are held to the
# standard strictly, secondary or not)
if not any(getattr(a, m) for m in ("rust", "ocaml", "lean")): SECONDARY = []
MEMBER = {"fumola": "Fumola", "rust": "adapton-rs", "ocaml": "adapton-ml", "lean": "adapton-lean"}


def view(d, impls, name):
    """a directory holding only these implementations' files of d (links), so that compare.py sees them alone"""
    v = os.path.join(d, name); os.makedirs(v, exist_ok=True)
    for m in impls:
        for ext in ("json", "out"):
            src, dst = os.path.join(d, f"{m}.{ext}"), os.path.join(v, f"{m}.{ext}")
            if os.path.exists(src) and not os.path.lexists(dst): os.symlink(os.path.abspath(src), dst)
    return v


def run(cmd, cwd=None, out=None, timeout=3600):
    t = time.time()
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if out: open(out, "w").write(r.stdout)
    if r.returncode:
        print(f"  failed ({r.returncode}): {' '.join(cmd[:3])} ...\n{r.stderr[-2000:]}\n{r.stdout[-2000:]}", flush=True)
    return r, time.time() - t


def run_fumola(ex, d):
    """the experiment as a Fumola program (drivers/fumola/gen.py), run by fumola-eval from the Fumola checkout's root"""
    g = subprocess.run([sys.executable, os.path.join(ROOT, "drivers", "fumola", "gen.py"), a.experiments, ex["name"]], capture_output=True, text=True)
    if g.returncode == 3:
        print(f"{ex['name']}: fumola has no program for it yet", flush=True); return
    g.check_returncode()
    prog = g.stdout
    open(os.path.join(d, "program.fumola"), "w").write(prog)
    files = sorted(os.path.relpath(p, a.fumola) for p in glob.glob(os.path.join(a.fumola, "fumola", "**", "*.fumola"), recursive=True))
    r, s = run([os.path.join(os.path.abspath(a.fumola), "target", "release", "fumola-eval"), "--log-warn", "eval", prog, "-i", *files], cwd=a.fumola)
    lines = r.stdout.splitlines()
    open(os.path.join(d, "fumola.out"), "w").write("\n".join(l for l in lines if l.startswith("OUT ")) + "\n")
    # (the history is one print, and may span many lines: everything from "HISTORY " to the end of its object)
    i = r.stdout.find("HISTORY ")
    hist = r.stdout[i + len("HISTORY "):] if i >= 0 else None
    if hist is not None:
        j = hist.rfind("\n}")
        open(os.path.join(d, "fumola.json"), "w").write(hist[:j + 2] if j >= 0 else hist)
    print(f"{ex['name']}: fumola {s:.1f} s" + ("" if hist else ", NO HISTORY"), flush=True)


all_ok, reports, summaries, lagging = True, [], [], {}
for ex in EXS:
    d = os.path.join(a.out, ex["name"]); os.makedirs(d, exist_ok=True)
    if ex.get("kind") in ("rename", "scope"):
        if a.fumola:
            from pathlib import Path
            import portable, runpy
            driver = Path(a.fumola) / "tools/check-v6.py"
            if driver.exists():
                (Path(d) / "program").write_text(portable.history(ex))
                runpy.run_path(str(driver))["run"](Path(d))
        if ex["kind"] == "scope":
            args = [",".join(ex["states"]), str(ex["k"])]
            driver = "Scope.lean"
        else:
            import rename_ref
            terms, targets = rename_ref.generate(ex)
            args = [",".join(terms), str(ex["k"]), ",".join(map(str,targets))]
            driver = "Rename.lean"
        for impl, binary in [("ocaml",a.ocaml), ("rust",a.rust), ("lean",a.lean)]:
            if not binary:
                continue
            cwd = None
            if impl == "lean":
                # Use the selected Lean build's evaluator and library, like the
                # OCaml/Rust drivers that live here alongside the standard.
                cwd = os.path.abspath(os.path.join(os.path.dirname(binary), "../../.."))
                cmd = ["lake", "env", "lean", "--run", os.path.join(ROOT,"drivers","lean",driver)]
            else:
                tc = "typecheck.exe" if impl == "ocaml" else "typecheck"
                cmd = [os.path.join(os.path.dirname(os.path.abspath(binary)), tc), ex["kind"]]
            path = os.path.abspath(os.path.join(d,impl+".json"))
            r, elapsed = run([*cmd,*args,path],cwd=cwd,out=os.path.join(d,impl+".out"))
            r.check_returncode()
            print(f"{ex['name']}: {impl} {elapsed:.1f} s", flush=True)
    elif ex.get("kind") == "typecheck":
        # (the type-checking experiment needs projected gets, a hash trie and a loop in the library: adapton-ml#3,
        # adapton-rs#4, fumola#164 and adapton-lean#1 each add them)
        edits = ",".join(f"{i}:{kind}" for i, kind in ex["edits"])
        if a.fumola: run_fumola(ex, d)
        if a.rust:
            # (the Rust driver's second binary, drivers/rust/src/bin/typecheck.rs, beside the merge sort's)
            tc = os.path.join(os.path.dirname(os.path.abspath(a.rust)), "typecheck")
            r, s = run([tc, "history", ex["name"], ex["shape"], str(ex["n"]), str(ex["k"]), edits, os.path.join(d, "rust.json")],
                       out=os.path.join(d, "rust.out"))
            print(f"{ex['name']}: rust {s:.1f} s", flush=True)
        if a.ocaml:
            tc = os.path.join(os.path.dirname(os.path.abspath(a.ocaml)), "typecheck.exe")
            r, s = run([tc, "history", ex["name"], ex["shape"], str(ex["n"]), str(ex["k"]),
                        edits, os.path.join(d, "ocaml.json")], out=os.path.join(d, "ocaml.out"))
            print(f"{ex['name']}: ocaml {s:.1f} s", flush=True)
        if a.lean:
            # (adapton-lean's executable takes the OCaml driver's typecheck arguments: its evaluator runs the experiment's
            # program, written in its core calculus, AdaptonLean/Typecheck.lean)
            r, s = run([os.path.abspath(a.lean), "typecheck", "history", ex["name"], ex["shape"], str(ex["n"]), str(ex["k"]),
                        edits, os.path.join(d, "lean.json")], out=os.path.join(d, "lean.out"))
            print(f"{ex['name']}: lean {s:.1f} s", flush=True)
    elif ex.get("kind") == "listtree":
        # (the list-tree experiments, the merge sort's treeFromList preparation step: each driver's listtree binary, beside its merge sort's)
        edits = ",".join(f"{p}:{v}" for p, v in ex["edits"])
        args = ["history", ex["name"], ex["mode"], str(ex["n"]), str(ex["k"]), str(ex["seed"]), edits]
        if a.fumola: run_fumola(ex, d)
        for impl, binary in (("rust", a.rust and os.path.join(os.path.dirname(os.path.abspath(a.rust)), "listtree")),
                             ("ocaml", a.ocaml and os.path.join(os.path.dirname(os.path.abspath(a.ocaml)), "listtree.exe")),
                             ("lean", a.lean and os.path.abspath(a.lean))):
            if not binary: continue
            if impl != "lean" and not os.path.exists(binary):
                print(f"{ex['name']}: {impl} has no listtree driver", flush=True); continue
            r, s = run([binary, *(["listtree"] if impl == "lean" else []), *args, os.path.join(d, f"{impl}.json")],
                       out=os.path.join(d, f"{impl}.out"))
            print(f"{ex['name']}: {impl} {s:.1f} s", flush=True)
    else:
        if a.fumola: run_fumola(ex, d)
        if a.rust:
            r, s = run([os.path.abspath(a.rust), a.experiments, ex["name"], os.path.join(d, "rust.json")], out=os.path.join(d, "rust.out"))
            print(f"{ex['name']}: rust {s:.1f} s", flush=True)
        if a.ocaml:
            r, s = run([os.path.abspath(a.ocaml), ex["name"], str(ex["n"]), str(ex["k"]), str(ex["sticky_above"]), str(ex["seed"]),
                        ",".join(map(str, ex["removals"])), os.path.join(d, "ocaml.json")], out=os.path.join(d, "ocaml.out"))
            print(f"{ex['name']}: ocaml {s:.1f} s", flush=True)
        if a.lean:
            # (adapton-lean's executable takes the OCaml driver's arguments: its evaluator runs the experiment's program,
            # written in its core calculus, AdaptonLean/MergeSort.lean)
            r, s = run([os.path.abspath(a.lean), "mergesort", ex["name"], str(ex["n"]), str(ex["k"]), str(ex["sticky_above"]), str(ex["seed"]),
                        ",".join(map(str, ex["removals"])), os.path.join(d, "lean.json")], out=os.path.join(d, "lean.out"))
            print(f"{ex['name']}: lean {s:.1f} s", flush=True)
    if a.standard:
        # (the core members, with each other and with the standard: this decides the run; then each secondary member
        # that ran, with the standard, on its own)
        core = view(d, [m for m in compare.IMPLS if m not in SECONDARY], "core")
        ok, text, summary = compare.compare(ex, core)
        sok, stext, ssum = compare.against_standard(ex, core, a.standard)
        ok &= sok; text = stext + "\n" + text; summary["standard"] = ssum
        for m in SECONDARY:
            if not os.path.exists(os.path.join(d, f"{m}.json")): lagging.setdefault(m, []).append((ex["name"], "did not run")); continue
            sec = view(d, [m], f"secondary-{m}")
            mok, mtext, _ = compare.compare(ex, sec)
            msok, mstext, _ = compare.against_standard(ex, sec, a.standard)
            if not (mok and msok): lagging.setdefault(m, []).append((ex["name"], "differs"))
            else: lagging.setdefault(m, [])
            text += f"\n\n### Secondary: {MEMBER.get(m, m)}\n\n" + mstext + "\n" + mtext
    else:
        ok, text, summary = compare.compare(ex, d)
    open(os.path.join(d, "report.md"), "w").write(text + "\n")
    json.dump(summary, open(os.path.join(d, "summary.json"), "w"), indent=1)
    all_ok &= ok; reports.append(text); summaries.append(summary)

# Each Core repository invokes this same entry point with its own binary.
# A targeted --only run is diagnostic and never constitutes a complete release check.
grid_note = ""
if a.standard and not a.only and int(open(os.path.join(a.standard, "VERSION")).read()) >= 6:
    selected = [m for m in ("ocaml","rust","lean") if getattr(a,m) and m not in SECONDARY]
    if selected:
        cmd = [sys.executable, os.path.join(ROOT,"tools","check_grid.py"),
               "--out", os.path.join(a.out,"grid"), "--jobs", "2",
               "--fixture", os.path.join(a.standard,"grid.json")]
        for m in selected:
            cmd.extend(["--"+m,getattr(a,m)])
        passed = subprocess.run(cmd).returncode == 0
        counts = "155 histories and 4,499 demands"
        if int(open(os.path.join(a.standard, "VERSION")).read()) >= 7:
            cmd[cmd.index("--fixture") + 1] = os.path.join(a.standard, "fanout.json")
            wide_passed = subprocess.run(cmd + ["--fanout"]).returncode == 0
            passed = passed and wide_passed
            counts = "167 histories and 4,831 demands"
        all_ok &= passed
        grid_note = f"General chunking · {counts} per port · " + ("PASS" if passed else "FAIL")
        summaries.append({"name":"general-chunking","ports":selected,"agree":passed})

versions = json.load(open(os.path.join(ROOT, "versions.json")))
version = open(os.path.join(a.standard, "VERSION")).read().strip() if a.standard and os.path.exists(os.path.join(a.standard, "VERSION")) else "?"
sec_lines = "".join(
    f"- secondary, {MEMBER.get(m, m)}: " + (f"agrees on the manifest cases tested here" if not bad else "**lagging** (" + ", ".join(f"{n}: {why}" for n, why in bad) + ")") + "\n"
    for m, bad in sorted(lagging.items()))
head = "# Consensus" + (" (core members)" if a.standard else "") + ": " + ("**AGREE**" if all_ok else "**DISAGREE**") + "\n\n" + sec_lines + "\n".join(
    f"- {k}: [`{v['commit'][:10]}`](https://github.com/{v['repository']}/commit/{v['commit']}) ({v.get('note', '')})" for k, v in versions.items()) + "\n"
if grid_note: head += "\n" + grid_note + "\n"
open(os.path.join(a.out, "report.md"), "w").write(head + "\n" + "\n".join(reports) + "\n")
json.dump({"agree": all_ok, "lagging": {m: bad for m, bad in lagging.items()}, "versions": versions, "experiments": summaries}, open(os.path.join(a.out, "summary.json"), "w"), indent=1)
print(head)
sys.exit(0 if all_ok else 1)
