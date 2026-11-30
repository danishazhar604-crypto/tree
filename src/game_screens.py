"""Complete workspaces for Game 01, Game 02, and Game 03 with always-available Help, Hints, and Guided Tutorials."""

from __future__ import annotations

from typing import List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .help_system import GameHelpOverlayDialog, GuidedTutorialBar
from .questions import TraversalQuestion, get_question_set
from .resources import PALETTE, asset_path
from .sound_manager import SoundManager
from .tree_canvas import InteractiveTreeCanvas
from .tutorial_store import LocalPreferences


class BaseGameWorkspace(QWidget):
    """Shared chrome for all 3 games: Top Bar with ⓘ HELP, Hint Banner, First-Time Tutorial, and Scoring."""

    back_to_dashboard = Signal()
    round_finished = Signal(str, int, int, int)  # (game_title, total_score, max_score, mistakes)

    def __init__(self, game_key: str, game_title: str, prefs: LocalPreferences, sound: SoundManager, parent=None) -> None:
        super().__init__(parent)
        self.game_key = game_key
        self.game_title = game_title
        self.prefs = prefs
        self.sound = sound
        self.questions: List[TraversalQuestion] = get_question_set()
        self.q_idx: int = 0
        self.round_score: int = 0
        self.q_mistakes: int = 0
        self.total_mistakes: int = 0

        self.root_lay = QVBoxLayout(self)
        self.root_lay.setContentsMargins(20, 14, 20, 16)
        self.root_lay.setSpacing(10)

        # Top navigation & Always-Available ⓘ HELP bar
        top = QHBoxLayout()
        b_back = QPushButton("← Dashboard")
        b_back.clicked.connect(self.back_to_dashboard.emit)
        top.addWidget(b_back)

        self.lbl_title = QLabel(game_title)
        self.lbl_title.setStyleSheet(f"font-size: 20px; font-weight: 800; color: {PALETTE['deep_navy']};")
        top.addWidget(self.lbl_title)
        top.addStretch()

        self.lbl_score = QLabel("Score: 0")
        self.lbl_score.setStyleSheet(
            f"background: {PALETTE['emerald_bg']}; color: {PALETTE['deep_navy']}; "
            f"border: 1px solid {PALETTE['soft_emerald']}; border-radius: 10px; padding: 6px 14px; font-weight: 700;"
        )
        top.addWidget(self.lbl_score)

        # Mandatory always-available Help button (opens non-destructive overlay)
        self.btn_help = QPushButton("  ⓘ HELP / HOW TO PLAY")
        self.btn_help.setObjectName("HelpBtn")
        self.btn_help.setIcon(QIcon(asset_path("icons", "help.png")))
        self.btn_help.clicked.connect(self._open_help_overlay)
        top.addWidget(self.btn_help)
        self.root_lay.addLayout(top)

        # First-Time Interactive Tutorial Bar (shown automatically on first visit, skippable & replayable)
        self.tutorial_bar = GuidedTutorialBar(game_key, self._on_tutorial_done)
        self.root_lay.addWidget(self.tutorial_bar)

        # Traversal Type Header + Progress
        info_row = QHBoxLayout()
        self.lbl_traversal_badge = QLabel("")
        self.lbl_traversal_badge.setStyleSheet(
            f"background: {PALETTE['light_blue']}; color: {PALETTE['royal_blue']}; "
            f"border: 1px solid #C2D7F5; border-radius: 10px; padding: 7px 16px; font-size: 16px; font-weight: 800;"
        )
        info_row.addWidget(self.lbl_traversal_badge)
        info_row.addStretch()
        self.progress = QProgressBar()
        self.progress.setFixedWidth(240)
        self.progress.setMaximum(len(self.questions))
        info_row.addWidget(self.progress)
        self.root_lay.addLayout(info_row)

        # Top Hint / Feedback Banner
        self.hint_frame = QFrame()
        self.hint_frame.setObjectName("HintBanner")
        hl = QHBoxLayout(self.hint_frame)
        hl.setContentsMargins(14, 8, 14, 8)
        self.lbl_hint = QLabel("Tip: Click ⓘ HELP anytime if you want a visual reminder — your progress is always kept!")
        self.lbl_hint.setWordWrap(True)
        self.lbl_hint.setStyleSheet(f"font-size: 13.5px; font-weight: 600; color: {PALETTE['deep_navy']};")
        hl.addWidget(self.lbl_hint)
        self.root_lay.addWidget(self.hint_frame)

        # Subclasses add their main interactive area here
        self.body_container = QVBoxLayout()
        self.root_lay.addLayout(self.body_container, 1)

    def start_new_round(self) -> None:
        self.questions = get_question_set()
        self.q_idx = 0
        self.round_score = 0
        self.total_mistakes = 0
        self.lbl_score.setText("Score: 0")
        if self.prefs.is_tutorial_done(self.game_key):
            self.tutorial_bar.hide()
        else:
            self.tutorial_bar.restart()
        self.load_current_question()

    def load_current_question(self) -> None:
        q = self.questions[self.q_idx]
        self.q_mistakes = 0
        self.lbl_traversal_badge.setText(f"{q.traversal_type.title}   ({q.traversal_type.rule})")
        self.progress.setValue(self.q_idx + 1)
        self.progress.setFormat(f"Question {self.q_idx + 1} / {len(self.questions)}")
        self.lbl_hint.setText(f"{q.title} — Apply {q.traversal_type.rule}.")
        self._load_question_impl(q)

    def _load_question_impl(self, q: TraversalQuestion) -> None:
        raise NotImplementedError

    def _complete_current_question(self) -> None:
        earned = max(40, 100 - self.q_mistakes * 15)
        self.round_score += earned
        self.lbl_score.setText(f"Score: {self.round_score}")
        self.sound.play("complete")
        if self.q_idx + 1 < len(self.questions):
            self.q_idx += 1
            self.load_current_question()
        else:
            self.round_finished.emit(self.game_title, self.round_score, len(self.questions) * 100, self.total_mistakes)

    def _open_help_overlay(self) -> None:
        # Non-destructive modal — student never loses progress or selected answers
        GameHelpOverlayDialog(self.game_key, self.tutorial_bar.restart, self).exec()

    def _on_tutorial_done(self) -> None:
        self.prefs.mark_tutorial_done(self.game_key)


