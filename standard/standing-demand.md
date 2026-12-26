# Standing Demand and hybrid Adapton programs

This section defines vocabulary for graph construction and repair (GCAR).
It is informative. [Version 8](README.md#version-8) remains the conformance
baseline. A port can implement v8 without exposing a Standing API.

## Demand is a choice for each root

An **ordinary demand** asks for a value now. In ordinary Adapton a write
can signal affected traces without running their computations. A force
follows the dependencies needed to validate or re-evaluate the answer.

A **standing demand** is a continuing commitment to ask for a root at
each stabilization of its group. The client can establish this commitment
before an edit. The implementation can use it to schedule repair. The
commitment says when an answer is due. It leaves room to decide when to
start the work.

A **hybrid program** combines these policies in one demanded computation
graph (DCG). The same root can serve both. Placing a standing demand on
a root does not commit the client to demanding every computation that has
ever been reachable from that root. A guard can choose a different branch.

## Vocabulary for clients

| Term | Meaning |
| --- | --- |
| Root | A computation whose answer a client requests. |
| Group | A set of registrations with a common stabilization boundary. |
| Observer | A handle for one registration. Two observers can refer to the same root. |
| Batch | A sequence of edits to be reflected by the next stabilization. An ordinary force may intervene. |
| Stabilization | Bring the answers for the group's live registrations up to date with the edits so far. Unrelated ordinary work may remain pending. |
| Release | End one registration's future demand. Other registrations and ordinary clients can still demand the computation. |
| Standing region | A part of the graph maintained to serve standing demand. Its inputs, outputs and scheduling policy depend on its representation. |
| Export | A way for an ordinary client to depend on a region's result. A named thunk is one possible representation. |

## Example: a checker and a Problems panel

The editor registers the checker. The panel is an ordinary named thunk
that depends on the same answer. After an edit that changes a diagnostic,
consider these separate executions.

| Order after the edit | Who repairs the checker? | What does the panel see? |
| --- | --- | --- |
| Stabilize, then force the panel | The editor can repair the checker. The panel may still need to validate its own trace. | Current diagnostics. |
| Force the panel, then stabilize | The panel can repair the checker first. Stabilization can reuse the result. | The same diagnostics. |
| Release the sole observer, stabilize the empty group, then force the panel | The ordinary demand can still drive repair. | The same diagnostics. |

The example assumes no intervening writes, successful evaluation and a
shared checker with an ordinary demand path. Compare each answer with
fresh evaluation at that point. Different orders can have different
histories. A cached force does not tell us whether a registration is live.
Keep the editor commands when comparing registrations across ports.

## Scheduling is a separate choice

A group can demand ordinary roots whose dependencies are discovered as
they run. A loop with forward dependencies can use source order while
keeping ordinary reads inside each step. A **fixed region** can instead
preconnect jobs in an acyclic graph and process pending jobs by height.
These are different engineering choices. Standing demand alone implies
neither a fixed graph nor a height for every DCG node.

At a boundary, ask how an edit reaches a waiting reader and how a reader
gets a current answer if it runs first. For example, a region that owns
all its inputs can signal a clock read by an ordinary thunk. If the
region also reads outside computations, those dependencies need their
own tracking. A clock advanced only by owned writes misses such changes.

## Evidence and scope

The [three-port experiments](https://github.com/Adapton/adapton-consensus/pull/54)
compare ordered ordinary forces with observer operations in OCaml, Rust
and Lean. The [mixed checker](https://adapton.github.io/adapton-reports/036/#mixed)
exercises both demand orders and release. The
[fixed-region experiments](https://github.com/Adapton/adapton-ml/pull/85)
study a separate OCaml implementation choice.

This vocabulary introduces no new history events, checkpoint fields,
counts, API signatures or performance requirements. A future conformance
proposal needs to specify registration and read timing, ordering and
duplicate handles, failure and reset behavior, and how to compare
commands with histories and checkpoints through the
[Core agreement process](../WORKFLOW.md).
