"""Check a synthetic RFC 3161 receipt against an external trust bundle, offline."""
import base64,hashlib,json,os,subprocess,tempfile,sys
from pathlib import Path
from datetime import datetime,timezone
from custody import rehearsal

HERE=Path(__file__).resolve().parent
def verify(ssl,ca,filename):
    info=json.loads((HERE/filename).read_text())
    commitment=('Synthetic Stage J custody log v1 '+rehearsal()[1]).encode('ascii')
    with tempfile.TemporaryDirectory() as folder:
        tmp=Path(folder)
        for name in ('query','reply'):
            (tmp/name).write_bytes(base64.b64decode(info[name],validate=True))
        def run(*args):
            return subprocess.run([ssl,'ts',*map(str,args)],capture_output=True,check=True,text=True).stdout
        message=run('-reply','-in',tmp/'reply','-text')
        line=next(x.split('Time stamp:')[1].strip() for x in message.splitlines() if 'Time stamp:' in x)
        utc=datetime.strptime(line,'%b %d %H:%M:%S %Y GMT').replace(tzinfo=timezone.utc)
        opts=['-verify','-in',tmp/'reply','-CAfile',ca,'-attime',str(int(utc.timestamp()))]
        run(*opts,'-queryfile',tmp/'query')
        (tmp/'payload').write_bytes(commitment)
        run(*opts,'-data',tmp/'payload')
        (tmp/'payload').write_bytes(commitment+b'!')
        try:run(*opts,'-data',tmp/'payload')
        except subprocess.CalledProcessError:pass
        else:raise ValueError('tamper test')
        if not datetime.fromisoformat(info['before'])<=utc<=datetime.fromisoformat(info['after']):
            raise ValueError('clock disagreement')
    print('External receipt verified against query and synthetic log. Tampering rejected.',line)

if __name__=='__main__':
    for name in ('receipt.json','backup.json'):verify(*sys.argv[1:],name)
