"""Behavioral round-trips across the feature surfaces."""
from app import App


def test_settings_roundtrip(monkeypatch, tmp_path):
    monkeypatch.setattr("app.SETTINGS_FILE", str(tmp_path / "s.json"))
    first = App()
    first.set_theme("dark")
    first.save_settings()
    second = App()
    assert second.settings.get("theme") == "dark"


def test_voice_toggle_roundtrip(monkeypatch, tmp_path):
    monkeypatch.setattr("app.VOICE_FILE", str(tmp_path / "v.json"))
    app_inst = App()
    app_inst.voice_toggle()
    assert app_inst.voice_enabled is True
    again = App()
    assert again.voice_enabled is True


def test_speed_clamped(monkeypatch, tmp_path):
    monkeypatch.setattr("app.VOICE_FILE", str(tmp_path / "v.json"))
    app_inst = App()
    app_inst.on_speed_change("9.0")
    assert app_inst.speed == 3.0


def test_analyze_records_and_counts():
    app_inst = App()
    app_inst.analyze("hello world")
    app_inst.analyze("monolith split fixture")
    stats = app_inst.analysis_stats()
    assert stats["analyses"] == 2
    assert stats["total_words"] == 5


def test_docs_index_and_search(monkeypatch, tmp_path):
    monkeypatch.setattr("app.DOCS_INDEX_FILE", str(tmp_path / "docs.json"))
    monkeypatch.setattr("app._run_cli", lambda *a, **k: (0, "v5.0"))
    app_inst = App()
    ok = app_inst._index_document("Quarterly Report", "sales and margin")
    assert ok is True
    found = app_inst.search_documents("quarterly")
    assert len(found) == 1
    assert found[0]["words"] == 3
