"""Validate trial order and report medians. Durations in input are nanoseconds."""
import csv
from pathlib import Path
from statistics import median
from math import floor, inf

here = Path(__file__).resolve().parent
ports = dict(hs='Haskell', rkt='Racket', mo='Motoko', ts='TypeScript',
             py='Python', scala='Scala', swift='Swift', jl='Julia', ex='Elixir')
sizes = (100, 400, 1000, 5000)
levels = (0, 2, 4)

def crossing(b, r, initial, s):
    if r >= s:
        return inf
    return max(0, floor((b-initial)/(s-r))+1)

def analyze(path):
    cases = {}
    with open(path) as stream:
        rows = csv.reader(stream)
        for rep in range(4):
            for n in ((100,) if rep == 0 else sizes):
                for shape in (0, 1):
                    for k in levels:
                        key = (shape,n,k)
                        sequence = [(-1,'build')] + [
                            (i,op) for i in (0,n//4,n//2-1) for op in ('same','new','orig')]
                        times = []
                        for i, op in sequence:
                            lang,b,m,c,j,label,t,s = next(rows)
                            assert lang==path.stem and (int(b),int(m),int(c))==key
                            assert (int(j),label)==(i,op) and float(t)>0 and float(s)>0
                            times.append((float(t)/1e6,float(s)/1e6))
                        if rep:
                            build,initial = times[0]
                            repair,scratch = map(median,zip(*times[1:]))
                            cases.setdefault(key, []).append((build,repair,initial,scratch))
        assert next(rows,None) is None
    return summarize(cases)

def summarize(cases):
    result = {}
    for key,runs in cases.items():
        med = tuple(map(median,zip(*runs)))
        result[key] = (*med, crossing(*med), sum(r<s for _,r,_,s in runs))
    return result

if __name__ == '__main__':
    print("port,large,defs,k,build_ms,repair_ms,initial_plain_ms,plain_ms,edits,repair_wins")
    for lang in ports:
        for key,values in analyze(here / 'raw' / (lang+'.csv')).items():
            print(lang,*key,*values,sep=',')
