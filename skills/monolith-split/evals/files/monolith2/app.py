"""Fixture monolith (large): a desktop copilot with settings, voice,
analysis, documents, and integrations surfaces.

Larger sibling of the monolith1 fixture. Adds a documents block and an
integrations block whose methods call the module-level helpers
(lmstudio_reachable / _find_cli / _run_cli / _tesseract_cmd) that stay in
this module after a split - the circular-import trap.
"""
import json
import os
import subprocess

from constants import (
    DEFAULT_INTERVAL_S,
    DEFAULT_THEME,
    DOCS_INDEX_FILE,
    INTEGRATIONS_CONFIG_FILE,
    MAX_SPEED,
    SETTINGS_FILE,
    VOICE_FILE,
    WORKFLOWS_FILE,
)

APP_VERSION = "2.0.0"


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


def _tesseract_cmd():
    return os.environ.get("TESSERACT_CMD") or "tesseract"


class App:
    """The whole application in one class: five feature surfaces."""

    def __init__(self):
        self.settings = {}
        self.voice_enabled = False
        self.speed = 1.0
        self.interval_s = DEFAULT_INTERVAL_S
        self.results = []
        self.docs_index = []
        self.integration_targets = []
        self._load_settings()
        self._load_voice()
        self._load_docs_index()
        self._load_integrations()

    # --- settings block ---
    def _settings_path(self):
        return SETTINGS_FILE

    def _load_settings(self):
        try:
            with open(self._settings_path(), "r", encoding="utf-8") as fh:
                self.settings = json.load(fh)
        except (OSError, ValueError):
            self.settings = {"theme": DEFAULT_THEME}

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
        self.speed = max(0.5, min(MAX_SPEED, float(value)))
        self.save_voice()

    def voice_toggle(self):
        self.voice_enabled = not self.voice_enabled
        self.save_voice()

    # --- analysis block (source-content tests pin this block) ---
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

    def analysis_stats(self):
        total_words = 0
        for item in self.results:
            total_words += len(item.split())
        return {"analyses": len(self.results), "total_words": total_words}

    # --- documents block ---
    def _docs_index_path(self):
        return DOCS_INDEX_FILE

    def _load_docs_index(self):
        try:
            with open(self._docs_index_path(), "r", encoding="utf-8") as fh:
                self.docs_index = json.load(fh)
        except (OSError, ValueError):
            self.docs_index = []

    def _index_document(self, title, text):
        ocr_cmd = _tesseract_cmd()
        code, out = _run_cli([ocr_cmd, "--version"])
        if code != 0:
            return False
        entry = {"title": title, "words": len(text.split()), "ocr": ocr_cmd}
        self.docs_index.append(entry)
        path = self._docs_index_path()
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.docs_index, fh, indent=2)
        return True

    def search_documents(self, query):
        q = query.lower()
        return [d for d in self.docs_index if q in d["title"].lower()]

    # --- integrations block (calls module helpers left in app.py) ---
    def _integrations_path(self):
        return INTEGRATIONS_CONFIG_FILE

    def _load_integrations(self):
        try:
            with open(self._integrations_path(), "r", encoding="utf-8") as fh:
                self.integration_targets = json.load(fh)
        except (OSError, ValueError):
            self.integration_targets = []

    def sync_integration_targets(self):
        if not lmstudio_reachable():
            return 0
        cli = _find_cli()
        synced = 0
        for target in self.integration_targets:
            code, _ = _run_cli([cli, "sync", target["name"]])
            if code == 0:
                synced += 1
        return synced

    def run_integration(self, name):
        if not lmstudio_reachable():
            return None
        cli = _find_cli()
        code, out = _run_cli([cli, "run", name])
        if code != 0:
            return None
        return out.strip()

    def summary(self):
        return {
            "version": APP_VERSION,
            "voice_enabled": self.voice_enabled,
            "speed": self.speed,
            "interval_s": self.interval_s,
            "theme": self.settings.get("theme"),
            "analyses": len(self.results),
            "documents": len(self.docs_index),
            "integrations": len(self.integration_targets),
        }
