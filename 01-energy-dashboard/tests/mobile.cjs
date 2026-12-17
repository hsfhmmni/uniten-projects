// mobile.cjs - automatic tests for the JavaScript inside dashboard.html.
//
// How it works: the page's own chart code is copied out of the finished page
// and run with stand-ins ("fakes") for the browser and for Plotly. The fakes
// check what they are given. assert(...) stops the test if something is false.
//
// Run from the project directory with node --no-opt tests/mobile.cjs.
// Test chart logic with simulated DOM controls. No live browser or network required.
// Load Node's tools for checking facts and reading files, then the page.
const assert = require("node:assert/strict");
const html = require("node:fs").readFileSync("output/dashboard.html","utf8");
// Cut out the chart code: everything between these two pieces of text. Do not
// reword them in build_dashboard.py, or this test cannot find the code.
const code = html.slice(html.lastIndexOf("const yearOf"),html.lastIndexOf("// Redraw when the page gets"));
// Read the chart data that Python wrote into the page.
const figs = JSON.parse(html.split("const FIGS = ").pop().split(/;\r?\n/)[0]);
// Add sectors before display rounding and reconcile with the independent local series.
const [business, domestic] = figs.monthly.data;
assert.equal(business.x.length,84);            // 7 years x 12 months
// In every month: same date, and both sectors add up to total consumption.
business.x.forEach((x,i)=>{
  assert.equal(x,figs.supply.data[0].x[i]);
  assert(Math.abs(business.y[i]+domestic.y[i]-figs.supply.data[0].y[i])<1e-6);
});
// Find every regional card: the regions it covers and its chart's name.
const cards = [...html.matchAll(/data-region="([^"]+)"[^>]*>([\s\S]*?)id="chart-([^"]+)"/g)]
  .map(m => ({dataset:{region:m[1]}, id:m[3]}));
// Fake page elements are stored here, so each one is made only once.
const controls = {};
// Screen being simulated: chart width, and whether it is a touch screen.
// Also count the charts drawn and the cases tested.
let width, touch, calls=0, tests=0;
// How many series each chart showed the last time it was drawn.
const drawn={};
// A fake page element with just the features the chart code uses.
function fake(id) {
  return {id, style:{}, value:"", children:[], events:{},
    setAttribute(){}, querySelector(){return null},
    append(...items){this.children.push(...items)}, add(item){this.append(item)},
    set textContent(value){this.children=[];this.text=value}, get textContent(){return this.text},
    // Fail if a tap handler is added twice, or the wrong one is removed.
    on(key,fn){assert(!this.events[key]);this.events[key]=fn},
    removeListener(key,fn){assert.equal(this.events[key],fn);delete this.events[key]},
    // Pretend to look for a hidden card around this chart.
    parentElement:{closest:()=>cards.find(c=>'chart-'+c.id===id)?.hidden},
    get clientWidth(){return width}
  };
}
// Replaces the page's el(). Fails if the real page has no such element.
function el(id){
  if(!controls[id])assert(html.includes('id="'+id+'"'),id);
  return controls[id] ||= fake(id);
}
// Fake versions of the browser's document and of a menu option.
const doc={querySelectorAll:()=>cards,createElement:fake,body:{classList:{contains:()=>false}}};
function Option(text,value){this.text=text;this.value=value}
// A fake Plotly. Where the real one draws a chart, this one checks the data
// (tr = traces) and the settings (l = layout) it was given.
const plot={Fx:{unhover(){}},
  // Remember the labels on each chart, so the tests can read them.
  relayout(box,change){if(change.annotations)box.labels=change.annotations},
  react(box,tr,l){
  calls++;
  assert.equal(l.width,width);                 // the chart fills its card
  const id=box.id.slice(6);                    // remove "chart-" from the name
  const visible=tr.filter(t=>t.visible);
  drawn[id]=visible.length;
  // A chart must never be drawn with nothing in it.
  assert(visible.some(t=>t.y.some(Number.isFinite)));
  // The dashed line must appear only when the years cross from 2022 to 2023.
  if(id==="margin"||id.startsWith("region_"))
    assert.equal(!!l.shapes?.some(s=>s.x0===2022.5),el("from").value<=2022&&el("to").value>=2023);
  // Check each visible line or set of bars.
  for(const t of visible){
    assert.equal(t.x.length,t.y.length);       // one value per period
    // No floating labels on touch screens; a label per point on a desktop.
    if(touch||width<480)assert.equal(t.hoverinfo,"none");
    else assert.equal(t.hoverinfo,id==="fuel"&&el("from").value<el("to").value?"none":"text");
    assert.equal(l.hovermode,"closest");
    // Bars must start at zero. Only line charts may zoom in.
    if(t.type==="bar")assert(!(l.yaxis.range&&l.yaxis.range[0]>0));
    if(id==="supply")assert(t.y.every(v=>v>=l.yaxis.range[0]&&v<=l.yaxis.range[1]));
    // Work out the calendar-month average again here and compare the answers.
    if(id==="season")for(let m=0;m<12;m++){
      let sum=0,n=0;
      for(let y=el("from").value;y<=el("to").value;y++){
        // Day 0 of the next month is the last day of this one, so getDate() gives
        // the number of days in the month, including leap years.
        sum+=t.meta.rawY[12*(y-2018)+m]/(el("basis").value==="daily"?new Date(y,m+1,0).getDate():1);
        n++;
      }
      assert(Math.abs(sum/n-t.y[m])<1e-7);
    }
    // Every point must be inside the chosen years.
    else assert(t.x.every(x=>+String(x).slice(0,4)>=el("from").value&&+String(x).slice(0,4)<=el("to").value));
  }
  // The real Plotly says when it has finished drawing. Do that straight away,
  // then test the Read values menu.
  return {then(done){
    done();
    const picker=el("period-"+id),result=el("values-"+id);
    const t=visible[0];
    // One option for each period, plus the blank prompt.
    assert.equal(picker.children.length,t.x.length+1);
    // Pretend to tap the first point: the menu must move to that period.
    box.events.plotly_click({points:[{data:t,pointNumber:0,curveNumber:tr.indexOf(t)}]});
    // The pinned label must name the series and show both x and y values.
    const pin=box.labels.at(-1).text,shownX=/^\d{4}-/.test(t.x[0])?String(t.x[0]).slice(0,4):String(t.x[0]);
    assert(pin.includes(t.name)&&pin.includes(shownX)&&/\d (MKWh|MW|ktoe)|\d%/.test(pin),pin);
    assert.equal(picker.value,String(t.x[0]));
    // One line per series, plus "Both sectors" where that applies.
    assert.equal(result.children.length,visible.length+Number(visible.length===2&&["monthly","season"].includes(id)));
    // Now choose the last period using the menu.
    picker.value=String(t.x.at(-1));picker.onchange();
    // Daily use must show the daily unit.
    if(id==="season"&&el("basis").value==="daily")assert(result.children[0].children[1].textContent.endsWith("MKWh/day"));
    // Sabah's missing 2024 figure must say No data.
    if(id==="margin_reports"&&el("region").value==="all"&&el("to").value===2024)
      assert.equal(result.children[1].children[1].textContent,"No data");
    // Choosing the blank prompt must clear the numbers.
    picker.value="";picker.onchange();assert.equal(result.children.length,0);
  }};
}};
// Build the page's draw() function from the copied code, handing it the fakes.
const draw=new Function("FIGS","document","el","Plotly","Option","matchMedia",code+";return draw")
  (figs,doc,el,plot,Option,()=>({matches:touch}));
