# Experimental ordinary observer agreement

This is a candidate for the smallest portable part of [Standing](https://adapton.github.io/adapton-reports/036/#readiness). It changes no registered experiment, version or history schema.

## Proposed contract

A group owns a list of registrations in insertion order. Observing first forces the root and registers it on success. Different handles may refer to the same root, even within a single group. Stabilization forces the live list in order, including duplicates. Reading a live handle forces the root immediately. Release removes only that registration and is idempotent. An ordinary force still works. Reading a released handle rejects without graph work and the session remains usable.

For a root evaluation failure, stop at the first error. Abandon the session and start with a fresh engine. No rollback, partial history, retry on the same engine or continued delivery to later roots is promised. This is a proposed client rule. The harness contains failures in separate processes. It does not install a new library exception handler. Restrict this experiment to editor operations on an unchanging list during delivery.

## Evidence

The two scripts in [observer.json](observer.json) use the same graph and reverse the root order. [observer.py](observer.py) generates expected demands and answers directly from the three current input values. The drivers implement the fixed graph and receive only commands. Changes to the graph require matching changes in all drivers.

- OCaml uses the experimental group from [adapton-ml #85](https://github.com/Adapton/adapton-ml/pull/85).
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

Keep this separate from the standard until the failure and lifetime rules are agreed, the experimental APIs cover the agreed fixtures, and the consensus workflow passes. The region builder, scheduling policy, imports and ordered loops are outside this experiment.
