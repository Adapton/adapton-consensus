// A counted AVL tree. Leaves are editable blocks. Parent pointers give a
// stable order comparison for history entries even when blocks split.
class Blocks {
 constructor(cap,join){this.cap=cap;this.join=join;this.serial=0;this.root=this.leaf([]);this.splits=this.merges=this.moves=this.work=0}
 leaf(a){return this.fix({a,id:++this.serial})}
 fix(n){
  n.dirty=true
  if(n.a){ n.h=1;n.size=n.a.length;n.a.forEach((r,i)=>{if(r.block!==n||r.off!==i)this.moves++;r.block=n;r.off=i}) }
  else {n.l.parent=n.r.parent=n;n.h=1+Math.max(n.l.h,n.r.h);n.size=n.l.size+n.r.size}
  return n
 }
 rot(n,k){let o=k==='l'?'r':'l',p=n[k];n[k]=p[o];p[o]=this.fix(n);return this.fix(p)}
 balance(n){
  this.fix(n)
  for(let [k,o] of [['l','r'],['r','l']])if(n[k].h>n[o].h+1){
   if(n[k][o].h>n[k][k].h)n[k]=this.rot(n[k],o)
   return this.rot(n,k)
  }
  return n
 }
 change(i,row){
  let edit=(n,j)=>{
   if(n.a){
    n.a.splice(j,row?0:1,...(row?[row]:[]))
    if(!n.a.length)return null
    if(n.a.length<=this.cap)return this.fix(n)
    this.splits++
    let r=this.leaf(n.a.splice(this.cap/2))
    return this.fix({l:this.fix(n),r})
   }
   if(j<n.l.size)n.l=edit(n.l,j)
   else n.r=edit(n.r,j-n.l.size)
   if(!n.l||!n.r){this.merges++;return n.l||n.r}
   if(!row&&n.l.a&&n.r.a&&n.l.size+n.r.size<=this.cap){
    this.merges++;n.l.a.push(...n.r.a);return this.fix(n.l)
   }
   return this.balance(n)
  }
  this.root=edit(this.root,i)||this.leaf([]);this.root.parent=null
 }
 rank(r){let i=r.off,n=r.block;while(n.parent){if(n===n.parent.r)i+=n.parent.l.size;n=n.parent}return i}
 at(i){let n=this.root;while(!n.a){if(i<n.l.size)n=n.l;else{i-=n.l.size;n=n.r}}return n.a[i]}
 mark(r){for(let n=r.block;n;n=n.parent)n.dirty=true}
 reduce(n=this.root){
  if(n.dirty){
   if(n.a){n.val=n.a[0].val;for(let j=1;j<n.a.length;j++){n.val=this.join(n.val,n.a[j].val);this.work++}}
   else {n.val=this.join(this.reduce(n.l),this.reduce(n.r));this.work++}
   n.dirty=false
  }
  return n.val
 }
 suffix(i,n=this.root){
  if(!i)return this.reduce(n)
  if(n.a)return n.a.slice(i).map(r=>r.val).reduce((a,b)=>this.join(a,b))
  return i>=n.l.size?this.suffix(i-n.l.size,n.r):this.join(this.suffix(i,n.l),this.reduce(n.r))
 }
 audit(ref){
  let visit=n=>{
   if(n.a){if(n.a.length>this.cap||n.size!==n.a.length||(!n.size&&n!==this.root))throw Error('occupancy');return}
   if(Math.abs(n.l.h-n.r.h)>1||n.size!==n.l.size+n.r.size||n.l.parent!==n||n.r.parent!==n)throw Error('AVL')
   visit(n.l);visit(n.r)
  }
  visit(this.root)
  if(this.root.size!==ref.length||ref.some((x,i)=>x!==this.at(i)||this.rank(x)!==i))throw Error('order')
 }
}
globalThis.Blocks=Blocks
