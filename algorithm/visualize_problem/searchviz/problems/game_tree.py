"""Bài toán trò chơi đối kháng (Adversarial Search — Russell & Norvig Chapter 5).

Gồm hai dạng trực quan ngay trong cùng một module:
  1. Cây trò chơi chuẩn giáo trình (AIMA Figure 5.2 / 5.5 và cây 3 tầng có cả α-cutoff lẫn β-cutoff).
  2. Bàn cờ Tic-Tac-Toe 3×3 (tàn cuộc 4–5 ô trống: MAX = X, MIN/CHANCE = O, utility ∈ {+1, 0, -1}).
"""

from __future__ import annotations

from typing import Any

from ..core import ADVERSARIAL_ALGORITHMS, Domain, search_trace
from .base import SolveOptions

KIND = "adversarial"

STATIC_TREES: dict[str, dict[str, Any]] = {
    "aima_52": {
        "title": "Cây trò chơi AIMA Figure 5.2 / 5.5",
        "description": "Bài toán kinh điển trong giáo trình Russell & Norvig: Alpha-Beta cắt tỉa ngay nhánh 4 và 6 dưới nút C (v=2 ≤ α=3).",
        "tree": {
            "id": "A",
            "player": "MAX",
            "children": [
                (
                    "a₁ → B",
                    {
                        "id": "B",
                        "player": "MIN",
                        "children": [
                            ("b₁", {"id": "B1", "value": 3}, 1 / 3),
                            ("b₂", {"id": "B2", "value": 12}, 1 / 3),
                            ("b₃", {"id": "B3", "value": 8}, 1 / 3),
                        ],
                    },
                    None,
                ),
                (
                    "a₂ → C",
                    {
                        "id": "C",
                        "player": "MIN",
                        "children": [
                            ("c₁", {"id": "C1", "value": 2}, 1 / 3),
                            ("c₂", {"id": "C2", "value": 4}, 1 / 3),
                            ("c₃", {"id": "C3", "value": 6}, 1 / 3),
                        ],
                    },
                    None,
                ),
                (
                    "a₃ → D",
                    {
                        "id": "D",
                        "player": "MIN",
                        "children": [
                            ("d₁", {"id": "D1", "value": 14}, 1 / 3),
                            ("d₂", {"id": "D2", "value": 5}, 1 / 3),
                            ("d₃", {"id": "D3", "value": 2}, 1 / 3),
                        ],
                    },
                    None,
                ),
            ],
        },
    },
    "ab_deep": {
        "title": "Cây 3 tầng — Cắt cả α-cutoff và β-cutoff",
        "description": "Cây MAX → MIN → MAX sâu 3 tầng cho thấy rõ cả hai loại cắt tỉa của Alpha-Beta và sự khác biệt với Expectimax.",
        "tree": {
            "id": "R",
            "player": "MAX",
            "children": [
                (
                    "Trái",
                    {
                        "id": "L",
                        "player": "MIN",
                        "children": [
                            (
                                "L1",
                                {
                                    "id": "L1",
                                    "player": "MAX",
                                    "children": [
                                        ("1", {"id": "L1a", "value": 3}, None),
                                        ("2", {"id": "L1b", "value": 5}, None),
                                    ],
                                },
                                0.5,
                            ),
                            (
                                "L2",
                                {
                                    "id": "L2",
                                    "player": "MAX",
                                    "children": [
                                        ("1", {"id": "L2a", "value": 6}, None),
                                        ("2", {"id": "L2b", "value": 9}, None),
                                    ],
                                },
                                0.5,
                            ),
                        ],
                    },
                    None,
                ),
                (
                    "Phải",
                    {
                        "id": "M",
                        "player": "MIN",
                        "children": [
                            (
                                "M1",
                                {
                                    "id": "M1",
                                    "player": "MAX",
                                    "children": [
                                        ("1", {"id": "M1a", "value": 1}, None),
                                        ("2", {"id": "M1b", "value": 2}, None),
                                    ],
                                },
                                0.5,
                            ),
                            (
                                "M2",
                                {
                                    "id": "M2",
                                    "player": "MAX",
                                    "children": [
                                        ("1", {"id": "M2a", "value": 0}, None),
                                        ("2", {"id": "M2b", "value": -1}, None),
                                    ],
                                },
                                0.5,
                            ),
                        ],
                    },
                    None,
                ),
            ],
        },
    },
}

