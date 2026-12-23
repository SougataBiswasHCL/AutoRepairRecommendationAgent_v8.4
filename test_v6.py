import unittest
from unittest.mock import patch
from config import runtime
from engine import load,parse,BASE
from intelligence import recommend
class V6(unittest.TestCase):
 def test_offline(self):
  with patch.dict("os.environ",{"MERACA_MODE":"offline"}):
   self.assertEqual(runtime()[0],"Offline basic")
 def test_cloud_guard(self):
  with patch.dict("os.environ",{"MERACA_MODE":"cloud","MERACA_ALLOW_CLOUD":"false"}):
   self.assertEqual(runtime()[0],"Offline basic")
 def test_recommend(self):
  pairs=load()
  for f in (BASE/"testing").glob("*.txt"):
   q=parse(f.read_bytes())
   paths,hits,actions,notes=recommend(q,pairs,"Offline basic")
   self.assertTrue(hits and actions and paths)
   self.assertFalse(notes)
 def test_llm_fallback(self):
  pairs=load()
  q=parse(next((BASE/"testing").glob("*.txt")).read_bytes())
  with patch("intelligence.complete",side_effect=RuntimeError("unavailable")):
   self.assertTrue(recommend(q,pairs,"Local Ollama")[3])
