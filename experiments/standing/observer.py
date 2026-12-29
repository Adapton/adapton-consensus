"""Generate proposed group replays and fresh answers without a DCG."""
from pathlib import Path
import json

def replay(a,b,*,race=False):
    inputs={'branch':True,'left-input':2,'right-input':2}
    handles={}
    steps=[]
    def step(op,*args):
        forces=[]
        error=None
        if op=='observe':
            group,token,root=args
            assert token not in handles
            handles[token]=(group,root)
            forces=[root]
        elif op=='put':
            name,value=args
            assert name in inputs
            inputs[name]=value
        elif op=='stabilize':
            forces=[root for group,root in handles.values() if group==args[0]]
        elif op=='value':
            if args[0] in handles:
                forces=[handles[args[0]][1]]
            else:
                error='released'
        elif op=='release':
            handles.pop(args[0],None)
        elif op=='force':
            forces=[args[0]]
        else:
            raise ValueError(op)
        v=inputs['left-input' if inputs['branch'] else 'right-input']
        fresh={'pick-input':v,'left-root':v+1,'right-root':2*v}
        steps.append(dict(command=[op,*args],demands=[[root,fresh[root]] for root in forces],error=error))

    initial=inputs.copy()
    if race:
        step('observe','g','keep',a)
        step('observe','g','drop',b)
        step('put','right-input',5)
        step('put','branch',False)
        step('release','drop')
        step('force','pick-input')
        step('value','drop')
        step('stabilize','g')
        step('value','keep')
        # An inactive write should be invisible. Then dirty the new path
        # again between the interior force and the next stabilization.
        step('put','left-input',9)
        step('stabilize','g')
        step('put','right-input',7)
        step('force','pick-input')
        step('put','right-input',8)
        step('stabilize','g')
        step('value','keep')
        step('force',b)
        step('release','keep')
        step('stabilize','g')
        return dict(initial=initial,steps=steps)

    step('stabilize','g')
    step('observe','g','first',a)
    step('observe','g','second',b)
    step('observe','g','duplicate',a)
    step('observe','h','other',b)
    step('stabilize','g')
    step('put','left-input',4)
    step('put','left-input',2)
    step('put','branch',False)
    step('stabilize','g')
    step('value','first')
    step('value','second')
    step('put','left-input',9)
    step('stabilize','h')
    step('put','right-input',5)
    step('value','duplicate')
    step('force',b)
    step('stabilize','g')
    step('release','first')
    step('release','first')
    step('value','first')
    step('put','right-input',7)
    step('stabilize','g')
    step('release','second')
    step('release','duplicate')
    step('put','right-input',8)
    step('stabilize','g')
    step('stabilize','h')
    step('value','other')
    step('release','other')
    step('put','right-input',10)
    step('stabilize','h')
    step('force',a)
    step('observe','g','again',a)
    step('value','again')
    step('release','again')
    assert not handles
    assert steps[22]['demands']==[[b,14 if b=='right-root' else 8],[a,14 if a=='right-root' else 8]]
    return dict(initial=initial,steps=steps)

fixture=dict(status='experimental',definitions=[
    ['pick-input','if','branch','left-input','right-input'],
    ['left-root','add','pick-input',1],
    ['right-root','multiply','pick-input',2]],
    scripts=[replay('left-root','right-root'),replay('right-root','left-root')])
if __name__ == '__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(fixture,indent=2)+'\n')
