"""Full-run wall time and peak RSS via fresh subprocess (Windows/Linux/macOS)."""
import argparse, json, subprocess, sys, time, platform, shutil, tempfile
from pathlib import Path
from engine import load,read

def main():
 p=argparse.ArgumentParser(); p.add_argument('--sizes',nargs='+',default=['1000','10000']); p.add_argument('--approaches',nargs='+',default=['baseline','entry']); a=p.parse_args()
 for size in a.sizes:
  folder=Path('data')/size/'shuttle'
  for approach in a.approaches:
   output=Path(f'bench-{size}-{approach}.jsonl'); cmd=[sys.executable,'engine.py',str(folder)]+(['--baseline'] if approach=='baseline' else [])
   with tempfile.TemporaryDirectory() as tmp:
    metric=Path(tmp)/'rss.json'
    cmd=[sys.executable,'measured_run.py',str(metric),str(folder),'--output',str(output)]+(['--baseline'] if approach=='baseline' else [])
    start=time.perf_counter(); subprocess.run(cmd,check=True); elapsed=time.perf_counter()-start
    peak=json.loads(metric.read_text(encoding='utf8'))
   # Separate update + answer measurement, excluding initial load.
   e=load(folder,approach=='entry'); q=next(q for q in read(folder,'questions') if q['login'].lower()=='mira.sen@tamarind.example' and '08:53' in q['at']); ans=e.answer(q); row=next(r for r in read(folder,'dispatch') if r['id']==ans['decision']['marshal']); row['access_ends']=q['at']; start=time.perf_counter(); e.upsert('dispatch',row); e.answer(q); update=time.perf_counter()-start
   print(json.dumps(dict(size=size,approach=approach,seconds=elapsed,peak_mib=peak,update_seconds=update,machine=platform.platform())),flush=True)
   subprocess.run([sys.executable,'check.py','shuttle',size,str(output)],check=True)
if __name__=='__main__':main()
