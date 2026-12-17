// Stable row handles and per-spelling histories shared by both traversals.
// History buckets are sets; recompute predecessor only for the edited name.
class Engine {
 constructor(cap,init,tail){
  Study.reset();this.empty=Study.empty();this.cap=cap;this.tail=tail
  this.dict=new Map();this.dirty=new Set();this.changed=new Set();this.rebuilds=0
  this.end=this.row(null);this.end.pos=Infinity
  if(cap)this.tree=new Blocks(cap,Study.join)
  else this.grid=Array(init.length*2).fill(null)
  init.forEach((r,i)=>this.place(i,this.row(r),true))
  this.index(this.end,true)
  this.dict.forEach((_,x)=>this.resolve(x))
  if(!cap)this.startSparse()
  else {this.repair(0);this.materialize()}
 }
 row(raw){
  let d=raw?Study.rhs(raw):this.tail
  return {raw,d,id:raw?Study.id(raw):'',name:raw?Study.name(raw):null,reads:Study.vars(d),targets:new Map(),users:new Set()}
 }
 rank(r){return r===this.end?Infinity:this.cap?this.tree.rank(r):r.pos}
 bucket(x){if(!this.dict.has(x))this.dict.set(x,{read:new Set(),write:new Set()});return this.dict.get(x)}
 index(r,add){
  let op=add?'add':'delete'
  if(r.raw){this.bucket(r.name).write[op](r);this.changed.add(r.name)}
  for(let x of r.reads){this.bucket(x).read[op](r);if(add)this.changed.add(x);else r.targets.get(x)?.users.delete(r)}
  if(add)this.dirty.add(r);else this.dirty.delete(r)
 }
 resolve(x){
  let b=this.bucket(x)
  for(let r of b.read){
   let prev=null,p=-1,i=this.rank(r)
   for(let w of b.write){let j=this.rank(w);if(j<i&&j>p){p=j;prev=w}}
   if(r.targets.get(x)!==prev){
    r.targets.get(x)?.users.delete(r);prev?.users.add(r);r.targets.set(x,prev)
    Study.route(r.d,x,prev?.id||'');this.dirty.add(r)
   }
  }
 }
 place(i,r,initial){
  if(this.cap)this.tree.change(i,r)
  else{r.pos=2*i;this.grid[r.pos]=r}
  this.index(r,true)
 }
 startSparse(){this.sp=Study.sparse(this.grid.map(r=>r?.raw||null),this.tail);this.dirty.clear();this.changed.clear()}
 patch(i,raw){
  this.changed.clear();let r=raw?this.row(raw):null,old=null,reset=false
  if(this.cap){
   if(!r){old=this.tree.at(i);this.index(old,false);Study.clear(old.sum)}
   this.tree.change(i,r)
  }else{
   let j=0,k=0
   while(j<this.grid.length&&k<i){if(this.grid[j])k++;j++}
   if(r){
    if(j===this.grid.length||this.grid[j]){
     // Overflow policy: re-space all live positions and rebuild the sparse graph.
     let a=this.grid.filter(Boolean);a.splice(i,0,r);this.grid=Array(a.length*2).fill(null)
     a.forEach((v,p)=>{v.pos=p*2;this.grid[v.pos]=v});reset=true;this.rebuilds++
    }else{r.pos=j;this.grid[j]=r}
   }else{
    while(!this.grid[j])j++
    old=this.grid[j];this.index(old,false);this.grid[j]=null
   }
   if(!reset)this.sp.patch(j,raw)
  }
  if(r)this.index(r,true)
  if(reset){
   Study.reset();this.empty=Study.empty()
   for(let {read} of this.dict.values())for(let q of read)q.targets.clear()
   this.dict.forEach((_,x)=>this.resolve(x));this.startSparse()
  }else{
   this.changed.forEach(x=>this.resolve(x))
   if(!this.cap){this.sp.run();this.dirty.clear()}
  }
  return reset
 }
 repair(i){
  let t=this.tree
  if(!t)return
  let high=Math.min(t.root.size,i+1),initial=!this.end.it
  while(this.dirty.size){
   let r,lo=Infinity
   if(initial)r=this.dirty.values().next().value,lo=this.rank(r);else for(let q of this.dirty){let j=this.rank(q);if(!r||j<lo){lo=j;r=q}}
   this.dirty.delete(r)
   let it=r.raw?Study.analyze(this.empty,r.raw):Study.tailItem(this.empty,this.tail)
   if(it===r.it)continue
   r.it=it;r.val=Study.leaf(it)
   if(r.raw)t.mark(r)
   high=Math.max(high,Math.min(t.root.size,lo))
   for(let q of r.users)this.dirty.add(q)
  }
  this.high=high
  this.root=Study.join(t.reduce(),this.end.val)
 }
 suffix(i){return i===this.tree.root.size?this.end.val:Study.join(this.tree.suffix(i),this.end.val)}
 materialize(){
  let t=this.tree,n=t.root.size
  for(let j=this.high;j>=0;j--){
   let r=j===n?this.end:t.at(j),p=j?t.at(j-1).it:null
   if(r.sum)Study.clear(r.sum)
   r.sum=Study.summarize(r.it,p,j===n?null:j+1===n?this.end.sum:t.at(j+1).sum)
  }
 }
 audit(ref,cold){
  let env=new Map()
  let rows=this.cap?ref.map((_,i)=>this.tree.at(i)):this.grid.filter(Boolean)
  if(this.cap)this.tree.audit(rows)
  if(ref.length!==rows.length||rows.some((x,j)=>x.raw!==ref[j]))throw Error('identity')
  for(let r of [...rows,this.end]){
   for(let x of r.reads)if(r.targets.get(x)!==(env.get(x)||null))throw Error('lookup')
   if(r.raw)env.set(r.name,r)
  }
  let sums=this.cap?[...rows,this.end].map(r=>r.sum):this.sp.sums()
  compare(sums,cold)
 }
}
function compare(a,b){
 if(a.length!==b.length)throw Error('length '+a.length+' '+b.length)
 for(let i=0;i<a.length;i++)if(!Study.same(a[i],b[i]))throw Error('summary '+i)
 if(!Study.elab(a[0],b[0]))throw Error('elaboration')
}
globalThis.Engine=Engine;globalThis.compare=compare
