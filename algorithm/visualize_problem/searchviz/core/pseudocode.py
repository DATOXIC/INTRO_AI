"""Mã giả hiển thị trong giao diện, dựng từ cây lệnh trong ``program.py``.

Mỗi dòng có một ``tag`` để trình ghi vết tô sáng đúng dòng; các cờ ``block / unit / can_up / can_down /
disabled / locked`` cho giao diện biết dòng nào tắt được, đổi chỗ được.
"""

from __future__ import annotations

from typing import Any

from .adversarial import adversarial_lines
from .and_or import and_or_lines
from .belief import belief_lines
from .csp import csp_lines
from .informed import best_first_lines
from .iterative import iterative_lines
from .local_search import local_search_lines
from .models import (
    ADVERSARIAL_ALGORITHMS,
    AND_OR_ALGORITHMS,
    BELIEF_ALGORITHMS,
    BEST_FIRST_ALGORITHMS,
    CSP_ALGORITHMS,
    ITERATIVE_ALGORITHMS,
    LOCAL_SEARCH_ALGORITHMS,
    RECURSIVE_ALGORITHMS,
    UCS_ALGORITHMS,
)
from .program import apply_edits, build_program, render_lines
from .rbfs import rbfs_lines
from .recursive import recursive_lines


def get_source_lines(
    algorithm: str = "bfs",
    graph_search: bool = True,
    early_goal_test: bool = True,
    edits: Any = None,
) -> list[dict[str, Any]]:
    """Các dòng mã giả có đánh số, khớp với tùy chọn đang chọn (và chỉnh sửa nếu có)."""
    if algorithm in ADVERSARIAL_ALGORITHMS:
        return adversarial_lines(algorithm)
    if algorithm in CSP_ALGORITHMS:
        return csp_lines(algorithm)
    if algorithm in BELIEF_ALGORITHMS:
        return belief_lines(algorithm)
    if algorithm in AND_OR_ALGORITHMS:
        return and_or_lines()
    if algorithm in LOCAL_SEARCH_ALGORITHMS:
        return local_search_lines(algorithm)
    if algorithm in BEST_FIRST_ALGORITHMS:
        return best_first_lines(algorithm, graph_search)
    if algorithm == "rbfs":
        return rbfs_lines(graph_search)
    if algorithm in RECURSIVE_ALGORITHMS:
        return recursive_lines(algorithm, graph_search)
    if algorithm in ITERATIVE_ALGORITHMS:
        return iterative_lines(algorithm, graph_search)
    if algorithm in UCS_ALGORITHMS:
        graph_search, early_goal_test = True, False
    program, disabled, _ = apply_edits(build_program(algorithm, graph_search, early_goal_test), edits)
    return render_lines(program, disabled)


def _vocabulary(algorithm: str) -> dict[str, str]:
    """Wording that differs between a FIFO queue (BFS) and a LIFO stack (DFS)."""
    if algorithm == "dfs":
        return {
            "container": "ngăn xếp",
            "out_where": "ĐỈNH ngăn xếp",
            "in_verb": "Push",
            "in_where": "lên ĐỈNH ngăn xếp",
        }
    if algorithm in UCS_ALGORITHMS:
        return {
            "container": "hàng đợi ưu tiên",
            "out_where": "ĐẦU hàng đợi ưu tiên (g nhỏ nhất)",
            "in_verb": "Thêm",
            "in_where": "vào hàng đợi ưu tiên (đúng vị trí theo g)",
        }
    return {
        "container": "hàng đợi",
        "out_where": "ĐẦU hàng đợi",
        "in_verb": "Thêm",
        "in_where": "vào CUỐI hàng đợi",
    }
