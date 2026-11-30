"""Unit tests for Tree Traversal Lab engine, textbook sequences, tutorial persistence, and offline assets."""

import os
import tempfile
import unittest

from src.questions import get_question_set, make_textbook_6_node_tree, make_textbook_7_node_tree
from src.resources import asset_path
from src.tree_engine import TraversalType
from src.tutorial_store import LocalPreferences


class TestTreeTraversalLab(unittest.TestCase):
    def test_textbook_6_node_traversals(self) -> None:
        t = make_textbook_6_node_tree()
        self.assertEqual(t.traverse(TraversalType.INORDER),   [4, 2, 5, 1, 3, 6])
        self.assertEqual(t.traverse(TraversalType.PREORDER),  [1, 2, 4, 5, 3, 6])
        self.assertEqual(t.traverse(TraversalType.POSTORDER), [4, 5, 2, 6, 3, 1])

    def test_textbook_7_node_traversals(self) -> None:
        t = make_textbook_7_node_tree()
        self.assertEqual(t.traverse(TraversalType.INORDER),   [4, 2, 5, 1, 6, 3, 7])
        self.assertEqual(t.traverse(TraversalType.PREORDER),  [1, 2, 4, 5, 3, 6, 7])
        self.assertEqual(t.traverse(TraversalType.POSTORDER), [4, 5, 2, 6, 7, 3, 1])

    def test_question_bank_and_flipped_indices_valid(self) -> None:
        qs = get_question_set()
        self.assertEqual(len(qs), 6)
        for q in qs:
            n_arrows = len(q.expected_sequence) - 1
            for idx in q.flipped_arrow_indices:
                self.assertTrue(0 <= idx < n_arrows)

    def test_tutorial_persistence_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "prefs.json")
            prefs = LocalPreferences(path=p)
            self.assertFalse(prefs.is_tutorial_done("game1"))
            prefs.mark_tutorial_done("game1")
            reloaded = LocalPreferences(path=p)
            self.assertTrue(reloaded.is_tutorial_done("game1"))
            reloaded.reset_tutorials()
            self.assertFalse(reloaded.is_tutorial_done("game1"))

    def test_offline_assets_exist(self) -> None:
        for folder, name in [
            ("icons", "app_icon.png"),
            ("icons", "app_icon.ico"),
            ("icons", "help.png"),
            ("badges", "traversal_master.png"),
            ("sounds", "correct.wav"),
            ("sounds", "complete.wav"),
        ]:
            self.assertTrue(os.path.exists(asset_path(folder, name)))


if __name__ == "__main__":
    unittest.main()
