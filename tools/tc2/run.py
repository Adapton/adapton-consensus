"""Run one benchmark in a temporary copy of the pinned port. See README.md."""
import subprocess as sp
import shlex
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
pins = dict(line.split() for line in (here / "pins").read_text().splitlines())
commands = {
    "hs": ["ghc -O2 -isrc -iapp app/Typecheck.hs -o bench-tc", "./bench-tc"],
    "rkt": ["racket private/typecheck.rkt"],
    "mo": ["python3 bench/main.py"],
    "ts": ["node src/typecheck.ts"],
    "py": ["python3 -m adapton.experiments"],
    "scala": ["scala-cli run src tests/Driver.scala --jvm system --server=false"],
    "swift": ["swift build -c release", ".build/release/Driver"],
    "jl": ["julia --project=. test/driver.jl"],
    "ex": ["elixir --erl '+S 2:2' -r lib/adapton.ex test/driver.exs"],
}
if len(sys.argv) != 2 or sys.argv[1] not in commands:
    sys.exit("run.py PORT   where PORT is one of " + ", ".join(commands))
port = sys.argv[1]
grid = sp.check_output([sys.executable, here / "grid.py"])
with tempfile.TemporaryDirectory() as directory:
    def run(*args, **kw):
        sp.run(args, cwd=directory, check=True, **kw)
    run("git", "init", "-q")
    run("git", "fetch", "--depth=1", f"https://github.com/Adapton/adapton-{port}.git", pins[port])
    run("git", "checkout", "--detach", "FETCH_HEAD")
    run("git", "apply", here / "patches" / (port + ".patch"))
    for cmd in commands[port][:-1]:
        run(*cmd.split(), stdout=sys.stderr)
    args = shlex.split(commands[port][-1])
    if port != "mo":
        run(*args, input=grid)
    else:
        # Use the measured version of each workload and restore grid order.
        result = {}
        for shape in (0,1):
            if shape:
                run("git", "apply", "-R", here / "patches/mo.patch")
                run("git", "apply", here / "patches/mo-unique.patch")
            lines = [line for line in grid.splitlines(True) if int(line.split()[2]) == shape]
            output = sp.check_output(args, cwd=directory, input=b"".join(lines))
            result[shape] = iter(output.splitlines(True))
        for line in grid.splitlines():
            for step in range(10):
                sys.stdout.buffer.write(next(result[int(line.split()[2])]))
