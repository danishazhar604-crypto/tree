"""Offline resource paths, light white-gradient colour palette, and QSS stylesheet."""

from __future__ import annotations

import os
import sys
from pathlib import Path

PALETTE = {
    "pure_white": "#FFFFFF",
    "soft_white": "#F8FAFD",
    "light_blue": "#EAF2FF",
    "pale_teal": "#E5F5F2",
    "royal_blue": "#4779D9",
    "deep_navy": "#17324D",
    "slate": "#3B556E",
    "muted": "#647B94",
    "soft_teal": "#45A6A0",
    "muted_lavender": "#9187CB",
    "soft_emerald": "#4A9D7B",
    "warm_amber": "#D6A04B",
    "coral_error": "#D95F5F",
    "coral_bg": "#FDECEC",
    "emerald_bg": "#E8F6F0",
    "amber_bg": "#FDF5E7",
    "lavender_bg": "#F2F0FA",
    "border": "#D4E1F0",
}


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def asset_path(*parts: str) -> str:
    return str(get_base_dir() / "assets" / os.path.join(*parts))


GLOBAL_QSS = f"""
QMainWindow, QDialog {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 {PALETTE['pure_white']},
        stop:0.55 {PALETTE['soft_white']},
        stop:1 {PALETTE['light_blue']});
    color: {PALETTE['deep_navy']};
    font-family: "Segoe UI", "Calibri", "Arial", sans-serif;
}}
QLabel {{ color: {PALETTE['deep_navy']}; background: transparent; }}
QFrame#Card {{
    background-color: rgba(255, 255, 255, 244);
    border: 1px solid {PALETTE['border']};
    border-radius: 16px;
}}
QFrame#TintedCard {{
    background-color: {PALETTE['light_blue']};
    border: 1px solid #C5D9F5;
    border-radius: 14px;
}}
QFrame#HintBanner {{
    background-color: {PALETTE['amber_bg']};
    border: 1.5px solid {PALETTE['warm_amber']};
    border-radius: 12px;
}}
QFrame#TutorialOverlay {{
    background-color: rgba(255, 255, 255, 250);
    border: 2px solid {PALETTE['royal_blue']};
    border-radius: 16px;
}}
QPushButton {{
    background-color: {PALETTE['pure_white']};
    color: {PALETTE['deep_navy']};
    border: 1.5px solid {PALETTE['border']};
    border-radius: 10px;
    padding: 9px 16px;
    font-size: 14px;
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: {PALETTE['light_blue']};
    border-color: {PALETTE['royal_blue']};
}}
QPushButton#PrimaryBtn {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {PALETTE['royal_blue']}, stop:1 {PALETTE['soft_teal']});
    color: {PALETTE['pure_white']};
    border: none;
    border-radius: 12px;
    padding: 11px 22px;
    font-size: 15px;
    font-weight: 700;
}}
QPushButton#PrimaryBtn:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #3B6BC8, stop:1 #3A958F);
}}
QPushButton#SuccessBtn {{
    background-color: {PALETTE['soft_emerald']};
    color: {PALETTE['pure_white']};
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 15px;
    font-weight: 700;
}}
QPushButton#HelpBtn {{
    background-color: {PALETTE['lavender_bg']};
    color: {PALETTE['deep_navy']};
    border: 1.5px solid {PALETTE['muted_lavender']};
    border-radius: 10px;
    padding: 8px 14px;
    font-size: 14px;
    font-weight: 700;
}}
QPushButton#HelpBtn:hover {{ background-color: #E5DFF7; }}
QPushButton#NumberCard {{
    background-color: {PALETTE['pure_white']};
    color: {PALETTE['deep_navy']};
    border: 2px solid {PALETTE['royal_blue']};
    border-radius: 12px;
    font-size: 20px;
    font-weight: 800;
    min-width: 56px;
    min-height: 52px;
}}
QPushButton#NumberCard:hover {{ background-color: {PALETTE['light_blue']}; }}
QPushButton#NumberCard:disabled {{
    background-color: #E8EEF5;
    color: #9AAEC2;
    border-color: #C8D6E5;
}}
QProgressBar {{
    background-color: #E6EEF8;
    border: none;
    border-radius: 7px;
    height: 14px;
    text-align: center;
    font-weight: 700;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {PALETTE['royal_blue']}, stop:1 {PALETTE['soft_emerald']});
    border-radius: 7px;
}}
"""
