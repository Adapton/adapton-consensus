#!/bin/sh
set -eu
cd "$(dirname "$0")"
# Build new entry points from the same bodies used by the matched sweep.
sed 's@cat ../../../tools/tc10/compare.ml@cat ../../../tools/tc10/rename.ml@;s@/compare-bench@/rename-ml@' compare.sh >.ml-build
sed 's@cat ../../../tools/tc10/chunk.rs@sed "/^fn main/,$ d" ../../../tools/tc10/chunk.rs >>"$file"\ncat ../../../tools/tc10/rename.rs@;s@/rust-bench@/rename-rs@' rust.sh >.rs-build
trap 'rm -f .ml-build .rs-build' EXIT
sh .ml-build
sh .rs-build
