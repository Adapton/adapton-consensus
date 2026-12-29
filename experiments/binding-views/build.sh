#!/bin/bash
set -eu
cd "$(dirname "$0")"
ml=$(realpath "$1")
rs=$(realpath "$2")
out=$(realpath "$3")
mkdir -p "$out/src"
(cd "$ml" && dune build --profile release src/adapton.cmxa)
m="$ml/_build/default/src"
cp clock.c oracle.ml driver.ml "$out/"
cp driver.rs "$out/src/main.rs"
cd "$out"
ocamlopt oracle.ml -o oracle
ocamlopt -I "$m/.adapton.objs/byte" -I "$m/.adapton.objs/native" -I "$m" -I +unix unix.cmxa "$m/adapton.cmxa" clock.c driver.ml -o ml
cat >Cargo.toml <<TOML
[package]
name="views"
version="0.0.0"
edition="2021"
[dependencies]
adapton-rs={path="$rs"}
TOML
cargo build --release
