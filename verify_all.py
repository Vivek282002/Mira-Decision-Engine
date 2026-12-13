import subprocess,sys
from pathlib import Path
base=Path(__file__).resolve().parent
def run(*args): subprocess.run([sys.executable,*args],cwd=base,check=True)
for size,name in [('1000','pilot'),('10000','rollout')]:
 run('engine.py',f'data/{size}/shuttle','--output',name+'.jsonl');run('check.py','shuttle',size,name+'.jsonl')
 for track in ('people','memory','context','rush'):
  out=f'practice/results/{size}-{track}.jsonl';run('practice/solve.py',track,f'practice/data/{size}','--output',out);run('practice/check.py',track,size,out)
run('practice/solve.py','rush','practice/data/10000','--workers','20','--output','practice/results/10000-rush-20.jsonl');run('practice/check.py','rush','10000','practice/results/10000-rush-20.jsonl','--workers','20');run('-m','unittest','-v','test_engine')
