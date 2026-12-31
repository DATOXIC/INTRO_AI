"""Ghi vết từng bước chạy của BFS / DFS / UCS thành dữ liệu JSON cho giao diện.

``search_trace(domain, ...)`` dựng chương trình của thuật toán (có thể kèm chỉnh sửa của người dùng: tắt dòng,
đổi chỗ dòng), chạy nó bằng ``engine.Engine`` trên một ``Domain`` bất kỳ rồi trả về toàn bộ nút + từng bước
(mỗi bước ứng với một dòng mã giả), kèm frontier/explored tại thời điểm đó.
"""

from __future__ import annotations

from typing import Any

from .adversarial import adversarial_trace
from .and_or import and_or_trace
from .belief import belief_trace
from .csp import csp_trace
from .engine import Engine
from .models import (
    ADVERSARIAL_ALGORITHMS,
    ALGORITHMS,
    AND_OR_ALGORITHMS,
    BELIEF_ALGORITHMS,
    BEST_FIRST_ALGORITHMS,
    CSP_ALGORITHMS,
    DEFAULT_BEAM_K,
    DEFAULT_BEAM_SEED,
    DEFAULT_DEPTH_LIMIT,
    DEFAULT_SA_ALPHA,
    DEFAULT_SA_SEED,
    DEFAULT_SA_T0,
    MAX_DEPTH_LIMIT,
    ITERATIVE_ALGORITHMS,
    LOCAL_SEARCH_ALGORITHMS,
    RECURSIVE_ALGORITHMS,
    UCS_ALGORITHMS,
    Domain,
)
from .informed import informed_trace
from .iterative import iterative_trace
from .local_search import local_search_trace
from .rbfs import rbfs_trace
from .program import apply_edits, build_program, render_lines
from .recorder import build_result
from .recursive import recursive_trace


