#!/bin/bash
# A dash skips a port when checking a single member.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=$(realpath "$3")
mkdir -p "$out"
if [ "$1" != - ]; then
  ml=$(realpath "$1")
  (cd "$ml" && dune build --root . --profile release src/adapton.cmxa)
  m="$ml/_build/default/src"
  cp "$here"/{clock.c,oracle.ml,driver.ml} "$out/"
  (cd "$out"
   ocamlopt oracle.ml -o oracle
   ocamlopt -I "$m/.adapton.objs/byte" -I "$m/.adapton.objs/native" -I "$m" -I +unix unix.cmxa "$m/adapton.cmxa" clock.c driver.ml -o ml)
fi
if [ "$2" != - ]; then
  rs=$(realpath "$2")
  mkdir -p "$out/src"
  cp "$here/driver.rs" "$out/src/main.rs"
  cat >"$out/Cargo.toml" <<TOML
[package]
name="views"
version="0.0.0"
edition="2021"
[dependencies]
adapton-rs={path="$rs"}
TOML
  (cd "$out" && cargo build --release)
fi
