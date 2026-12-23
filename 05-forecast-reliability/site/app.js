'use strict';
const el=id=>document.getElementById(id);
const fmt=x=>Number(x).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
const signed=x=>(+x>0?'+':'')+fmt(x);
const names={S:'Same month last year',G:'Full growth',A:'Equal blend',P:'Recent errors',E:'Electricity only',M:'Manufacturing'};
const labels={pilot:'2025 pilot',later_origins:'April–December 2025 subset',provisional:'January–June 2026 · provisional'};
const dates='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
const date=s=>dates[+s.slice(5,7)-1]+' '+s.slice(0,4);
const options=[...new Set(data.months.map(r=>r.b+','+r.d))];
el('delay').innerHTML=options.map(t=>'<option value="'+t+'">'+t.replace(',',' / ')+' months</option>').join('');
el('delay').value='2,2';
const root='https://github.com/hsfhmmni/uniten-projects/blob/b81187ce7e062ccd2d5626e258e7862080a4b6d9/05-forecast-reliability/';
el('links').innerHTML=Object.entries({'Study design':'METHOD_V1_1.md','Historical results':'results_c/REPORT.md','Pilot results':'results_d/REPORT.md','Monthly diagnostics':'stage_e/REPORT.md','Source register':'stage_b/sources.json'}).map(([title,path])=>'<a href="'+root+path+'">'+title+'</a>').join(' · ');
let period='pilot', rows=[], selected='';
const matches=r=>r.b+','+r.d===el('delay').value;
const windowMatches=r=>period==='provisional'?r.target>='2026-01':r.target<'2026-01'&&(period==='pilot'||r.target>='2025-04');
const floor=r=>Math.max(0,Math.min(r.S,r.G)-r.actual,r.actual-Math.max(r.S,r.G));
function inspect(r){
 selected=r.target;
 for(const b of el('plot').children)b.setAttribute('aria-pressed',b.dataset.month===selected);
 const lo=Math.min(r.S,r.G),hi=Math.max(r.S,r.G);
 const fact=floor(r)>0?'Consumption was '+fmt(floor(r))+' GWh '+(r.actual>hi?'above':'below')+' both starting forecasts. Even the closest possible blend missed by that amount.':'Consumption fell within that range. A different weight could have reached it in hindsight.';
 const stats={'Actual':r.actual,'Electricity only':r.E,'Manufacturing':r.M,'Error reduction':signed(r.EM)};
 el('detail').innerHTML='<h3>'+date(selected)+' · '+(r.EM>0?'Smaller miss':r.EM<0?'Larger miss':'Tie')+'</h3><div class="stats">'+
 Object.entries(stats).map(([k,v])=>'<div><span class="small">'+k+'</span><b>'+(k==='Error reduction'?v:fmt(v))+'</b></div>').join('')+
 '</div><p>Starting range: '+fmt(lo)+' to '+fmt(hi)+' GWh. '+fact+'</p><p class="small">Simulated issue date '+r.origin.slice(0,10)+' · Electricity through '+date(r.last_y)+' · Manufacturing through '+date(r.last_m)+'</p>';
}
function render(){
 const [b,d]=el('delay').value.split(',');
 const delayText='Electricity delay '+b+' months · Manufacturing delay '+d+' months';
 for(const btn of document.querySelectorAll('[data-p]'))btn.setAttribute('aria-pressed',period===btn.dataset.p);
 rows=data.months.filter(r=>matches(r)&&windowMatches(r)).sort((x,y)=>x.target.localeCompare(y.target));
 const scores=data.scores.filter(r=>matches(r)&&r.period===period);
 const score=key=>scores.find(r=>r.pair===key+'M');
 const main=score('E');
 const loss=k=>+(k==='M'?main.candidate_mae:score(k).control_mae);
 const ranking=Object.keys(names).sort((a,b)=>loss(a)-loss(b));
 const winner=ranking[0], cap=100*Math.ceil(loss(ranking[5])/100);
 el('context').textContent=delayText+' · '+({pilot:'12 retrospective months',later_origins:'9 months within the pilot, not an independent test',provisional:'6 provisional months, subject to revision'})[period];
 el('bars').innerHTML=ranking.map(k=>'<div class="bar"><span>'+names[k]+'</span><div class="track"><div class="fill '+k+'" style="width:'+loss(k)*100/cap+'%"></div></div><b>'+fmt(loss(k))+'</b></div>').join('');
 el('best').textContent='Lowest error: '+names[winner]+'. Scale runs from 0 to '+cap+' GWh.';
 const good=main.saving>0;
 el('take').innerHTML='<div class="eyebrow">'+labels[period]+'</div><strong style="color:'+(good?'#91e4cf':'#ffb69d')+'">'+fmt(Math.abs(main.percent))+'%</strong><h3>'+(good?'lower':'higher')+' average error</h3><p>Manufacturing versus electricity only, a difference of '+fmt(Math.abs(main.saving))+' GWh per month.</p><hr><p>Manufacturing helped in <b>'+main.wins+' of '+rows.length+'</b> months. Actual use fell outside both starting forecasts in <b>'+rows.filter(r=>floor(r)>0).length+'</b>.</p>';
 el('monthlyLabel').textContent=labels[period]+' · '+delayText+'. Select a month for its forecasts.';
 const max=Math.max(...rows.map(r=>Math.abs(r.EM)),1);
 el('monthlyLabel').textContent+=' The centre line is zero. The largest change is '+fmt(max)+' GWh in absolute terms.';
 el('plot').replaceChildren();
 for(const r of rows){
  const button=document.createElement('button'),value=+r.EM;
  button.dataset.month=r.target;
  button.setAttribute('aria-label',date(r.target)+', error reduction '+signed(value)+' GWh');
  button.innerHTML='<i style="height:'+Math.max(value?2:0,94*Math.abs(value)/max)+'px;'+(value>=0?'bottom:141px;background:var(--accent)':'top:100px;background:var(--red)')+'"></i><span>'+dates[+r.target.slice(5)-1].slice(0,innerWidth<440&&rows.length>8?1:3)+'</span>';
  for(const event of ['click','focus','pointermove'])button.addEventListener(event,e=>{
   if(event==='pointermove'&&e.pointerType!=='mouse')return;
   if(selected!==r.target)inspect(r);
  });
  el('plot').append(button);
 }
 inspect(rows.find(r=>r.target===selected)||rows[0]);
 el('table').innerHTML='<table><thead><tr><th>Month</th><th>Actual</th><th>Electricity</th><th>With factory data</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+date(r.target)+'</td><td>'+fmt(r.actual)+'</td><td>'+fmt(r.E)+'</td><td>'+fmt(r.M)+'</td></tr>').join('')+'</tbody></table>';
 const dev=data.dev.find(r=>r.pair==='EM');
 el('development').textContent='Development, 2022–24 at two-month delays: electricity only averaged '+fmt(dev.control_mae)+' GWh of error and manufacturing averaged '+fmt(dev.candidate_mae)+' GWh.';
 el('diagnostic').textContent=labels[period]+': at these delays the diagnostic averaged '+fmt(loss('N'))+' GWh of absolute error, versus '+fmt(loss('M'))+' for manufacturing. It is excluded from the six-rule ranking.';
 const paths={archive:'Archive',both:'Earlier inputs and targets',inputs_only:'Earlier inputs only',target_only:'Earlier targets only'};
 const grid=data.grid.filter(matches);
 el('delays').textContent=delayText+'. Positive values mean smaller errors with the named rule. Negative values mean larger errors.';
 el('changes').innerHTML='<table><thead><tr><th>Data edition</th><th>Manufacturing<br>2022–24</th><th>Full growth<br>2023–24</th></tr></thead><tbody>'+grid.map(r=>'<tr><td>'+paths[r.path]+'</td>'+[r.EM_common,r.SG_late].map(v=>'<td class="'+(v>=0?'good':'bad')+'">'+signed(v)+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
 const g=grid.find(r=>r.path==='archive'),h=grid.find(r=>r.path==='both');
 el('historyText').textContent='Error reductions in GWh. Manufacturing is compared with electricity only. Full growth is compared with the same month last year. Replacing both inputs and targets '+(g.SG_late*h.SG_late<0?'reversed':'preserved')+' the growth ranking at these delays. Only eligible 2023–24 records change. Mixed editions are diagnostic.';
 const r1=data.r1.filter(matches).find(r=>r.window==='common');
 el('r1').textContent='Across the separate checks using older 2020–22 observations, the 2022–24 manufacturing gain ranged from '+fmt(r1.min)+' to '+fmt(r1.max)+' GWh at these delays. The issues overlap and were never pooled. This range is descriptive.';
}
for(const btn of document.querySelectorAll('[data-p]'))btn.onclick=()=>{period=btn.dataset.p;render()};
el('delay').onchange=render;
matchMedia('(max-width:439px)').onchange=render;
el('download').onclick=()=>{
 const keys=Object.keys(rows[0]);
 const csv=['period,'+keys.join(','),...rows.map(r=>period+','+keys.map(k=>r[k]).join(','))].join('\r\n');
 const link=document.createElement('a');
 link.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
 link.download='malaysia-'+period+'-'+el('delay').value.replace(',','-')+'.csv';
 link.click();setTimeout(()=>URL.revokeObjectURL(link.href),2000);
};
render();
const sections=[...document.querySelectorAll('main>section')];
sections.forEach((section,i)=>{
 const number=String(i+1).padStart(2,'0');
 section.tabIndex=-1;
 const title=section.querySelector('h2');
 title.insertAdjacentHTML('beforebegin','<div class="tag" style="margin-bottom:13px">'+number+' / 0'+sections.length+'</div>');
 el('jump').add(new Option(number+' · '+title.textContent,section.id));
});
function jumpTo(id){
 const region=el(id);
 region.focus({preventScroll:true});
 region.scrollIntoView();
}
el('jump').onchange=()=>jumpTo(el('jump').value);
window.addEventListener('scroll',()=>{
 const current=sections.filter(s=>s.getBoundingClientRect().top<=90).pop()||sections[0];
 el('jump').value=innerHeight+scrollY>=document.documentElement.scrollHeight-1?'guide':current.id;
},{passive:true});
el('reset').onclick=()=>{
 period='pilot';selected='';el('delay').value='2,2';
 for(const d of document.querySelectorAll('details'))d.open=d.hasAttribute('data-default');
 render();jumpTo('summary');
};
el('print').onclick=()=>window.print();