TTT_LINES: tuple[tuple[int, int, int], ...] = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)

TTT_BOARDS: dict[str, dict[str, Any]] = {
    "ttt_endgame": {
        "title": "Tic-Tac-Toe 3×3 — Tàn cuộc 4 ô trống (X đi)",
        "description": "Bàn cờ 3×3 còn 4 ô trống, lượt MAX (X). Thấy rõ Alpha-Beta cắt bỏ các nhánh dư sau khi tìm được nước thắng (+1).",
        "board": ("X", "O", "X", "", "O", "", "", "", "X"),
        "turn": "X",
    },
    "ttt_tactical": {
        "title": "Tic-Tac-Toe 3×3 — Thế cờ đối kháng 5 ô trống (X đi)",
        "description": "Thế cờ 5 ô trống buộc X vừa phòng thủ vừa phản công. So sánh số nút Minimax vs Alpha-Beta cắt hơn 50%.",
        "board": ("X", "O", "", "", "X", "", "O", "", ""),
        "turn": "X",
    },
}


def _ttt_winner(board: tuple[str, ...]) -> str | None:
    for a, b, c in TTT_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


def _make_static_tree_domain(game_id: str) -> Domain:
    cfg = STATIC_TREES[game_id]
    root = cfg["tree"]

    def is_terminal(node: dict[str, Any]) -> bool:
        return "value" in node

    def utility(node: dict[str, Any]) -> float:
        return float(node["value"])

    def successors(node: dict[str, Any]) -> list[tuple[str, dict[str, Any], float | None]]:
        return list(node.get("children", []))

    def player_of(node: dict[str, Any]) -> str:
        return str(node.get("player", "MAX"))

    def state_to_json(node: dict[str, Any]) -> dict[str, Any]:
        return {
            "kind": "game_node",
            "label": node["id"],
            "player": "LEAF" if is_terminal(node) else player_of(node),
            "value": node.get("value"),
        }

    game_spec = {
        "game_id": game_id,
        "mode": "tree",
        "title": cfg["title"],
        "root_state": root,
        "is_terminal": is_terminal,
        "utility": utility,
        "successors": successors,
        "player_of": player_of,
        "state_to_json": state_to_json,
    }

    return Domain(
        kind=KIND,
        start_state=root,
        goal=lambda _s: False,
        get_moves=lambda _s: [],
        apply_move=lambda s, _m: s,
        state_to_json=state_to_json,
        node_extras=lambda _s, _p, _a: {"changed": []},
        solvability={
            "solvable": True,
            "formula": "Cây trò chơi hữu hạn luôn có giá trị Minimax / Expectimax duy nhất tại nút gốc.",
            "explanation": cfg["description"],
        },
        goal_description="Tìm nước đi tối ưu cho người chơi MAX tại nút gốc",
        result_fields={
            "size": None,
            "start_board": None,
            "target_board": None,
            "game_id": game_id,
            "game_mode": "tree",
            "game_title": cfg["title"],
        },
        game_spec=game_spec,
    )


