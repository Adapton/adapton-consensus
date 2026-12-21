#!/bin/sh
set -eu
cd "$(dirname "$0")/../../impl/adapton-rs/experiments"
file=src/bin/chunkstudy.rs
test ! -e "$file"
trap 'rm -f "$file"' EXIT
echo '#![allow(dead_code)]' >"$file"
sed '/^enum Study/,$d;s/put(\&errors_cell(x), errs);/put(\&errors_cell(x), 100 * ty_code(t) + errs);/' src/bin/typecheck.rs >>"$file"
cat ../../../tools/tc10/chunk.rs >>"$file"
cargo build --locked --release --bin chunkstudy
install -m 755 target/release/chunkstudy ../../../tools/tc10/rust-bench
