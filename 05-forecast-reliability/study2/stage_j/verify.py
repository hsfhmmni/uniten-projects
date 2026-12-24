"""Run from the implementation directory. No Stage K execution."""
from pathlib import Path
import sys,subprocess,json,tempfile
from lock import validate,HOME
from custody import schedule,month,number
from pipeline import check,rows
if __name__=='__main__':
    validate()
    start='2027-01'
    saved=json.loads((HOME/'schedule.json').read_text())
    check(saved==schedule(start),'schedule mismatch')
    check(sum(bool(r['issue']) for r in saved)==48 and saved[-1]['day']=='2032-03-31','follow-up')
    def run(*args):
        return subprocess.check_output([sys.executable,'-B',*args],cwd=HOME,text=True,stderr=subprocess.STDOUT)
    for cmd in [('-m','unittest','models.test_models','metrics.test_metrics','test_operational','-v'),
                ('independent/check.py',)]:
        print(run(*cmd))
    logs=[run('exercise.py') for _ in range(2)]
    check(logs[0]==logs[1],'isolated repeat failed')
    check(json.loads(logs[0])==json.loads((HOME/'reference_run.json').read_text()),'unexpected fingerprint')
    print('Two matching isolated runs',logs[0].strip())
    if len(sys.argv)==3:
        print(run('receipt_check.py',*sys.argv[1:]))
    else:print('External receipt not rechecked. Supply OpenSSL path and trusted certificate bundle.')
