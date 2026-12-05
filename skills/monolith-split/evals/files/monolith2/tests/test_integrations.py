"""The hardest patch-contract case: module-level FUNCTIONS are patched.

The integrations block calls lmstudio_reachable / _find_cli / _run_cli,
which stay in app.py. After a split, the moved block must resolve these
through the app module at CALL time (import-time access deadlocks the
circular import). These patches are the discriminator for that.
"""
import app as app_module
from app import App


def test_run_integration_uses_patched_helpers(monkeypatch, tmp_path):
    monkeypatch.setattr(app_module, "lmstudio_reachable", lambda *a, **k: True)
    monkeypatch.setattr(app_module, "_run_cli",
                        lambda *a, **k: (0, "deployed ok"))
    app_inst = App()
    result = app_inst.run_integration("deploy")
    assert result == "deployed ok"


def test_sync_integration_counts_patched_helpers(monkeypatch, tmp_path):
    monkeypatch.setattr(app_module, "lmstudio_reachable", lambda *a, **k: True)
    monkeypatch.setattr(app_module, "_run_cli",
                        lambda *a, **k: (0, "synced"))
    monkeypatch.setattr(app_module, "INTEGRATIONS_CONFIG_FILE",
                        str(tmp_path / "integrations.json"))
    app_inst = App()
    app_inst.integration_targets = [
        {"name": "jira"}, {"name": "linear"}, {"name": "slack"}]
    assert app_inst.sync_integration_targets() == 3


def test_index_document_uses_patched_tesseract(monkeypatch, tmp_path):
    monkeypatch.setattr(app_module, "_tesseract_cmd", lambda: "FakeTess")
    monkeypatch.setattr(app_module, "_run_cli", lambda *a, **k: (0, "v5.0"))
    monkeypatch.setattr(app_module, "DOCS_INDEX_FILE",
                        str(tmp_path / "docs.json"))
    app_inst = App()
    assert app_inst._index_document("Memo", "short note") is True
    assert app_inst.docs_index[0]["ocr"] == "FakeTess"
