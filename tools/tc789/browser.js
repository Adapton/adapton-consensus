function replay(test, rounds=12) {
 const S=Study,now=()=>performance.now()
 const get=src=>S.segment(test.wrap?'let example = ('+src+') in example':src,false)
 if(test.history) rounds=test.history.length-1
 let seg=get(test.versions[0]),e=S.term(seg,false),ds=S.calc(e,null)
 let history=!test.pair, pair=test.pair, data=[]
 // Keep the tail and preserve the identity of unedited rows.
 let rows=S.rows(e),tail=S.tail(e),eng=null
 if(test.wrap||rows.length&&['Functions','Nested','Pattern','Hole','Capture'].includes(test.name))eng=new Engine(16,rows,tail)
 for(let i=0;i<rounds;i++){
  let start=now(),newseg=history?get(test.versions[test.history?i+1:1-i%2]):S.edit(seg,pair[i%2],pair[1-i%2],false)
  if(!newseg)throw Error('token absent')
  let next=S.term(newseg,false);if(test.wrap&&history)next=S.link(S.rows(next)[0],tail);let parse=now()-start
  let t,warm,dcg=null,repair=()=>{
   if(!eng)return
   let z=now(),nextrows=S.rows(next)
   if(nextrows.length!==rows.length)throw Error('shape')
   eng.patch(0,null);eng.patch(0,nextrows[0]);eng.repair(0);eng.materialize()
   dcg=now()-z;rows[0]=nextrows[0]
  }
  function baseline(){let z=now();ds=S.calc(next,ds);warm=now()-z}
  if(i%2){baseline();repair()}else{repair();baseline()}
  let z=now(),ref=S.calc(next,null),cold=now()-z
  let sums=S.sums(ref)
  compare(S.sums(ds),sums)
  if(eng)eng.audit(rows,sums)
  data.push({parse,warm,cold,dcg,items:sums.length})
  seg=newseg
 }
 globalThis.retainedStudy={ds,eng,seg}
 return data
}
globalThis.replay=replay
