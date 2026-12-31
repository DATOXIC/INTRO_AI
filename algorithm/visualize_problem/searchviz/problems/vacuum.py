"""Vacuum Robot domain: a row of ``n`` rooms (A, B, C, ...), the classic AIMA vacuum world for n = 2.

State  : ``(robot_room, dirt_0, dirt_1, ..., dirt_{n-1})`` — robot_room is the index of the robot's room,
         dirt_i is True while room i is dirty. There are ``n * 2**n`` states (8 for two rooms).
Actions: "Trái", "Phải", "Hút bụi". Moving into a wall is a legal no-op (the state does not change),
         which creates self-loops and makes the explored set / Tree Search loops visible.
Costs  : moving (Trái / Phải) costs 2, sucking dirt (Hút bụi) costs 1.
Goal   : every room is clean (the robot may stop in any room).
"""

from __future__ import annotations

import random
from typing import Any

from ..core import BELIEF_ALGORITHMS, Domain, Move, search_trace
from .base import SolveOptions

KIND = "vacuum"
VacuumState = tuple
MIN_ROOMS = 2
MAX_ROOMS = 6
ROOM_NAMES = "ABCDEF"
VACUUM_ACTIONS: tuple[Move, ...] = ("Trái", "Phải", "Hút bụi")
VACUUM_MOVE_COSTS: dict[str, int] = {"Trái": 2, "Phải": 2, "Hút bụi": 1}


def room_count(state: VacuumState) -> int:
    return len(state) - 1


def validate_vacuum_state(raw: Any) -> VacuumState:
    """Validate and normalize ``{"robot": int, "dirt": [bool, ...]}`` into a state tuple.

    Raises:
        ValueError: If the structure or values are invalid.
    """
    if not isinstance(raw, dict):
        raise ValueError("Trạng thái Vacuum phải là một object {robot, dirt}.")
    robot = raw.get("robot")
    dirt = raw.get("dirt")
    if not isinstance(dirt, (list, tuple)) or not all(isinstance(d, bool) for d in dirt):
        raise ValueError("Trường 'dirt' phải là danh sách giá trị boolean (mỗi phòng một giá trị).")
    if not (MIN_ROOMS <= len(dirt) <= MAX_ROOMS):
        raise ValueError(f"Số phòng phải nằm trong khoảng [{MIN_ROOMS}, {MAX_ROOMS}].")
    if isinstance(robot, bool) or not isinstance(robot, int) or not (0 <= robot < len(dirt)):
        raise ValueError(f"Trường 'robot' phải là số nguyên trong khoảng [0, {len(dirt) - 1}] (chỉ số phòng).")
    return (robot, *[bool(d) for d in dirt])


def actions_vacuum(state: VacuumState) -> list[Move]:
    """All three actions are always legal in the vacuum world."""
    return list(VACUUM_ACTIONS)


def result_vacuum(state: VacuumState, move: Move) -> VacuumState:
    """Transition model of the n-room vacuum world."""
    robot = state[0]
    rooms = room_count(state)
    if move == "Trái":
        return (max(0, robot - 1), *state[1:])
    if move == "Phải":
        return (min(rooms - 1, robot + 1), *state[1:])
    if move == "Hút bụi":
        dirt = list(state[1:])
        dirt[robot] = False
        return (robot, *dirt)
    raise ValueError(f"Hành động không hợp lệ: {move!r}")


def cost_vacuum(state: VacuumState, move: Move) -> int:
    """Moving costs 2, sucking costs 1."""
    return VACUUM_MOVE_COSTS[move]


def is_all_clean(state: VacuumState) -> bool:
    """Goal test: no dirt left in any room."""
    return not any(state[1:])


def vacuum_state_to_json(state: VacuumState) -> dict[str, Any]:
    return {"robot": state[0], "dirt": [bool(d) for d in state[1:]]}


