"""Interactive vector Binary Tree canvas supporting Game 01 (dot-to-dot arrows), Game 02 (view), and Game 03 (click-to-reverse arrows)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from .questions import TraversalQuestion
from .resources import PALETTE
from .tree_engine import contextual_step_hint


@dataclass
class FixableArrow:
    src_val: int
    dst_val: int
    is_reversed: bool = False  # True means currently pointing dst -> src (wrong)


class InteractiveTreeCanvas(QWidget):
    """Reusable high-DPI vector binary tree canvas for all 3 Tree Traversal games."""

    step_correct = Signal(int)         # node value visited correctly
    step_incorrect = Signal(str)       # contextual hint message
    traversal_completed = Signal()     # Game 01 completed full sequence
    arrow_toggled = Signal()           # Game 03 arrow reversed

    NODE_RADIUS = 30.0
    DOT_RADIUS = 8.5

    def __init__(self, mode: str, parent=None) -> None:
        super().__init__(parent)
        self.mode = mode  # game1 | game2 | game3
        self.question: Optional[TraversalQuestion] = None
        self.setMinimumSize(560, 340)

        # Game 01 state: sequence of node values clicked so far
        self.selected_chain: List[int] = []
        self._flash_error_node: Optional[int] = None
        self._flash_timer = QTimer(self)
        self._flash_timer.setSingleShot(True)
        self._flash_timer.timeout.connect(self._clear_flash)

        # Game 03 state: existing arrows between consecutive expected nodes (some reversed)
        self.fix_arrows: List[FixableArrow] = []
        self._checked_arrows: bool = False

    def load_question(self, q: TraversalQuestion) -> None:
        self.question = q
        self.selected_chain = []
        self._flash_error_node = None
        self._checked_arrows = False
        self.fix_arrows = []
        if self.mode == "game3":
            seq = q.expected_sequence
            for i in range(len(seq) - 1):
                self.fix_arrows.append(
                    FixableArrow(seq[i], seq[i + 1], is_reversed=(i in q.flipped_arrow_indices))
                )
        self.update()

    def _node_positions(self) -> Dict[int, QPointF]:
        if not self.question:
            return {}
        w, h = self.width(), self.height()
        return {
            val: QPointF(node.x * w, node.y * h)
            for val, node in self.question.tree.all_nodes().items()
        }

    def _clear_flash(self) -> None:
        self._flash_error_node = None
        self.update()

    def mousePressEvent(self, event) -> None:
        if not self.question or event.button() != Qt.MouseButton.LeftButton:
            return
        pt = event.position()
        pos_map = self._node_positions()

        if self.mode == "game1":
            # Check clicks on node dots (or node body for smooth usability)
            clicked_val = None
            for val, center in pos_map.items():
                dot = center + QPointF(0, self.NODE_RADIUS + 4)
                if math.hypot(pt.x() - dot.x(), pt.y() - dot.y()) <= 18 or math.hypot(pt.x() - center.x(), pt.y() - center.y()) <= self.NODE_RADIUS:
                    clicked_val = val
                    break
            if clicked_val is None:
                return

            expected = self.question.expected_sequence
            next_idx = len(self.selected_chain)
            if next_idx >= len(expected):
                return
            if clicked_val == expected[next_idx]:
                self.selected_chain.append(clicked_val)
                self.step_correct.emit(clicked_val)
                self.update()
                if len(self.selected_chain) == len(expected):
                    self.traversal_completed.emit()
            else:
                # Incorrect selection does NOT create an arrow!
                self._flash_error_node = clicked_val
                self._flash_timer.start(650)
                hint = contextual_step_hint(self.question.tree, self.question.traversal_type, expected[next_idx], clicked_val)
                self.step_incorrect.emit(hint)
                self.update()

        elif self.mode == "game3":
            # Check click near any arrow midpoint/segment to reverse its direction
            best_idx = -1
            best_dist = 26.0
            for idx, arr in enumerate(self.fix_arrows):
                a, b = pos_map[arr.src_val], pos_map[arr.dst_val]
                dist = self._point_to_segment_dist(pt, a, b)
                if dist < best_dist:
                    best_dist = dist
                    best_idx = idx
            if best_idx >= 0:
                self.fix_arrows[best_idx].is_reversed = not self.fix_arrows[best_idx].is_reversed
                self._checked_arrows = False
                self.arrow_toggled.emit()
                self.update()

    def validate_game3(self) -> Tuple[bool, int]:
        """Return (all_correct, wrong_count) for Game 03."""
        self._checked_arrows = True
        wrong = sum(1 for a in self.fix_arrows if a.is_reversed)
        self.update()
        return wrong == 0, wrong

    @staticmethod
    def _point_to_segment_dist(p: QPointF, a: QPointF, b: QPointF) -> float:
        ab = b - a
        l2 = ab.x() * ab.x() + ab.y() * ab.y()
        if l2 < 1e-6:
            return math.hypot(p.x() - a.x(), p.y() - a.y())
        t = max(0.0, min(1.0, ((p.x() - a.x()) * ab.x() + (p.y() - a.y()) * ab.y()) / l2))
        proj = QPointF(a.x() + t * ab.x(), a.y() + t * ab.y())
        return math.hypot(p.x() - proj.x(), p.y() - proj.y())

    def _draw_directed_arrow(self, p: QPainter, start: QPointF, end: QPointF, color_hex: str, label: str = "") -> None:
        dx, dy = end.x() - start.x(), end.y() - start.y()
        dist = math.hypot(dx, dy)
        if dist < 1e-4:
            return
        ux, uy = dx / dist, dy / dist
        s = QPointF(start.x() + ux * (self.NODE_RADIUS + 6), start.y() + uy * (self.NODE_RADIUS + 6))
        e = QPointF(end.x() - ux * (self.NODE_RADIUS + 8), end.y() - uy * (self.NODE_RADIUS + 8))

        col = QColor(color_hex)
        p.setPen(QPen(col, 3.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(s, e)

        ang = math.atan2(e.y() - s.y(), e.x() - s.x())
        sz = 12.0
        p1 = e - QPointF(math.cos(ang - math.pi / 6) * sz, math.sin(ang - math.pi / 6) * sz)
        p2 = e - QPointF(math.cos(ang + math.pi / 6) * sz, math.sin(ang + math.pi / 6) * sz)
        p.setBrush(QBrush(col))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawPolygon(QPolygonF([e, p1, p2]))

        if label:
            mid = QPointF((s.x() + e.x()) / 2.0, (s.y() + e.y()) / 2.0)
            p.setBrush(QColor(PALETTE["pure_white"]))
            p.setPen(QPen(col, 1.5))
            p.drawEllipse(mid, 12, 12)
            p.setPen(QColor(PALETTE["deep_navy"]))
            p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            p.drawText(QRectF(mid.x() - 12, mid.y() - 10, 24, 20), Qt.AlignmentFlag.AlignCenter, label)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        # Soft white rounded container
        p.setBrush(QColor(PALETTE["pure_white"]))
        p.setPen(QPen(QColor(PALETTE["border"]), 1.5))
        p.drawRoundedRect(QRectF(4, 4, w - 8, h - 8), 16, 16)

        if not self.question:
            return

        pos_map = self._node_positions()

        # 1. Draw structural binary tree edges (subtle light slate lines)
        p.setPen(QPen(QColor("#C2D2E4"), 3.0))
        for u, v in self.question.tree.parent_child_edges():
            p.drawLine(pos_map[u], pos_map[v])

        # 2. Draw Game 01 student traversal arrows
        if self.mode == "game1":
            for i in range(len(self.selected_chain) - 1):
                a, b = pos_map[self.selected_chain[i]], pos_map[self.selected_chain[i + 1]]
                self._draw_directed_arrow(p, a, b, PALETTE["soft_emerald"], str(i + 1))

        # 3. Draw Game 03 fixable directional arrows
        elif self.mode == "game3":
            for i, arr in enumerate(self.fix_arrows):
                s_pt = pos_map[arr.dst_val] if arr.is_reversed else pos_map[arr.src_val]
                e_pt = pos_map[arr.src_val] if arr.is_reversed else pos_map[arr.dst_val]
                if self._checked_arrows:
                    col = PALETTE["coral_error"] if arr.is_reversed else PALETTE["soft_emerald"]
                else:
                    col = PALETTE["warm_amber"] if arr.is_reversed else PALETTE["royal_blue"]
                self._draw_directed_arrow(p, s_pt, e_pt, col, str(i + 1))

        # 4. Draw circular binary tree nodes + clickable dots (Game 01)
        root_val = self.question.tree.root.value
        for val, pt in pos_map.items():
            if val == self._flash_error_node:
                fill = PALETTE["coral_error"]
            elif val in self.selected_chain:
                fill = PALETTE["soft_emerald"]
            elif val == root_val:
                fill = PALETTE["deep_navy"]
            else:
                fill = PALETTE["royal_blue"]

            p.setBrush(QColor(fill))
            p.setPen(QPen(QColor(PALETTE["pure_white"]), 3.0))
            p.drawEllipse(pt, self.NODE_RADIUS, self.NODE_RADIUS)

            p.setPen(QColor(PALETTE["pure_white"]))
            p.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
            p.drawText(QRectF(pt.x() - 28, pt.y() - 18, 56, 36), Qt.AlignmentFlag.AlignCenter, str(val))

            # Visit badge in Game 01
            if val in self.selected_chain:
                order_num = self.selected_chain.index(val) + 1
                bp = pt + QPointF(24, -22)
                p.setBrush(QColor(PALETTE["warm_amber"]))
                p.setPen(QPen(QColor(PALETTE["pure_white"]), 2.0))
                p.drawEllipse(bp, 13, 13)
                p.setPen(QColor(PALETTE["pure_white"]))
                p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                p.drawText(QRectF(bp.x() - 13, bp.y() - 10, 26, 20), Qt.AlignmentFlag.AlignCenter, f"#{order_num}")

            # Clickable dot underneath node in Game 01
            if self.mode == "game1":
                dot = pt + QPointF(0, self.NODE_RADIUS + 4)
                is_last = bool(self.selected_chain and self.selected_chain[-1] == val)
                p.setBrush(QColor(PALETTE["warm_amber"] if is_last else PALETTE["pure_white"]))
                p.setPen(QPen(QColor(PALETTE["deep_navy"]), 2.2))
                p.drawEllipse(dot, self.DOT_RADIUS, self.DOT_RADIUS)
