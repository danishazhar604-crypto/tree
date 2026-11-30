"""Local JSON persistence for First-Time Interactive Tutorial completion & settings."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict


class LocalPreferences:
    """Stores tutorial completion state and audio settings locally (offline, no accounts)."""

    def __init__(self, path: str | None = None) -> None:
        if path:
            self._path = Path(path)
        else:
            home = Path(os.path.expanduser("~"))
            self._path = home / ".tree_traversal_lab_prefs.json"
        self.data: Dict = {
            "tutorials_completed": {
                "game1": False,
                "game2": False,
                "game3": False,
            },
            "sound_enabled": False,
            "volume": 0.65,
        }
        self.load()

    def load(self) -> None:
        if self._path.exists():
            try:
                loaded = json.loads(self._path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self.data.update(loaded)
            except Exception:
                pass

    def save(self) -> None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        except Exception:
            pass

    def is_tutorial_done(self, game_key: str) -> bool:
        return bool(self.data.get("tutorials_completed", {}).get(game_key, False))

    def mark_tutorial_done(self, game_key: str) -> None:
        self.data.setdefault("tutorials_completed", {})[game_key] = True
        self.save()

    def reset_tutorials(self) -> None:
        self.data["tutorials_completed"] = {"game1": False, "game2": False, "game3": False}
        self.save()
