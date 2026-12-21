"""Generate the conformance inventory in both READMEs, or check it in CI."""
import argparse
import json
from pathlib import Path

import check_settled
import grid

ROOT = Path(__file__).resolve().parents[1]
STANDARD = ROOT / "standard"
START = "<!-- experiment-index -->"
END = "<!-- /experiment-index -->"


def inventory(prefix):
    def link(name):
        if not (STANDARD / (name + ".json")).is_file():
            raise ValueError(f"missing fixture for {name}")
        return f"[`{name}`]({prefix}{name}.json)"

    manifest = json.loads((ROOT / "experiments.json").read_text())
    groups = [
        ("Type checking", ["typecheck"], "Replace an expression, change its type and restore it. Check dependent errors through projected hash-trie reads."),
        ("Renaming", ["typecheck-rename-8", "typecheck-rename-17"], "Rename a binder and all of its uses before one demand."),
        ("Scope", ["typecheck-scope"], "Track binding identity as definitions move, shadow one another and disappear."),
        ("List and tree conversion", ["listtree-list", "listtree-tree"], "Edit either representation and demand the output tree."),
        ("Merge sort", ["mergesort-list", "mergesort-tree"], "Compare sorted output after edits to the list or tree."),
    ]
    if sorted(e["name"] for e in manifest) != sorted(n for _, names, _ in groups for n in names):
        raise ValueError("update the experiment groups to cover the manifest exactly")
    lines = [START, "", f"**{len(manifest)} manifest histories**", "",
             "| Example | Fixtures | What changes |", "|---|---|---|"]
    for label, names, meaning in groups:
        lines.append(f"| {label} | {', '.join(map(link, names))} | {meaning} |")
    binary, wide = list(grid.cases()), list(grid.fanout_cases())
    demands = sum(case[-1] for case in binary + wide)
    windows = len((STANDARD / "counts-v8.txt").read_text().splitlines())
    probes = json.loads((STANDARD / "checkpoints-v8.json").read_text())
    cases = {"QuickHull": check_settled.quick_hull, "mergeSort": check_settled.merge_sort,
             "control": check_settled.long_value}
    if probes.keys() != cases.keys():
        raise ValueError("update checkpoint inventory")
    counts = [len(plan()[1]) for plan in cases.values()]
    lines.extend(["", "**Additional agreement checks**", "",
        f"- [Type checking across trie layouts]({prefix}general-chunking.md) covers {len(binary)} binary and {len(wide)} n-ary histories, totaling {demands:,} demands. The grid varies both definition chunks and trie layout.",
        f"- [Direct repair counters]({prefix}counts-v8.md) check {windows} windows in three modes.",
        f"- [Settled checkpoints]({prefix}settled-v8.md#core-agreement) cover {sum(counts)} demands. QuickHull removes and restores point 6 ({counts[0]} demands), mergeSort changes and restores a key ({counts[1]}), and the control alternates roots ({counts[2]}). QuickHull uses a bounded pivot plan here. The full performance study lives in [Report 023](https://adapton.github.io/adapton-reports/023/).",
        "", END])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for directory, prefix in [(ROOT, "standard/"), (STANDARD, "")]:
        path = directory / "README.md"
        text = path.read_text()
        if text.count(START) != 1 or text.count(END) != 1:
            raise ValueError(f"missing or duplicate inventory in {path}")
        expected = text.split(START)[0] + inventory(prefix) + text.split(END)[1]
        if expected != text:
            if not args.write:
                raise SystemExit(f"{path} is stale. Run python3 tools/experiment_index.py --write")
            path.write_text(expected)


if __name__ == "__main__":
    main()
