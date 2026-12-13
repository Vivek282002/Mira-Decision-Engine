"""Deterministic shuttle decision engine; no checker data is read."""
import argparse, json, re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from starter import read, TABLES

DAY = '2026-12-14'
PASS = re.compile(r'Pass (\d+) \| (?:Board (\S+)|Cancel) \| 2026-12-14')
TIME_FIELDS = ('start','end','sent','received','at','access_ends','forgot')

def normalize(row):
    return {k: datetime.fromisoformat(v) if k in TIME_FIELDS and isinstance(v,str) else v for k,v in row.items()}

def visible(start,end,at):
    return start <= at and (end is None or at < end)

class Engine:
    def __init__(self, tables, indexed=True):
        self.indexed = indexed
        self.tables = {name: [normalize(r) for r in rows] for name,rows in tables.items()}
        self.rebuild()

    def rebuild(self):
        self.index = {name: defaultdict(list) for name in TABLES}
        self.keys = {'staff':lambda r:(r['org'],r['staff']), 'aliases':lambda r:(r['org'],r['email'].lower()), 'mail':lambda r:(r['org'],r['to'].lower()), 'dispatch':lambda r:(r['org'],r['trip'],r['day']), 'notes':lambda r:(r['org'],r['owner'])}
        self.by_staff = defaultdict(list)
        self.positions = {name: {(r['org'],r['id']): i for i,r in enumerate(rows)} for name,rows in self.tables.items()} if self.indexed else {}
        if self.indexed:
            for name,rows in self.tables.items():
                for r in rows:
                    self.index[name][self.keys[name](r)].append(r)
                    if name=='aliases': self.by_staff[r['org'],r['staff']].append(r)

    def lookup(self,name,key):
        if self.indexed: return self.index[name].get(key,())
        return (r for r in self.tables[name] if self.keys[name](r)==key)

    def alias(self,org,email,at):
        matches=[r for r in self.lookup('aliases',(org,email.lower())) if visible(r['start'],r['end'],at) and any(s['active'] for s in self.lookup('staff',(org,r['staff'])))]
        return matches[0] if len(matches)==1 else None

    def answer(self,q):
        q=normalize(q); org=q['org']; at=q['at']
        out=dict(q=q['id'],identity=None,passage=None,decision=None,note=None)
        login=self.alias(org,q['login'],at)
        if login is None: return out
        staff=login['staff']; out['identity']={'staff':staff,'alias':login['id']}
        aliases=self.by_staff.get((org,staff),()) if self.indexed else (r for r in self.tables['aliases'] if r['org']==org and r['staff']==staff)
        addresses={r['email'].lower() for r in aliases}
        candidates=[]
        for address in addresses:
            for m in self.lookup('mail',(org,address)):
                if m['sender'].lower()!='tickets@tamarind.example' or max(m['sent'],m['received'])>at: continue
                match=PASS.fullmatch(m['body'].split('\n',1)[0])
                if not match: continue
                recipient=self.alias(org,m['to'],m['sent'])
                if recipient is None or recipient['staff']!=staff: continue
                candidates.append((int(match[1]),m['sent'],m,recipient,match[2]))
        if not candidates: return out
        _,_,m,a,trip=max(candidates,key=lambda x:x[:2])
        out['passage']={'mail':m['id'],'alias':a['id'],'trip':trip}
        if trip is None: return out
        records=[r for r in self.lookup('dispatch',(org,trip,DAY)) if visible(r['at'],r['access_ends'],at)]
        def latest(kind,status):
            return max((r for r in records if r['kind']==kind and r['status']==status),key=lambda r:(r['revision'],r['at']),default=None)
        sheet=latest('sheet','approved'); marshal=latest('marshal','confirmed')
        if sheet:
            out['decision']={'route':sheet['route'],'sheet':sheet['id'],'marshal':marshal['id'] if marshal else None,'gate':sheet['gate'] if marshal and sheet['gate']==marshal['gate'] else None}
        note=max((r for r in self.lookup('notes',(org,staff)) if visible(r['start'],r['forgot'],at)),key=lambda r:r['start'],default=None)
        if note: out['note']={'source':note['id'],'text':note['text']}
        return out

    def upsert(self,name,row):
        """Replace by organization and record ID; identical replay is a no-op."""
        row=normalize(row)
        key=(row['org'],row['id'])
        rows=self.tables[name]
        if not self.indexed:
            for i,old in enumerate(rows):
                if (old['org'],old['id'])==key:
                    if old==row: return False
                    rows[i]=row; return True
            rows.append(row); return True
        i=self.positions[name].get(key)
        if i is not None:
            old=rows[i]
            if old==row: return False
            oldkey=self.keys[name](old)
            bucket=self.index[name][oldkey]
            bucket.remove(old)
            if not bucket: del self.index[name][oldkey]
            if name=='aliases':
                k=(old['org'],old['staff']); self.by_staff[k].remove(old)
                if not self.by_staff[k]: del self.by_staff[k]
            rows[i]=row
        else:
            self.positions[name][key]=len(rows); rows.append(row)
        self.index[name][self.keys[name](row)].append(row)
        if name=='aliases': self.by_staff[row['org'],row['staff']].append(row)
        return True

def load(folder,indexed=True):
    return Engine({n:list(read(Path(folder),n)) for n in TABLES},indexed)

def main():
    p=argparse.ArgumentParser(); p.add_argument('folder',type=Path); p.add_argument('--baseline',action='store_true'); p.add_argument('--output',type=Path); a=p.parse_args()
    e=load(a.folder,not a.baseline)
    import sys
    f=a.output.open('w',encoding='utf-8') if a.output else sys.stdout
    try:
        for q in read(a.folder,'questions'): print(json.dumps(e.answer(q),ensure_ascii=False),file=f)
    finally:
        if a.output: f.close()
if __name__=='__main__': main()