def _vacuum_extras(state: VacuumState, parent: VacuumState | None, action: Move | None) -> dict[str, Any]:
    """Which parts of the world changed vs. the parent (for highlighting in the UI)."""
    changed: list[str] = []
    if parent is not None:
        if state[0] != parent[0]:
            changed.append("robot")
        for idx in range(room_count(state)):
            if state[1 + idx] != parent[1 + idx]:
                changed.append(f"dirt{idx}")
    return {"changed": changed}


VACUUM_HEURISTICS: list[dict[str, Any]] = [
    {
        "id": "dirty",
        "label": "Số phòng còn bẩn",
        "description": "Mỗi phòng bẩn cần ít nhất một lần Hút bụi (chi phí 1). Admissible nhưng bỏ qua quãng đường đi.",
        "admissible": True,
    },
    {
        "id": "dirty_travel",
        "label": "Số phòng bẩn + quãng đường",
        "description": "Số lần hút cộng chi phí đi qua mọi phòng bẩn (mỗi bước đi tốn 2). Ở bài này nó đúng bằng chi phí thật còn lại.",
        "admissible": True,
    },
]


def h_dirty(state: VacuumState) -> int:
    """Số phòng còn bẩn (mỗi phòng cần một lần hút, tốn 1)."""
    return sum(1 for d in state[1:] if d)


def h_dirty_travel(state: VacuumState) -> int:
    """Số lần hút + chi phí đi từ phòng hiện tại qua phòng bẩn xa nhất ở cả hai phía."""
    dirty_rooms = [i for i, d in enumerate(state[1:]) if d]
    if not dirty_rooms:
        return 0
    lo, hi, robot = dirty_rooms[0], dirty_rooms[-1], state[0]
    travel = (hi - lo) + min(abs(robot - lo), abs(robot - hi))
    return len(dirty_rooms) * VACUUM_MOVE_COSTS["Hút bụi"] + travel * VACUUM_MOVE_COSTS["Trái"]


def heuristic_infos() -> list[dict[str, Any]]:
    """Các heuristic chọn được cho Vacuum (hiển thị trong giao diện)."""
    return [dict(item) for item in VACUUM_HEURISTICS]


def results_vacuum_erratic(state: VacuumState, move: Move) -> list[VacuumState]:
    """Erratic Vacuum World (AIMA mục 4.3): hút phòng bẩn có thể hút sạch thêm phòng kề bên; hút phòng sạch có thể làm bẩn lại."""
    robot = state[0]
    rooms = room_count(state)
    if move in ("Trái", "Phải"):
        return [result_vacuum(state, move)]
    if move == "Hút bụi":
        dirt = list(state[1:])
        outcomes: list[VacuumState] = []
        if dirt[robot]:
            clean_cur = list(dirt)
            clean_cur[robot] = False
            outcomes.append((robot, *clean_cur))
            # Erratic: hút sạch thêm 1 phòng kề bên nếu đang bẩn (với 2 phòng là cả hai phòng sạch).
            neighbors = [idx for idx in (robot - 1, robot + 1) if 0 <= idx < rooms and clean_cur[idx]]
            if neighbors:
                clean_adj = list(clean_cur)
                clean_adj[neighbors[0]] = False
                outcomes.append((robot, *clean_adj))
        else:
            outcomes.append(state)
            dirty_cur = list(dirt)
            dirty_cur[robot] = True
            outcomes.append((robot, *dirty_cur))
        return list(dict.fromkeys(outcomes))
    raise ValueError(f"Hành động không hợp lệ: {move!r}")


def percept_vacuum(state: VacuumState) -> tuple[int, bool]:
    """Cảm biến cục bộ: chỉ biết robot đang ở phòng nào và phòng đó có bẩn không."""
    robot = state[0]
    return (robot, bool(state[1 + robot]))


def format_vacuum_percept(percept: tuple[int, bool]) -> str:
    pos, is_dirty = percept
    return f"({ROOM_NAMES[pos]}, {'Bẩn' if is_dirty else 'Sạch'})"


