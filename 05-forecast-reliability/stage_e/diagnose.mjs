// Post-hoc descriptive arithmetic only. No refitting or evaluation runner.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const read=name=>readFileSync(new URL(name,import.meta.url),'utf8').replaceAll('\r','')
const data=read('../results_d/monthly.csv')
if(createHash('sha256').update(data).digest('hex')!==read('../results_d/SHA256SUMS').split(' ')[0])throw Error('Unexpected monthly file')
const [header,...lines]=data.trim().split('\n').map(s=>s.split(','))
const rows=lines.map(a=>Object.fromEntries(header.map((k,j)=>[k,a[j]!==''&&Number.isFinite(+a[j])?+a[j]:a[j]])))
const analyse=rows=>{
 const out=[],detail=[]
 for(const r of rows){
  const {S,G,E,M,N,actual,weight_M:w,weight_E:v,Zi,Zy}=r
  const gap=G-S, floor=Math.max(0,Math.min(S,G)-actual,actual-Math.max(S,G))
  const shift=gap*(Zi-Zy)/8
  if(Math.abs(shift-(M-E))>1e-8||Math.abs((w-v)*gap-shift)>1e-8||floor>r.loss_M+1e-8||Math.abs(r.EM-(r.loss_E-r.loss_M))>1e-8) throw Error(r.target)
  detail.push({...r,floor,excess:r.loss_M-floor,shift,shrink:N-E,signal:M-N,pp:100*(w-v),moving:G>S?'up':'down',position:actual>Math.max(S,G)?'above':actual<Math.min(S,G)?'below':'inside'})
 }
 const mean=(a,k)=>a.reduce((s,r)=>s+r[k],0)/a.length
 for(const {b,d} of rows.filter(x=>x.target==='2025-01')){
  const a=detail.filter(x=>x.b===b&&x.d===d)
  if(a.length!==18)throw Error('dates')
  for(const [name,v] of Object.entries({pilot:a.slice(0,12),first:a.slice(0,3),later:a.slice(3,12),provisional:a.slice(12)})){
   const count=f=>v.filter(f).length
   out.push({b,d,name,n:v.length,below:count(r=>r.position==='below'),above:count(r=>r.position==='above'),inside:count(r=>r.position==='inside'),lowerWeight:count(r=>r.pp<0),weightsDownAndGrowthUp:count(r=>r.pp<0&&r.G>r.S),...Object.fromEntries(['weight_E','weight_M','pp','shift','shrink','signal','floor','excess','loss_M','EM','NM'].map(k=>[k,mean(v,k)]))})
  }
 }
 return {out,detail}
}
const {out,detail}=analyse(rows)
const csv=(rows,keys)=>[keys,...rows.map(x=>keys.map(k=>x[k]))].map(x=>x.join(',')).join('\n')+'\n'
for(const [file,computed] of [['summary.csv',csv(out,Object.keys(out[0]))],['months.csv',csv(detail,'b d target moving position floor excess shift shrink signal pp'.split(' '))]]){
 if(read(file)!==computed)throw Error(file)
}
console.log('PASS 90 rows, 20 summaries and exact component identities within tolerance')
