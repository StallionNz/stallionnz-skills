"""Behavioral round-trips: settings and voice persist to disk."""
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
    result = app_inst.analyze("hello world")
    assert result["words"] == 2
    assert app_inst.summary()["analyses"] == 1