def format_vacuum_state_short(state: VacuumState) -> str:
    pos = ROOM_NAMES[state[0]]
    dirt = " ".join(f"{ROOM_NAMES[i]}:{'B' if d else 'S'}" for i, d in enumerate(state[1:]))
    return f"({pos} | {dirt})"


def make_vacuum_belief(start_state: VacuumState, belief_mode: str) -> tuple[VacuumState, ...]:
    """Dựng tập niềm tin ban đầu cho Vacuum: 'all' (tất cả) hoặc 'obs_current' (khớp cảm biến hiện tại)."""
    rooms = room_count(start_state)
    if belief_mode == "obs_current":
        target_p = percept_vacuum(start_state)
        states: list[VacuumState] = []
        robot = start_state[0]
        for mask in range(2 ** rooms):
            dirt = [bool((mask >> i) & 1) for i in range(rooms)]
            cand = (robot, *dirt)
            if percept_vacuum(cand) == target_p:
                states.append(cand)
        return tuple(states)
    if rooms > 3:
        raise ValueError("Tập niềm tin 'all' chỉ hỗ trợ tối đa 3 phòng (24 trạng thái). Hãy chọn 2–3 phòng hoặc chế độ 'obs_current'.")
    return tuple(
        (robot, *[bool((mask >> i) & 1) for i in range(rooms)])
        for robot in range(rooms)
        for mask in range(2 ** rooms)
    )


def make_vacuum_domain(start_state: VacuumState, *, initial_belief: tuple[VacuumState, ...] | None = None) -> Domain:
    """Build the trace domain for one vacuum-world instance."""
    rooms = room_count(start_state)

    def random_state(rng: random.Random) -> VacuumState:
        non_clean = [
            tuple(bits)
            for mask in range(1, 2 ** rooms)
            for bits in [[bool((mask >> i) & 1) for i in range(rooms)]]
        ]
        robot = rng.randrange(rooms)
        dirt = rng.choice(non_clean)
        return (robot, *dirt)

    return Domain(
        kind="vacuum",
        start_state=start_state,
        goal=is_all_clean,
        get_moves=actions_vacuum,
        apply_move=result_vacuum,
        state_to_json=vacuum_state_to_json,
        node_extras=_vacuum_extras,
        solvability={
            "solvable": True,
            "formula": "Vacuum luôn giải được: hút bụi ở phòng hiện tại, đi sang phòng bẩn kế tiếp rồi hút tiếp.",
            "explanation": (
                f"Chỉ có {rooms * 2 ** rooms} trạng thái ({rooms} phòng × 2^{rooms} cách bụi) "
                "và từ mọi trạng thái đều tới được trạng thái sạch hoàn toàn."
            ),
        },
        goal_description="Tất cả các phòng đều sạch" if rooms > 2 else "Cả hai phòng đều sạch",
        result_fields={"size": None, "start_board": None, "target_board": None, "rooms": rooms},
        step_cost=cost_vacuum,
        move_costs=dict(VACUUM_MOVE_COSTS),
        heuristics={"dirty": h_dirty, "dirty_travel": h_dirty_travel},
        heuristic_info={item["id"]: item for item in VACUUM_HEURISTICS},
        default_heuristic="dirty",
        get_results=results_vacuum_erratic,
        random_state=random_state,
        belief_get_moves=actions_vacuum,
        belief_apply_move=result_vacuum,
        percept_fn=percept_vacuum,
        percept_label=format_vacuum_percept,
        belief_state_label=format_vacuum_state_short,
        initial_belief=initial_belief,
    )


def _preset(pid: str, rooms: int, name: str, description: str, robot: int, dirt: list[bool]) -> dict[str, Any]:
    return {
        "id": pid,
        "problem": "vacuum",
        "rooms": rooms,
        "name": f"Vacuum ({rooms} phòng) — {name}",
        "description": description,
        "start_state": {"robot": robot, "dirt": dirt},
    }


