"""Bài toán Map Coloring (Tô màu bản đồ — CSP, Russell & Norvig Chapter 6).

Hỗ trợ các bản đồ mẫu (Australia Figure 6.1 3 màu / 2 màu / bẫy gán sẵn, và bản đồ 6 vùng có tam giác chéo),
tùy chỉnh số màu (2–4) và chiến lược chọn biến (tuần tự / MRV).
"""

from __future__ import annotations

from typing import Any

from ..core import CSP_ALGORITHMS, Domain, search_trace
from .base import SolveOptions

KIND = "map_coloring"

COLOR_PALETTE: dict[str, str] = {
    "Đỏ": "#ef4444",
    "Xanh lục": "#10b981",
    "Xanh dương": "#3b82f6",
    "Vàng": "#f59e0b",
}
ALL_COLORS: tuple[str, ...] = ("Đỏ", "Xanh lục", "Xanh dương", "Vàng")

MAPS: dict[str, dict[str, Any]] = {
    "australia": {
        "title": "Bản đồ Australia (Figure 6.1 Russell & Norvig)",
        "variables": ["WA", "NT", "Q", "NSW", "V", "SA", "T"],
        "labels": {
            "WA": "Western Australia",
            "NT": "Northern Territory",
            "SA": "South Australia",
            "Q": "Queensland",
            "NSW": "New South Wales",
            "V": "Victoria",
            "T": "Tasmania",
        },
        "neighbors": {
            "WA": ["NT", "SA"],
            "NT": ["WA", "SA", "Q"],
            "SA": ["WA", "NT", "Q", "NSW", "V"],
            "Q": ["NT", "SA", "NSW"],
            "NSW": ["Q", "SA", "V"],
            "V": ["SA", "NSW"],
            "T": [],
        },
        "positions": {
            "WA": [110, 145],
            "NT": [245, 78],
            "SA": [260, 185],
            "Q": [395, 92],
            "NSW": [425, 190],
            "V": [375, 258],
            "T": [455, 295],
        },
    },
    "aus_trap": {
        "title": "Australia — bẫy gán sẵn (WA=Đỏ, Q=Xanh lục)",
        "variables": ["WA", "Q", "V", "NT", "NSW", "SA", "T"],
        "labels": {
            "WA": "Western Australia",
            "NT": "Northern Territory",
            "SA": "South Australia",
            "Q": "Queensland",
            "NSW": "New South Wales",
            "V": "Victoria",
            "T": "Tasmania",
        },
        "neighbors": {
            "WA": ["NT", "SA"],
            "NT": ["WA", "SA", "Q"],
            "SA": ["WA", "NT", "Q", "NSW", "V"],
            "Q": ["NT", "SA", "NSW"],
            "NSW": ["Q", "SA", "V"],
            "V": ["SA", "NSW"],
            "T": [],
        },
        "positions": {
            "WA": [110, 145],
            "NT": [245, 78],
            "SA": [260, 185],
            "Q": [395, 92],
            "NSW": [425, 190],
            "V": [375, 258],
            "T": [455, 295],
        },
        "fixed": {"WA": "Đỏ", "Q": "Xanh lục"},
    },
    "six_regions": {
        "title": "Bản đồ 6 vùng có ràng buộc chéo",
        "variables": ["A", "B", "C", "D", "E", "F"],
        "labels": {
            "A": "Vùng A",
            "B": "Vùng B",
            "C": "Vùng C",
            "D": "Vùng D",
            "E": "Vùng E",
            "F": "Vùng F",
        },
        "neighbors": {
            "A": ["B", "D", "E"],
            "B": ["A", "C", "E"],
            "C": ["B", "D", "F"],
            "D": ["A", "C", "E", "F"],
            "E": ["A", "B", "D", "F"],
            "F": ["C", "D", "E"],
        },
        "positions": {
            "A": [115, 95],
            "B": [280, 68],
            "C": [445, 95],
            "D": [155, 235],
            "E": [290, 185],
            "F": [430, 235],
        },
    },
}


def _edges_of(neighbors: dict[str, list[str]]) -> list[list[str]]:
    seen: set[tuple[str, str]] = set()
    edges: list[list[str]] = []
    for u, nbs in neighbors.items():
        for v in nbs:
            pair = (min(u, v), max(u, v))
            if pair not in seen:
                seen.add(pair)
                edges.append([u, v])
    return edges


