"""Experimental Standing histories for #58. Called by audit.py after v9."""
from collections import Counter
from random import Random
import subprocess

FIXED = """observe g active join
observe g other right-root
put left-input 4
release other
stabilize g
value active
put branch false
stabilize g
put left-input 8
stabilize g
value active
put branch true
force pick-input
stabilize g
value active
value other
release active
stabilize g""".splitlines()


def generate(seed, length=256):
    rng = Random(seed)
    live = []
    for i in range(length):
        group = rng.choice(['g', 'h'])
        root = rng.choice(['join', 'left-root', 'right-root', 'pick-input'])
        op = rng.randrange(9)
        if not live or (op == 0 and len(live) < 6):
            live.append(f'h{i}')
            yield f'observe {group} h{i} {root}'
        elif op == 1:
            yield 'release ' + live.pop(rng.randrange(len(live)))
        elif op == 2:
            yield 'value ' + rng.choice(live)
        elif op == 3:
            yield 'force ' + root
        elif op == 4:
            yield 'put branch ' + rng.choice(['true', 'false'])
        elif op < 7:
            yield 'put ' + rng.choice(['left-input', 'right-input']) + f' {rng.randrange(20)}'
        else:
            yield 'stabilize ' + group
    yield 'stabilize g'
    yield 'stabilize h'
    yield 'force join'


def oracle(commands):
    """Expand deliveries to ordinary demands and recompute from scalar inputs."""
    inputs = {'branch': 'true', 'left-input': '2', 'right-input': '2'}
    handles = {}
    explicit, answers, reads = [], [], []
    for command in commands:
        op, *args = command.split()
        demands = []
        if op == 'put':
            inputs[args[0]] = args[1]
            explicit.append(command)
        elif op == 'observe':
            group, token, root = args
            handles[token] = (group, root)
            demands = [root]
        elif op == 'release':
            del handles[args[0]]
        elif op == 'stabilize':
            demands = [r for g, r in handles.values() if g == args[0]]
        elif op == 'value':
            if args[0] in handles:
                demands = [handles[args[0]][1]]
            else:
                reads.append('released')
        elif op == 'force':
            demands = args
        else:
            raise ValueError(command)
        v = (int(inputs['left-input']) + 1 if inputs['branch'] == 'true'
             else 2 * int(inputs['right-input']))
        fresh = {'pick-input': v, 'left-root': v+1, 'right-root': 2*v, 'join': 3*v+1}
        for r in demands:
            explicit.append('force ' + r)
            answers.append(str(fresh[r]))
            if op in ('force', 'value'):
                reads.append(answers[-1])
    return explicit, answers, reads


def audit():
    from check import out, root, read, run, compare, ports, lean_ports
    cases = {f'fixed-{n}': FIXED[:n] for n in range(1, len(FIXED)+1)}
    for seed in (58, 89, 178):
        cases[f'seed-{seed}'] = list(generate(seed))
    paths = []
    expected = {}
    for label, cmds in cases.items():
        path = out / ('diamond-' + label)
        paths.append(path)
        path.write_text('\n'.join(cmds)+'\n')
        explicit, answers, reads = oracle(cmds)
        control = path.with_suffix('.control')
        run([*ports['ml'], '--diamond'], control, '\n'.join(explicit)+'\n')
        values, graph = read(control)
        assert values == answers, label
        expected[path] = reads, graph, counters(control)
        for port in ('ml', 'nativers'):
            run([*ports[port], '--diamond'], path.with_suffix('.'+port), path.read_text())
    subprocess.run([*lean_ports['nativelean'], '--diamond', *paths], cwd=root/'lean', check=True)
    for path in paths:
        reads, graph, counts = expected[path]
        for port in ('ml', 'nativers', 'nativelean'):
            result = path.with_suffix('.'+port)
            actual, history = read(result)
            assert actual == reads, (path, port, 'values')
            assert history == graph, (path, port, 'history')
            assert counters(result) == counts, (path, port, 'counts')
    # Repeat without history allocation, using the explicit force totals.
    perf = []
    for path in paths:
        copy = path.with_name('perf-' + path.name)
        copy.write_text(path.read_text())
        perf.append(copy)
        for port in ('ml', 'nativers'):
            run([*ports[port], '--diamond', '--counts'], copy.with_suffix('.'+port), copy.read_text())
    subprocess.run([*lean_ports['nativelean'], '--diamond', '--counts', *perf],
                   cwd=root/'lean', check=True)
    for path, copy in zip(paths, perf):
        reads, _, counts = expected[path]
        for port in ('ml', 'nativers', 'nativelean'):
            result = copy.with_suffix('.'+port)
            assert result.read_text().splitlines()[0].split() == reads, (path, port)
            assert counters(result) == counts, (path, port, 'direct counts')
            assert not compare.load_history(result).get('events')

    # Only the live join demands both paths. Its shared selector repairs once.
    def events(n):
        return compare.load_history(paths[n-1].with_suffix('.control'))['events']
    repaired = Counter(e['nodeId'][0] for e in events(5)[len(events(4)):]
                       if e['type'] == 'repairEnd' and e['outcome'] == 'reevaluated')
    assert repaired == Counter(['join','left-root','right-root','pick-input','x-arm']), repaired
    # The abandoned arm may be dirtied, but cannot force work in the live root.
    # One signal from the cell to x-arm, none from x-arm to the selector.
    assert expected[paths[8]][2][6] - expected[paths[7]][2][6] == 1
    before, after = (expected[paths[i-1]][2] for i in (9,10))
    assert after[2]-before[2] == 1 and after[4] == before[4] and after[9] == before[9]
    print('Diamond matched 18 prefixes and three 259-command histories.')


def counters(path):
    values = list(map(int, path.read_text().splitlines()[1].split()))
    assert len(values) == 10
    return values
