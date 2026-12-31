"""Lớp API thuần Python, không phụ thuộc HTTP.

Dùng chung cho hai cách chạy:
  - searchviz.web.server : máy chủ cục bộ (python run.py)
  - ui/pyodide_worker.js : chạy ngay trong trình duyệt (GitHub Pages, không cần máy chủ)

Hàm duy nhất cần gọi là `handle(method, path, payload)` -> (status, dict).
Lớp này chỉ đọc tham số chung rồi giao cho module bài toán trong ``searchviz.problems``.
"""

from __future__ import annotations

from typing import Any

from ..core import (
    ADVERSARIAL_ALGORITHMS,
    ALGORITHMS,
    BELIEF_ALGORITHMS,
    CSP_ALGORITHMS,
    DEFAULT_AND_OR_MAX_DEPTH,
    DEFAULT_BEAM_K,
    DEFAULT_BEAM_SEED,
    DEFAULT_BELIEF_MAX_DEPTH,
    DEFAULT_DEPTH_LIMIT,
    DEFAULT_SA_ALPHA,
    DEFAULT_SA_SEED,
    DEFAULT_SA_T0,
    MAX_BEAM_K,
    MAX_DEPTH_LIMIT,
    get_source_lines,
)
from ..problems import PROBLEMS, get_presets, npuzzle, vacuum
from ..problems.base import SolveOptions, parse_bool, parse_float, parse_int


def _presets() -> dict[str, Any]:
    return {
        "allowed_sizes": list(npuzzle.ALLOWED_SIZES),
        "problems": list(PROBLEMS),
        "algorithms": list(ALGORITHMS),
        "vacuum_rooms": list(range(vacuum.MIN_ROOMS, vacuum.MAX_ROOMS + 1)),
        "heuristics": {npuzzle.KIND: npuzzle.heuristic_infos(), vacuum.KIND: vacuum.heuristic_infos()},
        "presets": get_presets(),
        "default_source_lines": get_source_lines("bfs", True, True),
    }


def _parse_heuristic(value: Any) -> str | None:
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise ValueError("Tham số 'heuristic' phải là chuỗi (tên heuristic).")
    return value


def _solve(payload: dict[str, Any]) -> dict[str, Any]:
    problem_kind = payload.get("problem", npuzzle.KIND)
    if problem_kind not in PROBLEMS:
        raise ValueError(f"Tham số 'problem' phải thuộc {tuple(PROBLEMS)}.")
    algorithm = payload.get("algorithm", "bfs")
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Tham số 'algorithm' phải thuộc {ALGORITHMS}.")
    default_depth = (
        DEFAULT_AND_OR_MAX_DEPTH if algorithm == "and_or"
        else DEFAULT_BELIEF_MAX_DEPTH if algorithm in BELIEF_ALGORITHMS
        else DEFAULT_DEPTH_LIMIT
    )
    belief_mode = payload.get("belief_mode", "all")
    if not isinstance(belief_mode, str) or belief_mode not in ("all", "obs_current", "diff_blank", "same_blank", "three_boards", "current"):
        raise ValueError("Tham số 'belief_mode' không hợp lệ.")
    sensor_mode = payload.get("sensor_mode", "default")
    if not isinstance(sensor_mode, str) or sensor_mode not in ("default", "blank", "blank_right"):
        raise ValueError("Tham số 'sensor_mode' không hợp lệ.")
    csp_colors = parse_int(payload.get("csp_colors"), "csp_colors", 3, 2, 4)
    csp_var_order = payload.get("csp_var_order", "static")
    if not isinstance(csp_var_order, str) or csp_var_order not in ("static", "mrv"):
        raise ValueError("Tham số 'csp_var_order' phải là 'static' hoặc 'mrv'.")
    if algorithm in CSP_ALGORITHMS and problem_kind != "map_coloring":
        raise ValueError("Thuật toán CSP (Backtracking, Forward Checking, AC-3, MAC) chỉ chạy trên bài toán Map Coloring.")
    if algorithm in ADVERSARIAL_ALGORITHMS and problem_kind != "adversarial":
        raise ValueError("Thuật toán Adversarial (Minimax, Alpha-Beta, Expectimax) chỉ chạy trên bài toán Trò chơi (Adversarial).")
    options = SolveOptions(
        algorithm=algorithm,
        graph_search=parse_bool(payload.get("graph_search"), "graph_search", True),
        early_goal_test=parse_bool(payload.get("early_goal_test"), "early_goal_test", True),
        max_nodes=parse_int(payload.get("max_nodes"), "max_nodes", 300, 1, 3000),
        force_run=parse_bool(payload.get("force_run"), "force_run", False),
        edits=payload.get("program"),
        depth_limit=parse_int(payload.get("depth_limit"), "depth_limit", default_depth, 0, MAX_DEPTH_LIMIT),
        heuristic=_parse_heuristic(payload.get("heuristic")),
        sa_t0=parse_float(payload.get("sa_t0"), "sa_t0", DEFAULT_SA_T0, 0.01, 1000.0),
        sa_alpha=parse_float(payload.get("sa_alpha"), "sa_alpha", DEFAULT_SA_ALPHA, 0.5, 0.9999),
        sa_seed=parse_int(payload.get("sa_seed"), "sa_seed", DEFAULT_SA_SEED, 0, 999_999),
        beam_k=parse_int(payload.get("beam_k"), "beam_k", DEFAULT_BEAM_K, 1, MAX_BEAM_K),
        beam_seed=parse_int(payload.get("beam_seed"), "beam_seed", DEFAULT_BEAM_SEED, 0, 999_999),
        belief_mode=belief_mode,
        sensor_mode=sensor_mode,
        csp_colors=csp_colors,
        csp_var_order=csp_var_order,
    )
    return PROBLEMS[problem_kind].solve(payload, options)


_GET = {
    "/api/presets": lambda _payload: _presets(),
    "/api/health": lambda _payload: {"status": "ok"},
}
_POST = {
    "/api/solve": _solve,
    "/api/shuffle": npuzzle.shuffle,
    "/api/check": npuzzle.check,
}


def handle(method: str, path: str, payload: dict[str, Any] | None = None) -> tuple[int, dict[str, Any]]:
    """Xử lý một lời gọi API; trả về (mã HTTP, nội dung JSON)."""
    routes = _GET if method.upper() == "GET" else _POST
    route = routes.get(path)
    if route is None:
        label = "Đường dẫn" if method.upper() == "GET" else "Endpoint"
        return 404, {"error": f"{label} không tồn tại: {path}"}
    try:
        return 200, route(payload or {})
    except ValueError as exc:
        if path == "/api/check":
            return 400, {"valid": False, "error": str(exc)}
        return 400, {"error": str(exc)}