class Game01DrawWorkspace(BaseGameWorkspace):
    """GAME 01 — Draw the Traversal Directions by clicking node dots in exact visiting order."""

    def __init__(self, prefs: LocalPreferences, sound: SoundManager, parent=None) -> None:
        super().__init__("game1", "GAME 01 — Draw Traversal Directions", prefs, sound, parent)
        self.canvas = InteractiveTreeCanvas("game1")
        self.canvas.step_correct.connect(self._on_correct)
        self.canvas.step_incorrect.connect(self._on_wrong)
        self.canvas.traversal_completed.connect(self._on_done)
        self.body_container.addWidget(self.canvas, 1)

        foot = QHBoxLayout()
        self.lbl_seq = QLabel("Path Drawn: (Click the first node dot to begin)")
        self.lbl_seq.setStyleSheet(f"font-size: 15px; font-weight: 700; color: {PALETTE['royal_blue']};")
        foot.addWidget(self.lbl_seq)
        foot.addStretch()
        b_reset = QPushButton("Reset Tree")
        b_reset.clicked.connect(lambda: self.load_current_question())
        foot.addWidget(b_reset)
        self.body_container.addLayout(foot)

    def _load_question_impl(self, q: TraversalQuestion) -> None:
        self.canvas.load_question(q)
        self.lbl_seq.setText("Path Drawn: (Click the dot on the first node)")

    def _on_correct(self, val: int) -> None:
        self.sound.play("correct")
        self.lbl_seq.setText("Path Drawn:  " + "  →  ".join(str(v) for v in self.canvas.selected_chain))
        self.lbl_hint.setText(f"Great! Node {val} visited. Click the next node dot.")

    def _on_wrong(self, hint: str) -> None:
        self.q_mistakes += 1
        self.total_mistakes += 1
        self.sound.play("error")
        self.lbl_hint.setText(hint)

    def _on_done(self) -> None:
        self._complete_current_question()


