"""Offline WAV sound effects manager (default muted)."""

from __future__ import annotations

import os
from typing import Dict
from .resources import asset_path

try:
    from PySide6.QtCore import QUrl
    from PySide6.QtMultimedia import QSoundEffect
    _HAS_MEDIA = True
except Exception:
    _HAS_MEDIA = False


class SoundManager:
    FILES = {
        "correct": "correct.wav",
        "error": "error.wav",
        "click": "click.wav",
        "complete": "complete.wav",
    }

    def __init__(self, enabled: bool = False, volume: float = 0.65) -> None:
        self.enabled = enabled
        self.volume = max(0.0, min(1.0, volume))
        self._fx: Dict[str, object] = {}
        if _HAS_MEDIA:
            for k, f in self.FILES.items():
                p = asset_path("sounds", f)
                if os.path.exists(p):
                    e = QSoundEffect()
                    e.setSource(QUrl.fromLocalFile(p))
                    e.setVolume(self.volume)
                    self._fx[k] = e

    def set_enabled(self, on: bool) -> None:
        self.enabled = bool(on)

    def set_volume(self, v: float) -> None:
        self.volume = max(0.0, min(1.0, v))
        if _HAS_MEDIA:
            for e in self._fx.values():
                e.setVolume(self.volume)  # type: ignore[attr-defined]

    def play(self, key: str) -> None:
        if not self.enabled or not _HAS_MEDIA:
            return
        e = self._fx.get(key)
        if e is not None:
            e.play()  # type: ignore[attr-defined]
