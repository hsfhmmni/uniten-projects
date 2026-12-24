"""A5 controlled entry point. No CLI for empirical execution."""
from pathlib import Path
import sys, hashlib
def clean(home):
    for directory in (home,home.parent/'stage_j'):
        if any(p.name=='__pycache__' or p.suffix.lower() in ('.pyc','.pyo') or p.is_symlink()
               for p in directory.rglob('*')):
            raise ValueError('cached or linked code')
clean(Path(__file__).resolve().parent)
from analysis_a3 import ROOT,J,p,replay,reports,check,encode
import subprocess, json, os, re, tempfile
import lock

PARENT='4ecd52c5e2cfda518ac287663cd0c890d8941335'
A4='b487eebb421f8d35ff94f25ba53a9bf39885561a'
A3='76f815a3d615b8ef5f25f95ddc53924812db207d'
OLD='76214b7d3adede3dd2ea36269c09cb930785ecd9'
BRANCH='project-5-study-2-a5'
SOURCE=ROOT.parent/'stage_i'

def preflight(pin,archive):
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
    check(__debug__ and re.fullmatch('[a-f0-9]{40}',pin),'external pin required')
    check(git('rev-parse','HEAD')==pin and git('rev-parse','HEAD^@')==PARENT
          and git('rev-parse','HEAD^^')==A4 and git('rev-parse','HEAD^^^')==A3
          and git('rev-parse','HEAD^^^^')==OLD,'lineage')
    check(git('branch','--show-current')==BRANCH,'branch')
    check(git('ls-remote','origin','refs/heads/'+BRANCH).split()==[pin,'refs/heads/'+BRANCH],'remote')
    check(not git('status','--porcelain','--untracked-files=all','--','.', '../stage_j',
                  '../registration','../registration-v2.1.0','../registration-v2.2.0','../registration-v2.3.0','../registration-v2.4.0','../../stage_b/sources.json'),'dirty')
    check(not git('diff','--name-only',OLD,pin,'--','../stage_j','../registration',
                  '../registration-v2.1.0','../../stage_b/sources.json'),'inherited changes')
    check(not git('diff','--name-only',PARENT,pin,'--','../registration-v2.2.0',
                  '../registration-v2.3.0','../registration-v2.4.0'),'amendment changes')
    clean(ROOT)
    lock.validate()
    seal=ROOT/'FILES.sha256'
    entries=dict((n,h) for h,n in (line.split('  ',1) for line in seal.read_text().splitlines()))
    check(set(entries)=={f.name for f in ROOT.iterdir() if f!=seal and f.name!='__pycache__'},
          'unexpected candidate contents')
    for name,h in entries.items():
        check(p.sha(ROOT/name)==h,'candidate integrity')
    lock.verify_archives(Path(archive))
    check(p.sha(SOURCE/'SHA256SUMS')==p.sha(J/'stage_i.sha256'),'Stage I seal')
    for line in (J/'stage_i.sha256').read_text().splitlines():
        h,name=line.split('  ')
        check(p.sha(SOURCE/name)==h,'Stage I integrity')

def _worker(source,payload):
    # Workers are trusted internal functions, never a substitute for the controlled gate.
    check(__debug__,'assertions required')
    if not payload:
        db,records=p.decode(source)
        matrix=replay(db,records)
        check(sum(map(len,matrix.values()))==3163,'wrong forecast count')
        return encode([[list(k),list(v.items())] for k,v in matrix.items()])
    pairs=json.loads(payload)
    matrix=p.unique((tuple(k),p.unique(v)) for k,v in pairs)
    result=reports(matrix,*p.labels(source))
    check(len(result['release']['matched_controls'])==22 and
          sum(x['n'] for x in result['release']['matched_controls'].values())==3011,'incomplete controls')
    return encode(result)

def isolated(source,payload):
    clean(ROOT)
    code=("import sys;sys.path.insert(0,'.');import runner;"
          "sys.stdout.buffer.write(runner._worker(runner.Path(sys.argv[1]),sys.stdin.buffer.read()))")
    with tempfile.TemporaryDirectory() as cache:
        process=subprocess.run([sys.executable,'-I','-B','-X','pycache_prefix='+cache,'-c',code,str(source)],
                               cwd=ROOT,input=payload,capture_output=True)
    if process.returncode or process.stderr:
        # Only an allowlisted local source location may leave a failed worker.
        frames=re.findall(rb'File "[^"\n]*[\\/]([a-z_0-9]+\.py)", line ([0-9]+)',process.stderr)
        allowed={'analysis_a3.py','pipeline.py','controls.py','report_a5.py','runner.py',
                 'historical.py','core.py','extended.py','reference.py'}
        location=next((f.decode()+':'+n.decode() for f,n in reversed(frames) if f.decode() in allowed),'unknown')
        raise WorkerFailure(location)
    return process.stdout

class WorkerFailure(ValueError):
    pass

def discard(path):
    """Remove unreleased scores after a failure. Empty the file if it cannot be deleted."""
    try:
        path.unlink(missing_ok=True)
        return True
    except OSError:
        try:
            path.write_bytes(b'')
            return True
        except OSError:
            return False

