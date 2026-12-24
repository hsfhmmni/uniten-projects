"""Run with python -I -B bootstrap.py preflight PIN ARCHIVE. No default action."""
from pathlib import Path
import sys,tempfile,subprocess

def bootstrap(root,pin):
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):
        raise RuntimeError('isolated interpreter with assertions and -B required')
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()!=pin:
        raise RuntimeError('wrong checkout')
    for path in (root,root.parent/'stage_j'):
        if path.is_symlink() or path.is_junction():
            raise RuntimeError('linked source')
        for f in path.rglob('*'):
            if f.name=='__pycache__' or f.suffix.lower() in ('.pyc','.pyo') or f.is_symlink() or f.is_junction():
                raise RuntimeError('cache or link detected before imports')
        # Compare the source with the accepted Git tree before importing even runner.
        listing=subprocess.check_output(['git','ls-tree','-r','--name-only',pin,'.'],cwd=path,text=True).splitlines()
        if set(listing)!={f.relative_to(path).as_posix() for f in path.rglob('*') if f.is_file()}:
            raise RuntimeError('checkout inventory')
        for rel in listing:
            expected=subprocess.check_output(['git','show',pin+':./'+rel],cwd=path)
            if (path/rel).read_bytes().replace(b'\r\n',b'\n')!=expected.replace(b'\r\n',b'\n'):
                raise RuntimeError('source mismatch')
    sys.path.insert(0,str(root))
    import runner
    sys._a5_bootstrap=True
    return runner

def main(args):
    if len(args) not in (3,5) or (args[0],len(args)) not in [('preflight',3),('historical',5)]:
        raise SystemExit('explicit authorised mode required')
    mode,pin,archive,*extra=args
    with tempfile.TemporaryDirectory() as cache:
        sys.pycache_prefix=cache
        runner=bootstrap(Path(__file__).resolve().parent,pin)
        if mode=='preflight':
            runner.preflight(pin,archive)
            print('Full preflight passed',pin,'without scoring')
            return
        destination,authorization=extra
        runner.controlled_run(archive,destination,pin,authorization)

if __name__=='__main__':main(sys.argv[1:])
