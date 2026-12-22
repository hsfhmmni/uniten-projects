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
    raw=subprocess.check_output(['curl','-fsSL','--retry','1','--max-time','75',url])
    if hashlib.sha256(raw).hexdigest()!=files[key]:
        raise ValueError('Unexpected PDF '+key)
    with pymupdf.open(stream=raw,filetype='pdf') as doc:
        for i,page in enumerate(doc):
            t=' '.join(page.get_text().split())
            if i<7 and re.search('embargo|larangan|release|publication|diterbitkan',t,re.I):
                print('NOTE',key,i+1,t[:130],t[-235:])
            if re.search('elektrik|electricity',t,re.I) and i>50:
                print('POWER',key,i+1,t[:130],t[-180:])
    return key

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        print('Verified',list(pool.map(inspect,files)))