def transact(worker,dest,pin,guard):
    check(not any(dest.iterdir()),'fresh private directory required')
    final=dest/'MATCHED.json'
    phase='predictions'
    step='initial'
    data=None
    try:
        def matched(payload):
            nonlocal step
            step='first'
            first=worker(payload)
            step='repeat'
            second=worker(payload)
            step='compare'
            check(first and first==second,'duplicate mismatch')
            return first
        predictions=matched(b'')
        phase='pre-score integrity'
        step='guard'
        guard()
        phase='reports'
        pair=matched(predictions)
        phase='final integrity'
        step='guard'
        guard()
        step='decode'
        release=json.loads(pair)['release']
        phase='publication to private directory'
        data=encode(dict(commit=pin,matched=True,results=release))
        step='write'
        with (dest/'pending').open('xb') as fp:
            fp.write(data)
            fp.flush()
            os.fsync(fp.fileno())
        step='install'
        (dest/'pending').rename(final)
        step='monthly export'
        csv_bytes=json.loads(pair)['table'].encode('utf8')
        check(len(csv_bytes.splitlines())==3164,'monthly row count')
        for name,content in [('monthly.csv',csv_bytes),('COMPLETE.json',encode({
                'commit':pin,'MATCHED.json':hashlib.sha256(data).hexdigest(),
                'monthly.csv':hashlib.sha256(csv_bytes).hexdigest()}))]:
            with (dest/'pending').open('xb') as fp:
                fp.write(content)
                fp.flush()
                os.fsync(fp.fileno())
            if name=='COMPLETE.json':
                check(final.read_bytes()==data and (dest/'monthly.csv').read_bytes()==csv_bytes,'postcommit edit')
            (dest/'pending').rename(dest/name)
    except BaseException as err:
        if final.exists():
            # The aggregate commit cannot be rolled back. Incomplete exports are quarantined.
            discard(dest/'pending')
            if not isinstance(err,Exception):
                raise
            raise RuntimeError('postcommit incident: verify completion manifest') from None
        cleared=discard(dest/'pending')
        (dest/'HOLD.json').write_bytes(encode(dict(commit=pin,phase=phase,step=step,failure=type(err).__name__,
                                                  worker_location=str(err) if isinstance(err,WorkerFailure) else None,
                                                  cleared=cleared)))
        if not isinstance(err,Exception):
            raise
        raise RuntimeError('global hold during '+phase) from None

def classify(dest,pin):
    # Read-only incident triage. Never returns data, resumes a run or grants release.
    try:
        files={f.name for f in dest.iterdir()}
        if files=={'MATCHED.json','monthly.csv','COMPLETE.json'}:
            if any(f.is_symlink() for f in dest.iterdir()):return 'quarantine'
            manifest=json.loads((dest/'COMPLETE.json').read_bytes())
            if manifest!={'commit':pin,**{n:hashlib.sha256((dest/n).read_bytes()).hexdigest()
                                          for n in ('MATCHED.json','monthly.csv')}}:return 'quarantine'
            x=json.loads((dest/'MATCHED.json').read_bytes())
            if (set(x)=={'commit','matched','results'} and x['commit']==pin and
                x['matched'] is True and isinstance(x['results'],dict) and
                set(x['results'])=={'MY','monthend','clocks','panel','extended','matched_controls','interpretation','daily','rank_overlap','evidence_order'}):
                return 'installed-review-required'
        if files=={'HOLD.json'}:
            x=json.loads((dest/'HOLD.json').read_bytes())
            if x.get('commit')==pin and x.get('cleared') is True:
                return 'hold'
    except (ValueError,TypeError,AttributeError,OSError):
        pass
    return 'quarantine'

def controlled_run(archive,private_directory,pin,authorization):
    check(authorization=='STAGE K A5 AUTHORISED '+pin,'separate authorization required')
    check(sys.flags.isolated and sys.dont_write_bytecode and sys.pycache_prefix and
          getattr(sys,'_a5_bootstrap',False),'use isolated cache-checked bootstrap')
    dest=Path(private_directory).resolve()
    check(not dest.is_relative_to(J.parents[2]),'outside repo only')
    check(os.name=='nt' and not dest.parent.is_junction(),'private Windows storage required')
    def private(path):
        env=dict(os.environ,A5_FOLDER=str(path))
        script="""$ErrorActionPreference='Stop'
$acl=Get-Acl -LiteralPath $env:A5_FOLDER
$sid=[System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$rules=$acl.GetAccessRules($true,$true,[System.Security.Principal.SecurityIdentifier])
if ($rules.Count -ne 1 -or $rules[0].IdentityReference.Value -ne $sid -or
    $rules[0].AccessControlType -ne 'Allow' -or $acl.GetOwner([System.Security.Principal.SecurityIdentifier]).Value -ne $sid) {exit 1}"""
        subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],env=env,check=True)
    private(dest.parent)
    dest.mkdir(exist_ok=False)
    def guard():
        private(dest)
        preflight(pin,archive)
    try:
        step='guard'
        guard()
    except Exception as err:
        (dest/'HOLD.json').write_bytes(encode(dict(commit=pin,cleared=True,phase='initial integrity',failure=type(err).__name__)))
        raise
    transact(lambda b:isolated(SOURCE,b),dest,pin,guard)
