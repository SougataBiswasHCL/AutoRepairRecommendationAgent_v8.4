import unittest
from unittest.mock import patch
from engine import load,parse,BASE
from intelligence import recommend
class V7(unittest.TestCase):
 def test_unseen(self):
  q=parse(next((BASE/"testing").glob("*.txt")).read_bytes())
  q.update(exception="Novel exception",codes=["ZZ999"],failed=[])
  with patch("intelligence.complete",side_effect=['{"paths":["Txn/Amount"]}','{"actions":["Investigate the current exception."]}']) as llm:
   paths,hits,actions,notes=recommend(q,load(),"Local Ollama")
   self.assertFalse(hits)
   self.assertEqual(llm.call_count,2)
   self.assertIn("Investigate the current exception.",actions)
