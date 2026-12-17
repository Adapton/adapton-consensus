# Adapton standard

The version in [VERSION](VERSION) and the JSON histories in this directory are the conformance fixtures. See [the experiments](../README.md#the-experiments) and [the agreement process](../WORKFLOW.md).

## Drawing a demanded computation graph

This visual language is **informative and optional**. It helps people and agents share illustrations across implementations. It adds no events, serialization requirements, test conditions or version changes. An implementation need not draw a graph. The comparator ignores this guide and its SVG.

![DCG key showing blue thunk circles, green cell squares, four action arrows, a magenta signal and a brown repair ring](dcg-key.svg)

The conventions come from Replayground and the [Hazel Report 098 drawings](https://matthewhammer.org/hazel/reports/098/). The same shapes work on a flat page.

| Object or state | Appearance |
| --- | --- |
| Thunk | Blue circle `#4488aa`. Hollow with a dashed outline if created but still lazy. |
| Cell | Green square `#55aa44`. A changed cell has an outer magenta square. |
| Signaled edge | Magenta `#f06ecb` on shaft and heads. Keep the action's head count and thickness. |
| Thunk undergoing repair | Brown ring `#e6b775` outside its blue circle. |

| Action | Shaft | Heads at target | Color | Reading |
| --- | --- | --- | --- | --- |
| `get` | Thin | One | Blue `#0088aa` | Read a cell |
| `force` | Thick | One | Blue `#0088aa` | Demand a thunk |
| `put` | Thin | Two | Teal `#008877` | Create or update a named node |
| `putForce` | Thick | Two | Grey `#aaaaaa` | Name and demand a thunk, as in memoization |

Draw from the actor to the node it acts on. Both heads point forward at the target. For example, if thunk T reads cell C, draw a thin single-headed arrow from T to C. Changing C may signal this edge. Keep the arrow pointing toward C. Signaling alone does not mean T ran again.

### For agents preparing an illustration

1. Choose the operation and instant being explained. Say whether the picture is a trace, a schematic, or a proposal. If a single figure spans two instants, label them.
2. Use the [shared Python shapes and markers](../tools/dcg_style.py) and [figure examples](../tools/dcg_figures.py). Give each SVG a page-unique prefix. Call `defs(prefix)` once, then `edge(prefix, x1, y1, x2, y2, kind, state)`, then `cell` and `thunk`. The helper uses 1.5 and 3.4 unit strokes. Scale the entire figure together.
3. Label the operation as well as showing color. Include the glyphs in use once in a key or explain them in the caption. State the effect in words for readers who cannot see the figure.
4. Keep container structure, order and edit instructions separate from DCG actions. A balanced tree link does not by itself imply a force. An empty position can have a real cell holding a neutral value.
5. Check labels and arrowheads on light and dark backgrounds and at phone width. Run `python3 tools/dcg_figures.py` to regenerate the standalone key. The same shapes appear in [the sparse traversal report](../reports/006/index.html).

The guide can evolve independently of the agreement protocol. Source of the original glyphs — [Hazel reports’ dcg_style.py](https://github.com/matthewhammer/hazel-reports/blob/d41ba3efe5ea86bfab842c40ef1314c0d513ec04/tools/dcg_style.py).
