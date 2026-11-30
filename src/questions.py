"""Question bank preserving exact Class 12 textbook binary trees plus extra practice trees."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

from .tree_engine import BinaryTree, TraversalType, TreeNode


@dataclass
class TraversalQuestion:
    qid: str
    title: str
    tree: BinaryTree
    traversal_type: TraversalType
    # For Game 03 (Fix Wrong Arrows): indices in the traversal arrow list that start reversed
    flipped_arrow_indices: Tuple[int, ...] = (1, 3)

    @property
    def expected_sequence(self) -> List[int]:
        return self.tree.traverse(self.traversal_type)


def make_textbook_6_node_tree() -> BinaryTree:
    """Exact textbook 6-node tree (Fig. 2.17–2.19): 1 -> (2 -> (4, 5), 3 -> (None, 6))."""
    n4 = TreeNode(4, x=0.22, y=0.78)
    n5 = TreeNode(5, x=0.44, y=0.78)
    n6 = TreeNode(6, x=0.80, y=0.78)
    n2 = TreeNode(2, left=n4, right=n5, x=0.33, y=0.48)
    n3 = TreeNode(3, right=n6, x=0.68, y=0.48)
    n1 = TreeNode(1, left=n2, right=n3, x=0.50, y=0.18)
    return BinaryTree(n1)


def make_textbook_7_node_tree() -> BinaryTree:
    """Exact textbook 7-node complete binary tree (Fig. 2.20): 1 -> (2 -> (4, 5), 3 -> (6, 7))."""
    n4 = TreeNode(4, x=0.18, y=0.78)
    n5 = TreeNode(5, x=0.39, y=0.78)
    n6 = TreeNode(6, x=0.61, y=0.78)
    n7 = TreeNode(7, x=0.82, y=0.78)
    n2 = TreeNode(2, left=n4, right=n5, x=0.30, y=0.48)
    n3 = TreeNode(3, left=n6, right=n7, x=0.70, y=0.48)
    n1 = TreeNode(1, left=n2, right=n3, x=0.50, y=0.18)
    return BinaryTree(n1)


def make_practice_5_node_tree() -> BinaryTree:
    """Balanced 5-node practice tree: 10 -> (20 -> (40, 50), 30)."""
    n40 = TreeNode(40, x=0.22, y=0.78)
    n50 = TreeNode(50, x=0.46, y=0.78)
    n20 = TreeNode(20, left=n40, right=n50, x=0.34, y=0.48)
    n30 = TreeNode(30, x=0.70, y=0.48)
    n10 = TreeNode(10, left=n20, right=n30, x=0.50, y=0.18)
    return BinaryTree(n10)


def get_question_set() -> List[TraversalQuestion]:
    """Return 6 structured questions covering all three traversal types on textbook & practice trees."""
    return [
        TraversalQuestion("q1", "Textbook 6-Node Tree — In-Order", make_textbook_6_node_tree(), TraversalType.INORDER, (0, 2, 4)),
        TraversalQuestion("q2", "Textbook 6-Node Tree — Pre-Order", make_textbook_6_node_tree(), TraversalType.PREORDER, (1, 3)),
        TraversalQuestion("q3", "Textbook 6-Node Tree — Post-Order", make_textbook_6_node_tree(), TraversalType.POSTORDER, (0, 3, 4)),
        TraversalQuestion("q4", "Textbook 7-Node Tree — In-Order", make_textbook_7_node_tree(), TraversalType.INORDER, (1, 2, 5)),
        TraversalQuestion("q5", "Textbook 7-Node Tree — Pre-Order", make_textbook_7_node_tree(), TraversalType.PREORDER, (0, 3, 4)),
        TraversalQuestion("q6", "Textbook 7-Node Tree — Post-Order", make_textbook_7_node_tree(), TraversalType.POSTORDER, (1, 4, 5)),
    ]
