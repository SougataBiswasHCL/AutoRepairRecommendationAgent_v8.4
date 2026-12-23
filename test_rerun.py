import unittest, runpy, sys
from unittest.mock import patch, Mock
from pathlib import Path

class EntrypointTest(unittest.TestCase):
    def test_main_called_on_every_rerun(self):
        app = Mock()
        with patch.dict(sys.modules, {"app": app}):
            for _ in range(3):
                runpy.run_path(str(Path(__file__).with_name("streamlit_app.py")))
        self.assertEqual(app.main.call_count, 3)
