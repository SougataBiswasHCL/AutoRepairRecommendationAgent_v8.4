import unittest
from engine import *
from ask_assistant import answer,context
class AskTests(unittest.TestCase):
 def test_questions(self):
  pairs=load()
  for f in (BASE/"testing").glob("*.txt"):
   q=parse(f.read_bytes()); paths=select(q,False); hits=retrieve(q,pairs,paths); actions=guidance(q,hits)
   for question,expected in [("What is the amount?","Txn/Amount"),("Explain audit","Current XML audit"),("Historical matches",hits[0]["before"]["file"]),("What is a Nostro account?","General payment knowledge"),("What business rule?","Synthetic demo"),("Unrelated question","cannot reliably answer")]:
    self.assertIn(expected,answer(q,paths,hits,actions,question,"Offline basic",[]))
   self.assertIn("sop.json",context(q,paths,hits,actions,"rules")["synthetic_reference_documents"])
