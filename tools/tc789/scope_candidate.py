"""Optional experiment sketch, intentionally outside the agreement manifest."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from typecheck_ref import statics
A=('A','x',('int',1))
B=('B','x',('int',2))
C=('C','x',('bin','+',('var','x'),('int',1)))
Y=('Y','y',('bin','+',('var','x'),('var','x')))
Z=('Z','z',('var','x'))
def observe(program):
    codes=statics([(name,rhs) for _,name,rhs in program])
    env={};out=[]
    for i,((uid,name,rhs),code) in enumerate(zip(program,codes)):
        def uses(e):
            if e[0]=='var':return [e[1]]
            if e[0]=='bin':return uses(e[2])+uses(e[3])
            return []
        reads=[[x,env.get(x)] for x in uses(rhs)]
        for x,target in reads:
            assert target==next((k for k,y,_ in reversed(program[:i]) if y==x),None)
        out.append([uid,name,reads,code])
        env[name]=uid
    return out
def trace():
    p=[A,Y,Z]
    records=[]
    def demand(label):
        assert len(p)==len({x[0] for x in p})
        records.append({'after':label,'program':p[:],'expected':observe(p)})
    demand('initial')
    p.insert(1,B);demand('insert same-type shadow B before Y')
    p.insert(2,p.pop(1));demand('move B past Y')
    p[2]=('B','x',('float',1.5));demand('retype B')
    p.insert(3,C);demand('insert C reading the preceding x')
    p.pop(2);demand('delete B')
    p.pop(0);demand('delete A')
    p.insert(0,A);demand('restore A')
    p.pop(2);demand('delete C')
    p[0]=('A','u',A[2]);demand('change binder alone')
    p[0]=A;demand('restore spelling')
    assert records[0]['expected']==records[-1]['expected']
    assert records[0]['expected'][1][-1]==records[1]['expected'][2][-1]==0
    assert records[1]['expected'][2][2]==[['x','B'],['x','B']]
    assert records[2]['expected'][1][2]==[['x','A'],['x','A']]
    assert records[4]['expected'][3][-1]==1
    assert records[6]['expected'][0][-1]==2 and records[6]['expected'][1][2]==[['x',None]]
    assert records[9]['expected'][-1][-1]==301
    return records
if __name__=='__main__':
    out=Path(__file__).with_name('scope-candidate.json')
    s=json.dumps(trace(),indent=1)+'\n'
    if '--check' in sys.argv:assert s==out.read_text()
    else:out.write_text(s)
