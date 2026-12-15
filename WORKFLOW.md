# Workflow: keeping the four implementations in consensus

This repository keeps [Fumola](https://github.com/Adapton/fumola), [adapton-rs](https://github.com/Adapton/adapton-rs),
[adapton-ml](https://github.com/Adapton/adapton-ml) and [adapton-lean](https://github.com/Adapton/adapton-lean) in
agreement: the same history (events, node versions, edges)
for the same program, up to how each language shows values and thunk bodies. This document says how a change in one
of them is caught, and how a change of semantics is agreed.

**No implementation is canonical.** The standard is the history all four have agreed on, kept here. Any
implementation can drift from it, and any implementation can propose to change it. adapton-lean is a formalization
(Adapton's graphical semantics in Lean 4, whose evaluator runs to give histories), and it is an equal member: it counts
as one of the four, and its output is no more canonical than the others'. The Adapton recipe, which still needs
revisions, is out of scope for now.

## The standard

For each experiment in [`experiments.json`](experiments.json), the standard is its agreed history, normalized as
[`tools/compare.py`](tools/compare.py) normalizes it: identities and shapes (node ids, edge ids, meta-times, event
kinds, traces, edge actions), with value and thunk-body text dropped. From version 3 it has three parts, all read
from that one history: the histories agree; where each timed span begins and ends in them agrees (`timeBegin` and
`timeEnd` events, so every implementation times the same spans); and what the engine counts within each span agrees
(puts, gets, forces, misses, re-evaluations and reuses, carried by its `timeEnd` event). adapton-lean defines both the
history and the counts from its derivation tree. In performance mode no history is logged; a span only reads the
clock, at the place the history it could have logged would show. The standard has a version number, and each
version has an entry in [`HISTORY.md`](HISTORY.md) saying what changed in the event logs and why. Version 1 is the
agreement of [HISTORY entry 3](HISTORY.md).

## Situation 1: an implementation drifts

A change to one implementation that changes its history, by accident or as a side effect, is caught before it reaches
that implementation's `main`:

1. Each implementation repository has a required CI check, `consensus`. It checks out this repository at the
   standard's current version, builds its driver against the pull request's own code, runs every experiment, and
   compares the result with the standard. (adapton-lean's check is still to do; see the table below.)
2. A pull request whose history differs fails that check. The report names the first differing item in each of the
   three parts, with the items around it.
3. The changed implementation agrees again before its pull request merges. The standard does not move.

A scheduled nightly run here, against all four `main` branches, catches anything merged around the check.

## Situation 2: a new semantics

Any implementation can propose a change of semantics, for the others to adopt by analogous changes:

1. **The proposal.** The proposer opens a pull request here that updates the standard (made from its own output), with
   a description of the change in its HISTORY entry: what changes in the event logs, and why.
2. **The proposer's implementation.** Its pull request names the proposal (a one-line file, `consensus-ref`, naming
   the branch here), and its `consensus` check compares with the proposed standard instead of the current one. It
   passes; it does not merge yet.
3. **The count.** This repository's CI on the proposal shows how many implementations reproduce the proposed standard:
   one of four at first. The proposal merges only at four of four.
4. **The others follow,** each with its own pull request naming the proposal, until all four reproduce it.
5. **Together.** The proposal and the four implementation pull requests merge together, and the standard's version
   goes up. Until then every `main` keeps matching the previous standard.

   *Later, not yet:* for adapton-lean to agree to a change, its pull request will also redo its theorems about
   from-scratch consistency for the new semantics, as well as reproduce the proposed standard.

A proposal that the others cannot or should not follow is closed, with the reasons in its pull request; the proposer's
implementation pull request is then revised to agree, as in situation 1.

## Adding an experiment

An experiment enters the standard only when all four implementations produce the same history for it, every output
right. Agreement covers only what the experiments run, so behavior the existing experiments never exercise can still
drift unnoticed: more experiments mean more of the semantics held in common.

## Versions of this repository

[`versions.json`](versions.json) pins each implementation to a commit, and each version of this repository bumps one or
more of them. Each time the experiments are redone, [`HISTORY.md`](HISTORY.md) gets an entry: what was pinned, what
was compared, and what happened.

## What exists today

| piece | status |
|---|---|
| the experiments, the four drivers, the comparison, this repository's CI on every push | in place |
| `versions.json` and `HISTORY.md` | in place |
| the standard committed as a file, with a version number (`standard/`, version 1) | in place |
| the `consensus` check in each implementation repository, and its `consensus-ref` file | in place for Fumola, adapton-rs and adapton-ml; to do for adapton-lean |
| the count of implementations reproducing a proposed standard, on a pull request here | to do |
| the nightly run against the four `main` branches | to do |
| a second experiment: type checking (`typecheck`), with a hash trie and a loop in each library | in place: standard version 2 ([HISTORY](HISTORY.md) entries 6 and 7) |
| a third experiment: the 500-element reallocation case (adapton-rs's `tests/repair_after_reallocation.rs`) | to do |

The `consensus-ref` file was first used for a change of driver rather than of semantics: when adapton-ml's library was
renamed `adapton`, its pull request checked against a branch here whose OCaml driver linked the new name, and both
merged together.
