# Rendering a demanded computation graph in 3D

This guide extends the [2D DCG key](README.md#drawing-a-demanded-computation-graph). It is informative and optional. It adds no conformance tests, required APIs, history fields or renderer dependencies.

**A reader should be able to pick a result and trace it back to the computation that produced it.** Show the input, the actual dependencies and the demanded output together. Let the reader distinguish a stored pointer from an operation performed by a thunk.

## Explore the graphs in Report 029

Start with [What changes after one edit?](https://adapton.github.io/adapton-reports/029/#explore) Pick a workload, pause after removal and follow one dependency back to its input. After reinsertion, check whether the same site returns and which actions survived. Each replay links to its measurements and to the matching [OCaml listing and margin notes](https://adapton.github.io/adapton-reports/029/#appendix).

| Workload | Open a replay | What to follow |
| --- | --- | --- |
| Matrix multiplication | [Dense product](https://adapton.github.io/adapton-reports/029/#run-matrix) | Switch the edited input from A to B. Follow a tile’s two reads to see why the affected strip changes direction. |
| QuickHull | [Gaussian](https://adapton.github.io/adapton-reports/029/#run-gaussian) · [Uniform disk](https://adapton.github.io/adapton-reports/029/#run-disk) | Compare the pivot choices. Switch **Recording** to **Original · circle** to see how point coordinates anchor the recursion. |
| mergeSort | [First chunk](https://adapton.github.io/adapton-reports/029/#run-sort0) · [10%](https://adapton.github.io/adapton-reports/029/#run-sort10) · [25%](https://adapton.github.io/adapton-reports/029/#run-sort25) · [50%](https://adapton.github.io/adapton-reports/029/#run-sort50) · [Full](https://adapton.github.io/adapton-reports/029/#run-sort100) | Change the amount of output requested. Which producers does the demand reach? |
| Type checking | Single name [General](https://adapton.github.io/adapton-reports/029/#run-single-general) · [Bespoke](https://adapton.github.io/adapton-reports/029/#run-single-bespoke) <br> Eight names [General](https://adapton.github.io/adapton-reports/029/#run-general) · [Bespoke](https://adapton.github.io/adapton-reports/029/#run-bespoke) | Follow a binding through the environment trie, then compare the direct export in the Bespoke graph. |
| Quadtree | [Construction](https://adapton.github.io/adapton-reports/029/#run-quad) | Remove a point and watch a region collapse. Trace the writer that restores it. |
| List reversal | [Chunked list](https://adapton.github.io/adapton-reports/029/#run-reverse) | Compare a chunk that shrinks with one that disappears. Check the order of the two output streams. |

## Choose a root and an instant

Start at the benchmark’s output demand root after the initial answer. Identify the implementation, workload, input, chunk levels, root and checkpoint. Label a schematic, a recorded run and a proposed design distinctly. A more finely memoized teaching run has its own DCG, even if its answers agree with the benchmark.

- **Completed demand.** Follow the current ordered outgoing traces from the root. Draw a shared node once with all incoming edges. Distinguish lazy thunks, cached answers and cells. Show any external caller or unreachable historical context separately from root-reachable counts.
- **Live inspection.** Capture from the outer driver with an empty thunk stack and the engine quiescent. Read existing descriptors without forcing lazy results, installing dependencies or changing counters. Release the engine before laying out the immutable snapshot. A driver can use ordinary loops to inspect it.
- **Replay.** Reconstruct frames from recorded history in event order, including events with equal meta-time. Preserve complete node versions, edge IDs and action order. Replay can show a repair in progress without inspecting the live runtime inside a thunk. A final snapshot alone cannot establish allocation order or earlier signal states.

Treat scene objects as derived data. Keep a reference from every rendered action to its recorded edge or edges. Preserve the root, input reference, coordinate units, layout version and deterministic tie rules needed to recreate the scene. Supply missing geometry from the matching input or a documented companion capture. Label unavailable details as unknown.

## Choose an orientation from the data

Preserve the geometry that helps people recognize the input. Use a remaining axis to separate computational roles. Keep time on a separate control. Explain the camera’s starting position and label the direction of progression. The axis is a layout choice. An arrow always points from actor to target, even when a demand travels against that progression.

### Sequences and trees · front to back

Use the horizontal axis for sequence order and the vertical axis for tree height. Place successive structures at different depths. In [Fumola’s mergeSort scene](https://github.com/Adapton/fumola/blob/133a8e40dde2b47efa91badf9e583951f0449f77/fumola/examples/mergeSort/mergeSort.fumola#L82-L152), the input tree determines the spacing. Its height sets a depth interval. The reduction follows the tree and the lazy merge streams extend along depth in smaller steps.

| From the front | Placement and meaning |
| --- | --- |
| Source list, when present | Place the source in sequence order one interval in front of the input tree. |
| Conversion | Show the thunks that construct the tree halfway between the list and tree. Omit this stage for a tree supplied directly. |
| Input tree | Anchor the tree at zero depth. Place leaves in input order and preserve the recursive branching pattern. |
| Recursive sorts and streams | Place the child sorts behind the corresponding input subtrees. Keep the first producer aligned with its fork. Extend each chunk continuation farther back. Distinguish child putForce pairs from a tail put by one thunk and forced later by another. |
| Output tree, when demanded | Beyond the streams, place chunk leaves in sorted order and show the actual demand thunks and stored child pointers. Preserve occurrence identity across the change of order. |

[Report 023’s 23-item mergeSort](https://adapton.github.io/adapton-reports/023/#merge) extends that layout with the output demand tree. Start obliquely. A side view exposes depth intervals. A front view of an isolated tree exposes branching without depth overlap. Select an occurrence and compare its input leaf, intermediate chunks and output leaf before and after an edit. Treat matching contents and a retained cached result as separate observations.

[Report 025](https://adapton.github.io/adapton-reports/025/#merge) lets you follow two merge streams through an edit. Compare the point where the streams [rejoin](https://adapton.github.io/adapton-reports/025/#rejoin) with the first output chunk that changes.

### Spatial problems · bottom to top

For spatial algorithms use the problem’s own coordinates on the plane at height zero. Preserve distances and orientation with a documented uniform scale. Use height to separate computational roles. The following example is QuickHull.

| Layer | Placement | What to inspect |
| --- | --- | --- |
| Input structure | Put the binary input root at the lowest point. Raise children toward the plane. Center each parent over its ordered leaf span. | Show both children and the chunk leaves. Draw a fine membership line from each leaf to each member on the plane. Preserve input order even when random membership makes lines cross. |
| Domain | Draw the actual points, tiles or regions on the plane. | Keep stable anchors through edits. Highlight the edited item separately from its readers. |
| Recursive computation | Above the plane, give the primary call tree room. Put its root above its children, with terminal calls nearest the plane. | Emphasize recorded recursive `putForce` pairs. Keep other actions available. Preserve shared subcomputations and cross-links. |
| Intermediate output | Above the producers, arrange emitted values in traversal order. | Show actual cons cells, tail destinations and chunk boundaries where present. For packed values, draw slots inside their owner. |
| Output demand | Place the output leaves above the chunks they index. Raise internal branches toward the result root. Put the demand thunk highest. | Distinguish stored tree children from the thunks that build or demand them. Follow one leaf to the root. |

Use only layers the run has. If the input tree is an ordinary value, show it as structure with a separate key. If a producer uses a private stack, its frames are not memoized child thunks. When a node cannot sit over its spatial anchor and also preserve output order, connect the two positions with a guide. Do not duplicate the DCG node.

For a region-based layout, start at the [point plane in Report 024](https://adapton.github.io/adapton-reports/024/#points), then [read the layers from below](https://adapton.github.io/adapton-reports/024/#read). Look for [the four thunks above an empty quadrant](https://adapton.github.io/adapton-reports/024/#joins) and identify the join that needs them.

### Source code as a plane

In [Report 026](https://adapton.github.io/adapton-reports/026/#3d), select **3D mode**. Look down at the source text, then switch to the oblique view. Trace one name from its definition to the uses that depend on it. [Report 027’s gallery](https://adapton.github.io/adapton-reports/027/gallery.html#gallery) lets you compare what stays in place across edits.

## Carry the 2D key into depth

| Meaning | 3D treatment |
| --- | --- |
| Thunk | Blue sphere (`#4488aa`). Use a hollow, dashed silhouette for a lazy thunk. |
| Cell | Green cube (`#55aa44`). An outer magenta frame marks an edit annotation only. |
| `get` | Thin blue shaft, one filled head. |
| `force` | Thick blue shaft, one hollow head. |
| `put` | Thin teal shaft, two filled heads. |
| `putForce` | Widest shaft with a teal core and blue exterior. A filled teal head precedes a hollow blue head nearest the target. |
| Signaled action | Use magenta (`#f06ecb`) on shaft and heads. Preserve width, head count, fill and direction. |
| Repair | Brown ring (`#e6b775`) around the active thunk. Reserve a distinct treatment for selection. |

Use the [action colors and relative widths](README.md#drawing-a-demanded-computation-graph) from the shared key. Point from actor to target. Keep arrowheads clear of the target surface and readable when the camera rotates. A screen-facing outline can keep a hollow head open. Signaling does not reverse the arrow or prove that a thunk re-evaluated.

Contract only a consecutive put and force by the same actor on the same target in its trace. Preserve both IDs and their order in the inspector. Expand the pair if contraction would hide different states. Never infer a pair from common endpoints alone.

Give **stored pointers** a separate line style without action heads. Use lighter guides for membership, spatial alignment, chunk brackets and selection paths. Label these in the key. Exclude them from action totals. If the scene dims secondary edges, restore their direction and labels on selection.

## Follow one pivot

In [Report 023](https://adapton.github.io/adapton-reports/023/#prototype), [compare the two runs](https://adapton.github.io/adapton-reports/023/#reading), then open **Recursive DCG**, choose **Initial answer** and select **Find allocation** for pivot 4. The completed scene contains 148 reachable sites and 286 recorded action edges before visual contractions.

1. On the plane, locate point 4 and the segment from 0 to 23. Below it, follow the membership guide to the input chunk beginning at 3.
2. Select `solve-0-23`. Its put `#1039` allocates `cons-4` before the left recursion. The cons already refers to `tail-4`. A later call, `solve-4-3`, fills that destination with put `#1088`.
3. Read the list from left to right. The first seven slots are 0, 15, 9, 12, 8, 11, 4. The first pivot reserved occupies the seventh slot. Its output chunk begins at 12.
4. Follow the chunk leaf up the output tree. The highlighted path indicates containment. Inspect the action list separately to see which thunk read the tail.

Switch to **K2 event replay**. This run keeps recursive work inside chunk producers. Its history supports a different picture. Showing the teaching run’s recursive edges over K2 would misrepresent the benchmark.

## Make edits comparable

- Start with a readable oblique view. Offer orbit, top view, zoom, layer spacing and reset. Preserve the camera and selection across checkpoints when possible. Mark a missing selection as absent.
- Let readers toggle membership, pointers, actions and labels independently. Make the primary structure legible before adding secondary detail. Offer a text inspector with names, versions, actions, signal states and edge IDs.
- Keep unchanged sites stable. If layout changes follow from a changed split or output order, preserve identity across the move. Separate event playback from stepping through allocations on a completed graph.
- At large sizes, collapse by chunk, subtree or region. Report hidden site and edge counts and support expansion. Distinguish a filtered view from the full graph.
- For mergeSort, show input order, the recursive sorts, two incoming chunks and one open output chunk at a merge, then the final demand tree. For graph search, align occupancy, frontier work and cost information with board tiles. A rejected candidate can still have a recorded read.

## Animate one edit at a time

Use the [mergeSort movie](https://adapton.github.io/adapton-reports/023/#merge) as the default playback model. The [recursive QuickHull movie](https://adapton.github.io/adapton-reports/023/#quickhull-movie) shows two successive edits. Keep the same conventions across layouts and rendering libraries.

1. Begin at a completed demand. Keep the camera and surviving site positions stable. Let the viewer orbit, pause, change speed, scrub, step by one event and jump to significant checks. Allow a pause before the outer demand starts repair.
2. Advance in recorded order, even at equal meta-times. Keep the current event and edge IDs visible. Use mint for the current event, magenta for signaled actions and amber rings for open repair checks. Preserve direction. Allow additional signaling during repair.
3. Track nested forces and repair checks separately. A repair can choose re-evaluation and close its check before the body finishes. Removing an edge retires that action. A later action between the same endpoints may have a fresh identity.
4. After the final recorded event of **each** edit, verify that the outer demand returned and both stacks are empty. Add a distinct **settled frame**. Clear all active-event cues and replace the playback legend. Stepping back once should reveal the last real event. The extra frame belongs to the viewer and contributes no runtime events, counts or timing.
5. Compare the settled answer with the immediately preceding completed demand. Hold the diff long enough to inspect and allow a pause. In a removal and reinsertion pair, compare the reinsertion with the removed state.

### Settled frame key

[Report 023’s worked example](https://adapton.github.io/adapton-reports/023/#settled) shows how to read a completed repair. The [v8 checkpoint format](settled-v8.md) explains how to tell a changed value from a new version with the same result.

| Object | Meaning | Default appearance |
| --- | --- | --- |
| Untouched site | No recorded visit in the edit | Ordinary glyph without a ring |
| Visited, same value | Cell contents or cached thunk result compare equal | Violet ring (#cf9aff) |
| Visited, changed value | The stored value differs | Orange ring (#ff9865) |
| Cleaned action | A previously existing edge signaled and returned to alignment with the same ID | Dashed cyan (#5edaff) |
| New action | An edge first recorded during the edit survives in the final graph | Solid green (#8be78e) |
| Other retained action | No such transition | Subdued shaft |

Keep the action heads and node shapes. List the status in text on selection. Expand a putForce pair if its two actions have different statuses. Classify a fresh edge as new even if cleaned later in that edit. Removed edges are absent. Preserve identities across temporary disconnection. Mark reattachment and detachment separately with + and −. A retained ID reappearing in the traversal is not a new allocation.

Use the footprint visible in the history. A node event visits its site. An action visits the actor and target. Removing an action alone visits only its actor. Count sites and actions in the final reachable graph and label any additional context. Compare actual values using the runtime’s equality, with references compared as stored. A version change or re-execution alone cannot establish a value change. Show missing comparisons as unknown. A genuinely new site has no previous value and needs a separate first-appearance annotation.

## Review a rendering

Check a small deterministic input before scaling up. Compare the reachable site and action counts with the source before any grouping. Pick a shared child, a lazy thunk and a contracted arrow where available. Resolve their identities and actions against the record. Scrub through an edit, repair and undo. Confirm that obsolete edges disappear at the correct event and that reused work stays identifiable.

Check both themes, a narrow viewport and several camera angles. Explain the selected path in text. When live capture is available, compare runs with and without inspection for identical answers, histories, counts and subsequent repair behavior.

[Report 029 collection and players](https://github.com/Adapton/adapton-reports/tree/main/reports/029) · [Report 023 implementation and fixtures](https://github.com/Adapton/adapton-reports/tree/main/reports/023) · [Reflection and replay](https://adapton.github.io/adapton-reports/023/#reflection) · [Design patterns](https://adapton.github.io/adapton-reports/design-patterns/)
