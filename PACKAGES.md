# Library registration and release queue

Checked December 21, 2026. Start with Rust, OCaml and Lean. Then check the existing Racket listing and prioritize Motoko for first publication. Fumola is outside this library queue. [Consensus membership](members.json) tracks agreement separately. A public package may still ship an older standard.

Check off a release after installing it in a clean project from its public source and running a small edit and re-demand. Record the public link, version or revision, and standard tested. Recheck ownership and name availability immediately before first publication. A missing listing is not a reservation.

## Core

- [ ] **1. Rust** · [adapton-rs on crates.io](https://crates.io/crates/adapton-rs) already lists 0.2.0. [0.3.0](https://github.com/Adapton/adapton-rs/pull/13) merged at `32a1d89` for v8. From a clean approved revision run `cargo publish --dry-run --locked`, then have an owner run `cargo publish --locked`. Verify `cargo add adapton-rs@0.3.0` and the docs.rs build.
- [ ] **2. OCaml** · [adapton on opam](https://opam.ocaml.org/packages/adapton/) lists 0.1.0. [0.3.0](https://github.com/Adapton/adapton-ml/pull/21) includes the intervening 0.2.0 work and v8. The [opam submission](https://github.com/ocaml/opam-repository/compare/master...matthewhammer:opam-repository:adapton-0.3.0) uses the source archive at `619c7ae` with SHA-256 and SHA-512 checksums. Check upstream review and indexing. Test `opam install adapton.0.3.0` in a fresh switch once indexed.
- [ ] **3. Lean** · [Reservoir](https://reservoir.lean-lang.org/inclusion-criteria) indexes eligible projects automatically. [adapton-lean](https://github.com/Adapton/adapton-lean) is public, non-forked, has an Apache-2.0 license and tracks a root Lake manifest. At this check GitHub showed 0 of the 2 stars required. Recheck indexing after eligibility. Meanwhile use the tested Lake dependency below.

Add this table to a consumer’s `lakefile.toml` with Lean 4.36.0. Run `lake update` and `lake build AdaptonLean`, then use `import AdaptonLean`.

```toml
[[require]]
name = "adapton-lean"
git = "https://github.com/Adapton/adapton-lean.git"
rev = "7c7cb274fb2e21f7a8daeae47b835368353d27c4"
```

## Existing non-Core listing

- [ ] **4. Racket** · [adapton-rkt](https://pkgs.racket-lang.org/package/adapton-rkt) tracks [main](https://github.com/Adapton/adapton-rkt), with [v8](https://github.com/Adapton/adapton-rkt/pull/8) merged at `89a70dc`. Keep this listing. Confirm `raco pkg install --auto adapton-rkt` and `(require adapton)` in a clean installation. Document the collection conflict with the older [Adapton](https://pkgs.racket-lang.org/package/Adapton) before recommending migration. Recheck the catalog build against this revision.

## First registrations

Motoko has reached v8. The remaining ports in this section currently record v7. Each repository already has a Git release tag. Check that the chosen tag matches the package contents and use a new version for changed code. The registry checks used the package names declared by the projects. Verify the intended release revision before labeling a package v8.

- [ ] **5. Motoko** · [adapton-mo](https://github.com/Adapton/adapton-mo) → [Mops](https://mops.one/). `mops info adapton` found no listing. [Package preparation](https://github.com/Adapton/adapton-mo/pull/8) and [v8](https://github.com/Adapton/adapton-mo/pull/9) merged. Use revision `4b98872` for v8. The existing [v0.1.0 tag](https://github.com/Adapton/adapton-mo/tree/v0.1.0) targets standard v4. Candidate 0.2.0 passed the Mops 3.9.0 dry run and a separate local consumer test. On the maintainer machine, check `mops user get-principal`. If needed, [import the intended identity locally](https://docs.mops.one/cli/mops-user-import). Run `mops publish --dry-run`, then `mops publish` as the chosen owner. In a clean project run `mops add adapton` and test `import A "mo:adapton";`.
- [ ] **6. TypeScript** · [adapton-ts](https://github.com/Adapton/adapton-ts) → [npm](https://www.npmjs.com/). Confirm rights to the `@adapton` scope, run `npm ci && npm test && npm pack --dry-run`, then publish `@adapton/core` with public access. Test both exported entry points.
- [ ] **7. Python** · [adapton-py](https://github.com/Adapton/adapton-py) → [PyPI](https://pypi.org/). Configure a publisher for `adapton-py`, build and check the sdist and wheel, then upload. Verify `import adapton` outside the checkout.
- [ ] **8. Haskell** · [adapton-hs](https://github.com/Adapton/adapton-hs) → [Hackage](https://hackage.haskell.org/). Confirm uploader access. Run `cabal check`, test the source distribution and review a candidate for `adapton-hs` before release.
- [ ] **9. Scala** · [adapton-scala](https://github.com/Adapton/adapton-scala) → [Maven Central](https://central.sonatype.com/). Verify the `io.github.adapton` namespace and signing setup, check the POM, sources and documentation, then test the published Scala 3 coordinate `io.github.adapton:adapton_3`.
- [ ] **10. Swift** · [adapton-swift](https://github.com/Adapton/adapton-swift) → [Swift Package Index](https://github.com/SwiftPackageIndex/PackageList). Check existing tags, test a semantic version through SwiftPM and submit the repository URL for discovery. Verify the `Adapton` product.
- [ ] **11. Julia** · [adapton-jl](https://github.com/Adapton/adapton-jl) → [General](https://github.com/JuliaRegistries/General). Preserve the Project.toml UUID, run package tests, request registration of `Adapton` through Registrator and follow the registry review. Verify `using Adapton`.
- [ ] **12. Elixir** · [adapton-ex](https://github.com/Adapton/adapton-ex) → [Hex](https://hex.pm/). Check ownership of `adapton`, run `mix test` and `mix hex.build`, inspect the archive and publish from the maintainer account. Verify the dependency in a fresh Mix project.
