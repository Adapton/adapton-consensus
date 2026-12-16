# Workflow: keeping the implementations in consensus

This repository keeps the implementations of Adapton in agreement: the same history (events, node versions, edges) for
the same program, up to how each language shows values and thunk bodies. This document says who the members are, how
a change in one of them is caught, and how a change of semantics is agreed.

## Members: core and secondary

[`members.json`](members.json) lists the members in two groups.

**The core group** is [adapton-ml](https://github.com/Adapton/adapton-ml) (OCaml),
[adapton-rs](https://github.com/Adapton/adapton-rs) (Rust) and [adapton-lean](https://github.com/Adapton/adapton-lean)
(Lean 4). **A new version of the standard needs all three, and only these three:** it is adopted when every core member
reproduces it. Two are written for speed and one is a formalization, adapton-lean: Adapton's graphical semantics in
Lean 4, whose evaluator runs to give histories. It is an equal member, and its output is no more canonical than the
others'.

**The secondary members** are [Fumola](https://github.com/Adapton/fumola),
[adapton-hs](https://github.com/Adapton/adapton-hs) (Haskell), [adapton-rkt](https://github.com/Adapton/adapton-rkt)
(Racket) and [adapton-mo](https://github.com/Adapton/adapton-mo) (Motoko). **A secondary member follows when it can and
never holds a version back.** Each records the version of the standard it reproduces; one that is behind the current
version is **lagging**, and says so. Fumola is where Adapton's design is worked out, and it would be core if its checks
were faster. adapton-rkt and adapton-mo are work in progress.

- **Joining.** An implementation joins as a secondary member when it reproduces every experiment of the current
  standard and its repository has a `consensus` check.
- **Lagging.** After a version is adopted, a secondary member that has not followed keeps checking itself against the
  version it reproduces: its `consensus-ref` names that version's tag here (`v3`, `v4`, ...). It moves the tag forward
  in the pull request that catches it up, and `members.json` is updated here.
- **Changing groups** is Matthew's decision, recorded in [`HISTORY.md`](HISTORY.md).

**No implementation is canonical.** The standard is the history the core members have agreed on, kept here. Any
member can drift from it, and any member, core or secondary, can propose to change it. The Adapton recipe, which still
needs revisions, is out of scope for now.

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

A scheduled nightly run here, against the members' `main` branches, catches anything merged around the check.

## Situation 2: a new semantics

Any implementation can propose a change of semantics, for the others to adopt by analogous changes:

1. **The proposal.** The proposer opens a pull request here that updates the standard (made from its own output), with
   a description of the change in its HISTORY entry: what changes in the event logs, and why.
2. **The proposer's implementation.** Its pull request names the proposal (a one-line file, `consensus-ref`, naming
   the branch here), and its `consensus` check compares with the proposed standard instead of the current one. It
   passes; it does not merge yet.
3. **The count.** This repository's CI on the proposal shows which core members reproduce the proposed standard, and
   which secondary members do. The proposal merges only when all three core members do.
4. **The core members follow,** each with its own pull request naming the proposal, until all three reproduce it.
   Secondary members may follow at the same time; none is waited for.
5. **Together.** The proposal and the core members' pull requests merge together, with those of any secondary member
   that is ready; the standard's version goes up, and that commit is tagged (`v4`, ...). Until then every `main` keeps
   matching the previous standard. A secondary member that is not ready is lagging from then on (see Members).

   *Later, not yet:* for adapton-lean to agree to a change, its pull request will also redo its theorems about
   from-scratch consistency for the new semantics, as well as reproduce the proposed standard.

A proposal that the others cannot or should not follow is closed, with the reasons in its pull request; the proposer's
implementation pull request is then revised to agree, as in situation 1.

## Adding an experiment

An experiment enters the standard only when all three core members produce the same history for it, every output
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
| core and secondary members ([`members.json`](members.json)); this repository's CI decides by the core members and reports each secondary member as agreeing or lagging | in place ([HISTORY](HISTORY.md) entry 12) |
| a tag for each version of the standard (`v3`, `v4`, ...), for a lagging member's `consensus-ref` | in place from `v3` |
| adapton-hs, adapton-rkt and adapton-mo run by this repository's CI | to do: each has, or will have, its own `consensus` check first |
| the nightly run against the members' `main` branches | to do |
| a second experiment: type checking (`typecheck`), with a hash trie and a loop in each library | in place: standard version 2 ([HISTORY](HISTORY.md) entries 6 and 7) |
| a third experiment: the 500-element reallocation case (adapton-rs's `tests/repair_after_reallocation.rs`) | to do |

The `consensus-ref` file was first used for a change of driver rather than of semantics: when adapton-ml's library was
renamed `adapton`, its pull request checked against a branch here whose OCaml driver linked the new name, and both
merged together.
