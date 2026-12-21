"""Measure one Core driver. Run from the root after building all its binaries."""
import csv
from functools import lru_cache
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tools"))
from typecheck_ref import expected

programs = {"ml": "impl/adapton-ml/_build/default/experiments/typecheck.exe",
            "rs": "impl/adapton-rs/experiments/target/release/typecheck"}
variants = ["trie", "shallow", "direct"]


@lru_cache(None)
def reference(shape, n):
    edits = [(i, op) for i in (0, n // 2, n - 1) for op in ("same", "new", "orig")]
    return [(-1,"build")] + edits, expected(dict(shape=shape, n=n, edits=edits))


def measure(lang, shape, n, k, variant, cycles=1):
    exe = root / programs[lang]
    args = [exe, "study", shape, str(n), str(k), variant, str(cycles)]
    lines = subprocess.check_output(args, text=True, timeout=180).splitlines()
    edits, want = reference(shape, n)
    edits = edits[:1] + edits[1:] * cycles
    want = want[:1] + want[1:] * cycles
    for line, (i, op), codes in zip(lines, edits, want, strict=True):
        graph, plain, checks, chunks, output = line.split()
        if list(map(int, output.rstrip(",").split(","))) != codes:
            raise ValueError((args, i, op, "reference mismatch"))
        yield i, op, int(graph), int(plain), int(checks), int(chunks)


def verify(lang, label):
    exe = Path(programs[lang]).with_name("consensus.exe" if lang == "ml" else "consensus")
    out = root / "out" / ("tc3-" + lang + "-" + label)
    assert int((root / "standard/VERSION").read_text()) >= 4
    subprocess.run([sys.executable, "tools/run.py", "--standard",
                    "--ocaml" if lang == "ml" else "--rust", str(exe), "--out", out],
                   cwd=root, check=True)


def run(lang, destination, study="main"):
    if study == "sharing" and lang != "rs":
        raise ValueError("sharing is a Rust-only control")
    arms = ["direct", "shared"] if study == "sharing" else variants
    verify(lang, study + "-before")
    with open(destination, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("sweep variant shape defs k index edit graph_ns fresh_ns checks chunks".split())
        for sweep in range(4):
            for n in ([50] if not sweep else [50, 200, 500, 2500]):
                for shape in ("small", "large"):
                    for k in (0, 2, 4):
                        rotation = (sweep + k) % len(arms)
                        for v in arms[rotation:] + arms[:rotation]:
                            for row in measure(lang, shape, n, k, v):
                                writer.writerow([sweep, v, shape, 2*n, k, *row])
                            f.flush()
            print(lang, "finished sweep", sweep, flush=True)
    verify(lang, study + "-after")


if __name__ == "__main__":
    if sys.argv[1] == "replay":
        with open(sys.argv[2], "w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow("lang sweep variant index edit graph_ns fresh_ns checks chunks".split())
            for lang in programs:
                verify(lang, "replay-before")
                arms = ["trie", "direct"] + (["shared"] if lang == "rs" else [])
                for rep in range(3):
                    for v in arms[rep:] + arms[:rep]:
                        for row in measure(lang, "large", 2500, 2, v, cycles=10):
                            writer.writerow([lang, rep+1, v, *row])
                        f.flush()
                verify(lang, "replay-after")
    else:
        run(*sys.argv[1:])
