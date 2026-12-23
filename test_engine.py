import unittest
from engine import *
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.pairs=load()
 def test_inventory(self):
  self.assertEqual(len(self.pairs),1002)
  self.assertFalse(load.issues)
 def test_current(self):
  for f in (BASE/"testing").glob("*.txt"):
   raw=f.read_bytes(); q=parse(raw); h=retrieve(q,self.pairs,select(q,False))
   self.assertEqual(len(h),1)
   self.assertNotEqual(q["ref"],h[0]["before"]["ref"])
   self.assertEqual(h[0]["status"],"Referred for investigation" if "Duplicate" in q["exception"] else "Approved Repair")
   self.assertIn(h[0]["before"]["file"],ask(q,select(q,False),h,guidance(q,h),"historical files"))
   self.assertEqual(raw,f.read_bytes())
 def test_self(self):
  for q,_ in self.pairs:
   self.assertTrue(all(h["before"]["ref"]!=q["ref"] for h in retrieve(q,self.pairs,select(q,False))))
 def test_legacy(self):
  q=dict(self.pairs[-1][0]); q["ref"]="NEW-LEGACY"
  self.assertTrue(retrieve(q,self.pairs,select(q,False)))
