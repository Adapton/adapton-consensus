#!/bin/sh
set -eu
cd "$(dirname "$0")/../../impl/adapton-ml/experiments"
test ! -e chunkstudy.ml
trap 'rm -f chunkstudy.ml; cp "$save" dune; rm "$save"' EXIT
save=$(mktemp)
cp dune "$save"
# Reuse the pinned checker, syntax, baseline and fresh oracle. Make its one
# output cell carry the complete code so both layouts materialize equal results.
sed '/^let out r =/,/^let binding x /{ /^let binding x /!d; }; /^let study /,$d;s/(Symbol.text x))) errs;/(Symbol.text x))) (100 * ty_code t + errs);/' typecheck.ml >chunkstudy.ml
sed "/^let build defs k =/,$ d" ../../../tools/tc10/chunk.ml >>chunkstudy.ml
echo "let _ = setup,edit,refine" >>chunkstudy.ml
cat ../../../tools/tc10/compare.ml >>chunkstudy.ml
echo '(executable (name chunkstudy) (modules chunkstudy) (libraries adapton unix))' >>dune
dune build ./chunkstudy.exe
install -m 755 ../_build/default/experiments/chunkstudy.exe ../../../tools/tc10/compare-bench
