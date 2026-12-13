# History

Each time the experiment is redone: the versions pinned, what was compared, and what happened. Newest first.

## 1. 2026-12-13: the first comparison

**Pinned:**
- Fumola `bff785e9ad`: Adapton/fumola#162, a `pokeNode` event, and signaling that counts a thunk's allocation;
- adapton-rs `6e3664a81d`: Adapton/adapton-rs#3, the history log, 0.1.5;
- adapton-ml `035a7c8d11`: Adapton/adapton-ml#1, the history log.

**Before this repository's first CI run, on the laptop (adapton-rs and adapton-ml only):**
- The first comparison found adapton-ml's history apart from adapton-rs's at event 291. Both had right outputs.
  - **Cause:** OCaml evaluates a function's arguments right to left. At a chunk boundary, adapton-ml made the rest's thunk before bumping the `chunkMerged` counter; Fumola's `chunkMerge` and adapton-rs bump first.
  - **Second difference,** at event 1,558, the same cause: `chunk_stream_tree` put its first leaf before forcing the rest.
- **Fixed in adapton-ml** (`035a7c8d11`). After the fix, adapton-rs and adapton-ml agree item for item: 20,677 events, 2,723 node versions and 10,587 edges, statuses included.

**Earlier, while building the history logs:**
- Fumola's rule that a put signals only when a get or a force reads the name made adapton-rs's sort lose an element.
  - **The case:** adapton-rs's `tests/repair_after_reallocation.rs`, 500 elements, K = 1, 42 kept removals.
  - **The cause:** a thunk's allocation edge must count as a reader too. That edge is the one ticket 1048's fix marks.
  - **Fixed in all three.** Whether Fumola itself lost an element on that sequence is not yet checked; a second experiment can run it.

**The three-way CI run:** pending (this commit).