class Game02SequenceWorkspace(BaseGameWorkspace):
    """GAME 02 — Complete the Traversal Sequence using answer boxes and number-selection cards."""

    def __init__(self, prefs: LocalPreferences, sound: SoundManager, parent=None) -> None:
        super().__init__("game2", "GAME 02 — Complete Traversal Sequence", prefs, sound, parent)
        self.canvas = InteractiveTreeCanvas("game2")
        self.body_container.addWidget(self.canvas, 1)

        # Answer boxes row
        self.ans_frame = QFrame()
        self.ans_frame.setObjectName("Card")
        self.ans_lay = QHBoxLayout(self.ans_frame)
        self.ans_lay.setContentsMargins(16, 10, 16, 10)
        self.body_container.addWidget(self.ans_frame)

        # Number selection cards row
        self.cards_row = QHBoxLayout()
        self.body_container.addLayout(self.cards_row)

        # Action row
        act = QHBoxLayout()
        b_undo = QPushButton("← Remove Last")
        b_undo.clicked.connect(self._undo_last)
        b_clear = QPushButton("Clear Boxes")
        b_clear.clicked.connect(self._clear_answers)
        b_check = QPushButton("  Check Answer")
        b_check.setObjectName("SuccessBtn")
        b_check.setIcon(QIcon(asset_path("icons", "check.png")))
        b_check.clicked.connect(self._check_answer)
        act.addWidget(b_undo)
        act.addWidget(b_clear)
        act.addStretch()
        act.addWidget(b_check)
        self.body_container.addLayout(act)

        self._chosen: List[int] = []
        self._box_labels: List[QLabel] = []
        self._card_btns: dict[int, QPushButton] = {}

    def _load_question_impl(self, q: TraversalQuestion) -> None:
        self.canvas.load_question(q)
        self._chosen = []
        self._box_labels = []
        self._card_btns = {}

        while self.ans_lay.count():
            w = self.ans_lay.takeAt(0).widget()
            if w:
                w.deleteLater()
        while self.cards_row.count():
            w = self.cards_row.takeAt(0).widget()
            if w:
                w.deleteLater()

        self.ans_lay.addWidget(QLabel("<b>Your Sequence:</b>"))
        for _ in q.expected_sequence:
            box = QLabel("?")
            box.setAlignment(Qt.AlignmentFlag.AlignCenter)
            box.setFixedSize(56, 48)
            box.setStyleSheet(
                f"background: {PALETTE['soft_white']}; border: 2px solid {PALETTE['royal_blue']}; "
                f"border-radius: 10px; font-size: 20px; font-weight: 800;"
            )
            self.ans_lay.addWidget(box)
            self._box_labels.append(box)
        self.ans_lay.addStretch()

        self.cards_row.addStretch()
        for val in sorted(q.tree.all_nodes().keys()):
            btn = QPushButton(str(val))
            btn.setObjectName("NumberCard")
            btn.clicked.connect(lambda _=False, v=val: self._pick_number(v))
            self.cards_row.addWidget(btn)
            self._card_btns[val] = btn
        self.cards_row.addStretch()

    def _pick_number(self, val: int) -> None:
        if len(self._chosen) >= len(self._box_labels):
            return
        self.sound.play("click")
        idx = len(self._chosen)
        self._chosen.append(val)
        self._box_labels[idx].setText(str(val))
        self._box_labels[idx].setStyleSheet(
            f"background: {PALETTE['light_blue']}; border: 2px solid {PALETTE['royal_blue']}; "
            f"border-radius: 10px; font-size: 20px; font-weight: 800;"
        )
        self._card_btns[val].setEnabled(False)

    def _undo_last(self) -> None:
        if not self._chosen:
            return
        val = self._chosen.pop()
        idx = len(self._chosen)
        self._box_labels[idx].setText("?")
        self._box_labels[idx].setStyleSheet(
            f"background: {PALETTE['soft_white']}; border: 2px solid {PALETTE['royal_blue']}; "
            f"border-radius: 10px; font-size: 20px; font-weight: 800;"
        )
        self._card_btns[val].setEnabled(True)

    def _clear_answers(self) -> None:
        while self._chosen:
            self._undo_last()

    def _check_answer(self) -> None:
        q = self.questions[self.q_idx]
        if len(self._chosen) < len(q.expected_sequence):
            self.lbl_hint.setText("Fill all answer boxes before clicking Check Answer.")
            return
        if self._chosen == q.expected_sequence:
            self._complete_current_question()
        else:
            self.q_mistakes += 1
            self.total_mistakes += 1
            self.sound.play("error")
            # Highlight first mismatch position
            for i, (got, exp) in enumerate(zip(self._chosen, q.expected_sequence)):
                ok = got == exp
                col = PALETTE["soft_emerald"] if ok else PALETTE["coral_error"]
                bg = PALETTE["emerald_bg"] if ok else PALETTE["coral_bg"]
                self._box_labels[i].setStyleSheet(
                    f"background: {bg}; border: 2px solid {col}; border-radius: 10px; font-size: 20px; font-weight: 800;"
                )
            self.lbl_hint.setText(
                f"Almost there! Red boxes need fixing. Remember {q.traversal_type.title}: {q.traversal_type.rule}."
            )


class Game03FixArrowsWorkspace(BaseGameWorkspace):
    """GAME 03 — Fix the Wrong Arrows by clicking reversed arrows to flip their direction."""

    def __init__(self, prefs: LocalPreferences, sound: SoundManager, parent=None) -> None:
        super().__init__("game3", "GAME 03 — Fix the Wrong Arrows", prefs, sound, parent)
        self.canvas = InteractiveTreeCanvas("game3")
        self.canvas.arrow_toggled.connect(lambda: self.sound.play("click"))
        self.body_container.addWidget(self.canvas, 1)

        foot = QHBoxLayout()
        foot.addWidget(QLabel("<b>Click any arrow directly on the tree to reverse its direction.</b>"))
        foot.addStretch()
        b_check = QPushButton("  Check Directions")
        b_check.setObjectName("SuccessBtn")
        b_check.setIcon(QIcon(asset_path("icons", "check.png")))
        b_check.clicked.connect(self._check_directions)
        foot.addWidget(b_check)
        self.body_container.addLayout(foot)

    def _load_question_impl(self, q: TraversalQuestion) -> None:
        self.canvas.load_question(q)

    def _check_directions(self) -> None:
        ok, wrong_cnt = self.canvas.validate_game3()
        if ok:
            self._complete_current_question()
        else:
            self.q_mistakes += 1
            self.total_mistakes += 1
            self.sound.play("error")
            q = self.questions[self.q_idx]
            self.lbl_hint.setText(
                f"{wrong_cnt} arrow(s) highlighted in coral still point the wrong way. "
                f"Click them to reverse! Rule: {q.traversal_type.rule}."
            )
