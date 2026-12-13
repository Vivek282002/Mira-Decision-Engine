import unittest
from pathlib import Path
from engine import load,read
ROOT=Path(__file__).parent/'data/1000/shuttle'
class Safety(unittest.TestCase):
    def setUp(self):
        self.e=load(ROOT)
        self.qs=[q for q in read(ROOT,'questions') if q['login'].lower()=='mira.sen@tamarind.example']
    def test_timeline(self):
        a=[self.e.answer(q) for q in self.qs]
        self.assertEqual([x['decision']['gate'] for x in a[:3]],[4,None,7])
        self.assertIsNotNone(a[2]['note']); self.assertIsNone(a[3]['note'])
    def test_duplicate_and_revocation(self):
        q=self.qs[2]; a=self.e.answer(q)
        row=next(r for r in read(ROOT,'dispatch') if r['id']==a['decision']['marshal'])
        self.assertFalse(self.e.upsert('dispatch',row)); self.assertEqual(a,self.e.answer(q))
        row['access_ends']=q['at']; self.assertTrue(self.e.upsert('dispatch',row)); self.assertNotEqual(self.e.answer(q)['decision']['gate'],7)
        self.assertFalse(self.e.upsert('dispatch',row))
    def test_cross_org(self):
        q=dict(self.qs[0],org='UNKNOWN'); self.assertIsNone(self.e.answer(q)['identity'])
    def test_forget_update(self):
        q=self.qs[2]; a=self.e.answer(q); row=next(r for r in read(ROOT,'notes') if r['id']==a['note']['source'])
        row['forgot']=q['at']; self.e.upsert('notes',row); self.assertIsNone(self.e.answer(q)['note'])
    def test_alias_key_change(self):
        q=self.qs[0]; a=self.e.answer(q)
        row=next(r for r in read(ROOT,'aliases') if r['id']==a['identity']['alias'])
        row['email']='changed@tamarind.example'; self.e.upsert('aliases',row)
        self.assertIsNone(self.e.answer(q)['identity'])
        self.assertEqual(self.e.answer(dict(q,login=row['email']))['identity'],a['identity'])
    def test_inactive_staff(self):
        q=self.qs[0]; a=self.e.answer(q)
        row=next(r for r in read(ROOT,'staff') if r['staff']==a['identity']['staff'] and r['org']==q['org'])
        row['active']=False; self.e.upsert('staff',row)
        self.assertTrue(all(self.e.answer(q)[k] is None for k in ('identity','passage','decision','note')))
    def test_future_and_conflict(self):
        q=self.qs[2]; a=self.e.answer(q)
        row=next(r for r in read(ROOT,'dispatch') if r['id']==a['decision']['marshal'])
        row.update(id='test-new',revision=999,gate=99,at='2026-12-14T09:59+05:30')
        self.e.upsert('dispatch',row); self.assertEqual(a,self.e.answer(q))
        row['at']=q['at']; self.e.upsert('dispatch',row)
        self.assertIsNone(self.e.answer(q)['decision']['gate'])
    def test_cancel(self):
        q=self.qs[2]; a=self.e.answer(q)
        row=next(r for r in read(ROOT,'mail') if r['id']==a['passage']['mail'])
        row.update(id='test-cancel',body='Pass 999999 | Cancel | 2026-12-14')
        self.e.upsert('mail',row); result=self.e.answer(q)
        self.assertEqual(result['passage']['mail'],'test-cancel')
        self.assertIsNone(result['passage']['trip']); self.assertIsNone(result['decision']); self.assertIsNone(result['note'])
if __name__=='__main__':unittest.main()
