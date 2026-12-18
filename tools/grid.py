"""Compile bounded source programs to the same straight-line chunk bodies for every engine.
Registers describe computations, never expected values or a replay of recorded events.
"""
import json
from functools import lru_cache
from pathlib import Path
import scope_ref, typecheck_ref as tc

ROOT = Path(__file__).resolve().parents[1]
SCOPE = next(ex for ex in json.loads((ROOT/'experiments.json').read_text()) if ex['kind']=='scope')
N = 64

def _hash(s):
    mask = (1 << 64) - 1

    def rot(x, n):
        return ((x << n) | (x >> (64 - n))) & mask

    a, b, c, d = (
        0x736F6D6570736575,
        0x646F72616E646F6D,
        0x6C7967656E657261,
        0x7465646279746573,
    )

    def mix():
        nonlocal a, b, c, d
        a = (a + b) & mask
        b = rot(b, 13) ^ a
        a = rot(a, 32)
        c = (c + d) & mask
        d = rot(d, 16) ^ c
        a = (a + d) & mask
        d = rot(d, 21) ^ a
        c = (c + b) & mask
        b = rot(b, 17) ^ c
        c = rot(c, 32)

    data = s.encode()
    data += bytes(7 - len(data) % 8) + bytes([len(data) % 256])
    for i in range(0, len(data), 8):
        m = int.from_bytes(data[i : i + 8], "little")
        d ^= m
        mix()
        a ^= m
    c ^= 255
    for _ in range(3):
        mix()
    return a ^ b ^ c ^ d


