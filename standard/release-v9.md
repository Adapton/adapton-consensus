# Adapton standard v9

December 26, 2026 · [Consensus #54](https://github.com/Adapton/adapton-consensus/pull/54)

An editor can register the answer it needs after each batch. Other clients
can still force the same computation before or after the editor, or after
the editor releases its registration.

## What to implement

Follow the [ordinary-root contract](standing-v9.md). A list of live
registrations and ordinary forces is sufficient. Existing clients keep
their ordinary demand behavior. There are no new history variants or
checkpoint fields. Keep the editor commands if a viewer must explain the
lifetime of a registration.

## What to check

Run the inherited v8 suite and the [Standing replay](../experiments/standing/README.md).
The [workflow](../.github/workflows/observer.yml) uses the same three
[Core pins](../versions.json) as the inherited suite. The replay includes
two root orders, 72 command boundaries, 36 checkpoints, 18 stabilization
spans, failure and recovery cases, and two programs with five schedules
for the ordinary panel.

Secondary members keep their [recorded versions](../members.json) until
they reproduce v9. The [OCaml performance study](https://adapton.github.io/adapton-reports/036/)
explores additional scheduling and representation choices. Those measurements
are separate from agreement.
