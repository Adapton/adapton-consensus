# Standing Demand on ordinary roots · v9

A client can keep a root current at batch boundaries while another client
continues to demand it in the ordinary way. This version specifies the
observable behavior of that combination. See the [vocabulary](standing-demand.md)
and [release notes](release-v9.md).

## Reference semantics

Start with an empty ordered sequence of live registrations in each group.
Use ordinary named roots in one engine session. Perform these operations
in the editor, outside a running thunk. Do not mutate the registrations
during delivery. The operation names below are descriptive. Ports can
choose idiomatic types and names.

| Operation | Equivalent behavior |
| --- | --- |
| Create a group | Start a fresh, independent sequence. No force. |
| Observe a root | Force it now. After success append a distinct live registration for the root and return its handle. |
| Stabilize a group | Force each live registration in insertion order, including duplicates. An empty group performs no forces. |
| Read a live handle | Force its root now and return the answer, even between a write and stabilization. |
| Release a handle | Remove only its registration. Repeating release has no effect. Neither operation forces a root. |
| Read a released handle | Report the released condition without graph work. The session remains usable. |

Writes and explicit ordinary demands retain their previous meaning. A
registration does not force its root on every write. A force before
stabilization may already have repaired the root. Stabilization still
visits that registration. Releasing the final handle does not disable
ordinary demand or erase other clients' dependencies.

If a root fails during observation, reading or stabilization, report the
first failure in that order of execution. Stop the batch. Failed observation
does not return a live handle. Discard the failed session before resuming.
There is no requirement to roll back, retry or reproduce a partial failed
history. A new session starts with fresh state, counters and registrations.
Handles belong to their original session. Cross-session use and reentrant
operations are outside this contract.

## Agreement

Compare answers, histories and direct counts with the corresponding sequence
of ordinary forces. The [two command scripts](../experiments/standing/observer.json)
are part of v9. Keep the script alongside the normalized history. Release
and empty batches can have identical empty ranges of events. No registration
event or new edge action is added. A history alone need not reconstruct
the client's live handles.

The [replay](../experiments/standing/README.md) checks every prefix against
fresh answers and explicit demands. It compares normalized events, nodes,
edges and edge statuses across Core. In separate passes it checks all ten
[v8 counters](counts-v8.md), [settled checkpoints](settled-v8.md) after
the final completed outer force of a demanding command, and the six
counts in each stabilization span. Do not re-force to capture a checkpoint.
The command-to-event ranges are auxiliary test data. The replay also
checks ordered failures and clean-session recovery.

The [mixed replay](../experiments/standing/mixed.py) shares a checker with
an ordinary Problems panel, including early access and a pause in
observation. Different command orders may have different histories.
Compare like orders across implementations.

## Scope

The v8 fixtures and history schema still apply. Portability covers the
ordinary-root contract above. A port need not implement fixed regions,
a height queue, direct region readers, an ordered loop scheduler or any
particular performance target. An optimization to the portable operations
must preserve the required observations in each measurement mode.
