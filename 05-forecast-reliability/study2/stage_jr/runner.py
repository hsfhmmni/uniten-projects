"""A4 controlled entry point. No CLI for empirical execution."""
from analysis_a3 import ROOT,J,p,replay,reports,check,encode
from pathlib import Path
import sys, subprocess, json, os, re
import lock

PARENT='b487eebb421f8d35ff94f25ba53a9bf39885561a'
A3='76f815a3d615b8ef5f25f95ddc53924812db207d'
OLD='76214b7d3adede3dd2ea36269c09cb930785ecd9'
BRANCH='project-5-study-2-a4'
SOURCE=ROOT.parent/'stage_i'

def preflight(pin,archive):
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
    check(__debug__ and re.fullmatch('[a-f0-9]{40}',pin),'external pin required')
    check(git('rev-parse','HEAD')==pin and git('rev-parse','HEAD^@')==PARENT
          and git('rev-parse','HEAD^^')==A3 and git('rev-parse','HEAD^^^')==OLD,'lineage')
    check(git('branch','--show-current')==BRANCH,'branch')
    check(git('ls-remote','origin','refs/heads/'+BRANCH).split()==[pin,'refs/heads/'+BRANCH],'remote')
    check(not git('status','--porcelain','--untracked-files=all','--','.', '../stage_j',
                  '../registration','../registration-v2.1.0','../registration-v2.2.0','../registration-v2.3.0','../../stage_b/sources.json'),'dirty')
    check(not git('diff','--name-only',OLD,pin,'--','../stage_j','../registration',
                  '../registration-v2.1.0','../../stage_b/sources.json'),'inherited changes')
    check(not git('diff','--name-only',PARENT,pin,'--','../registration-v2.2.0',
                  '../registration-v2.3.0'),'amendment changes')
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
    code=("import sys;sys.path.insert(0,'.');import runner;"
          "sys.stdout.buffer.write(runner._worker(runner.Path(sys.argv[1]),sys.stdin.buffer.read()))")
    process=subprocess.run([sys.executable,'-I','-B','-c',code,str(source)],cwd=ROOT,
                           input=payload,capture_output=True)
    check(process.returncode==0 and not process.stderr,'worker error')
    return process.stdout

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
    except BaseException as err:
        # The committed rename is authoritative even if Python gets interrupted
        # before the filesystem call returns to this frame.
        if step=='install' and final.exists():
            if not (dest/'pending').exists() and final.read_bytes()==data:
                if not isinstance(err,Exception):
                    raise
                return
            raise RuntimeError('ambiguous installation, quarantine directory') from None
        cleared=discard(dest/'pending')
        (dest/'HOLD.json').write_bytes(encode(dict(commit=pin,phase=phase,step=step,failure=type(err).__name__,
                                                  cleared=cleared)))
        if not isinstance(err,Exception):
            raise
        raise RuntimeError('global hold during '+phase) from None

def classify(dest,pin):
    # Read-only incident triage. Never returns data, resumes a run or grants release.
    try:
        files={f.name for f in dest.iterdir()}
        if files=={'MATCHED.json'}:
            x=json.loads((dest/'MATCHED.json').read_bytes())
            if (set(x)=={'commit','matched','results'} and x['commit']==pin and
                x['matched'] is True and isinstance(x['results'],dict) and
                set(x['results'])=={'MY','monthend','clocks','panel','extended','matched_controls','interpretation'}):
                return 'installed-review-required'
        if files=={'HOLD.json'}:
            x=json.loads((dest/'HOLD.json').read_bytes())
            if x.get('commit')==pin and x.get('cleared') is True:
                return 'hold'
    except (ValueError,TypeError,AttributeError,OSError):
        pass
    return 'quarantine'

def controlled_run(archive,private_directory,pin,authorization):
    check(authorization=='STAGE K A4 AUTHORISED '+pin,'separate authorization required')
    dest=Path(private_directory).resolve()
    check(not dest.is_relative_to(J.parents[2]),'outside repo only')
    dest.mkdir(exist_ok=False)
    guard=lambda:preflight(pin,archive)
    try:
        step='guard'
        guard()
    except Exception as err:
        (dest/'HOLD.json').write_bytes(encode(dict(commit=pin,cleared=True,phase='initial integrity',failure=type(err).__name__)))
        raise
    transact(lambda b:isolated(SOURCE,b),dest,pin,guard)
