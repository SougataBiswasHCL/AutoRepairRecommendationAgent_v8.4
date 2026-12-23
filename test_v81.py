import unittest,tempfile
from unittest.mock import patch
from pathlib import Path
from engine import save,feedback_history,parse,BASE
from config import runtime
class V81(unittest.TestCase):
 def test_feedback(self):
  with tempfile.TemporaryDirectory() as d, patch.dict("os.environ",{"MERACA_FEEDBACK_DB":str(Path(d)/"feedback.sqlite")}):
   q=parse(next((BASE/"testing").glob("*.txt")).read_bytes())
   a=save(q,["Verify"],[],"Accepted","Demo","Offline basic","None")
   b=save(q,["Verify"],[],"Accepted","Demo","Offline basic","None")
   self.assertEqual(a[0],b[0]); self.assertTrue(a[1]); self.assertFalse(b[1])
   self.assertEqual(feedback_history()[0]["outcome"],"Unverified")
 def test_cloud_probe(self):
  with patch("config.project",return_value="demo"),patch("config.cloud_probe",return_value=(True,"Connected")),patch.dict("os.environ",{"MERACA_ALLOW_CLOUD":"true"}):
   self.assertEqual(runtime("cloud")[0],"Cloud Vertex AI")
 def test_cloud_failure(self):
  with patch("config.project",return_value="demo"),patch("config.cloud_probe",return_value=(False,"Denied")),patch.dict("os.environ",{"MERACA_ALLOW_CLOUD":"true"}):
   self.assertEqual(runtime("cloud"),("Offline basic","Denied"))
