"""The patch contract: tests monkeypatch constants on the app module.

Moved code must still read the *patched* values through the app module
namespace, not a private copy in whatever module the code moved to.
"""
import app as app_module
from app import App


def test_save_settings_honors_patched_path(monkeypatch, tmp_path):
    monkeypatch.setattr(app_module, "SETTINGS_FILE", str(tmp_path / "s.json"))
    app_inst = App()
    app_inst.set_theme("dark")
    app_inst.save_settings()
    assert (tmp_path / "s.json").exists()


def test_voice_path_honors_patched_constant(monkeypatch, tmp_path):
    monkeypatch.setattr(app_module, "VOICE_FILE", str(tmp_path / "v.json"))
    app_inst = App()
    assert app_inst._voice_path() == str(tmp_path / "v.json")


def test_docs_index_honors_patched_constant(monkeypatch, tmp_path):
    monkeypatch.setattr(app_module, "DOCS_INDEX_FILE",
                        str(tmp_path / "docs.json"))
    app_inst = App()
    assert app_inst._docs_index_path() == str(tmp_path / "docs.json")


def test_integrations_honors_patched_constant(monkeypatch, tmp_path):
    monkeypatch.setattr(app_module, "INTEGRATIONS_CONFIG_FILE",
                        str(tmp_path / "integrations.json"))
    app_inst = App()
    assert app_inst._integrations_path() == str(tmp_path / "integrations.json")