def search_trace(
    domain: Domain,
    *,
    algorithm: str = "bfs",
    graph_search: bool = True,
    early_goal_test: bool = True,
    max_nodes: int = 300,
    edits: Any = None,
    depth_limit: int = DEFAULT_DEPTH_LIMIT,
    heuristic: str | None = None,
    sa_t0: float = DEFAULT_SA_T0,
    sa_alpha: float = DEFAULT_SA_ALPHA,
    sa_seed: int = DEFAULT_SA_SEED,
    beam_k: int = DEFAULT_BEAM_K,
    beam_seed: int = DEFAULT_BEAM_SEED,
    csp_var_order: str = "static",
) -> dict[str, Any]:
    """Chạy thuật toán có ghi vết trên ``domain`` và trả về toàn bộ vết từng dòng mã giả.

    Args:
        domain: Bài toán (trạng thái đầu, hành động, đích, cách xuất JSON).
        algorithm: ``"bfs"`` (FIFO), ``"dfs"`` (LIFO) hoặc ``"ucs"`` / ``"ucs_fast"`` (hàng đợi ưu tiên).
        graph_search: True thì lọc trùng bằng explored/frontier, False là Tree Search.
        early_goal_test: True thì kiểm tra đích khi sinh nút con, False thì khi lấy ra khỏi frontier.
        max_nodes: Số nút mở rộng tối đa trước khi dừng an toàn.
        edits: Chỉnh sửa mã giả ``{"disabled": [tag], "order": {khối: [tag]}}`` (xem ``program.py``).
        depth_limit: Giới hạn độ sâu của ``"dls"`` (``"ids"`` tự tăng dần nên không dùng).
        heuristic: Tên heuristic của ``"greedy"`` / ``"astar"`` / ``"rbfs"`` (None là heuristic mặc định của bài toán).

    ``"dls"`` và ``"ids"`` là thuật toán đệ quy (xem ``recursive.py``): ``graph_search`` là kiểm tra chu trình trên
    đường đi hiện tại, ``early_goal_test`` và ``edits`` không áp dụng. ``"dls_it"`` và ``"ids_it"`` là bản không đệ
    quy dùng frontier / explored / seen (xem ``iterative.py``): ``graph_search`` bật explored + seen, tắt là Tree Search.
    ``"greedy"`` và ``"astar"`` là best-first search (xem ``informed.py``): ``graph_search`` bật ``reached``, tắt là Tree
    Search. ``"rbfs"`` là đệ quy (xem ``rbfs.py``): ``graph_search`` bật kiểm tra chu trình trên đường đi hiện tại.
    """
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Thuật toán phải thuộc {ALGORITHMS}, nhận được: {algorithm!r}")
    if not (1 <= max_nodes <= 3000):
        raise ValueError("max_nodes phải nằm trong khoảng [1, 3000].")
    if algorithm in ADVERSARIAL_ALGORITHMS:
        return adversarial_trace(domain, algorithm=algorithm, max_nodes=max_nodes)
    if algorithm in CSP_ALGORITHMS:
        return csp_trace(domain, algorithm=algorithm, var_order=csp_var_order, max_nodes=max_nodes)
    if algorithm in BELIEF_ALGORITHMS:
        if not (0 <= depth_limit <= MAX_DEPTH_LIMIT):
            raise ValueError(f"depth_limit phải nằm trong khoảng [0, {MAX_DEPTH_LIMIT}].")
        return belief_trace(domain, algorithm=algorithm, max_depth=depth_limit, max_nodes=max_nodes)
    if algorithm in AND_OR_ALGORITHMS:
        if not (0 <= depth_limit <= MAX_DEPTH_LIMIT):
            raise ValueError(f"depth_limit phải nằm trong khoảng [0, {MAX_DEPTH_LIMIT}].")
        return and_or_trace(domain, max_depth=depth_limit, max_nodes=max_nodes)
    if algorithm in LOCAL_SEARCH_ALGORITHMS:
        return local_search_trace(
            domain,
            algorithm=algorithm,
            max_nodes=max_nodes,
            heuristic=heuristic,
            sa_t0=sa_t0,
            sa_alpha=sa_alpha,
            sa_seed=sa_seed,
            beam_k=beam_k,
            beam_seed=beam_seed,
        )
    if algorithm in BEST_FIRST_ALGORITHMS:
        return informed_trace(
            domain, algorithm=algorithm, graph_search=graph_search, max_nodes=max_nodes, heuristic=heuristic
        )
    if algorithm == "rbfs":
        return rbfs_trace(domain, graph_search=graph_search, max_nodes=max_nodes, heuristic=heuristic)
    if algorithm in RECURSIVE_ALGORITHMS or algorithm in ITERATIVE_ALGORITHMS:
        if not (0 <= depth_limit <= MAX_DEPTH_LIMIT):
            raise ValueError(f"depth_limit phải nằm trong khoảng [0, {MAX_DEPTH_LIMIT}].")
        run = recursive_trace if algorithm in RECURSIVE_ALGORITHMS else iterative_trace
        return run(
            domain, algorithm=algorithm, graph_search=graph_search, depth_limit=depth_limit, max_nodes=max_nodes
        )
    if algorithm in UCS_ALGORITHMS:
        graph_search, early_goal_test = True, False

    program, disabled, applied = apply_edits(build_program(algorithm, graph_search, early_goal_test), edits)
    source_lines = render_lines(program, disabled)
    engine = Engine(domain, program, source_lines, disabled, max_nodes=max_nodes)
    engine.run()

    extra: dict[str, Any] = {}
    if applied["disabled"] or applied["order"]:
        extra["program"] = applied
    if engine.error:
        extra["error"] = engine.error
    return build_result(
        domain=domain,
        algorithm=algorithm,
        status=engine.status,
        graph_search=graph_search,
        early_goal_test=early_goal_test,
        max_nodes=max_nodes,
        source_lines=source_lines,
        nodes=engine.nodes,
        steps=engine.steps,
        solution_ids=engine.solution_ids,
        extra=extra,
    )
