// node --expose-gc run.js N trial capacity body
global.window=global
require(process.env.HAZEL_BUNDLE||'./study.js')
require('./blocks');require('./engine')
const [n,trial,cap,big]=process.argv.slice(2).map(Number)
const now=()=>performance.now(),heap=()=>process.memoryUsage().heapUsed
let seed=8107+trial,rand=k=>Math.floor((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296*k)
const program=Study.program(n/2,!!big),init=Study.rows(program),tail=Study.tail(program)
const extra=Array.from({length:160},(_,i)=>Study.rows(Study.parse('let '+(i%17===0?'a0':'v'+i)+' = '+(i+3)+' in 0'))[0])
let a=init.slice(),cursor=0
function syntax(){let e=tail;for(let i=a.length-1;i>=0;i--)e=Study.link(a[i],e);return e}
function clock(fn){let t=now();const value=fn();return [value,now()-t]}
function retained(){global.gc();return heap()}
let before=retained(),[eng,setup]=clock(()=>new Engine(cap,init,tail)),bytes=retained()-before
let [ds,base]=clock(()=>Study.calc(program,null)),baseBytes=retained()-before-bytes
eng.audit(a,Study.sums(ds))
let rows=[]
function step(kind,i,insert){
 let row=insert?extra[cursor++]:null
 if(insert)a.splice(i,0,row);else a.splice(i,1)
 let [e,syn]=clock(syntax),t=eng.tree
 if(t)t.work=t.moves=t.splits=t.merges=0
 let ta,td,tm=0,tq=0,tc=0,agg,suf,mid=Math.floor(a.length/2),reset,calls=Study.counts()[0],pending
 function repair(){
  let start=now();reset=eng.patch(i,row)
  if(t){
   let p=now();eng.repair(i);tc=now()-p
   agg=eng.root
   let q=now();suf=eng.suffix(mid);tq=now()-q
   let m=now();eng.materialize();tm=now()-m
  }
  ta=now()-start-tq
 }
 function warm(){[ds,td]=clock(()=>Study.calc(e,ds))}
 if((rows.length+trial)%2){warm();repair()}else{repair();warm()}
 let mem=heap(),cold=Study.sums(Study.calc(e,null))
 compare(Study.sums(ds),cold)
 eng.audit(a,cold)
 if(t){
  let result=Study.diagnostics(agg,cold[0]),sub=Study.diagnostics(suf,cold[mid])
  if(result!=='true,true,true,true'||sub!=='true,true,true,true')throw Error('aggregate '+[result,sub,kind,i])
 }
 rows.push([kind,i,+insert,+reset,syn,ta,td,tc,tm,tq,t?.work||0,t?.moves||0,t?.splits||0,t?.merges||0,t?eng.high+1:0,Study.counts()[0]-calls,mem].map(v=>typeof v==='number'?+v.toFixed(5):v))
}
let mid=n/2
for(let j=0;j<12;j++){let i=rand(n);step('random',i,true);step('random',i,false)}
for(let j=0;j<72;j++)step('burst',mid,true)
for(let j=0;j<72;j++)step('delete',mid,false)
if(a.some((r,i)=>r!==init[i]))throw Error('restore')
let end=retained()
console.log(JSON.stringify({n,trial,cap,big,setup,base,bytes,baseBytes,before,end,peak:process.resourceUsage().maxRSS,rows}))
