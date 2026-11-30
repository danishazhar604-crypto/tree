"""Real Binary Tree data structure and recursive In-Order, Pre-Order, and Post-Order traversal engine."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple


class TraversalType(str, Enum):
    INORDER = "inorder"
    PREORDER = "preorder"
    POSTORDER = "postorder"

    @property
    def title(self) -> str:
        return {
            TraversalType.INORDER: "In-Order Traversal",
            TraversalType.PREORDER: "Pre-Order Traversal",
            TraversalType.POSTORDER: "Post-Order Traversal",
        }[self]

    @property
    def rule(self) -> str:
        return {
            TraversalType.INORDER: "LEFT → ROOT → RIGHT",
            TraversalType.PREORDER: "ROOT → LEFT → RIGHT",
            TraversalType.POSTORDER: "LEFT → RIGHT → ROOT",
        }[self]

    @property
    def short_hint(self) -> str:
        return {
            TraversalType.INORDER: "Visit the entire LEFT subtree first, then ROOT, then RIGHT subtree.",
            TraversalType.PREORDER: "Visit the ROOT node first, then LEFT subtree, then RIGHT subtree.",
            TraversalType.POSTORDER: "Visit LEFT subtree, then RIGHT subtree, and finally the ROOT node.",
        }[self]


class TreeNode:
    """Real Binary Tree node with value, left child, right child, and normalized layout coordinates."""

    def __init__(
        self,
        value: int,
        left: Optional[TreeNode] = None,
        right: Optional[TreeNode] = None,
        x: float = 0.5,
        y: float = 0.2,
    ) -> None:
        self.value: int = value
        self.left: Optional[TreeNode] = left
        self.right: Optional[TreeNode] = right
        self.x: float = x
        self.y: float = y


class BinaryTree:
    """Binary Tree wrapper providing real recursive traversal and structural inspection."""

    def __init__(self, root: TreeNode) -> None:
        self.root = root

    def traverse(self, t_type: TraversalType) -> List[int]:
        out: List[int] = []

        def _in(n: Optional[TreeNode]) -> None:
            if not n:
                return
            _in(n.left)
            out.append(n.value)
            _in(n.right)

        def _pre(n: Optional[TreeNode]) -> None:
            if not n:
                return
            out.append(n.value)
            _pre(n.left)
            _pre(n.right)

        def _post(n: Optional[TreeNode]) -> None:
            if not n:
                return
            _post(n.left)
            _post(n.right)
            out.append(n.value)

        if t_type == TraversalType.INORDER:
            _in(self.root)
        elif t_type == TraversalType.PREORDER:
            _pre(self.root)
        else:
            _post(self.root)
        return out

    def all_nodes(self) -> Dict[int, TreeNode]:
        nodes: Dict[int, TreeNode] = {}

        def _walk(n: Optional[TreeNode]) -> None:
            if not n:
                return
            nodes[n.value] = n
            _walk(n.left)
            _walk(n.right)

        _walk(self.root)
        return nodes

    def parent_child_edges(self) -> List[Tuple[int, int]]:
        edges: List[Tuple[int, int]] = []

        def _walk(n: Optional[TreeNode]) -> None:
            if not n:
                return
            if n.left:
                edges.append((n.value, n.left.value))
                _walk(n.left)
            if n.right:
                edges.append((n.value, n.right.value))
                _walk(n.right)

        _walk(self.root)
        return edges


def contextual_step_hint(tree: BinaryTree, t_type: TraversalType, expected_next: int, clicked: int) -> str:
    """Generate a clear, educational hint when a student picks the wrong next node."""
    return (
        f"Not {clicked}! Remember {t_type.title} ({t_type.rule}). "
        f"{t_type.short_hint} Look carefully for which node comes next."
    )