// Repeat for nine screen sizes: vw = screen width, vh = screen height.
for(const [vw,vh] of [[320,568],[375,667],[390,844],[430,932],[360,800],[412,915],[768,1024],[844,390],[1366,768]]){
  touch=vw<=960;                               // treat phones and tablets as touch screens
  width=vw<=640?vw-50:vw<=960?vw-82:538;       // screen width minus margins, roughly
  // Try every combination of basis, years (a to b), sector and region.
  for(const basis of ["daily","monthly"])for(let a=2018;a<=2024;a++)for(let b=2018;b<=2024;b++)
  for(const sector of ["all","local_domestic","local_commercial"])
  for(const region of ["all","Peninsular Malaysia","Sabah","Sarawak"]){
    // Set the fake filters, then draw.
    for(const [name,val] of Object.entries({basis,from:a,to:b,region}))el(name).value=val;
    // Each sector chart has its own menu. The annual chart uses its own names.
    for(const id of ["monthly","season","share"])el("sector-"+id).value=sector;
    el("sector-sector").value={all:"all",local_domestic:"Residential (homes)",local_commercial:"Transport"}[sector];
    const before=calls;
    draw();
    // Sabah in 2024 alone has no annual report figure, so that chart is hidden.
    // One sector chosen: exactly one series. All sectors: two, or six for annual energy.
    for(const [id,n] of [["monthly",2],["season",2],["share",2],["sector",6]])
      assert.equal(drawn[id],sector==="all"?n:1);
    const missing=region==="Sabah"&&a===2024&&b===2024;
    // Years chosen the wrong way round must be swapped.
    assert.equal(el("from").value,Math.min(a,b));
    // Charts expected: 11 for all regions, 8 for Sarawak, 9 for the others.
    assert.equal(calls-before+Number(missing),region==="all"?11:region==="Sarawak"?8:9);
    // The annual report chart and its message must show or hide correctly.
    if(region!=="Sarawak"){
      assert.equal(el("reader-margin_reports").hidden,missing);
      assert.equal(el("report-status").hidden,!(Math.max(a,b)===2024&&region!=="Peninsular Malaysia"));
    }
    tests++;
  }
  console.log(vw+"x"+vh+" simulated chart width "+width+" passed");
}
console.log(tests+" cases, "+calls+" simulated chart draws");