# SipHash-1-3 from adapton-py/adapton/experiments.py. Only the top level limb
# controls these cuts. Keep distinct high thresholds on a 64-slot fixture.
def level(j):
    h = _hash('def-'+'ab'[j%2]+str(j//2)) >> 48
    return {16:6,32:9,48:7}.get(j,(h & -h).bit_length()-1 if h else 16)


def cases():
    for k in range(3):
        for b in range(3):
            yield f'identity-K{k}-B{b}', 'identity', k, 2-b, 11
    for shape in ['small','large']:
        for k in [0,2,4,6]:
            for b in [1,3,5,6]:
                yield f'leaf-{shape}-K{k}-B{b}', shape, k, 6-b, 31
        for k in [0,2,4]:
            yield f'legacy-{shape}-K{k}', shape, k, 5, 10
    # Union of the two reports' depth grids. Do not invent missing pairs.
    depth_pairs = {(k,d) for k in (0,3,5,7,9) for d in (0,3,5,7,9,11)}
    depth_pairs.update((k,d) for k in (0,3,6) for d in (0,3,6,9))
    for shape in ['large','shadow','scope']:
        for k,d in sorted(depth_pairs):
            yield f'depth-{shape}-K{k}-D{d}', shape, k, d, 31


@lru_cache(None)
def inputs(shape, demands):
    if shape=='identity':
        return [[None if tag=='0' else (int(tag),*scope_ref.source[tag][:3])
                 for tag in state] for state in SCOPE['states']],scope_ref.expected(SCOPE)
    def rename(x):
        return x[0]+str(int(x[1:])%4) if shape in ('shadow','scope') else x
    def expr(e):
        if e[0]=='var':
            return ('var',rename(e[1]))
        return tuple(expr(x) if isinstance(x,tuple) else x for x in e)
    defs = [(0,i+1,rename(x),expr(e)) for i,(x,e) in enumerate(tc.program(shape=='large',N//2))]
    states = [defs.copy()]
    for j in range(demands-1):
        i = [0,N//4,N//2-1][j//3] if demands==10 else (7919*(j//3)+17)%(N//2)
        name = rename(f'a{i}')
        body = tc.edit_exp(i,['same','new','orig'][j%3])
        if shape=='scope' and j%3==0:
            name,body = 'hidden',('int',i)
        defs[2*i] = (0,2*i+1,name,body)
        states.append(defs.copy())
    return states,[tc.statics([(x,e) for _,_,x,e in state]) for state in states]


def fanout_cases():
    for k in (0, 2):
        yield f'wide-2-identity-K{k}', 'identity', k, 2, 11
    for shape in ('large', 'scope'):
        for policy in ('2', '3', '6', 'global', 'local'):
            yield f'wide-{policy}-{shape}', shape, 2, 6, 31


def standard_cases():
    yield from cases()
    yield from fanout_cases()


def standard_fixtures():
    fixtures = {}
    for filename, count in [('grid.json', 155), ('fanout.json', 12)]:
        data = json.loads((ROOT/'standard'/filename).read_text())
        if len(data) != count or fixtures.keys() & data.keys():
            raise ValueError(f'invalid fixture set in {filename}')
        fixtures.update(data)
    return fixtures


def layout(depth, routes, policy, size):
    # Width is fixed across demands, even when the visible bindings change.
    widths = {}
    def plan(path, names):
        d = len(path)
        if d == depth:
            return
        if policy in ('global', 'local'):
            pop = size if policy == 'global' else len(names)
            width = next((w for w in range(1, 6) if pop <= 8**w), 6)
        else:
            width = int(policy)
        w = widths[path] = min(width, depth-d)
        groups = {}
        for x in names:
            groups.setdefault(routes[x][:d+w], []).append(x)
        for prefix, group in groups.items():
            plan(prefix, group)
    plan('', routes)
    return widths


class Body:
    def __init__(self):
        self.code = []
        self.pure = {}

    def op(self,op,*args):
        key = (op,*args)
        if op in ('G','W') or key not in self.pure:
            self.pure[key] = len(self.code)
            self.code.append(' '.join(map(str,key)))
        return self.pure[key]

    def nat(self,x):
        return self.op('N',x)

    def seq(self,fields):
        tail = self.nat(0)
        for x in reversed(fields):
            tail = self.op('P',x,tail)
        return tail

    def compile(self,defs,start,end,prev,tree,identity):
        op,n = self.op,self.nat
        # Each leaf is a fixed tuple of (binder, type) pairs in spelling order.
        # Absent bindings have ID zero and type Unknown.
        empty = op('P',n(0),n(3))
        cache,pending = {},{}
        def visit(path,keys,ptr=None,init=False):
            if not keys:
                return n(0)
            if not init and not any(x in pending for x in keys):
                return ptr
            old = None if init else read(path,ptr)
            if len(path)==depth:
                vals = []
                for x in keys:
                    vals.append(empty if init else pending[x] if x in pending else op('F',old))
                    if not init:
                        old = op('S',old)
                value = self.seq(vals)
            else:
                # Pair projections inside a wide node are pure. Only a
                # complete digit crosses a cell boundary.
                stop = len(path) + widths[path]
                def pack(prefix, group, reg):
                    if len(prefix) == stop:
                        return visit(prefix, group, reg, init)
                    return op('P', *(pack(prefix+bit,
                                         [x for x in group if routes[x][len(prefix)] == bit],
                                         None if init else op(side, reg))
                                     for bit,side in [('0','F'),('1','S')]))
                value = pack(path, keys, old)
            return op('W',f'node{start}_{path}',value)

        def read(path,ptr):
            if path not in cache:
                cache[path] = op('G',ptr)
            return cache[path]

        depth,routes,widths = tree
        if defs is None:
            return op('W','rootI',visit('',sorted(routes),init=True))
        root = op('G',op('R','root'+prev))
        def lookup(x):
            if x in pending:
                return pending[x]
            ptr,path = root,''
            while len(path) < depth:
                bits = routes[x][len(path):len(path)+widths[path]]
                ptr = read(path,ptr)
                for bit in bits:
                    ptr = op('F' if bit=='0' else 'S',ptr)
                path += bits
            leaf = read(path,ptr)
            for name in sorted(routes):
                if name==x:
                    return op('F',leaf)
                if routes[name]==path:
                    leaf = op('S',leaf)
            raise KeyError(x)

        def infer(e):
            kind = e[0]
            if kind in ('int','float'):
                # Include the literal in the thunk key even for same-type edits.
                op('N',int(e[1]*2))
                return n(int(kind=='float')),n(0)
            if kind=='var':
                binding = lookup(e[1])
                targets.append(op('F',binding))
                ty = op('S',binding)
                return ty,op('C',ty,n(3),n(1),n(0))
            if kind=='if':
                # All conditions are comparisons and both arms are arithmetic.
                _,a = infer(e[1])
                t,b = infer(e[2])
                _,c = infer(e[3])
                return t,op('A',a,op('A',b,c))
            assert kind in ('bin','gt')
            def errors(term):
                t,c = infer(term)
                extra = op('C',t,n(0),n(0),op('C',t,n(3),n(0),n(1)))
                return op('A',c,extra)
            return n(2 if kind=='gt' else 0),op('A',errors(e[-2]),errors(e[-1]))

        result = []
        for item in defs[start:end]:
            if item is None:
                result.extend([n(0)]*4)
                continue
            tag,uid,name,e = item
            targets = []
            ty,errors = infer(e)
            if identity:
                result.extend([n(tag),*(targets+[n(0),n(0)])[:2]])
            base = op('C',ty,n(0),n(0),op('C',ty,n(1),n(100),n(300)))
            result.append(op('A',base,errors))
            pending[name] = op('P',n(uid),ty)
        op('W',f'root{start}',visit('',sorted(routes),root))
        return self.seq(result)


def compile_case(case):
    name,shape,k,d,demands = case
    states,want = inputs(shape,demands)
    identity = shape=='identity'
    levels = [3,0,1,0,2,0] if identity else list(map(level,range(N)))
    cuts = [j for j,h in enumerate(levels) if j==0 or h>=k]+[len(levels)]
    keys = {item[2] for state in states for item in state if item}
    routes = {x:(format('xyzu'.index(x),'02b')[:d] if identity
                 else ''.join(str((_hash(x)>>i)&1) for i in range(d))) for x in keys}
    policy = name.split('-')[1] if name.startswith('wide-') else '1'
    widths = layout(d, routes, policy, len(states[0]))
    def body(state,start,end,prev):
        b = Body()
        result = b.compile(state,start,end,prev,(d,routes,widths),identity)
        return ' '.join([str(start),str(result),*b.code])
    lines = [body(None,'I',0,None)]
    for turn,state in enumerate(states):
        prev = 'I'
        for a,b in zip(cuts,cuts[1:]):
            if not turn or state[a:b]!=states[turn-1][a:b]:
                lines.append(body(state,a,b,prev))
            prev = str(a)
        lines.append('D '+' '.join(map(str,cuts[:-1])))
    return '\n'.join(lines)+'\n',want
