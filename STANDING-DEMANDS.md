# Standing demands in Adapton

*Design sketch for discussion. No change to the current standard.*

[Report 034, *Who decides what runs again?*](https://adapton.github.io/adapton-reports/034/)
suggests a question. Adapton already walks from an edited entry toward its
readers while signaling. If the editor has promised to demand a particular
root, how much of the next repair could that walk start, or even finish?

## Let the editor declare the next demand

Borrow the idea of an observer from Jane Street Incremental. An editor
could register a **standing demand** on a named thunk before it edits the
graph. Registration establishes the initial answer. After each completed
edit, or at the end of an explicit batch, the editor can read the current
answer. Releasing the last observer removes that obligation. Ordinary
forces remain available throughout the rest of the graph.

The intent is continual re-demand of the affected computation. The root
stays fixed, but the forces needed to produce its answer may change.
A shared child can remain in demand after one observer leaves.

## Where the work might disappear

- [mergeSort](https://adapton.github.io/adapton-reports/034/#sort).
  Follow the edited chunk toward the root. In a fixed, pure merge tree
  the runtime could sort the affected leaf while propagating the edit.
  If the sorted run is equal, could it stop there, before signaling the
  next merge? If it differs, could that merge consume the settled run
  directly, avoiding another trip down the same path?
- [General type checking](https://adapton.github.io/adapton-reports/034/#general).
  A later declaration shadows the edited binding. An unchanged outgoing
  environment could spare the next use even a validation visit.
- [Bespoke type checking](https://adapton.github.io/adapton-reports/034/#bespoke).
  A direct export can avoid the route entirely. But removing a declaration
  can also make a previously unused fallback necessary. The old reader
  graph alone cannot tell us everything the next demand will need.

## Two experiments worth separating

1. **Schedule the existing repair.** During signaling, collect affected
   observed roots. At the boundary, force them in a specified order using
   ordinary trace repair. Compare with the editor issuing those same
   forces explicitly. This gives a reference for what the API means.
   Merely moving the work earlier may save little.
2. **Start repair during signaling.** Where dependencies are stable and
   computations are pure, settle children before their parents and stop
   at equal observations. Coalesce repeated writes and wait for all
   affected inputs of a join. Use ordinary ordered repair at a boundary
   where these assumptions no longer hold.

The hard case is [a dependency that changes direction](https://adapton.github.io/adapton-reports/034/#reversal-test).
Both X and Y can remain observed while Y stops reading X and X starts
reading Y. A guard read may invalidate an old force before it should be
followed. Similarly, a nested put can signal an observation already
checked. Knowing that the root is demanded does not authorize executing
every old dependency.

## What would establish a benefit?

Compare identical edits, batching and observations. Include switching
roots, shared readers, undo with and without an intervening demand, and
a later root that writes something an earlier root read. For that last
case, should the mode restrict writers, or promise only the specified
sequence of forces? Do not assume repeated forcing converges.

Charge registration, maintaining the observed region, signaling, repair
and delivery of the answer. Count visits avoided as well as bodies rerun.
Check returned values and independently observable publications. If the
shortcut changes logical traces, counts or checkpoints, describe that
difference explicitly before proposing any new standard mode.
