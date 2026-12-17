"""Recover consecutive versions from Git. The trace records source states, not keystrokes."""
import json,sys,subprocess,pathlib,re
repo=sys.argv[1]
def get(c,path):return subprocess.check_output(['git','-C',repo,'show',c+':'+path]).decode()
out=[]
for name,c,f in [('Flight','8bec3e1c9f289fc5c4e6a08a335898f4f1b92a93','world/rules/Fly.hz'),('Darkness','7a48b5126cb1adc4ba8340f3d023d7026f1d793f','world/draw/Dark.hz'),('Cat walk','7a192e5f8a04169e6f736120452b482504166bbd','world/step/LevelWalk.hz')]:
 def src(v):return 'module Scene = {\n'+get(v,f)+'\n} in 0'
 out.append(dict(name=name,commit=c,file=f,versions=[src(c+'^'),src(c)]))
c='dc4751e10b580e98f58d5226b8d3071190a434c1'
for name,f,pair in [('Petri','petri-net/rules/Rules.hz',['0','1']),('Aspects','astrology/rules/Aspects.hz',['360.','359.']),('Wind','world/rules/Wind.hz',['60.','61.'])]:
 out.append(dict(name=name,file=f,commit=c,versions=['module Scene = {\n'+get(c,f)+'\n} in 0'],pair=pair))
for name,s in [('Nested','let x = 1 in let f = fun y -> let x = y + 2 in x + y in f(x)'),('Pattern','let x = 1 in let f = fun ys -> case ys | [] => x | h :: t => h + 2 end in f([x])'),('Hole','let x = 1 in let b = x + in b'),('Capture','let x = 1 in let y = x + x in let x = 2 in let w = x + y in w')]:
 out.append(dict(name=name,versions=[s],pair=['1','3']))
trail=['ee81d04da10035aa6ff1c98815b92d7ae8d6bda9','af23ec381958ca85cb21fb79df1c44037fe6185f','b4376ea6117619f8cb01e5528575d776b292b5fc','7a192e5f8a04169e6f736120452b482504166bbd','3be07b57da6fb93a9bff23213c17eff3372cf7e7']
f='world/step/LevelWalk.hz'
out.append(dict(name='LevelWalk',file=f,history=trail,versions=['module Scene = {\n'+get(rev,f)+'\n} in 0' for rev in trail]))
for case in out:
 if case['name'] in ('Cat walk','LevelWalk'):
  def isolate(s):
   part=next(x for x in re.split(r'\n(?=let )',s) if x.startswith('let steer :'))
   return 'module Scene = {\n'+part.split('\n#')[0].rstrip().removesuffix(';')+'\n} in 0'
  case['versions']=list(map(isolate,case['versions']))
pathlib.Path('corpus.json').write_text(json.dumps(out))
# Expose the same per-function boundaries in the DCG and DefStatics.
common='petri-net/rules/Common.hz'
content=get(c,common).strip()
src=re.sub(r';(?=\s*(?:#[^#]*#\s*)?let )',' in',content)+' in fire'
pathlib.Path('functions.json').write_text(json.dumps([dict(name='Functions',file=common,commit=c,versions=[src],pair=['0','2'])]))
