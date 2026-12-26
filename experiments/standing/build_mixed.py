"""Build from the consensus checker sources, stopping before the editor driver."""
from pathlib import Path

here=Path(__file__).parent
for src,end,dest in [('drivers/ocaml/typecheck.ml','type run =','ml/replay/mixed.ml'),
                     ('drivers/rust/src/bin/typecheck.rs','struct Run {','rs/examples/mixed.rs')]:
    code=Path(src).read_text()
    assert code.count(end)==1
    checker=code.split(end)[0].replace('use std::rc::Rc;','')
    Path(dest).write_text(checker+'\n'+(here/Path(dest).name).read_text())
