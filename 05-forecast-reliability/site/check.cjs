const {chromium}=require('playwright'), fs=require('fs'), path=require('path'),assert=require('assert'),{pathToFileURL}=require('url');
const base=path.resolve(process.argv[2]||'.');
function csv(name){let [head,...body]=fs.readFileSync(path.join(base,name),'utf8').trim().split(/\r?\n/);return body.map(line=>Object.fromEntries(line.split(',').map((v,i)=>[head.split(',')[i],v])))}
(async()=>{
const browser=await chromium.launch({channel:process.env.CHANNEL||'chrome',headless:true});
try{
const page=await browser.newPage({offline:true,reducedMotion:'reduce'});
let errors=[];page.on('pageerror',err=>errors.push(err.message));page.on('request',r=>{if(/^http/.test(r.url()))errors.push(r.url())});
await page.goto(pathToFileURL(path.join(base,'index.html')).href);
await page.waitForSelector('.bar',{timeout:4500}).catch(e=>{throw Error(errors.join(';')||e.message)});
await page.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
const source=csv('results_d/scores.csv');
for(const width of [1440,1024,768,390,360,320]){
 await page.setViewportSize({width,height:850});await page.evaluate(()=>{window.scrollTo(0,0);document.querySelectorAll("details").forEach(d=>d.open=d.hasAttribute("data-default"))});
 await page.waitForTimeout(180);
 if(process.env.SNAP && (width===1440||width===390))await page.screenshot({path:path.join(process.env.SNAP,'view'+width+'.png'),fullPage:true});
 if([1440,320].includes(width)){
  await page.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
  const violations=await page.evaluate(async()=> (await axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa','best-practice']})).violations.map(v=>[v.id,v.nodes.slice(0,3).map(n=>n.target)]));
  errors.push(...violations);
 }
 for(const period of ['pilot','later_origins','provisional']){
 await page.click('[data-p='+period+']');
 for(const delays of ['2,2','3,2','4,2','3,3','4,4']){
 await page.selectOption('#delay',delays);
 let s=source.filter(r=>r.period===period&&r.b+','+r.d===delays),m=s.find(r=>r.pair==='EM');
 const v=await page.evaluate(()=>[document.documentElement.scrollWidth,document.querySelector('#take strong').textContent,Array.from(document.querySelectorAll('.bar b'),b=>b.textContent),document.querySelectorAll('#plot button').length,document.querySelectorAll('#changes tbody tr').length]);
 if(v[0]>width)errors.push([width,v[0],period]);
 assert.equal(v[1],Math.abs(+m.percent).toFixed(2)+'%');
 assert.deepEqual(v[2],[...s.filter(r=>/^[SGAPE]M$/.test(r.pair)).map(r=>+r.control_mae),+m.candidate_mae].sort((a,b)=>a-b).map(x=>x.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})));
 assert.equal(v[3],+m.n);assert.equal(v[4],4);
 if(width===1440){
  for(let i=0;i<v[3];i++){
   const btn=page.locator('#plot button').nth(i);await btn.focus();await page.keyboard.press('Enter');
   assert.equal(await btn.getAttribute('aria-pressed'),'true');
  }
 }
 }}
 await page.selectOption('#delay','2,2');await page.click('[data-p=pilot]');
}
const touch=await browser.newPage({viewport:{width:375,height:812},hasTouch:true,isMobile:true,offline:true});
await touch.goto(pathToFileURL(path.join(base,'output/dashboard.html')).href);
await touch.tap('[data-p=provisional]');
await touch.tap('[data-month="2026-06"]');
assert.match(await touch.innerText('#detail'),/Jun 2026/);
await touch.selectOption('#delay','4,4');
assert.match(await touch.innerText('#historyText'),/reversed/);
assert.equal(await touch.locator('#table tr').count(),7);
await touch.selectOption('#jump','history');
assert.equal(await touch.evaluate(()=>document.activeElement.id),'history');
await touch.tap('#reset');
assert.equal(await touch.inputValue('#delay'),'2,2');
assert.equal(await touch.innerText('#take strong'),'2.47%');
await touch.evaluate(()=>{window.print=()=>window.printCalled=true});
await touch.tap('#print');
assert(await touch.evaluate(()=>window.printCalled));
await touch.close();
const [file]=await Promise.all([page.waitForEvent('download'),page.click('#download')]);
assert.equal(fs.readFileSync(await file.path(),'utf8').trim().split('\n').length,13);
console.log(browser.version(),JSON.stringify(errors.slice(0,8)));assert.equal(errors.length,0);
console.log('PASS 90 layout states, 90 monthly keyboard selections, touch selection, pilot download, two automated accessibility scans, offline redirect');
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
