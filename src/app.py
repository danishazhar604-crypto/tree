"""Main Dashboard, Results & Overall Performance screen, Settings Dialog, and App Window for Tree Traversal Lab."""

from __future__ import annotations

from typing import List, Tuple

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QSlider,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .game_screens import Game01DrawWorkspace, Game02SequenceWorkspace, Game03FixArrowsWorkspace
from .help_system import MainInstructionsDialog, TraversalRuleDemoWidget
from .resources import GLOBAL_QSS, PALETTE, asset_path
from .sound_manager import SoundManager
from .tutorial_store import LocalPreferences


class SettingsDialog(QDialog):
    """Audio settings (default muted), Reset Tutorials option, and Full-Screen toggle."""

    def __init__(self, prefs: LocalPreferences, sound: SoundManager, toggle_fs_cb, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Settings — Tree Traversal Lab")
        self.resize(440, 310)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(14)

        t = QLabel("Settings & Tutorials")
        t.setStyleSheet(f"font-size: 22px; font-weight: 800; color: {PALETTE['deep_navy']};")
        lay.addWidget(t)

        chk = QCheckBox("Enable Sound Effects (Default: Muted)")
        chk.setChecked(sound.enabled)
        chk.toggled.connect(lambda on: (sound.set_enabled(on), prefs.data.__setitem__("sound_enabled", on), prefs.save()))
        lay.addWidget(chk)

        vrow = QHBoxLayout()
        vrow.addWidget(QLabel("Volume:"))
        sl = QSlider(Qt.Orientation.Horizontal)
        sl.setRange(0, 100)
        sl.setValue(int(sound.volume * 100))
        sl.valueChanged.connect(lambda v: (sound.set_volume(v / 100.0), prefs.data.__setitem__("volume", v / 100.0), prefs.save()))
        vrow.addWidget(sl, 1)
        lay.addLayout(vrow)

        b_reset_tut = QPushButton("Reset First-Time Tutorials (Show Again)")
        b_reset_tut.clicked.connect(prefs.reset_tutorials)
        lay.addWidget(b_reset_tut)

        b_fs = QPushButton("Toggle Full-Screen (F11)")
        b_fs.clicked.connect(toggle_fs_cb)
        lay.addWidget(b_fs)

        b_ok = QPushButton("Save & Close")
        b_ok.setObjectName("PrimaryBtn")
        b_ok.clicked.connect(self.accept)
        lay.addWidget(b_ok, alignment=Qt.AlignmentFlag.AlignRight)


class TreeTraversalWindow(QMainWindow):
    """Top-level desktop window for Tree Traversal Lab."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Tree Traversal Lab — Class 12 CS Interactive Game")
        self.setWindowIcon(QIcon(asset_path("icons", "app_icon.png")))
        self.resize(1280, 760)
        self.setMinimumSize(1160, 680)
        self.setStyleSheet(GLOBAL_QSS)

        self.prefs = LocalPreferences()
        self.sound = SoundManager(
            enabled=bool(self.prefs.data.get("sound_enabled", False)),
            volume=float(self.prefs.data.get("volume", 0.65)),
        )
        self.history: List[Tuple[str, int, int, int]] = []

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.dashboard = self._build_dashboard()
        self.game1 = Game01DrawWorkspace(self.prefs, self.sound)
        self.game2 = Game02SequenceWorkspace(self.prefs, self.sound)
        self.game3 = Game03FixArrowsWorkspace(self.prefs, self.sound)
        self.results_page = QWidget()
        self._results_lay = QVBoxLayout(self.results_page)
        self._results_lay.setContentsMargins(40, 28, 40, 28)

        for w in (self.dashboard, self.game1, self.game2, self.game3, self.results_page):
            self.stack.addWidget(w)

        for g in (self.game1, self.game2, self.game3):
            g.back_to_dashboard.connect(lambda: self.stack.setCurrentWidget(self.dashboard))
            g.round_finished.connect(self._show_results)

        QShortcut(QKeySequence("F11"), self).activated.connect(self.toggle_fullscreen)

    def _build_dashboard(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(42, 28, 42, 28)
        lay.setSpacing(18)

        # Header Row with clearly visible HOW TO PLAY button
        top = QHBoxLayout()
        title_box = QVBoxLayout()
        t = QLabel("TREE TRAVERSAL LAB")
        t.setStyleSheet(f"font-size: 38px; font-weight: 800; color: {PALETTE['deep_navy']};")
        s = QLabel("Class 12 Computer Science  ·  Master In-Order, Pre-Order & Post-Order Traversals")
        s.setStyleSheet(f"font-size: 15px; font-weight: 600; color: {PALETTE['slate']};")
        title_box.addWidget(t)
        title_box.addWidget(s)
        top.addLayout(title_box)
        top.addStretch()

        b_how = QPushButton("  HOW TO PLAY")
        b_how.setObjectName("HelpBtn")
        b_how.setIcon(QIcon(asset_path("icons", "help.png")))
        b_how.setFixedHeight(46)
        b_how.clicked.connect(lambda: MainInstructionsDialog(self).exec())
        top.addWidget(b_how)

        b_set = QPushButton("  Settings")
        b_set.setIcon(QIcon(asset_path("icons", "settings.png")))
        b_set.setFixedHeight(46)
        b_set.clicked.connect(lambda: SettingsDialog(self.prefs, self.sound, self.toggle_fullscreen, self).exec())
        top.addWidget(b_set)
        lay.addLayout(top)

        # Quick Visual Rules Strip (3 animated mini binary trees)
        rules_row = QHBoxLayout()
        rules_row.setSpacing(14)
        for key, name, rule, col in [
            ("inorder", "In-Order", "LEFT → ROOT → RIGHT", PALETTE["royal_blue"]),
            ("preorder", "Pre-Order", "ROOT → LEFT → RIGHT", PALETTE["soft_emerald"]),
            ("postorder", "Post-Order", "LEFT → RIGHT → ROOT", PALETTE["warm_amber"]),
        ]:
            card = QFrame()
            card.setObjectName("Card")
            cl = QHBoxLayout(card)
            cl.setContentsMargins(14, 10, 14, 10)
            cl.addWidget(TraversalRuleDemoWidget(key))
            txt = QVBoxLayout()
            txt.addStretch()
            txt.addWidget(QLabel(f"<span style='font-size:17px;font-weight:800;color:{col};'>{name}</span>"))
            txt.addWidget(QLabel(f"<b>{rule}</b>"))
            txt.addStretch()
            cl.addLayout(txt)
            rules_row.addWidget(card)
        lay.addLayout(rules_row)

        # 3 Interactive Game Mode Cards
        modes_row = QHBoxLayout()
        modes_row.setSpacing(18)
        mode_specs = [
            ("GAME 01", "Draw Traversal Directions", "Click node dots in exact visiting order to automatically draw directional arrows.", "game1.png", PALETTE["royal_blue"], lambda: self._launch_game(self.game1)),
            ("GAME 02", "Complete Traversal Sequence", "Inspect the binary tree and fill the answer boxes using number-selection cards.", "game2.png", PALETTE["soft_emerald"], lambda: self._launch_game(self.game2)),
            ("GAME 03", "Fix the Wrong Arrows", "Spot arrows pointing the wrong way on the tree and click them to reverse direction.", "game3.png", PALETTE["warm_amber"], lambda: self._launch_game(self.game3)),
        ]
        for tag, title, desc, ico, col, cb in mode_specs:
            card = QFrame()
            card.setObjectName("Card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(20, 18, 20, 18)
            cl.setSpacing(10)

            icon_l = QLabel()
            px = QPixmap(asset_path("icons", ico))
            if not px.isNull():
                icon_l.setPixmap(px.scaled(52, 52, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            cl.addWidget(icon_l)
            cl.addWidget(QLabel(f"<span style='font-size:12px;font-weight:800;color:{col};'>{tag}</span>"))
            cl.addWidget(QLabel(f"<span style='font-size:19px;font-weight:800;color:{PALETTE['deep_navy']};'>{title}</span>"))
            dl = QLabel(desc)
            dl.setWordWrap(True)
            dl.setStyleSheet(f"font-size: 13.5px; color: {PALETTE['slate']};")
            cl.addWidget(dl)
            cl.addStretch()

            btn = QPushButton(f"Play {tag}")
            btn.setObjectName("PrimaryBtn")
            btn.clicked.connect(cb)
            cl.addWidget(btn)
            modes_row.addWidget(card)

        lay.addLayout(modes_row, 1)
        return page

    def _launch_game(self, workspace) -> None:
        workspace.start_new_round()
        self.stack.setCurrentWidget(workspace)

    def _show_results(self, game_title: str, score: int, max_score: int, mistakes: int) -> None:
        self.history.append((game_title, score, max_score, mistakes))
        while self._results_lay.count():
            w = self._results_lay.takeAt(0).widget()
            if w:
                w.deleteLater()

        pct = int(round((score / max(1, max_score)) * 100))
        badge_file = "traversal_master.png" if pct >= 85 else ("tree_explorer.png" if pct >= 60 else "keep_practicing.png")
        badge_name = "Traversal Master" if pct >= 85 else ("Tree Explorer" if pct >= 60 else "Keep Practicing")

        head = QLabel(f"Round Complete — {game_title}")
        head.setStyleSheet(f"font-size: 28px; font-weight: 800; color: {PALETTE['deep_navy']};")
        self._results_lay.addWidget(head)

        card = QFrame()
        card.setObjectName("Card")
        cl = QHBoxLayout(card)
        cl.setContentsMargins(28, 24, 28, 24)
        cl.setSpacing(24)

        b_img = QLabel()
        bp = QPixmap(asset_path("badges", badge_file))
        if not bp.isNull():
            b_img.setPixmap(bp.scaled(160, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        cl.addWidget(b_img)

        stats = QVBoxLayout()
        stats.addWidget(QLabel(f"<span style='font-size:24px;font-weight:800;color:{PALETTE['soft_emerald']};'>{badge_name}</span>"))
        stats.addWidget(QLabel(f"<span style='font-size:32px;font-weight:800;color:{PALETTE['royal_blue']};'>{score} / {max_score}  ({pct}%)</span>"))
        stats.addWidget(QLabel(f"Total Mistakes: {mistakes}"))
        bar = QProgressBar()
        bar.setMaximum(100)
        bar.setValue(pct)
        stats.addWidget(bar)

        hist_lines = [f"• {g}: {s}/{m} ({int(round(s/max(1,m)*100))}%)" for g, s, m, _ in self.history[-5:]]
        stats.addWidget(QLabel("<b>Session Performance History:</b><br>" + "<br>".join(hist_lines)))
        cl.addLayout(stats, 1)
        self._results_lay.addWidget(card)
        self._results_lay.addStretch()

        b_home = QPushButton("Back to Dashboard")
        b_home.setObjectName("PrimaryBtn")
        b_home.clicked.connect(lambda: self.stack.setCurrentWidget(self.dashboard))
        self._results_lay.addWidget(b_home, alignment=Qt.AlignmentFlag.AlignRight)
        self.stack.setCurrentWidget(self.results_page)

    def toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
