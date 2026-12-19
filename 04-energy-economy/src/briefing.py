"""Build editable slides and the one-page handout from Project 4 results."""
from pathlib import Path
import io,csv,re
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE,XL_LABEL_POSITION
p=Path(__file__).resolve().parents[1]
out=Path('briefing')
out.mkdir(exist_ok=True)
def data(k):
    return list(csv.DictReader(io.StringIO((p/'audit/TABLES.md').read_text().split('## '+k+'\n')[1].split('```csv\n')[1].split('```')[0])))
def nums(k,col):
    return [float(r[col]) for r in data(k)]
C=RGBColor.from_string
dark='073940'
teal='08736B'
ink='15333B'
paper='F7F7F0'
rust='AC491C'
def blank(deck,bg=paper):
    s=deck.slides.add_slide(deck.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb=C(bg)
    return s
def box(s,x,y,w,h,text,size,color=ink,bold=False,fill=None):
    a=s.shapes.add_textbox(*[Inches(t) for t in (x,y,w,h)])
    if fill:
        a.fill.solid()
        a.fill.fore_color.rgb=C(fill)
    f=a.text_frame
    f.word_wrap=True
    f.auto_size=None
    f.vertical_anchor=MSO_ANCHOR.MIDDLE
    f.margin_top=f.margin_bottom=Pt(0)
    f.margin_left=f.margin_right=Pt(9 if fill else 0)
    f.text=text
    for b in f.paragraphs:
        b.font.name='Liberation Sans'
        b.font.size=Pt(size)
        b.font.bold=bold
        b.font.color.rgb=C(color)
        b.space_after=Pt(0)
    return a
d=Presentation()
d.slide_width=Inches(13.333)
d.slide_height=Inches(7.5)
s=blank(d,dark)
box(s,.8,.6,11,.5,'MALAYSIA     /     PROJECT 04                                     RESEARCH BRIEF FOR DR. HAZLI',15,'A7EACB',True)
s.notes_slide.notes_text_frame.text='Dr. Hazli, you asked how energy use moves with economic activity. I tested whether manufacturing can explain the difference between customer groups and help us predict future electricity use.'
box(s,.8,1.65,11.7,2.1,'Electricity and the economy',54,'FFFFFF',True)
box(s,.8,4,10.9,1.25,'When manufacturing grows, who uses more electricity?\nDoes that information improve a forecast?',26,'D0F1E9')
box(s,.8,6.4,11,.5,'Hasif Hammani Mohd Alizam     •     Independent student project     •     1980–2024',16,'FFFFFF')
def slide(topic,title,source,note):
    s=blank(d)
    box(s,.64,.32,12,.4,topic.upper(),14,teal,True)
    box(s,.64,.82,12.15,1,title,31,dark,True)
    box(s,.64,6.8,11.3,.36,source,12,'415F61')
    box(s,12.15,6.8,.6,.36,str(len(d.slides)).zfill(2),13,teal,True)
    s.notes_slide.notes_text_frame.text=note
    return s
def bars(s,labels,values,unit,dec=2):
    box(s,.64,1.98,7.35,.52,unit,16,ink,True)
    high=max(map(abs,values))
    for i,(lab,v) in enumerate(zip(labels,values)):
        y=2.85+i*min(.83,3.15/len(labels))
        box(s,.64,y,2.74,.57,lab,15,ink)
        box(s,3.43,y+.1,3.1*abs(v)/high,.36,'',1,ink,False,rust if i==0 else teal)
        box(s,6.68,y,1.46,.57,f'{v:,.{dec}f}',16,ink,True)
def side(s,head,body):
    box(s,8.35,2.12,4.3,1.15,head,22,'FFFFFF',True,dark)
    box(s,8.35,3.27,4.3,2.98,body,18,ink,False,'DFEEE7')
def cards(s,items):
    for i,(head,body) in enumerate(items):
        x=.65+i*4.05
        box(s,x,2.13,3.86,1.18,head,21,'FFFFFF',True,dark)
        box(s,x,3.31,3.86,2.96,body,18,ink,False,'DFEEE7')
s=slide('01   /   Study design','Three time scales answer different questions','Data card   •   Department of Statistics Malaysia, Energy Commission, World Bank and International Monetary Fund','The main monthly question was fixed after earlier exploration. Forecasting is a separate test of practical value.')
cards(s,[('45 national years','Compare real gross domestic product (GDP), population and energy use from 1980 to 2024.'),('72 monthly changes','Compare manufacturing with commercial and domestic electricity growth from 2019 to 2024.'),('Six economies','Compare energy per unit of output at equal purchasing power from 1990 to 2023.')])
gap=nums('monthly','gap')
s=slide('02   /   Monthly activity','The commercial link depends on the period','Monthly findings   •   RESULTS.md, tables 06B–06F   •   ROBUSTNESS.md','Subtract domestic from commercial using the same dates. Commercial includes industry and mining. Domestic includes public lighting. The two correlations are +0.766 and −0.476. The paired 95% block interval is 1.000 to 1.437. Removing pandemic comparisons leaves only 36 months.')
bars(s,['All 72 months','Rank correlations','Without 2023','Outside pandemic'],[gap[i] for i in [0,3,2,1]],'Commercial minus domestic correlation',3)
side(s,'Why remove 2022?','Growth in 2022 compares against 2021. Removing pairs touching 2020 or 2021 cuts the gap by 96%. Shared shocks remain a possible explanation.')
s=slide('03   /   National growth','The annual link also changes across samples','Annual electricity growth   •   ROBUSTNESS.md, national evidence','Both series use annual log changes. This is a historical association. The later-period slope becomes smaller than the earlier slope after exclusions.')
slopes=nums('slopes','slope')
bars(s,['1981–2024','1981–2002','2003–2024','Later, omit 2020–22'],[slopes[i] for i in [0,1,2,5]],'Electricity growth points per point of GDP growth',3)
side(s,'No clear strengthening','The later slope falls from 0.662 to 0.175 without 2020–2022. The data cannot establish a permanent change.')
s=slide('04   /   Final energy','The starting year changes the conclusion','National accounts   •   RESULTS.md, tables 06G and 06H','Both accounts agree on the endpoints. The accounting contributions use annual weights. They cannot isolate factory efficiency.')
cards(s,[('+4.97%','Final energy per unit of real output rose from 1980 to 2024.'),('−15.03%','Using 1997 as the starting year gives a decline through 2024.'),('Output per person','This was the largest upward contribution to energy use in both national accounts.')])
s=slide('05   /   Regional comparison','Malaysia ranked highest in primary energy intensity','International Energy Agency via World Bank   •   ASEAN.md and ROBUSTNESS.md   •   Six economies only','The unit is kilograms of oil equivalent per 1,000 constant 2021 international dollars. Primary energy differs from national final energy. Malaysia ranked second on electricity intensity.')
regions=sorted([r for r in data('regional') if r['use']=='energy'],key=lambda r:-float(r['last']))
names=dict(MYS='Malaysia',THA='Thailand',VNM='Viet Nam',IDN='Indonesia',PHL='Philippines',SGP='Singapore')
bars(s,[names[r['country']] for r in regions],[float(r['last']) for r in regions],'2023   /   kg oil equivalent per 1,000 international dollars',1)
side(s,'The ranking holds','Malaysia also ranked highest using 2021–2023 averages. Economic structure and energy conversion both affect this measure.')
s=slide('06   /   Forecasts','Manufacturing helped, but the growth rule led','FORECASTS.md and extension/RESULTS.md   •   24 targets in 2023–2024, assumed two-month delay','The registered comparison has adjusted p = 0.000285. The simple growth rule was evaluated later on the same dates. Its lead over the forest is descriptive.')
r=next(r for r in data('forecast') if r['model']=='forest' and r['months']=='3' and r['delay']=='2')
v=float(r['D_error'])
bars(s,['Forest without indicator','Forest with indicator','Seasonal growth rule'],[v+float(r['gain']),v,float(r['growth_error'])],'Three months ahead   /   mean absolute error in gigawatt-hours')
side(s,'9.71% lower error','That gain is against the same forest without manufacturing. Adjusting last year’s electricity use for recent growth had the smallest average miss.')
s=slide('07   /   Annual predictions','Knowing future GDP would help more than forecasting it','FORECASTS.md   •   Annual targets from 2005 to 2024','The hypothetical case uses unavailable actual GDP. Neither annual comparison met the adjusted statistical threshold. Revisions remain possible.')
bars(s,['Electricity history','Actual future GDP','Published GDP forecast'],[3.278,2.666,3.260],'Annual growth   /   mean absolute error in log percentage points',3)
side(s,'Only 0.56% saved','The previous autumn’s GDP forecast barely improved average error. Neither annual improvement was statistically conclusive.')
s=slide('08   /   Next experiment','Test the growth rule and forest on new releases','Project 4   •   Registered study, exploratory extensions and sensitivity checks   •   AI-assisted preparation','Ask which forecast horizon and cost of error matter most. The dashboard can demonstrate the exclusion filter and three-month comparison.')
cards(s,[('Archive each release','Save the values available on each forecast date. Track later revisions separately.'),('Fix the comparison','Choose the horizon, benchmark and cost of a miss before looking at outcomes.'),('Review fresh errors','Compare forecasts on identical new dates. Report both average errors and costly extremes.')])
d.save(out/'Briefing-for-Dr-Hazli.pptx')
h=Presentation()
h.slide_width=Inches(8.27)
h.slide_height=Inches(11.69)
s=blank(h,'FFFFFF')
box(s,.55,.38,7.2,.35,'PROJECT 04    /    MALAYSIA                                      RESEARCH BRIEF',11,teal,True)
box(s,.55,.88,7.25,.67,'Electricity and Malaysia’s economy',27,dark,True)
box(s,.55,1.58,7.2,.4,'For Dr. Hazli     •     Hasif Hammani Mohd Alizam     •     Student project',12,ink)
texts=(p/'EXECUTIVE_SUMMARY.md').read_text().split('\n\n')
for i,y,height in [(2,2.08,.67),(3,2.85,.32),(4,3.20,.91),(5,4.16,1.08),(6,5.35,.32),(7,5.72,.88),(8,6.65,.65),(9,7.41,.32),(10,7.79,1.45),(11,9.42,1.21)]:
    head=i in [3,6,9]
    box(s,.55,y,7.17,height,texts[i].replace('## ','').replace('**',''),14 if head else 10.8,teal if head else ink,head,'DFEEE7' if i==11 else None)
box(s,.55,10.97,7.2,.35,'Sources   /   Project 4 results, forecasts and robustness audit     •     AI-assisted preparation',10,ink)
h.save(out/'Executive-summary.pptx')
