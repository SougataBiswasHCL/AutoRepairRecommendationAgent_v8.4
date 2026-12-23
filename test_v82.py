import unittest
from unittest.mock import patch
from engine import load,parse,BASE
from intelligence import recommend
class V82(unittest.TestCase):
 def test_recovery(self):
  q=parse(next((BASE/"testing").glob("*.txt")).read_bytes())
  with patch("intelligence.complete",side_effect=['{"paths":["Txn/Amount"]}',TypeError("SDK"),'```json\n{"actions":["Verify current evidence."]}\n```']) as call:
   _,_,actions,notes=recommend(q,load(),"Cloud Vertex AI")
   self.assertIn("Verify current evidence.",actions)
   self.assertFalse(notes)
   self.assertEqual(call.call_args_list[-1].args[-1],False)
 def test_empty_response(self):
  q=parse(next((BASE/"testing").glob("*.txt")).read_bytes())
  with patch("intelligence.complete",side_effect=['{"paths":["Txn/Amount"]}',None,'{"actions":["Check evidence."]}']):
   self.assertIn("Check evidence.",recommend(q,load(),"Cloud Vertex AI")[2])
 def test_invalid_response(self):
  q=parse(next((BASE/"testing").glob("*.txt")).read_bytes())
  with patch("intelligence.complete",side_effect=['{"paths":["Txn/Amount"]}','{"actions":null}','{"actions":[123]}']):
   _,_,actions,notes=recommend(q,load(),"Cloud Vertex AI")
   self.assertTrue(actions and notes)
