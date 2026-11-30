"""Section 16 Mandatory In-Game Instructions, Rules, Live Animated Demos, and First-Time Interactive Tutorial."""

from __future__ import annotations

import math
from typing import Callable, List, Tuple

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont, QIcon, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .resources import PALETTE, asset_path


def _draw_arrow(p: QPainter, start: QPointF, end: QPointF, color_hex: str, width: float = 3.2) -> None:
    col = QColor(color_hex)
    p.setPen(QPen(col, width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(start, end)
    ang = math.atan2(end.y() - start.y(), end.x() - start.x())
    sz = 10.0
    p1 = end - QPointF(math.cos(ang - math.pi / 6) * sz, math.sin(ang - math.pi / 6) * sz)
    p2 = end - QPointF(math.cos(ang + math.pi / 6) * sz, math.sin(ang + math.pi / 6) * sz)
    p.setBrush(QBrush(col))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawPolygon(QPolygonF([end, p1, p2]))


class TraversalRuleDemoWidget(QWidget):
    """Animated mini 3-node binary tree illustrating In-Order, Pre-Order, or Post-Order."""

    def __init__(self, mode: str, parent=None) -> None:
        super().__init__(parent)
        self.mode = mode  # inorder | preorder | postorder
        self.setMinimumSize(210, 145)
        self._step = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(850)

    def _tick(self) -> None:
        self._step = (self._step + 1) % 4
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        pts = {
            "ROOT": QPointF(w * 0.50, h * 0.28),
            "LEFT": QPointF(w * 0.24, h * 0.72),
            "RIGHT": QPointF(w * 0.76, h * 0.72),
        }
        order = {
            "inorder": ["LEFT", "ROOT", "RIGHT"],
            "preorder": ["ROOT", "LEFT", "RIGHT"],
            "postorder": ["LEFT", "RIGHT", "ROOT"],
        }[self.mode]

        p.setPen(QPen(QColor(PALETTE["deep_navy"]), 2.2))
        p.drawLine(pts["ROOT"], pts["LEFT"])
        p.drawLine(pts["ROOT"], pts["RIGHT"])

        active_key = order[self._step] if self._step < 3 else None
        for idx, key in enumerate(order):
            pt = pts[key]
            is_act = (key == active_key)
            fill = PALETTE["soft_emerald"] if is_act else (PALETTE["royal_blue"] if key == "ROOT" else PALETTE["soft_teal"])
            p.setBrush(QColor(fill))
            p.setPen(QPen(QColor(PALETTE["pure_white"]), 2.0))
            p.drawEllipse(pt, 22, 22)
            p.setPen(QColor(PALETTE["pure_white"]))
            p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            p.drawText(QRectF(pt.x() - 22, pt.y() - 12, 44, 24), Qt.AlignmentFlag.AlignCenter, key[0])

            # Visit order badge
            bp = pt + QPointF(18, -16)
            p.setBrush(QColor(PALETTE["warm_amber"]))
            p.setPen(QPen(QColor(PALETTE["pure_white"]), 1.5))
            p.drawEllipse(bp, 11, 11)
            p.setPen(QColor(PALETTE["pure_white"]))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            p.drawText(QRectF(bp.x() - 11, bp.y() - 9, 22, 18), Qt.AlignmentFlag.AlignCenter, str(idx + 1))


class GameAnimatedDemoWidget(QWidget):
    """Live animated visual demonstration tailored for Game 01, Game 02, or Game 03."""

    def __init__(self, game_key: str, parent=None) -> None:
        super().__init__(parent)
        self.game_key = game_key  # game1 | game2 | game3
        self.setMinimumSize(460, 150)
        self._phase = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(950)

    def _tick(self) -> None:
        self._phase = (self._phase + 1) % 4
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.setBrush(QColor(PALETTE["soft_white"]))
        p.setPen(QPen(QColor(PALETTE["border"]), 1.5))
        p.drawRoundedRect(QRectF(4, 4, w - 8, h - 8), 12, 12)

        if self.game_key == "game1":
            # Demo: Click dot on 4 -> click dot on 2 -> arrow appears!
            c1, c2 = QPointF(w * 0.28, h * 0.50), QPointF(w * 0.72, h * 0.50)
            for idx, (pt, val) in enumerate([(c1, "4"), (c2, "2")]):
                sel = (idx == 0 and self._phase >= 1) or (idx == 1 and self._phase >= 2)
                p.setBrush(QColor(PALETTE["soft_emerald"] if sel else PALETTE["royal_blue"]))
                p.setPen(QPen(QColor(PALETTE["pure_white"]), 2.5))
                p.drawEllipse(pt, 26, 26)
                p.setPen(QColor(PALETTE["pure_white"]))
                p.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
                p.drawText(QRectF(pt.x() - 26, pt.y() - 14, 52, 28), Qt.AlignmentFlag.AlignCenter, val)
                # Clickable dot on node
                dot = pt + QPointF(0, 26)
                p.setBrush(QColor(PALETTE["warm_amber"] if sel else PALETTE["pure_white"]))
                p.setPen(QPen(QColor(PALETTE["deep_navy"]), 2.0))
                p.drawEllipse(dot, 7, 7)

            if self._phase >= 2:
                _draw_arrow(p, c1 + QPointF(30, 0), c2 - QPointF(30, 0), PALETTE["soft_emerald"], 4.0)

            caption = [
                "Step 1: Click the dot on the first node (4)",
                "Step 2: First node selected — now click the next node dot (2)",
                "Step 3: Arrow created automatically (4 → 2)!",
                "Continue clicking node dots in traversal order!",
            ][self._phase]
            p.setPen(QColor(PALETTE["deep_navy"]))
            p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            p.drawText(QRectF(12, h - 30, w - 24, 24), Qt.AlignmentFlag.AlignCenter, caption)

        elif self.game_key == "game2":
            # Demo: Answer boxes filling 4 -> 2 -> 5
            vals = ["4", "2", "5"]
            start_x = w * 0.5 - 110
            for i in range(3):
                rx = start_x + i * 80
                filled = i < self._phase
                p.setBrush(QColor(PALETTE["emerald_bg"] if filled else PALETTE["pure_white"]))
                p.setPen(QPen(QColor(PALETTE["soft_emerald"] if filled else PALETTE["royal_blue"]), 2.2))
                p.drawRoundedRect(QRectF(rx, 36, 62, 54), 10, 10)
                p.setPen(QColor(PALETTE["deep_navy"]))
                p.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
                p.drawText(QRectF(rx, 36, 62, 54), Qt.AlignmentFlag.AlignCenter, vals[i] if filled else "?")
            p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            p.drawText(QRectF(12, h - 32, w - 24, 24), Qt.AlignmentFlag.AlignCenter,
                       "Click number cards in visiting order to fill every box, then press Check Answer.")

        else:
            # Game 03 Demo: Arrow pointing wrong (coral) -> clicked -> reverses & turns green!
            c1, c2 = QPointF(w * 0.28, h * 0.46), QPointF(w * 0.72, h * 0.46)
            for pt, val in [(c1, "4"), (c2, "2")]:
                p.setBrush(QColor(PALETTE["royal_blue"]))
                p.setPen(QPen(QColor(PALETTE["pure_white"]), 2.5))
                p.drawEllipse(pt, 25, 25)
                p.setPen(QColor(PALETTE["pure_white"]))
                p.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
                p.drawText(QRectF(pt.x() - 25, pt.y() - 14, 50, 28), Qt.AlignmentFlag.AlignCenter, val)

            if self._phase < 2:
                _draw_arrow(p, c2 - QPointF(30, 0), c1 + QPointF(30, 0), PALETTE["coral_error"], 4.0)
                cap = "Wrong direction (2 → 4). Click this arrow to reverse it!"
            else:
                _draw_arrow(p, c1 + QPointF(30, 0), c2 - QPointF(30, 0), PALETTE["soft_emerald"], 4.0)
                cap = "Reversed! Now pointing correctly (4 → 2)."
            p.setPen(QColor(PALETTE["deep_navy"]))
            p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            p.drawText(QRectF(12, h - 30, w - 24, 24), Qt.AlignmentFlag.AlignCenter, cap)


class MainInstructionsDialog(QDialog):
    """Main Dashboard HOW TO PLAY screen covering all Section 16A topics with live illustrated trees."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("HOW TO PLAY — Tree Traversal Lab")
        self.setWindowIcon(QIcon(asset_path("icons", "help.png")))
        self.resize(860, 620)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(14)

        head = QLabel("How to Play — Complete Guide to Tree Traversals")
        head.setStyleSheet(f"font-size: 24px; font-weight: 800; color: {PALETTE['deep_navy']};")
        lay.addWidget(head)

        tabs = QTabWidget()

        # Tab 1: Concepts & 3 Traversal Rules with Live Animated Trees
        t1 = QWidget()
        t1_l = QVBoxLayout(t1)
        t1_l.setSpacing(12)
        intro = QLabel(
            "<b>What is a Binary Tree?</b> A hierarchical structure where each <b>Node</b> holds a value and connects to at most two children: <b>LEFT</b> and <b>RIGHT</b>.<br>"
            "<b>What is Tree Traversal?</b> Visiting every node in the tree exactly once in a systematic order."
        )
        intro.setWordWrap(True)
        intro.setStyleSheet(f"background: white; padding: 12px; border-radius: 10px; font-size: 14px; color: {PALETTE['slate']};")
        t1_l.addWidget(intro)

        rule_row = QHBoxLayout()
        for key, title, rule, col in [
            ("inorder", "In-Order", "LEFT → ROOT → RIGHT", PALETTE["royal_blue"]),
            ("preorder", "Pre-Order", "ROOT → LEFT → RIGHT", PALETTE["soft_emerald"]),
            ("postorder", "Post-Order", "LEFT → RIGHT → ROOT", PALETTE["warm_amber"]),
        ]:
            card = QFrame()
            card.setObjectName("Card")
            cl = QVBoxLayout(card)
            l_t = QLabel(f"<b>{title}</b>")
            l_t.setStyleSheet(f"font-size: 16px; color: {col};")
            l_t.setAlignment(Qt.AlignmentFlag.AlignCenter)
            l_r = QLabel(rule)
            l_r.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {PALETTE['deep_navy']};")
            l_r.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(l_t)
            cl.addWidget(l_r)
            cl.addWidget(TraversalRuleDemoWidget(key))
            rule_row.addWidget(card)
        t1_l.addLayout(rule_row)
        tabs.addTab(t1, "1. Traversal Rules")

        # Tab 2: The 3 Game Modes
        t2 = QWidget()
        t2_l = QVBoxLayout(t2)
        t2_l.setSpacing(10)
        for title, desc, col in [
            ("GAME 01 — Draw the Traversal Directions", "Click node dots in the exact visiting order to automatically draw directional arrows. Wrong clicks will not draw an arrow and will show a helpful hint.", PALETTE["royal_blue"]),
            ("GAME 02 — Complete the Traversal Sequence", "Inspect the binary tree and traversal rule above it, then click the number cards to fill every answer box in order and press Check Answer.", PALETTE["soft_emerald"]),
            ("GAME 03 — Fix the Wrong Arrows", "Some arrows on the tree point in the wrong direction. Click any incorrect arrow to flip its direction, then press Check Directions.", PALETTE["warm_amber"]),
        ]:
            box = QFrame()
            box.setObjectName("Card")
            bl = QVBoxLayout(box)
            bl.addWidget(QLabel(f"<span style='font-size:15px;font-weight:800;color:{col};'>{title}</span>"))
            d = QLabel(desc)
            d.setWordWrap(True)
            d.setStyleSheet(f"font-size: 13.5px; color: {PALETTE['slate']};")
            bl.addWidget(d)
            t2_l.addWidget(box)
        t2_l.addStretch()
        tabs.addTab(t2, "2. Three Game Modes")

        # Tab 3: Scoring, Hints & Results
        t3 = QWidget()
        t3_l = QVBoxLayout(t3)
        score_info = QLabel(
            "<b>Points & Scoring:</b> Each completed question earns up to <b>100 points</b>. Clean first-try answers earn full marks; extra mistakes reduce the question score slightly while still letting you learn.<br><br>"
            "<b>Hints & Error Messages:</b> Whenever you make an incorrect choice, a soft amber hint banner appears at the top explaining the traversal rule without giving away the entire solution.<br><br>"
            "<b>Completing Questions & Results:</b> After solving a question, you see instant feedback and move to the next tree. At the end of a round, review your total score, accuracy, achievement badge, and per-question performance."
        )
        score_info.setWordWrap(True)
        score_info.setStyleSheet(f"background: white; padding: 18px; border-radius: 12px; font-size: 14px; color: {PALETTE['slate']};")
        t3_l.addWidget(score_info)
        t3_l.addStretch()
        tabs.addTab(t3, "3. Scoring & Hints")

        lay.addWidget(tabs, 1)

        btn_close = QPushButton("Start Playing")
        btn_close.setObjectName("PrimaryBtn")
        btn_close.clicked.connect(self.accept)
        lay.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignRight)


GAME_RULES = {
    "game1": (
        "GAME 01 — Draw the Traversal Directions",
        [
            "1. Click the dot on the first node to select your starting point.",
            "2. Click the dot on the next node you want to visit.",
            "3. The application automatically creates an arrow connecting the two nodes.",
            "4. Continue clicking the nodes in the correct traversal order.",
            "5. Complete the full traversal to submit your answer.",
            "6. An incorrect selection will not create an arrow.",
            "7. Read the hint displayed at the top and try again.",
        ],
    ),
    "game2": (
        "GAME 02 — Complete the Traversal Sequence",
        [
            "1. Look carefully at the binary tree.",
            "2. Check the traversal type displayed above the tree.",
            "3. Enter the node values in the correct visiting order.",
            "4. Use the available answer boxes or number-selection cards.",
            "5. Click Check Answer when all answer spaces are completed.",
            "6. If your answer is incorrect, read the hint and correct your sequence.",
        ],
    ),
    "game3": (
        "GAME 03 — Fix the Wrong Arrows",
        [
            "1. Observe the binary tree and its existing directional arrows.",
            "2. Identify arrows that point in the wrong direction.",
            "3. Click an incorrect arrow to reverse its direction.",
            "4. Continue until all arrows represent the correct traversal sequence.",
            "5. Click Check Directions to validate your solution.",
            "6. If any arrow is incorrect, read the hint and try again.",
        ],
    ),
}


class GameHelpOverlayDialog(QDialog):
    """Always-available per-game ⓘ HELP panel preserving current game state & offering Replay Tutorial."""

    def __init__(self, game_key: str, replay_tutorial_cb: Callable[[], None], parent=None) -> None:
        super().__init__(parent)
        title, rules = GAME_RULES[game_key]
        self.setWindowTitle(f"Help — {title}")
        self.setWindowIcon(QIcon(asset_path("icons", "help.png")))
        self.resize(580, 520)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(12)

        t = QLabel(title)
        t.setStyleSheet(f"font-size: 20px; font-weight: 800; color: {PALETTE['deep_navy']};")
        lay.addWidget(t)

        # Live animated demonstration widget
        lay.addWidget(GameAnimatedDemoWidget(game_key))

        rules_lbl = QLabel("<br>".join(rules))
        rules_lbl.setWordWrap(True)
        rules_lbl.setStyleSheet(
            f"background: white; border: 1px solid {PALETTE['border']}; border-radius: 12px; "
            f"padding: 14px; font-size: 13.5px; color: {PALETTE['slate']};"
        )
        lay.addWidget(rules_lbl)

        btn_row = QHBoxLayout()
        b_replay = QPushButton("  Replay Tutorial")
        b_replay.setIcon(QIcon(asset_path("icons", "tutorial.png")))
        b_replay.clicked.connect(lambda: (self.accept(), replay_tutorial_cb()))
        b_close = QPushButton("Back to Game (Keep Progress)")
        b_close.setObjectName("PrimaryBtn")
        b_close.clicked.connect(self.accept)
        btn_row.addWidget(b_replay)
        btn_row.addStretch()
        btn_row.addWidget(b_close)
        lay.addLayout(btn_row)


TUTORIAL_STEPS = {
    "game1": [
        ("Welcome to Game 01!", "Would you like a quick 5-step guided tour of how to draw traversal arrows?"),
        ("1. Traversal Rule", "Look at the top badge to see whether you are tracing In-Order, Pre-Order, or Post-Order."),
        ("2. Binary Tree & Clickable Dots", "Each circular node has a glowing dot below it. Click the dot of the FIRST node to start."),
        ("3. Automatic Arrow Creation", "Now click the dot of the NEXT node in order — an arrow connects them automatically!"),
        ("4. Mistakes & Hints", "If you click the wrong node, no arrow is drawn and the amber Hint Banner at the top guides you."),
    ],
    "game2": [
        ("Welcome to Game 02!", "Would you like a quick guided tour of how to complete traversal sequences?"),
        ("1. Check the Traversal Type", "Read the traversal rule above the binary tree before selecting numbers."),
        ("2. Click Number Cards", "Click the number cards below the tree to fill the answer boxes in exact visiting order."),
        ("3. Check Answer & Hints", "Press Check Answer when full. Wrong answers keep your progress and display a helpful hint!"),
    ],
    "game3": [
        ("Welcome to Game 03!", "Would you like a quick guided tour of how to fix wrong traversal arrows?"),
        ("1. Inspect Existing Arrows", "Arrows between nodes show a proposed traversal path — some point the wrong way!"),
        ("2. Click to Reverse", "Click any incorrect arrow to flip its direction immediately."),
        ("3. Check Directions", "When every arrow follows the traversal rule, click Check Directions to validate!"),
    ],
}


class GuidedTutorialBar(QFrame):
    """Non-blocking first-time guided tutorial bar with Start, Skip, Next, and local persistence."""

    def __init__(self, game_key: str, on_finished: Callable[[], None], parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("TutorialOverlay")
        self.game_key = game_key
        self._steps = TUTORIAL_STEPS[game_key]
        self._idx = 0
        self._on_finished = on_finished

        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 10, 16, 10)
        lay.setSpacing(12)

        self.lbl_text = QLabel("")
        self.lbl_text.setWordWrap(True)
        self.lbl_text.setStyleSheet(f"font-size: 13.5px; color: {PALETTE['deep_navy']};")
        lay.addWidget(self.lbl_text, 1)

        self.btn_skip = QPushButton("Skip Tutorial")
        self.btn_skip.clicked.connect(self._finish)
        self.btn_next = QPushButton("Start Tutorial")
        self.btn_next.setObjectName("PrimaryBtn")
        self.btn_next.clicked.connect(self._advance)

        lay.addWidget(self.btn_skip)
        lay.addWidget(self.btn_next)
        self._render_step()

    def restart(self) -> None:
        self._idx = 0
        self._render_step()
        self.show()

    def _render_step(self) -> None:
        title, body = self._steps[self._idx]
        self.lbl_text.setText(f"<b>{title}</b> — {body}")
        if self._idx == 0:
            self.btn_next.setText("Start Tutorial")
        elif self._idx < len(self._steps) - 1:
            self.btn_next.setText("Next Step →")
        else:
            self.btn_next.setText("Finish Tutorial ✓")

    def _advance(self) -> None:
        if self._idx < len(self._steps) - 1:
            self._idx += 1
            self._render_step()
        else:
            self._finish()

    def _finish(self) -> None:
        self.hide()
        self._on_finished()
