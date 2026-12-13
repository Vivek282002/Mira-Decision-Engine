"""Local evaluation console. Trusted identity is simulated; no real actions."""
import argparse,json,time,webbrowser
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
from datetime import datetime
from engine import load,read
from starter import TABLES
from practice.solve import Practice, rush, read as pread
from collections import defaultdict
import math
BASE=Path(__file__).resolve().parent
class State:
 def __init__(self,folder):
  self.folder=Path(folder); self.engine=load(self.folder); self.questions=list(read(self.folder,'questions')); self.last=None
  self.by_id={q['id']:q for q in self.questions}
 def evaluate(self,b):
  q=self.by_id[b['id']]; action=b.get('action','answer'); gate=int(b.get('gate',4)); start=time.perf_counter(); a=self.engine.answer(q); event='Evaluated current records'
  if action=='reset': self.engine=load(self.folder); self.last=None; event='Original dataset restored'
  elif action in ('revoke','forget'):
   name='dispatch' if action=='revoke' else 'notes'; ident=(a['decision'] or {}).get('marshal') if action=='revoke' else (a['note'] or {}).get('source')
   if ident:
    row=dict(next(r for r in self.engine.tables[name] if r['id']==ident and r['org']==q['org'])); row['access_ends' if action=='revoke' else 'forgot']=q['at']; self.last=(name,row); self.engine.upsert(*self.last); event='Event applied to affected index bucket'
   else: event='No eligible record to change'
  elif action=='replay': event=('Event applied' if self.engine.upsert(*self.last) else 'Duplicate ignored — no state change') if self.last else 'Apply an event first'
  elif action!='answer': raise ValueError('Unknown action')
  a=self.engine.answer(q); d=a['decision']; p=a['passage']; advice='Verify login with support' if not a['identity'] else 'No valid boarding pass — contact transport desk' if not p or not p['trip'] else 'Check with transport desk' if not d or d['gate'] is None else f"{'Stay at' if d['gate']==gate else 'Walk to'} Gate {d['gate']}"
  return dict(advice=advice,note=a['note'] is not None,evidence={k:a[k] for k in ('identity','passage','decision')},ms=(time.perf_counter()-start)*1000,event=event,question=q)
class Handler(BaseHTTPRequestHandler):
 def send(self,obj,status=200,kind='application/json'):
  data=(json.dumps(obj) if kind=='application/json' else obj).encode(); self.send_response(status); self.send_header('Content-Type',kind+'; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
 def do_GET(self):
  if self.path=='/': self.send((BASE/'dashboard.html').read_text(encoding='utf8'),kind='text/html')
  elif self.path=='/practice': self.send((BASE/'practice.html').read_text(encoding='utf8'),kind='text/html')
  elif self.path=='/questions': self.send(dict(folder=str(state.folder),questions=state.questions,counts={n:len(r) for n,r in state.engine.tables.items()}))
  else: self.send({'error':'Not found'},404)
 def do_POST(self):
  global state
  try:
   b=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
   if self.path=='/practice-api':
    track=b['track']; size=str(b['size']); folder=BASE/'practice'/'data'/size
    if size not in ('1000','10000'): raise ValueError('Invalid size')
    if track=='rush':
     workers=int(b.get('workers',24)); assert workers in (20,24)
     rows=rush(folder,workers); jobs={r['user']:r for r in pread(folder,'jobs')}; opens={r['user'] for r in pread(folder,'events') if r['trigger']=='open'}; seen=set(); ends=[]; full=miss=0; sample=[]
     for a in sorted(rows,key=lambda r:r['start_ms']):
      u=a['user']; failed=jobs[u]['fail_first'] and u not in seen; seen.add(u); end=a['start_ms']+(400 if failed else 1200 if a['mode']=='full' else 250)
      if not failed: ends.append(end); full+=a['mode']=='full'; miss+=u in opens and (end>120000 or a['mode']!='full')
      if len(sample)<25: sample.append(dict(a,end_ms=end,outcome='retry required' if failed else 'delivered'))
     ends.sort(); self.send(dict(deliveries=len(ends),full=full,p95_ms=ends[math.ceil(.95*len(ends))-1],last_ms=ends[-1],late=sum(x>300000 for x in ends),open_missed=miss,attempts=len(rows),sample=sample))
    else:
     e=Practice(folder,track); qs=e.queries
     if 'q' not in b and 'inputs' not in b: self.send({'queries':qs,'directory':pread(folder,'directory')})
     else:
      q=next(q for q in qs if q['q']==b['q']) if 'q' in b else dict(b['inputs'],q='custom'); before=e.answer(q,True)
      if track=='context' and b.get('scenario') in ('conflict','missing'):
       blocks=before['details']['blocks']; board=next((r for r in blocks if r['kind']=='board'),None)
       if board:
        if b['scenario']=='conflict': board['gate']=board['gate']+1
        else:
         for r in e.rows:
          if e.key(r)==e.key(q) and r['kind']=='board': r['readable']=False
       self.send(e.answer(q,True)); return
      if b.get('deactivate') and track=='people' and before['answer']['user']:
       for r in e.rows:
        if r['org']==q['org'] and r['id']==before['answer']['user']: r['active']=False
       self.send({'before':before,'after':e.answer(q,True)})
      else: self.send(before)
   elif self.path=='/load':
    folder=Path(b['folder']); state=State(folder); self.send({'ok':True})
   elif self.path=='/api': self.send(state.evaluate(b))
   else: self.send({'error':'Not found'},404)
  except (ValueError,KeyError,StopIteration,TypeError,OSError) as e: self.send({'error':str(e)},400)
if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('folder',nargs='?',default=str(BASE/'data/10000/shuttle')); p.add_argument('--port',type=int,default=8765); p.add_argument('--no-browser',action='store_true'); args=p.parse_args(); state=State(args.folder); url=f'http://127.0.0.1:{args.port}'; print(url); server=HTTPServer(('127.0.0.1',args.port),Handler)
 if not args.no_browser: webbrowser.open(url)
 server.serve_forever()
