"""Check pinned historical bulletins for embargo notices and electricity tables."""
import subprocess, hashlib, re, pymupdf
from concurrent.futures import ThreadPoolExecutor

files={
    "20221005144617": "13364ed68ff6333025f24052efda3a13ba5557d0625c831513644602b1db45a6",
    "20221005145018": "667600a5c665c39363d75c5210290df2292727c7242ec2201238a0e42c6b8649",
    "20221019165137": "3678c3458411f73cb36266ec676e4d473fa23d9aca1c1bfa2d7edbcd86f00e09",
    "20221007100138": "b0080087fdea47162bb6cb537361be7d8321cf6aa1b57d049f61f287b07e453a",
    "20221018172104": "a57a2b60e21f3ec845b525daca5a383654814d81704a20f3711fe67a8f7dd916",
    "20221006110801": "4a754c405e6aaecf96798b8ef8bb8c4c27a76251bc5a0d115c883525b51e9e68",
    "20221020154043": "416f65c0c798eab4714abc19fac31aab06d2013f88262fc9988a433d82fb7215"
}
def inspect(key):
    url='https://www.dosm.gov.my/uploads/publications/'+key+'.pdf'
    raw=subprocess.check_output(['curl','-fsSL','--retry','3','--connect-timeout','12','--max-time','75',url])
    if hashlib.sha256(raw).hexdigest()!=files[key]:
        raise ValueError('Unexpected PDF '+key)
    with pymupdf.open(stream=raw,filetype='pdf') as doc:
        for i in range(65,80):
            page=doc[i]
            if 'Local consumption' not in ' '.join(page.get_text().split()):
                continue
            rows=[]
            for line in page.get_text(sort=True).splitlines():
                nums=re.findall(r'(?<![\d.])\d+\.\d(?!\d)',line.replace(',',''))
                if len(nums)==5 and re.search(r'Jan|Feb|Mac|Apr|Mei|Jun|Jul|Ogos|Sep|Okt|Nov|Dis',line):
                    rows.append((' '.join(line.split())[:22],list(map(float,nums))))
            print('DATA',key,i+1,len(rows),rows[:1],rows[-1:],rows[12:13])
            return rows
    raise ValueError(key)

if __name__=='__main__':
    import csv,json
    from pathlib import Path
    spec=json.loads(Path('05-forecast-reliability/stage_b/sources.json').read_text())['files']['crosscheck']
    src=Path(spec['path'])
    assert hashlib.sha256(src.read_bytes()).hexdigest()==spec['sha256']
    with src.open() as f:
        ref={r['date'][:7]:[float(r[c]) for c in ('total','commercial','domestic')] for r in csv.DictReader(f) if r['date'][:7]<='2024-12'}
    ends=['2022-06','2022-07','2021-12','2022-03','2022-01','2022-04','2021-11']
    months=['Jan','Feb','Mac','Apr','Mei','Jun','Jul','Ogos','Sep','Okt','Nov','Dis']
    unique=set()
    observations={}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for key,end,rows in zip(files,ends,pool.map(inspect,files),strict=True):
            year,stop=map(int,end.split('-'))
            assert rows and (len(rows)-stop)%12==0
            first=year-(len(rows)-stop)//12
            errors=[]
            for j,(label,x) in enumerate(rows):
                m=f'{first+j//12}-{j%12+1:02d}'
                assert months[j%12] in label and (j%12 or m[:4] in label), (m,label)
                if abs(x[0]-x[1]-x[2])>.10001: print('FLAG',key,m)
                observations.setdefault(m,[]).append(x[0])
                unique.add(m)
                errors.append([abs(a-b) for a,b in zip(x[:3],ref[m],strict=True)])
            assert m==end
            print('CHECK',key,first,end,len(errors),[sum(x>.050001 for x in xs) for xs in zip(*errors)],max(map(max,errors)))
    print('COVERAGE',len(unique),min(unique),max(unique))
    assert len(unique)==31
    for year in ('2020','2021','2022'):
        data={m:xs for m,xs in observations.items() if m.startswith(year)}
        gaps=[(abs(ref[m][0]-x),m,x,ref[m][0]) for m,xs in data.items() for x in xs]
        print('TOTAL',year,len(gaps),sum(g[0]>.050001 for g in gaps),max(gaps),sum(len(set(xs))>1 for xs in data.values()))
