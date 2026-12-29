# Standing v9 agreement

See the [v9 specification](../../standard/standing-v9.md) for the portable semantics.

## Portable contract

A group owns a list of registrations in insertion order. Observing first forces the root and registers it on success. Different handles may refer to the same root, even within a single group. Stabilization forces the live list in order, including duplicates. Reading a live handle forces the root immediately. Release removes only that registration and is idempotent. An ordinary force still works. Reading a released handle rejects without graph work and the session remains usable.

For a root evaluation failure, stop at the first error. Abandon the session and start with a fresh engine. No rollback, partial history, retry on the same engine or continued delivery to later roots is promised. The harness contains failures in separate processes. It does not install a new library exception handler. Restrict this experiment to editor operations on an unchanging list during delivery.

## Evidence

The two scripts in [observer.json](observer.json) use the same graph and reverse the root order. [observer.py](observer.py) generates expected demands and answers directly from the three current input values. The drivers implement the fixed graph and receive only commands. Changes to the graph require matching changes in all drivers.

- OCaml uses the group from [adapton-ml #85](https://github.com/Adapton/adapton-ml/pull/85).
- Rust uses [standing::Group](https://github.com/Adapton/adapton-rs/pull/26) and retains the vector driver as a control.
- Lean uses the [Standing editor](https://github.com/Adapton/adapton-lean/pull/15) over ListGraph. The earlier elaboration to an expression with explicit forces is the control. Successful reads are the list result. A unit value denotes a released handle.

For each of 72 prefixes, [check.py](check.py) starts from the initial graph, compares returned values and released-handle errors, and compares each history with an independent OCaml run of ordinary puts and explicit forces. The control checks every demanded value against fresh evaluation. We use the consensus normalizer and also compare edge statuses and checkpoint arrays. This baseline has no checkpoint or timed span. The additional passes below reuse its event positions.

The experiment also produces observer-out/observer-commands.json. Each script entry retains the fixture command, expected demands and error and adds the verified half-open range [eventBegin, eventEnd) in the ordinary event list. Initial graph construction precedes the first range. For empty ranges we also require unchanged nodes, edges, status and checkpoints. This auxiliary file belongs to the harness. It is not a new History format or an instrumented engine log.

A negative test observes an invalid root. Two more stabilize a valid root followed by two failing roots in either order. Each failing root attempts to force a different cell after a guard switches. We require the error for the first invalid target and then check a new clean session. No claim is made about the state left behind by the error.

## What settles, what runs, and what survives a failure

Run [audit.py](audit.py) from the repository root after building the drivers. It first runs check.py, then compares three additional passes on the native APIs.

1. Capture all ten direct counters in history and performance mode at every command prefix. Check cumulative totals against the explicit force control and subtract adjacent totals for per-command work.
2. Insert a checkpoint after each command that demanded a root. For a multi-root batch, only the last completed outer force is eligible. Compare root identity, previous event index for that root, event count and site rows sorted by identity. Verify that checkpoints leave ordinary history and counters unchanged.
3. Wrap each stabilization in its own span. Check both boundaries and all six recorded counters against the direct deltas. Keep span markers out of the checkpoint pass.

In addition to failed registration and two batch orders, exercise a failing value read and three invalid checkpoint requests (no demand, wrong root, duplicate). For each rejection, run a full clean script in a fresh engine session in the same process. Check answers, normalized graph history and direct totals. Rust requires unwinding for this probe. No in-place repair or retry of the failed engine is tested. Reading a released handle is separately tested as a recoverable operation.

The workflow retains observer-audit.json with per-command counters, checkpoints, span counts and the restart cases. These checks do not define partial failed histories, checkpoint callbacks inside a batch or runtime scheduling.

## Replay

See the [workflow](../../.github/workflows/observer.yml) for the exact temporary checkout layout and build commands. Run from the consensus repository root with the three pinned checkouts. Use Python 3 without optimization. The checker writes the raw prefix inputs, output values and histories under observer-out.

Run [mixed.py](mixed.py) to exercise a checker shared by an editor and ordinary panel. The workflow builds the OCaml and Rust programs with [build_mixed.py](build_mixed.py) and imports the Lean checker. The region builder, scheduling policy, imports and ordered loops are outside v9.

## Experimental interleavings for [#58](https://github.com/Adapton/adapton-consensus/issues/58)

The 72 v9 prefixes include ordinary root forces, branch changes and releases.
Of the five mixed schedules, early opens the panel before a batch and pause
releases before an edit. Neither directly forces the shared selector after
an edit and release. The audit appends two 19-command scripts in memory,
leaving the v9 fixture and standard unchanged. These are sequential editor
commands. No callback interrupts a stabilization.

Both roots read the same selector. One adds one and the other doubles it.
Register both, change the right input to 5, switch from left to right,
release one handle and force the selector directly. Repeat with the other
root kept live. The table gives the run keeping the addition root.

| Command | Result | Reevaluations | Repair checks |
|---|---|---:|---:|
| 6. Force selector | 5 | 1 | 1 |
| 8. Stabilize after rejecting a released read | live root computes 6 | 1 | 1 |
| 11. Stabilize after writing 9 to the inactive left input | still 6 | 0 | 0 |
| 13. Force selector after writing 7 on the right | 7 | 1 | 1 |
| 15. Stabilize after another write on the right, now 8 | live root computes 9 | 2 | 2 |
| 17. Force the released root directly | 16 | 1 | 1 |

The second right-hand write invalidates the selector again before delivery.
Releasing a handle stops delivery while leaving ordinary demand available.
The final stabilization has no live handles. Each order has 15 forces,
6 reevaluations and 6 repair checks including setup. The existing workflow
runs these cases through the same fresh oracle, explicit forces, history,
counter, checkpoint and span checks. See scripts 2 and 3 (zero-based) in
observer-out/observer-audit.json. This probes a changing cell dependency
shared by two roots. A dynamically replaced subtree or a reconverging
diamond would exercise additional graph shapes.

## Diamond and branch replacement

[diamond.py](diamond.py) runs automatically at the end of the audit. The
experimental `--diamond` flag selects this graph in the three replay drivers.

```text
left input  → x-arm (x+1) ─┐                 ┌→ left-root (+1) ─┐
                            ├→ pick-input ───┤                  ├→ join (+)
right input → y-arm (2y) ──┘       ↑         └→ right-root (×2) ┘
                                 branch
```

Arrows point from a dependency to its consumer. The selector forces only
the chosen arm. The graph switches between preallocated thunks, so this
test does not measure reclamation or allocation of new names.

1. Observe the join and the right root, change x from 2 to 4 and release
   the right observer. The join still needs that path. Stabilization
   changes the sum from 10 to 16. The event log must show one reevaluation
   each for x-arm, the selector, both roots and the join.
2. Switch to y and stabilize. The sum becomes 13. Changing x to 8 sends
   one signal to the abandoned x-arm. It stops there. The next batch
   reuses the join with zero repair checks and zero reevaluations.
3. Switch back, force the selector, then stabilize. The sum becomes 28.
   Reading the released handle rejects. Release the join and run an empty batch.

All 18 fixed prefixes run separately. Seeds 58, 89 and 178 each generate
256 editor operations across two groups, followed by two stabilizations
and a final ordinary join force. Each seeded trace runs as one session.
The workflow saves the exact command files. The fresh scalar oracle checks
the ordinary force expansion. Each native implementation must match the
visible reads and normalized history, plus all ten counter totals in
history and performance modes. For seeded runs these totals are checked
at the end of each session. These are correctness tests without timings.
