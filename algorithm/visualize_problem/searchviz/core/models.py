"""Kiểu dữ liệu nền của bộ máy tìm kiếm: Node, Problem, Domain và các hằng số dùng chung.

Bộ máy không biết gì về một bài toán cụ thể. Mỗi bài toán (n-Puzzle, Vacuum, ...) tự mô tả
mình bằng một ``Domain`` (trạng thái đầu, đích, hành động, chuyển trạng thái, cách xuất JSON),
nên cùng một mã giả, một định dạng trace và một giao diện dùng được cho mọi bài.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

Move = str
ALGORITHMS = (
    "bfs", "dfs", "ucs", "ucs_fast", "dls", "ids", "dls_it", "ids_it",
    "greedy", "astar", "rbfs", "hill_climbing", "simulated_annealing",
    "local_beam", "and_or",
    "sensorless_bfs", "sensorless_dfs", "po_bfs", "po_dfs",
    "csp_bt", "csp_fc", "csp_ac3", "csp_mac",
    "minimax", "alpha_beta", "expectimax",
)
UCS_ALGORITHMS = ("ucs", "ucs_fast")
RECURSIVE_ALGORITHMS = ("dls", "ids")
ITERATIVE_ALGORITHMS = ("dls_it", "ids_it")
BEST_FIRST_ALGORITHMS = ("greedy", "astar")
LOCAL_SEARCH_ALGORITHMS = ("hill_climbing", "simulated_annealing", "local_beam")
AND_OR_ALGORITHMS = ("and_or",)
SENSORLESS_ALGORITHMS = ("sensorless_bfs", "sensorless_dfs")
PO_ALGORITHMS = ("po_bfs", "po_dfs")
BELIEF_ALGORITHMS = SENSORLESS_ALGORITHMS + PO_ALGORITHMS
CSP_ALGORITHMS = ("csp_bt", "csp_fc", "csp_ac3", "csp_mac")
ADVERSARIAL_ALGORITHMS = ("minimax", "alpha_beta", "expectimax")
INFORMED_ALGORITHMS = ("greedy", "astar", "rbfs")
CUTOFF = "cutoff"
DEFAULT_DEPTH_LIMIT = 3
MAX_DEPTH_LIMIT = 30
DEFAULT_SA_T0 = 2.0
DEFAULT_SA_ALPHA = 0.98
DEFAULT_SA_SEED = 42
DEFAULT_SA_MIN_TEMP = 1e-6
DEFAULT_BEAM_K = 3
MAX_BEAM_K = 10
DEFAULT_BEAM_SEED = 42
DEFAULT_AND_OR_MAX_DEPTH = 6
DEFAULT_BELIEF_MAX_DEPTH = 6

MAX_TRACE_ELEMENTS = 3_000_000


class Node:
    """Search tree node following the lecture slide structure."""

    def __init__(
        self,
        state: Any,
        parent: Node | None = None,
        action: Move | None = None,
        depth: int = 0,
        node_id: int = 0,
        path_cost: int = 0,
    ) -> None:
        self.state = state
        self.parent = parent
        self.action = action
        self.depth = depth
        self.node_id = node_id
        self.path_cost = path_cost


class Problem:
    """Problem formulation bundling start state, goal condition, actions, and transition model."""

    def __init__(
        self,
        start_state: Any,
        target_state: Any | Callable[[Any], bool],
        get_moves: Callable[[Any], list[Move]],
        apply_move: Callable[[Any, Move], Any],
        step_cost: Callable[[Any, Move], int] | None = None,
    ) -> None:
        self.start_state = start_state
        self.target_state = target_state
        self.get_moves = get_moves
        self.apply_move = apply_move
        self.step_cost = step_cost or unit_cost


def unit_cost(state: Any, move: Move) -> int:
    """Chi phí mặc định: mọi hành động đều tốn 1."""
    return 1


def is_goal(puzzle: Problem, cur_state: Any) -> bool:
    """Return True if cur_state satisfies the problem's goal condition."""
    if callable(puzzle.target_state):
        return bool(puzzle.target_state(cur_state))
    return cur_state == puzzle.target_state



@dataclass(frozen=True)
class Domain:
    """Everything the tracer needs to know about one concrete problem instance."""

    kind: str
    start_state: Any
    goal: Any
    get_moves: Callable[[Any], list[Move]]
    apply_move: Callable[[Any, Move], Any]
    state_to_json: Callable[[Any], Any]
    node_extras: Callable[[Any, Any, Move | None], dict[str, Any]]
    solvability: dict[str, Any]
    goal_description: str
    result_fields: dict[str, Any]
    step_cost: Callable[[Any, Move], int] = unit_cost
    move_costs: dict[str, int] = field(default_factory=dict)
    heuristics: dict[str, Callable[[Any], int]] = field(default_factory=dict)
    heuristic_info: dict[str, dict[str, Any]] = field(default_factory=dict)
    default_heuristic: str = ""
    get_results: Callable[[Any, Move], list[Any]] | None = None
    random_state: Callable[[Any], Any] | None = None
    belief_get_moves: Callable[[Any], list[Move]] | None = None
    belief_apply_move: Callable[[Any, Move], Any] | None = None
    percept_fn: Callable[[Any], Any] | None = None
    percept_label: Callable[[Any], str] | None = None
    belief_state_label: Callable[[Any], str] | None = None
    initial_belief: tuple[Any, ...] | None = None
    csp_spec: dict[str, Any] | None = None
    game_spec: dict[str, Any] | None = None