def _make_ttt_domain(game_id: str) -> Domain:
    cfg = TTT_BOARDS[game_id]
    root_state = (tuple(cfg["board"]), cfg["turn"])

    def is_terminal(state: tuple[tuple[str, ...], str]) -> bool:
        board, _ = state
        return _ttt_winner(board) is not None or "" not in board

    def utility(state: tuple[tuple[str, ...], str]) -> float:
        w = _ttt_winner(state[0])
        if w == "X":
            return 1.0
        if w == "O":
            return -1.0
        return 0.0

    def successors(state: tuple[tuple[str, ...], str]) -> list[tuple[str, tuple[tuple[str, ...], str], float | None]]:
        board, turn = state
        nxt_turn = "O" if turn == "X" else "X"
        empties = [i for i, cell in enumerate(board) if cell == ""]
        prob = (1.0 / len(empties)) if (turn == "O" and empties) else None
        out = []
        for idx in empties:
            r, c = divmod(idx, 3)
            nb = list(board)
            nb[idx] = turn
            out.append((f"{turn}({r},{c})", (tuple(nb), nxt_turn), prob))
        return out

    def player_of(state: tuple[tuple[str, ...], str]) -> str:
        return "MAX" if state[1] == "X" else "MIN"

    def state_to_json(state: tuple[tuple[str, ...], str]) -> dict[str, Any]:
        board, turn = state
        w = _ttt_winner(board)
        return {
            "kind": "tictactoe",
            "board": [list(board[0:3]), list(board[3:6]), list(board[6:9])],
            "turn": turn,
            "winner": w,
        }

    game_spec = {
        "game_id": game_id,
        "mode": "tictactoe",
        "title": cfg["title"],
        "root_state": root_state,
        "is_terminal": is_terminal,
        "utility": utility,
        "successors": successors,
        "player_of": player_of,
        "state_to_json": state_to_json,
    }

    return Domain(
        kind=KIND,
        start_state=root_state,
        goal=lambda _s: False,
        get_moves=lambda _s: [],
        apply_move=lambda s, _m: s,
        state_to_json=state_to_json,
        node_extras=lambda _s, _p, _a: {"changed": []},
        solvability={
            "solvable": True,
            "formula": "Tic-Tac-Toe là trò chơi tổng bằng 0, thông tin hoàn hảo: MAX (X) tối đa hóa {+1, 0, -1}.",
            "explanation": cfg["description"],
        },
        goal_description="X (MAX) thắng = +1 · Hòa = 0 · O (MIN) thắng = −1",
        result_fields={
            "size": None,
            "start_board": None,
            "target_board": None,
            "game_id": game_id,
            "game_mode": "tictactoe",
            "game_title": cfg["title"],
        },
        game_spec=game_spec,
    )


def make_adversarial_domain(game_id: str = "aima_52") -> Domain:
    if game_id in STATIC_TREES:
        return _make_static_tree_domain(game_id)
    if game_id in TTT_BOARDS:
        return _make_ttt_domain(game_id)
    allowed = tuple(STATIC_TREES) + tuple(TTT_BOARDS)
    raise ValueError(f"Tham số 'game_id' phải thuộc {allowed}, nhận được: {game_id!r}")


def presets() -> list[dict[str, Any]]:
    return [
        {
            "id": "adv_aima_52",
            "problem": KIND,
            "name": "Cây AIMA Figure 5.2 / 5.5 (kinh điển)",
            "description": STATIC_TREES["aima_52"]["description"],
            "game_id": "aima_52",
        },
        {
            "id": "adv_ab_deep",
            "problem": KIND,
            "name": "Cây 3 tầng — Cắt cả α-cutoff & β-cutoff",
            "description": STATIC_TREES["ab_deep"]["description"],
            "game_id": "ab_deep",
        },
        {
            "id": "adv_ttt_endgame",
            "problem": KIND,
            "name": "Tic-Tac-Toe 3×3 — Tàn cuộc 4 ô trống",
            "description": TTT_BOARDS["ttt_endgame"]["description"],
            "game_id": "ttt_endgame",
        },
        {
            "id": "adv_ttt_tactical",
            "problem": KIND,
            "name": "Tic-Tac-Toe 3×3 — Đối kháng 5 ô trống",
            "description": TTT_BOARDS["ttt_tactical"]["description"],
            "game_id": "ttt_tactical",
        },
    ]


def solve(payload: dict[str, Any], options: SolveOptions) -> dict[str, Any]:
    if options.algorithm not in ADVERSARIAL_ALGORITHMS:
        raise ValueError("Bài toán Trò chơi (Adversarial) chỉ chạy với Minimax, Alpha-Beta hoặc Expectimax.")
    game_id = payload.get("game_id", "aima_52")
    if not isinstance(game_id, str):
        raise ValueError("Tham số 'game_id' phải là chuỗi.")
    domain = make_adversarial_domain(game_id)
    return search_trace(domain, algorithm=options.algorithm, max_nodes=options.max_nodes)
