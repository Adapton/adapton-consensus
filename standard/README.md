# Adapton standard

The version in [VERSION](VERSION) and the JSON histories in this directory are the conformance fixtures. See [the experiments](../README.md#the-experiments) and [the agreement process](../WORKFLOW.md).

## What runs in v8

<!-- experiment-index -->

**8 manifest histories**

| Example | Fixtures | What changes |
|---|---|---|
| Type checking | [`typecheck`](typecheck.json) | Replace an expression, change its type and restore it. Check dependent errors through projected hash-trie reads. |
| Renaming | [`typecheck-rename-8`](typecheck-rename-8.json), [`typecheck-rename-17`](typecheck-rename-17.json) | Rename a binder and all of its uses before one demand. |
| Scope | [`typecheck-scope`](typecheck-scope.json) | Track binding identity as definitions move, shadow one another and disappear. |
| List and tree conversion | [`listtree-list`](listtree-list.json), [`listtree-tree`](listtree-tree.json) | Edit either representation and demand the output tree. |
| Merge sort | [`mergesort-list`](mergesort-list.json), [`mergesort-tree`](mergesort-tree.json) | Compare sorted output after edits to the list or tree. |

**Additional agreement checks**

- [Type checking across trie layouts](general-chunking.md) covers 155 binary and 12 n-ary histories, totaling 4,831 demands. The grid varies both definition chunks and trie layout.
- [Direct repair counters](counts-v8.md) check 6 windows in three modes.
- [Settled checkpoints](settled-v8.md#core-agreement) cover 12 demands. QuickHull removes and restores point 6 (3 demands), mergeSort changes and restores a key (3), and the control alternates roots (6). QuickHull uses a bounded pivot plan here. The full performance study lives in [Report 023](https://adapton.github.io/adapton-reports/023/).

<!-- /experiment-index -->

From the repository root, run `python3 tools/experiment_index.py --write` to refresh both README tables. Run it without `--write` to check them.

[Run a port’s examples](../README.md#drivers-and-checks) · [Reproduce agreement](../README.md#running-it-here) · [Shared inputs](../experiments.json)

## Version 8

The [direct counter specification](counts-v8.md) specifies three modes and a six-window test. The [settled checkpoint specification](settled-v8.md) explains how to distinguish a new version with an equal result from a changed value. The [agreement checks](../tools/check_settled.py) compare QuickHull, mergeSort and an alternating-root control. The v7 execution histories remain unchanged. See the [v8 release notes](release-v8.md).

## General chunking

A full Core run includes [155 binary histories](general-chunking.md) in addition to the eight experiments in the manifest. [The grid checker](../tools/check_grid.py) compares every demand with an independent fresh traversal and each normalized history with [its counts and fingerprint](grid.json). See the [rollout plan](../V6-ROLLOUT.md).

Version 7 adds [12 n-ary hash trie histories](general-chunking.md#n-ary-hash-tries) to each full check. Together the two grids cover 167 histories and 4,831 demands. The v6 fixtures remain unchanged.

## The top-level caller in performance mode

`Here` stands for the external caller. In history mode, keep its edges so the history and its illustrations show which entries the caller named, read or forced. These edges complete the account of the execution.

In performance mode, perform those same operations **without recording edges from Here**. The caller has no recorded thunk body, so change propagation can never re-evaluate it. When a demand enters a thunk, record that thunk’s dependencies normally, including dependencies created by nested demands.

For example, suppose the caller forces T and T reads cell C. The history shows both actions. The performance graph keeps T’s `get` edge to C. Changing C signals that edge, and the next demand can repair T. A collector that needs to keep T reachable can track its identity separately from the reader index.

Disabling history output alone can leave caller edges in the live graph. [Report 015](https://adapton.github.io/adapton-reports/015/#here) discusses this distinction. This clarification leaves the v6 history fixtures and comparison rules unchanged.

## Drawing a demanded computation graph

This visual language is **informative and optional**. It helps people and agents share illustrations across implementations. It adds no events, serialization requirements, test conditions or version changes. An implementation need not draw a graph. The comparator ignores this guide and its illustrations.

For an interactive scene, follow [Rendering a DCG in 3D](dcg-3d.md). It extends the key below to volumes, spatial layers, selection and replay. The same action meanings apply in both views.

**Light mode**

![DCG key showing blue thunk circles, green cell squares, four actions in both signal states and a brown repair ring](dcg-key.svg)

**Dark mode**

![The same DCG key on a dark background with each action shown unsignaled and signaled](dcg-key-dark.svg)

The conventions build on Replayground and the [Hazel Report 098 drawings](https://matthewhammer.org/hazel/reports/098/). The same shapes work on a flat page.

| Object or state | Appearance |
| --- | --- |
| Thunk | Blue circle `#4488aa`. Hollow with a dashed outline if created but still lazy. |
| Cell | Green square `#55aa44`. An outer magenta square marks a changed cell.¹ |
| Signaled edge | Magenta `#f06ecb` on shaft and heads. Keep the shaft width, head count and filled or hollow shapes. |
| Thunk undergoing repair | Brown ring `#e6b775` outside its blue circle. |

¹ The outer square marks an edit in the illustration. Only edges carry signal states in the DCG.

| Action | Shaft | Heads at target | Color | Reading |
| --- | --- | --- | --- | --- |
| `get` | Thin (1.5) | One filled | Blue `#0088aa` | Read a cell |
| `force` | Thick (3.4) | One hollow | Blue `#0088aa` | Demand a thunk |
| `put` | Thin (1.5) | Two filled | Teal `#008877` | Name a cell or thunk |
| `putForce`² | Widest (6) | Filled, then hollow | Teal core (3) inside blue | Name and demand a thunk, as in memoization |

² `putForce` is a visual contraction of two consecutive actions, a `put` followed by a `force`. DCG edge lists record each action separately.

Draw from the actor to the node it acts on. Both heads of a double arrow point forward. Read the heads in that order from source to target. The filled teal head comes first and the hollow blue head sits nearest the target.

For example, if thunk T reads cell C, draw a thin single-headed arrow from T to C. Changing C may signal this edge. Keep the arrow pointing toward C. Signaling alone does not mean T ran again.

### For agents preparing an illustration

1. Choose the operation and instant being explained. Say whether the picture is a trace, a schematic, or a proposal. If a single figure spans two instants, label them.
2. For SVG, use the [shared Python shapes and markers](../tools/dcg_style.py) and [figure examples](../tools/dcg_figures.py). Give each SVG a page-unique prefix. Call `defs(prefix)` once, then `edge(prefix, x1, y1, x2, y2, kind, state)`, then `cell` and `thunk`. Widths above are in SVG user units. Scale the entire figure together.
3. Label the operation as well as showing color. Include the glyphs in use once in a key or explain them in the caption. State the effect in words for readers who cannot see the figure.
4. Keep container structure, order and edit instructions separate from DCG actions. A balanced tree link does not by itself imply a force. An empty position can have a real cell holding a neutral value.
5. Check labels and arrowheads on light and dark backgrounds and at phone width. Run `python3 tools/dcg_figures.py` to regenerate both versions of the key. The same shapes appear in [the sparse traversal report](../reports/006/index.html).

The guide can evolve independently of the agreement protocol. Source of the original glyphs — [Hazel reports’ dcg_style.py](https://github.com/matthewhammer/hazel-reports/blob/d41ba3efe5ea86bfab842c40ef1314c0d513ec04/tools/dcg_style.py).
