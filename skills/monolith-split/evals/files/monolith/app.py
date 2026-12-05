"""Fixture monolith: a desktop copilot's settings/voice/analysis surface.

Eval fixture for the monolith-split skill. Three cohesive method blocks
(settings, voice, analysis) plus module-level helpers.
"""
import json
import os
import subprocess

from constants import DEFAULT_INTERVAL_S, SETTINGS_FILE, VOICE_FILE

APP_VERSION = "1.0.0"


def lmstudio_reachable(timeout=3.0):
    try:
        import requests
        requests.get("http://localhost:1234/api/v0/models", timeout=timeout)
        return True
    except Exception:
        return False


def _find_cli():
    return os.environ.get("LMS_CLI") or "lms"


def _run_cli(args, timeout=120):
    try:
        proc = subprocess.run(args, capture_output=True, text=True,
                              timeout=timeout)
        return proc.returncode, proc.stdout or proc.stderr
    except Exception:
        return 1, ""


class App:
    """The whole application in one class: settings, voice, analysis."""

    def __init__(self):
        self.settings = {}
        self.voice_enabled = False
        self.speed = 1.0
        self.interval_s = DEFAULT_INTERVAL_S
        self.results = []
        self._load_settings()
        self._load_voice()

    # --- settings block ---
    def _settings_path(self):
        return SETTINGS_FILE

    def _load_settings(self):
        try:
            with open(self._settings_path(), "r", encoding="utf-8") as fh:
                self.settings = json.load(fh)
        except (OSError, ValueError):
            self.settings = {}

    def save_settings(self):
        path = self._settings_path()
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.settings, fh, indent=2)

    def set_theme(self, theme):
        self.settings["theme"] = theme

    # --- voice block ---
    def _voice_path(self):
        return VOICE_FILE

    def _load_voice(self):
        try:
            with open(self._voice_path(), "r", encoding="utf-8") as fh:
                data = json.load(fh)
            self.voice_enabled = bool(data.get("enabled", False))
            self.speed = float(data.get("speed", 1.0))
        except (OSError, ValueError):
            self.voice_enabled = False
            self.speed = 1.0

    def save_voice(self):
        data = {"enabled": self.voice_enabled, "speed": self.speed}
        path = self._voice_path()
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)

    def on_speed_change(self, value):
        self.speed = max(0.5, min(3.0, float(value)))
        self.save_voice()

    def voice_toggle(self):
        self.voice_enabled = not self.voice_enabled
        self.save_voice()

    # --- analysis block ---
    def analyze(self, text):
        if not text:
            return None
        self.results.append(text)
        return {"text": text, "words": len(text.split())}

    def _parse_result(self, raw):
        return raw.get("text", "") if raw else ""

    def run_analysis(self, text):
        if not lmstudio_reachable():
            return None
        cli = _find_cli()
        code, out = _run_cli([cli, "analyze", text])
        if code != 0:
            return None
        return self._parse_result({"text": out})

    def summary(self):
        return {
            "version": APP_VERSION,
            "voice_enabled": self.voice_enabled,
            "speed": self.speed,
            "interval_s": self.interval_s,
            "theme": self.settings.get("theme"),
            "analyses": len(self.results),
        }
