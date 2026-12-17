#!/bin/sh
set -eu
cd "$(dirname "$0")"
lib=../../drivers/ocaml/_build/default/vendor/adapton-ml/src
ocamlopt -I "$lib/.adapton.objs/byte" -I "$lib/.adapton.objs/native" -I "$lib" "$lib/adapton.cmxa" sizes.ml -o sizes
./sizes >sizes.csv
