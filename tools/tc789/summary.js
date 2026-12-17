// A cost curve for a single integer token changed in place. The changed
// binder keeps its ID. Constructing and validating edits is outside timing.
global.window=global;require(process.env.HAZEL_BUNDLE)
require('./blocks');require('./engine')
const [n,trial]=process.argv.slice(2).map(Number),now=()=>performance.now()
const e=Study.program(n/2,false),a=Study.rows(e),tail=Study.tail(e)
const positions=[0,2*Math.floor(n/4),n-2]
const edits=positions.map(i=>{
 let v=i/2,s=Study.segment('let a'+v+' = '+v+' in 0',false)
 let r=Study.rows(Study.term(s,false))[0]
 let u=Study.edit(s,''+v,''+(v+1000),false)
 if(!u)throw Error('token')
 let replacement=Study.rows(Study.term(u,false))[0]
 if(Study.id(r)!==Study.id(replacement))throw Error('identity')
 a[i]=r;return [r,replacement]
})
const eng=new Engine(16,a,tail),tr=eng.tree,rows=[]
for(let k=0;k<8;k++)for(let p of trial===1?[0,1,2]:[2,1,0]){
 const i=positions[p],r=edits[p][1-k%2];a[i]=r
 const calls=Study.counts()[0]
 tr.work=tr.moves=0
 let t=now()
 eng.patch(i,null);eng.patch(i,r);eng.repair(i)
 let d=now(),root=eng.root,suffix=eng.suffix(i)
 let q=now();eng.materialize();let m=now()
 let ct=Study.counts()[0]-calls
 let next=tail
 for(let j=n-1;j>=0;j--)next=Study.link(a[j],next)
 let ref=Study.sums(Study.calc(next,null))
 eng.audit(a,ref)
 for(let [b,j] of [[root,0],[suffix,i]]){
  let same=Study.diagnostics(b,ref[j])
  if(same!=='true,true,true,true')throw Error('diagnostics '+same)
 }
 rows.push({i,k,root:d-t,suffix:q-d,eager:m-q,joins:tr.work,sums:eng.high+1,calls:ct})
}
console.log(JSON.stringify({n,trial,rows}))
