"""Source-content pins: these tests read app.py's source text.

A method asserted to live in app.py must not be moved without updating the
test. The analysis block is pinned here.
"""
import app as app_module


def test_analysis_block_stays_in_app():
    content = open("app.py", encoding="utf-8").read()
    assert "def analyze" in content
    assert "def run_analysis" in content
    assert "def analysis_stats" in content


def test_module_constants_still_resolve():
    assert app_module.APP_VERSION == "2.0.0"
    assert callable(app_module.lmstudio_reachable)
    assert callable(app_module._tesseract_cmd)
