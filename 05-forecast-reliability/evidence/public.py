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
    with ThreadPoolExecutor(max_workers=2) as pool:
        for key,rows in zip(files,pool.map(inspect,files)):
            if not rows: continue
            year=re.search(r'20\d\d',rows[0][0])
            if not year: continue
            for j,(label,x) in enumerate(rows):
                m=f'{int(year[0])+j//12}-{j%12+1:02d}'
                if m in ref and j%12==0: print('START',key,m,label)
            for k in (0,2):
                diffs=[abs(x[k+c]-ref[m][c]) for j,(_,x) in enumerate(rows)
                       if (m:=f'{int(year[0])+j//12}-{j%12+1:02d}') in ref for c in range(3)]
                if diffs: print('COMPARE',key,k,len(diffs),sum(v<=.050001 for v in diffs),max(diffs))
