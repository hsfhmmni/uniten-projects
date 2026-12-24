"""Fail-closed lock validation and duplicate processing. No execution at import."""
from pathlib import Path
import hashlib,json,sys,platform,subprocess,csv,tempfile,os
from pipeline import sha,check,stored,replay,labels,reports,HOME
from custody import encode

def environment():
    return dict(python=sys.version,implementation=platform.python_implementation(),
                system=platform.platform(),float_mantissa=sys.float_info.mant_dig,
                binary_sha256=hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest())

def signature():
    return ''.join(sha(f)+'  '+f.relative_to(HOME).as_posix()+'\n'
                   for f in sorted(HOME.rglob('*')) if f.is_file() and
                   '__pycache__' not in f.parts and f!=HOME/'LOCK.sha256')

def validate():
    check(__debug__,'assertions disabled')
    check(signature()==(HOME/'LOCK.sha256').read_text(),'different Stage J contents')
    check(environment()==json.loads((HOME/'environment.json').read_text()),'different runtime')
    for folder in ['registration','registration-v2.1.0']:
        subprocess.run([sys.executable,'-B',str(HOME.parent/folder/'audit.py')],check=True)
    for line in (HOME/'parents.sha256').read_text().splitlines():
        h,f=line.split('  ')
        check(sha(HOME.parent/f)==h,'registration change')

def verify_archives(g):
    """Only for subsequent authorised historical execution. Original bytes are never changed."""
    for rel,base in [('registration/sources.tsv','Gplus/raw'),('registration-v2.1.0/sources.tsv','cache'),
                     ('stage_i/us/notices.tsv','Gplus/raw')]:
        with (HOME.parent/rel).open(encoding='utf8') as fp:
            for r in csv.DictReader(fp,delimiter='\t'):
                check(hashlib.sha256((g/base/r['file']).read_bytes()).hexdigest()==r['sha256'],'archive mismatch')
    spec=json.loads((HOME.parents[1]/'stage_b/sources.json').read_text())
    for k in ('electricity','manufacturing','clean','dates','crosscheck'):
        r=spec['files'][k]
        b=subprocess.check_output(['git','show',spec['source_tree']+':'+r['path']],cwd=HOME)
        check(hashlib.sha256(b).hexdigest()==r['sha256'],'archive mismatch')

def historical_worker(destination):
    """Controlled worker, use only via the later authorised release protocol."""
    validate()
    source=HOME.parent/'stage_i'
    db,records=stored(source)
    matrix=replay(db,records)
    # Unrounded predictions fixed before attaching separate truth and official comparator.
    for name,obj in [('predictions',[(list(k),rows) for k,rows in matrix.items()])]:
        with (destination/(name+'.json')).open('xb') as f:f.write(encode(obj))
    report=reports(matrix,*labels(source))
    with (destination/'summaries.json').open('xb') as f:f.write(encode(report))

def controlled_run(archive,private_directory,commit,authorization):
    """Stage K entry point. No command-line default or automatic publication."""
    check(authorization=='STAGE K AUTHORISED' and len(commit)==40,'separate authorisation required')
    validate()
    def git(*args):return subprocess.check_output(['git',*args],cwd=HOME,text=True).strip()
    check(git('rev-parse','HEAD')==commit,'wrong checkout')
    check(git('rev-parse','HEAD^')=='dc25b2d1331419317e8982e24927d7e8c59e5db8','wrong predecessor')
    check(git('ls-remote','origin','refs/heads/project-5-study-2').split()[0]==commit,'remote lock mismatch')
    check(not git('status','--porcelain','--','.','../registration','../registration-v2.1.0'),'uncommitted change')
    source=HOME.parent/'stage_i'
    check(sha(source/'SHA256SUMS')==sha(HOME/'stage_i.sha256'),'stage I lock')
    for line in (HOME/'stage_i.sha256').read_text().splitlines():
        h,name=line.split('  ')
        check(sha(source/name)==h,'source changed')
    verify_archives(Path(archive))
    dest=Path(private_directory).resolve()
    check(not dest.is_relative_to(HOME.parents[2]),'outside repository only')
    dest.mkdir(exist_ok=False)
    (dest/'lock.txt').write_text(commit+'\n',encoding='ascii')
    for name in ['first','repeat']:
        part=dest/name
        part.mkdir()
        with (part/'audit.log').open('xb') as f:
            subprocess.run([sys.executable,'-B','-c',
                "from lock import historical_worker;import sys;from pathlib import Path;historical_worker(Path(sys.argv[1]))",str(part)],
                cwd=HOME,stdout=f,stderr=subprocess.STDOUT,check=True)
    hashes={}
    for file in ['predictions.json','summaries.json','audit.log']:
        a,b=((dest/name/file).read_bytes() for name in ('first','repeat'))
        check(a==b,'replay mismatch, retain both and stop')
        hashes[file]=hashlib.sha256(a).hexdigest()
    (dest/'MATCHED.json').write_bytes(encode(hashes))
    return hashes