def make_map_coloring_domain(map_id: str = "australia", num_colors: int = 3) -> Domain:
    if map_id not in MAPS:
        raise ValueError(f"Bản đồ không hợp lệ: {map_id!r}. Chọn một trong {tuple(MAPS)}.")
    if not (2 <= num_colors <= len(ALL_COLORS)):
        raise ValueError(f"Số màu phải nằm trong khoảng [2, {len(ALL_COLORS)}].")
    spec = MAPS[map_id]
    colors = list(ALL_COLORS[:num_colors])
    variables = list(spec["variables"])
    neighbors = {v: list(spec["neighbors"][v]) for v in variables}
    domains = {v: list(colors) for v in variables}
    fixed = {k: v for k, v in (spec.get("fixed") or {}).items() if v in colors}
    palette = {c: COLOR_PALETTE[c] for c in colors}

    csp_spec = {
        "map_id": map_id,
        "title": spec["title"],
        "variables": variables,
        "labels": dict(spec["labels"]),
        "neighbors": neighbors,
        "domains": domains,
        "constraints": lambda A, a, B, b: a != b,
        "positions": {k: list(v) for k, v in spec["positions"].items()},
        "edges": _edges_of(neighbors),
        "palette": palette,
        "colors": colors,
        "fixed": fixed,
    }

    return Domain(
        kind=KIND,
        start_state={},
        goal=lambda s: len(s) == len(variables),
        get_moves=lambda _s: [],
        apply_move=lambda s, _m: s,
        state_to_json=lambda s: {
            "kind": "csp",
            "assignment": dict(s),
            "assigned_count": len(s),
            "total_vars": len(variables),
            "palette": palette,
        },
        node_extras=lambda _s, _p, _a: {"changed": []},
        solvability={
            "solvable": num_colors >= 3,
            "formula": "Đồ thị chứa tam giác (K3) cần ít nhất 3 màu để tô không trùng màu kề nhau.",
            "explanation": (
                f"Bản đồ '{spec['title']}' với {num_colors} màu ({', '.join(colors)})."
                + (" Vì có tam giác 3 vùng giáp nhau đôi một nên 2 màu chắc chắn vô nghiệm!" if num_colors == 2 else "")
            ),
        },
        goal_description=f"Tất cả {len(variables)} vùng được tô màu khác vùng kề",
        result_fields={
            "size": None,
            "start_board": None,
            "target_board": None,
            "map_id": map_id,
            "num_colors": num_colors,
        },
        csp_spec=csp_spec,
    )


def presets() -> list[dict[str, Any]]:
    return [
        {
            "id": "mc_aus_3",
            "problem": KIND,
            "name": "Australia — 3 màu (Figure 6.1)",
            "description": "Bài toán CSP kinh điển trong giáo trình Russell & Norvig: 7 bang Australia, 3 màu.",
            "map_id": "australia",
            "num_colors": 3,
        },
        {
            "id": "mc_aus_2",
            "problem": KIND,
            "name": "Australia — 2 màu (vô nghiệm)",
            "description": "Thấy rõ tốc độ phát hiện mâu thuẫn: Backtracking (10 gán) → Forward Checking (4 gán) → AC-3/MAC (2 gán).",
            "map_id": "australia",
            "num_colors": 2,
        },
        {
            "id": "mc_aus_trap",
            "problem": KIND,
            "name": "Australia — bẫy gán sẵn (WA=Đỏ, Q=Xanh lục)",
            "description": "Thử gán V trước NT/SA: Backtracking đi sâu rồi mới phát hiện SA kẹt, còn FC & AC-3 cắt tỉa sớm ngay khi gán V.",
            "map_id": "aus_trap",
            "num_colors": 3,
        },
        {
            "id": "mc_six_3",
            "problem": KIND,
            "name": "Bản đồ 6 vùng chéo — 3 màu",
            "description": "Đồ thị 6 vùng có nhiều tam giác kề nhau, minh họa rõ lan truyền cung của AC-3 so với Forward Checking.",
            "map_id": "six_regions",
            "num_colors": 3,
        },
    ]


def solve(payload: dict[str, Any], options: SolveOptions) -> dict[str, Any]:
    if options.algorithm not in CSP_ALGORITHMS:
        raise ValueError("Bài toán Map Coloring chỉ chạy với các thuật toán CSP (Backtracking, Forward Checking, AC-3/MAC).")
    map_id = payload.get("map_id", "australia")
    if not isinstance(map_id, str) or map_id not in MAPS:
        raise ValueError(f"Tham số 'map_id' phải thuộc {tuple(MAPS)}.")
    domain = make_map_coloring_domain(map_id=map_id, num_colors=options.csp_colors)
    return search_trace(
        domain,
        algorithm=options.algorithm,
        max_nodes=options.max_nodes,
        csp_var_order=options.csp_var_order,
    )
