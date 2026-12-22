"""Inspect public pre-2023 issues only. No target scoring or production inputs."""
import subprocess, hashlib, re, pymupdf
for key in "20221005144617 20221005145018 20221019165137 20221007100138 20221018172104 20221006110801 20221020154043".split():
    url='https://www.dosm.gov.my/uploads/publications/'+key+'.pdf'
    try:
        raw=subprocess.check_output(['curl','-fsSL','--max-time','40',url])
        with pymupdf.open(stream=raw,filetype='pdf') as doc:
            print('DOC',key,hashlib.sha256(raw).hexdigest(),' '.join(doc[0].get_text().split())[:250])
            for i in list(range(1,7))+list(range(84,min(115,len(doc)))):
                t=doc[i].get_text(sort=True)
                if i<7:
                    print('FRONT',i+1,' '.join(t.split())[:125])
                elif re.search('elektrik|electricity',t,re.I):
                    print('TABLE',i+1,' '.join(t.split())[:130],' '.join(t.split())[-230:])
    except Exception as err:
        print('FAILED',key,str(err)[:120])