def vacuum_presets() -> list[dict[str, Any]]:
    """Curated vacuum-world learning presets for 2..MAX_ROOMS rooms."""
    presets = [
        _preset(
            "v_both_a", 2, "Cả hai bẩn, robot ở A",
            "Bài toán kinh điển trong AIMA. Lời giải tối ưu 3 bước: Hút bụi → Phải → Hút bụi.",
            0, [True, True],
        ),
        _preset(
            "v_both_b", 2, "Cả hai bẩn, robot ở B",
            "Đối xứng với bài trên: Hút bụi → Trái → Hút bụi.",
            1, [True, True],
        ),
        _preset(
            "v_far", 2, "Chỉ phòng B bẩn, robot ở A",
            "Robot phải sang phòng B trước rồi mới hút: Phải → Hút bụi.",
            0, [False, True],
        ),
        _preset(
            "v_near", 2, "Chỉ phòng A bẩn, robot ở A",
            "Chỉ cần 1 bước: Hút bụi. Quan sát kiểm tra đích ngay khi sinh con.",
            0, [True, False],
        ),
    ]
    for rooms in range(3, MAX_ROOMS + 1):
        last = ROOM_NAMES[rooms - 1]
        mid = rooms // 2
        presets += [
            _preset(
                f"v{rooms}_all_left", rooms, "Tất cả bẩn, robot ở A",
                f"Robot phải quét qua cả {rooms} phòng: càng nhiều phòng, cây tìm kiếm càng rộng.",
                0, [True] * rooms,
            ),
            _preset(
                f"v{rooms}_all_mid", rooms, f"Tất cả bẩn, robot ở {ROOM_NAMES[mid]} (giữa)",
                "Robot ở giữa nên phải chọn đi bên nào trước: thấy rõ DFS và BFS chọn khác nhau.",
                mid, [True] * rooms,
            ),
            _preset(
                f"v{rooms}_far", rooms, f"Chỉ phòng {last} bẩn, robot ở A",
                f"Robot phải đi qua {rooms - 1} phòng sạch mới tới phòng bẩn duy nhất.",
                0, [False] * (rooms - 1) + [True],
            ),
            _preset(
                f"v{rooms}_alt", rooms, f"Bẩn xen kẽ, robot ở {last}",
                "Phòng A, C, E... bẩn xen kẽ phòng sạch: nhiều cách xếp thứ tự hút khác nhau.",
                rooms - 1, [i % 2 == 0 for i in range(rooms)],
            ),
        ]
    return presets


presets = vacuum_presets


def solve(payload: dict[str, Any], options: SolveOptions) -> dict[str, Any]:
    """Chạy thuật toán trên một đề Vacuum (``start_state`` = {robot, dirt})."""
    start = validate_vacuum_state(payload.get("start_state"))
    initial_belief = None
    extra_meta: dict[str, Any] = {}
    if options.algorithm in BELIEF_ALGORITHMS:
        mode = options.belief_mode if options.belief_mode in ("all", "obs_current") else "all"
        initial_belief = make_vacuum_belief(start, mode)
        extra_meta = {"belief_mode": mode, "sensor_mode": "pos_dirt"}
    domain = make_vacuum_domain(start, initial_belief=initial_belief)
    res = search_trace(
        domain,
        algorithm=options.algorithm,
        graph_search=options.graph_search,
        early_goal_test=options.early_goal_test,
        max_nodes=options.max_nodes,
        edits=options.edits,
        depth_limit=options.depth_limit,
        heuristic=options.heuristic,
        sa_t0=options.sa_t0,
        sa_alpha=options.sa_alpha,
        sa_seed=options.sa_seed,
        beam_k=options.beam_k,
        beam_seed=options.beam_seed,
    )
    if extra_meta:
        res.update(extra_meta)
    return res
