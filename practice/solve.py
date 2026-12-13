"""Data-driven optional practice tracks. No checker fingerprints are read."""
import argparse,json,heapq,time
from pathlib import Path
from collections import defaultdict,Counter

def read(folder,name):
 with (Path(folder)/(name+'.jsonl')).open(encoding='utf8') as f: return [json.loads(l) for l in f if l.strip()]
def norm(s): return s.strip().casefold()
class Practice:
 def __init__(self,folder,track,indexed=True):
  self.track=track; self.indexed=indexed; self.rows=read(folder,{'people':'directory','memory':'facts','context':'blocks'}[track]); self.index=defaultdict(list)
  self.queries=read(folder,track+'_queries')
  for r in self.rows: self.index[self.key(r)].append(r)
 def key(self,r): return (r['org'],r['route'],r['day']) if self.track=='context' else (r['org'],r['route'])
 def answer(self,q,details=False):
  candidates=self.index.get(self.key(q),[]) if self.indexed else self.rows
  rows=[r for r in candidates if self.key(r)==self.key(q)]; extra={'inspected':len(candidates)}
  if self.track=='people':
   matches=[r for r in rows if r['state']=='member' and r['active'] and (q['role'] is None or r['role']==q['role']) and (r['id']==q['caller'] if norm(q['name'])=='me' else norm(r['name'])==norm(q['name']))]
   a=dict(q=q['q'],action='match' if len(matches)==1 else 'ask' if matches else 'none',user=matches[0]['id'] if len(matches)==1 else None); extra['eligible_roles']=sorted({r['role'] for r in matches}); extra['counts']=dict(Counter('active' if r['state']=='member' and r['active'] else 'deactivated' if r['state']=='member' else r['state'] for r in self.rows if r['org']==q['org'])) if details else {}
  elif self.track=='memory':
   at=q['at']; plan=q['as_of'] or at
   valid=[r for r in rows if r['owner'] in (None,q['viewer']) and r['start']<=plan and (r['end'] is None or plan<r['end']) and all(r[k] is None or at<r[k] for k in ('forgot_at','revoked_at'))]
   values={r['field']:r['value'] for r in valid}; a=dict(q=q['q'],gate=values.get('gate'),note=values.get('note'),sources=sorted(r['id'] for r in valid)); extra.update(plan_time=plan,request_time=at)
  else:
   eligible=[r for r in rows if r['readable']]; selected=[max((r for r in eligible if r['kind']==kind and r['state']==status),key=lambda r:r['rev'],default=None) for kind,status in [('docs','approved'),('board','confirmed')]]; selected=[r for r in selected if r]; ok=len(selected)==2 and selected[0]['gate']==selected[1]['gate']; gate=selected[0]['gate'] if ok else None; packed=selected[:]; cost=sum(r['cost'] for r in packed); topics=set()
   if ok:
    for r in sorted(eligible,key=lambda r:(r['cost'],r['id'])):
     if r['kind']=='guide' and r['state']=='approved' and r['gate']==gate and r['topic'] not in topics and cost+r['cost']<=q['budget']: packed.append(r); topics.add(r['topic']); cost+=r['cost']
   a=dict(q=q['q'],action='print' if ok else 'hold',gate=gate,citations=sorted(r['id'] for r in selected),packed=[r['id'] for r in packed]); extra.update(cost=cost,blocks=packed,reason='Confirmed agreement' if ok else 'Missing confirmation' if len(selected)<2 else 'Conflicting gates')
  return dict(answer=a,details=extra) if details else a

def rush(folder,workers=24):
 jobs={r['user']:r for r in read(folder,'jobs')}; opens={r['user'] for r in read(folder,'events') if r['trigger']=='open'}; lanes=[(0,i) for i in range(workers)]; heapq.heapify(lanes); out=[]
 # Schedule failures first within each priority class; reserve retry release times.
 def attempt(uid,mode,failed=False,release=0):
  t,w=heapq.heappop(lanes); t=max(t,release); end=t+(400 if failed else 1200 if mode=='full' else 250); heapq.heappush(lanes,(end,w)); out.append(dict(user=uid,worker=w,start_ms=t,mode=mode,gate=None if failed else jobs[uid]['gate'])); return end
 def phase(ids,full_count):
  retry={}; ids=sorted(ids,key=lambda u:(not jobs[u]['fail_first'],u)); modes={u:'full' if i<full_count else 'basic' for i,u in enumerate(ids)}
  for u in ids:
   if jobs[u]['fail_first']: retry[u]=attempt(u,modes[u],True)+2000
  for u in sorted(ids,key=lambda u:(u in retry,retry.get(u,0),u)): attempt(u,modes[u],release=retry.get(u,0))
 phase(opens,len(opens)); rest=set(jobs)-opens
 # Conservative capacity bound leaves a small tail margin for worker imbalance.
 available=sum(max(0,300000-t) for t,w in lanes); base=len(rest)*250+sum(jobs[u]['fail_first'] for u in rest)*400; full=max(0,min(len(rest),(available-base-workers*1200)//950)); phase(rest,full)
 return out

def main():
 p=argparse.ArgumentParser(); p.add_argument('track',choices=['people','memory','context','rush']); p.add_argument('folder',type=Path); p.add_argument('--output',required=True,type=Path); p.add_argument('--workers',type=int,choices=[20,24],default=24); p.add_argument('--baseline',action='store_true'); a=p.parse_args(); t=time.perf_counter()
 if a.track=='rush': rows=rush(a.folder,a.workers)
 else:
  e=Practice(a.folder,a.track,not a.baseline); rows=[e.answer(q) for q in e.queries]
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('w',encoding='utf8') as f:
  for r in rows: f.write(json.dumps(r,ensure_ascii=False)+'\n')
 print(f'{len(rows)} rows | {time.perf_counter()-t:.3f} seconds')
if __name__=='__main__': main()
