"""Các thuật toán chạy thuần (không ghi vết), bám sát mã giả: BFS, DFS, UCS, DLS, IDS, Greedy BFS, A*, RBFS, Hill-Climbing, Simulated Annealing, Local Beam Search, AND-OR Graph Search, Sensorless & Partial-Observable (BFS/DFS)."""

from __future__ import annotations

from collections import defaultdict, deque
import heapq
import math
import random
from itertools import count
from typing import Any, Callable

from .primitives import (
    Queue,
    Stack,
    child_node,
    dequeue,
    enqueue,
    is_empty,
    pop,
    push,
    solution,
)
from .models import CUTOFF, Node, Problem, is_goal


def BFS(puzzle: Problem) -> list[Any] | None:
    """Standard Graph-Search BFS matching the lecture slide pseudocode."""
    root = Node(puzzle.start_state)
    if is_goal(puzzle, root.state):
        return solution(root)

    wait_queue = Queue()
    enqueue(wait_queue, root)
    seen_states: set[Any] = set()

    while not is_empty(wait_queue):
        cur_node = dequeue(wait_queue)
        assert cur_node is not None
        seen_states.add(cur_node.state)

        for move in puzzle.get_moves(cur_node.state):
            next_node = child_node(puzzle, cur_node, move)
            in_queue = any(queued.state == next_node.state for queued in wait_queue)
            if next_node.state not in seen_states and not in_queue:
                if is_goal(puzzle, next_node.state):
                    return solution(next_node)
                enqueue(wait_queue, next_node)
    return None


def DFS(puzzle: Problem) -> list[Any] | None:
    """Graph-Search DFS: same skeleton as BFS but the frontier is a LIFO stack."""
    root = Node(puzzle.start_state)
    if is_goal(puzzle, root.state):
        return solution(root)

    frontier = Stack()
    push(frontier, root)
    explored: set[Any] = set()

    while not is_empty(frontier):
        cur_node = pop(frontier)
        assert cur_node is not None
        explored.add(cur_node.state)

        for move in puzzle.get_moves(cur_node.state):
            child = child_node(puzzle, cur_node, move)
            in_frontier = any(queued.state == child.state for queued in frontier)
            if child.state not in explored and not in_frontier:
                if is_goal(puzzle, child.state):
                    return solution(child)
                push(frontier, child)
    return None


def UCS(puzzle: Problem) -> list[Any] | None:
    """UCS đúng mã giả trên slide: frontier ưu tiên theo path_cost; gặp đường rẻ hơn thì REPLACE."""
    arrival = count()
    root = Node(puzzle.start_state)
    frontier: list[tuple[int, int, Node]] = []
    heapq.heappush(frontier, (root.path_cost, next(arrival), root))
    explored: set[Any] = set()

    while frontier:
        cur_node = heapq.heappop(frontier)[2]
        if is_goal(puzzle, cur_node.state):
            return solution(cur_node)
        explored.add(cur_node.state)

        for move in puzzle.get_moves(cur_node.state):
            child = child_node(puzzle, cur_node, move)
            pos = next((i for i, e in enumerate(frontier) if e[2].state == child.state), -1)
            if child.state not in explored and pos == -1:
                heapq.heappush(frontier, (child.path_cost, next(arrival), child))
            elif pos != -1 and frontier[pos][2].path_cost > child.path_cost:
                frontier[pos] = (child.path_cost, next(arrival), child)
                heapq.heapify(frontier)
    return None


def _is_cycle(node: Node) -> bool:
    ancestor = node.parent
    while ancestor is not None:
        if ancestor.state == node.state:
            return True
        ancestor = ancestor.parent
    return False


def _recursive_dls(puzzle: Problem, node: Node, limit: int, check_cycle: bool) -> Node | str | None:
    if is_goal(puzzle, node.state):
        return node
    if limit == 0:
        return CUTOFF

    cutoff_occurred = False
    for move in puzzle.get_moves(node.state):
        child = child_node(puzzle, node, move)
        if check_cycle and _is_cycle(child):
            continue
        result = _recursive_dls(puzzle, child, limit - 1, check_cycle)
        if result == CUTOFF:
            cutoff_occurred = True
        elif result is not None:
            return result
    return CUTOFF if cutoff_occurred else None


def DLS(puzzle: Problem, limit: int, check_cycle: bool = True) -> list[Any] | str | None:
    """DLS đệ quy đúng mã giả (AIMA): trả về danh sách trạng thái lời giải, ``CUTOFF`` hoặc ``None`` (failure)."""
    result = _recursive_dls(puzzle, Node(puzzle.start_state), limit, check_cycle)
    return solution(result) if isinstance(result, Node) else result


def IDS(puzzle: Problem, max_depth: int | None = None, check_cycle: bool = True) -> list[Any] | str | None:
    """IDS: lặp DLS với giới hạn 0, 1, 2, ... đến khi kết quả khác ``CUTOFF`` (hoặc quá ``max_depth`` thì ``CUTOFF``)."""
    for depth in count():
        if max_depth is not None and depth > max_depth:
            return CUTOFF
        result = DLS(puzzle, depth, check_cycle)
        if result != CUTOFF:
            return result
    return None


def DLS_iter(puzzle: Problem, limit: int, graph_search: bool = True) -> list[Any] | str | None:
    """DLS không đệ quy: frontier (ngăn xếp) + seen (đang chờ -> tầng) + explored (đã xét xong -> tầng).

    Child chỉ bị bỏ khi đã có trong explored hoặc seen ở tầng ``<= child.depth``; gặp đường ngắn hơn thì nhận lại.
    ``graph_search`` = False là Tree Search (không explored / seen). Trả về danh sách trạng thái lời giải,
    ``CUTOFF`` hoặc ``None`` (failure).
    """
    root = Node(puzzle.start_state)
    frontier = [root]
    explored: dict[Any, int] = {}
    seen: dict[Any, int] = {root.state: 0}
    cutoff_occurred = False

    while frontier:
        cur_node = frontier.pop()
        if graph_search:
            del seen[cur_node.state]
        if is_goal(puzzle, cur_node.state):
            return solution(cur_node)
        if graph_search:
            explored[cur_node.state] = cur_node.depth
        if cur_node.depth == limit:
            cutoff_occurred = True
            continue

        for move in reversed(puzzle.get_moves(cur_node.state)):
            child = child_node(puzzle, cur_node, move)
            if graph_search:
                if child.state in explored and explored[child.state] <= child.depth:
                    continue
                if child.state in seen and seen[child.state] <= child.depth:
                    continue
                seen[child.state] = child.depth
            frontier.append(child)
    return CUTOFF if cutoff_occurred else None


def IDS_iter(puzzle: Problem, max_depth: int | None = None, graph_search: bool = True) -> list[Any] | str | None:
    """IDS không đệ quy: lặp ``DLS_iter`` với giới hạn 0, 1, 2, ... đến khi kết quả khác ``CUTOFF``."""
    for limit in count():
        if max_depth is not None and limit > max_depth:
            return CUTOFF
        result = DLS_iter(puzzle, limit, graph_search)
        if result != CUTOFF:
            return result
    return None


def UCS_fast(puzzle: Problem) -> list[Any] | None:
    """UCS tối ưu: best_cost thay cho việc tìm trong frontier, nút cũ bị bỏ qua khi được pop."""
    arrival = count()
    root = Node(puzzle.start_state)
    frontier: list[tuple[int, int, Node]] = []
    heapq.heappush(frontier, (root.path_cost, next(arrival), root))
    best_cost: dict[Any, int] = {root.state: 0}
    explored: set[Any] = set()

    while frontier:
        cur_node = heapq.heappop(frontier)[2]
        if cur_node.state in explored:
            continue
        if is_goal(puzzle, cur_node.state):
            return solution(cur_node)
        explored.add(cur_node.state)

        for move in puzzle.get_moves(cur_node.state):
            child = child_node(puzzle, cur_node, move)
            if child.state in explored:
                continue
            if child.state not in best_cost or child.path_cost < best_cost[child.state]:
                best_cost[child.state] = child.path_cost
                heapq.heappush(frontier, (child.path_cost, next(arrival), child))
    return None


Heuristic = Callable[[Any], int]


def Greedy_BFS(puzzle: Problem, heuristic: Heuristic, graph_search: bool = True) -> list[Any] | None:
    """Greedy best-first search: hàng đợi ưu tiên theo f = h(n); ``reached`` là tập trạng thái đã từng được sinh.

    Hòa f thì nút vào trước ra trước. ``graph_search`` = False bỏ ``reached`` (Tree Search): mọi nút con đều được thêm.
    """
    arrival = count()
    root = Node(puzzle.start_state)
    frontier: list[tuple[int, int, Node]] = []
    heapq.heappush(frontier, (heuristic(root.state), next(arrival), root))
    reached: set[Any] = {root.state}

    while frontier:
        cur_node = heapq.heappop(frontier)[2]
        if is_goal(puzzle, cur_node.state):
            return solution(cur_node)

        for move in puzzle.get_moves(cur_node.state):
            child = child_node(puzzle, cur_node, move)
            if graph_search:
                if child.state in reached:
                    continue
                reached.add(child.state)
            heapq.heappush(frontier, (heuristic(child.state), next(arrival), child))
    return None


def A_Star(puzzle: Problem, heuristic: Heuristic, graph_search: bool = True) -> list[Any] | None:
    """A*: hàng đợi ưu tiên theo f = g + h(n); ``reached`` ghi g nhỏ nhất đã thấy của từng trạng thái.

    Nút cũ (g lớn hơn ``reached``) không được xóa khỏi hàng đợi mà bị bỏ qua khi được pop (lazy deletion).
    Hòa f thì nút vào trước ra trước. ``graph_search`` = False bỏ ``reached`` (Tree Search).
    """
    arrival = count()
    root = Node(puzzle.start_state)
    frontier: list[tuple[int, int, Node]] = []
    heapq.heappush(frontier, (heuristic(root.state), next(arrival), root))
    reached: dict[Any, int] = {root.state: 0}

    while frontier:
        cur_node = heapq.heappop(frontier)[2]
        if graph_search and reached[cur_node.state] < cur_node.path_cost:
            continue
        if is_goal(puzzle, cur_node.state):
            return solution(cur_node)

        for move in puzzle.get_moves(cur_node.state):
            child = child_node(puzzle, cur_node, move)
            if graph_search:
                if child.state in reached and reached[child.state] <= child.path_cost:
                    continue
                reached[child.state] = child.path_cost
            heapq.heappush(frontier, (child.path_cost + heuristic(child.state), next(arrival), child))
    return None


def RBFS(puzzle: Problem, heuristic: Heuristic, graph_search: bool = True) -> list[Any] | None:
    """Recursive best-first search (AIMA): đi theo nhánh f nhỏ nhất, quay lui khi f vượt nhánh thay thế tốt nhất.

    ``graph_search`` = True bỏ qua nút con trùng một trạng thái đang nằm trên đường đi hiện tại; False là đúng mã giả gốc.
    """

    def rbfs(node: Node, f_node: int, f_limit: float, path: set[Any]) -> tuple[Node | None, float]:
        if is_goal(puzzle, node.state):
            return node, f_node
        successors: list[list[Any]] = []
        for move in puzzle.get_moves(node.state):
            child = child_node(puzzle, node, move)
            if graph_search and child.state in path:
                continue
            successors.append([max(child.path_cost + heuristic(child.state), f_node), child])
        if not successors:
            return None, float("inf")

        while True:
            successors.sort(key=lambda item: item[0])
            best = successors[0]
            if best[0] == float("inf"):
                return None, best[0]
            if best[0] > f_limit:
                return None, best[0]
            alternative = successors[1][0] if len(successors) > 1 else float("inf")
            path.add(best[1].state)
            result, best[0] = rbfs(best[1], best[0], min(f_limit, alternative), path)
            path.discard(best[1].state)
            if result is not None:
                return result, best[0]

    root = Node(puzzle.start_state)
    found, _ = rbfs(root, heuristic(root.state), float("inf"), {root.state})
    return solution(found) if found is not None else None


def Hill_Climbing(puzzle: Problem, heuristic: Heuristic, max_steps: int = 1000) -> list[Any]:
    """Steepest-ascent Hill-Climbing (Russell & Norvig): tối đa hóa VALUE(s) = -h(s).

    Trả về đường đi từ trạng thái đầu tới trạng thái dừng (có thể là đích hoặc cực trị địa phương / plateau).
    """
    current = Node(puzzle.start_state)
    cur_val = -int(heuristic(current.state))

    for _ in range(max_steps):
        moves = puzzle.get_moves(current.state)
        if not moves:
            break
        best_neighbor: Node | None = None
        best_val = 0
        for move in moves:
            neighbor = child_node(puzzle, current, move)
            val = -int(heuristic(neighbor.state))
            if best_neighbor is None or val > best_val:
                best_neighbor = neighbor
                best_val = val
        if best_neighbor is None or best_val <= cur_val:
            break
        current = best_neighbor
        cur_val = best_val
    return solution(current)


def Simulated_Annealing(
    puzzle: Problem,
    heuristic: Heuristic,
    *,
    t0: float = 2.0,
    alpha: float = 0.98,
    min_temp: float = 1e-6,
    max_steps: int = 10000,
    seed: int = 42,
) -> list[Any]:
    """Simulated Annealing (Russell & Norvig): chọn ngẫu nhiên 1 láng giềng, chấp nhận bước xấu với xác suất e^(ΔE/T).

    Dùng hàm VALUE(s) = -h(s) và lịch giảm nhiệt T(t) = t0 * alpha**t.
    """
    rng = random.Random(seed)
    current = Node(puzzle.start_state)
    cur_val = -int(heuristic(current.state))

    for t in range(1, max_steps + 1):
        if is_goal(puzzle, current.state):
            break
        temp = t0 * (alpha ** t)
        if temp <= min_temp:
            break
        moves = puzzle.get_moves(current.state)
        if not moves:
            break
        move = rng.choice(moves)
        nxt = child_node(puzzle, current, move)
        nxt_val = -int(heuristic(nxt.state))
        delta_e = nxt_val - cur_val
        if delta_e > 0 or rng.random() < math.exp(delta_e / temp):
            current = nxt
            cur_val = nxt_val
    return solution(current)


def Local_Beam_Search(
    puzzle: Problem,
    heuristic: Heuristic,
    *,
    k: int = 3,
    max_steps: int = 100,
    random_state: Callable[[random.Random], Any] | None = None,
    seed: int = 42,
) -> list[Any]:
    """Local Beam Search (Russell & Norvig): giữ k trạng thái tốt nhất ở mỗi bước, tối đa hóa VALUE(s) = -h(s)."""
    if k <= 0:
        return []
    rng = random.Random(seed)
    states: list[Any] = []
    if random_state is not None:
        seen_init: set[Any] = set()
        attempts = 0
        while len(states) < k and attempts < k * 30:
            attempts += 1
            s = random_state(rng)
            if s not in seen_init:
                seen_init.add(s)
                states.append(s)
    if not states:
        states = [puzzle.start_state]

    beam = [Node(s) for s in states]
    for node in beam:
        if is_goal(puzzle, node.state):
            return solution(node)

    for _ in range(max_steps):
        pool: list[tuple[int, int, Node]] = []
        seen: set[Any] = set()
        seq = 0
        for cur in beam:
            for move in puzzle.get_moves(cur.state):
                child = child_node(puzzle, cur, move)
                if child.state in seen:
                    continue
                seen.add(child.state)
                if is_goal(puzzle, child.state):
                    return solution(child)
                val = -int(heuristic(child.state))
                pool.append((val, seq, child))
                seq += 1
        if not pool:
            break
        pool.sort(key=lambda item: (-item[0], item[1]))
        beam = [item[2] for item in pool[:k]]

    best = max(beam, key=lambda n: -int(heuristic(n.state)))
    return solution(best)


def AND_OR_Graph_Search(
    puzzle: Problem,
    *,
    get_results: Callable[[Any, str], list[Any]] | None = None,
    max_depth: int | None = None,
) -> list[Any] | None:
    """AND-OR Graph Search (Russell & Norvig, Figure 4.11): trả về kế hoạch có điều kiện hoặc None."""

    def outcomes(state: Any, action: str) -> list[Any]:
        if get_results is not None:
            return list(dict.fromkeys(get_results(state, action)))
        return [puzzle.apply_move(state, action)]

    def or_search(state: Any, path: set[Any]) -> list[Any] | None:
        if is_goal(puzzle, state):
            return []
        if state in path:
            return None
        if max_depth is not None and len(path) >= max_depth:
            return None
        new_path = path | {state}
        for action in puzzle.get_moves(state):
            plan = and_search(outcomes(state, action), new_path)
            if plan is not None:
                if isinstance(plan, dict):
                    return [action, plan]
                return [action] + plan
        return None

    def and_search(states: list[Any], path: set[Any]) -> list[Any] | dict[Any, Any] | None:
        if not states:
            return None
        branches: dict[Any, Any] = {}
        for s in states:
            sub = or_search(s, path)
            if sub is None:
                return None
            branches[s] = sub
        if len(branches) == 1:
            return next(iter(branches.values()))
        return branches

    return or_search(puzzle.start_state, set())


class BeliefProblem:
    """Belief-state problem for Sensorless (conformant) and Partial-Observable search (AIMA Ch. 4.4)."""

    def __init__(
        self,
        initial_belief: list[Any] | tuple[Any, ...] | set[Any] | frozenset[Any],
        target_state: Any | Callable[[Any], bool],
        get_moves: Callable[[Any], list[Move]],
        apply_move: Callable[[Any, Move], Any],
        percept_fn: Callable[[Any], Any] | None = None,
        get_results: Callable[[Any, Move], list[Any]] | None = None,
    ) -> None:
        self.initial_belief = frozenset(initial_belief)
        self.target_state = target_state
        self.get_moves = get_moves
        self.apply_move = apply_move
        self.percept_fn = percept_fn
        self.get_results = get_results


def is_goal_state(problem: BeliefProblem, cur_state: Any) -> bool:
    if callable(problem.target_state):
        return bool(problem.target_state(cur_state))
    return cur_state == problem.target_state


def is_goal_belief(problem: BeliefProblem, belief: frozenset[Any]) -> bool:
    return bool(belief) and all(is_goal_state(problem, s) for s in belief)


def _physical_results(problem: BeliefProblem, cur_state: Any, action: Move) -> list[Any]:
    if problem.get_results is not None:
        return list(problem.get_results(cur_state, action))
    return [problem.apply_move(cur_state, action)]


def belief_actions(problem: BeliefProblem, belief: frozenset[Any]) -> list[Move]:
    if not belief:
        return []
    states = list(belief)
    first_moves = problem.get_moves(states[0])
    if len(states) == 1:
        return list(first_moves)
    common = set(first_moves)
    for s in states[1:]:
        common &= set(problem.get_moves(s))
    return [m for m in first_moves if m in common]


def predict_belief(problem: BeliefProblem, belief: frozenset[Any], action: Move) -> frozenset[Any]:
    next_states: set[Any] = set()
    for s in belief:
        for nxt in _physical_results(problem, s, action):
            next_states.add(nxt)
    return frozenset(next_states)


def percept_groups(problem: BeliefProblem, states: frozenset[Any] | set[Any]) -> list[tuple[Any, frozenset[Any]]]:
    if problem.percept_fn is None:
        return [(None, frozenset(states))]
    groups: dict[Any, list[Any]] = {}
    for s in sorted(states):
        p = problem.percept_fn(s)
        groups.setdefault(p, []).append(s)
    return [(p, frozenset(items)) for p, items in groups.items()]


def po_results(problem: BeliefProblem, belief: frozenset[Any], action: Move) -> list[tuple[Any, frozenset[Any]]]:
    return percept_groups(problem, predict_belief(problem, belief, action))


def Sensorless_BFS(problem: BeliefProblem, max_depth: int | None = None) -> list[tuple[frozenset[Any], Move | None]] | None:
    """Sensorless (Conformant) BFS over belief states (matches BUOI12)."""
    b0 = problem.initial_belief
    if not b0:
        return None
    frontier = deque([Node(b0, depth=0)])
    explored = {b0}
    while frontier:
        cur = frontier.popleft()
        if is_goal_belief(problem, cur.state):
            path: list[tuple[frozenset[Any], Move | None]] = []
            node: Node | None = cur
            while node is not None:
                path.append((node.state, node.action))
                node = node.parent
            return path[::-1]
        if max_depth is not None and cur.depth >= max_depth:
            continue
        for action in belief_actions(problem, cur.state):
            nxt = predict_belief(problem, cur.state, action)
            if nxt not in explored:
                explored.add(nxt)
                frontier.append(Node(nxt, parent=cur, action=action, depth=cur.depth + 1))
    return None


def Sensorless_DFS(problem: BeliefProblem, max_depth: int | None = None) -> list[tuple[frozenset[Any], Move | None]] | None:
    """Sensorless (Conformant) DFS with best_depth pruning (matches BUOI12)."""
    b0 = problem.initial_belief
    if not b0:
        return None
    frontier = [Node(b0, depth=0)]
    best_depth: dict[frozenset[Any], int] = {b0: 0}
    while frontier:
        cur = frontier.pop()
        if is_goal_belief(problem, cur.state):
            path: list[tuple[frozenset[Any], Move | None]] = []
            node: Node | None = cur
            while node is not None:
                path.append((node.state, node.action))
                node = node.parent
            return path[::-1]
        if max_depth is not None and cur.depth >= max_depth:
            continue
        for action in reversed(belief_actions(problem, cur.state)):
            nxt = predict_belief(problem, cur.state, action)
            nd = cur.depth + 1
            if nxt not in best_depth or (max_depth is not None and nd < best_depth[nxt]):
                best_depth[nxt] = nd
                frontier.append(Node(nxt, parent=cur, action=action, depth=nd))
    return None


def Partial_Observable_DFS(problem: BeliefProblem, max_depth: int | None = None) -> list[Any] | None:
    """Partial-Observable DFS (AND-OR search over belief states, matches BUOI12)."""

    def or_search(belief: frozenset[Any], path: set[frozenset[Any]]) -> list[Any] | None:
        if is_goal_belief(problem, belief):
            return []
        if belief in path:
            return None
        if max_depth is not None and len(path) >= max_depth:
            return None
        new_path = path | {belief}
        for action in belief_actions(problem, belief):
            outcomes = po_results(problem, belief, action)
            plan = and_search(outcomes, new_path)
            if plan is not None:
                if isinstance(plan, dict):
                    return [action, plan]
                return [action] + plan
        return None

    def and_search(outcomes: list[tuple[Any, frozenset[Any]]], path: set[frozenset[Any]]) -> list[Any] | dict[Any, Any] | None:
        if not outcomes:
            return None
        branches: dict[Any, Any] = {}
        for percept, nb in outcomes:
            sub = or_search(nb, path)
            if sub is None:
                return None
            branches[percept] = sub
        if len(branches) == 1:
            return next(iter(branches.values()))
        return branches

    init_groups = percept_groups(problem, problem.initial_belief)
    if not init_groups:
        return None
    if len(init_groups) == 1:
        return or_search(init_groups[0][1], set())
    branches: dict[Any, Any] = {}
    for percept, belief in init_groups:
        sub = or_search(belief, set())
        if sub is None:
            return None
        branches[percept] = sub
    return [branches]


def Partial_Observable_BFS(problem: BeliefProblem, max_depth: int | None = None) -> list[Any] | None:
    """Partial-Observable BFS with bottom-up solution propagation (matches BUOI12)."""

    def bfs_single(start_belief: frozenset[Any]) -> list[Any] | None:
        if is_goal_belief(problem, start_belief):
            return []
        frontier: deque[tuple[frozenset[Any], int]] = deque([(start_belief, 0)])
        visited = {start_belief}
        solved: dict[frozenset[Any], list[Any]] = {}
        action_outcomes: dict[tuple[frozenset[Any], Move], list[tuple[Any, frozenset[Any]]]] = {}
        dependents: dict[frozenset[Any], list[tuple[frozenset[Any], Move]]] = defaultdict(list)

        def propagate(seed: frozenset[Any]) -> None:
            prop = deque([seed])
            while prop:
                child = prop.popleft()
                for parent, act in dependents[child]:
                    if parent in solved:
                        continue
                    outcomes = action_outcomes[(parent, act)]
                    if all(nb in solved for _, nb in outcomes):
                        if len(outcomes) == 1:
                            solved[parent] = [act] + solved[outcomes[0][1]]
                        else:
                            solved[parent] = [act, {p: solved[nb] for p, nb in outcomes}]
                        prop.append(parent)

        while frontier:
            cur, depth = frontier.popleft()
            if cur in solved:
                continue
            if is_goal_belief(problem, cur):
                solved[cur] = []
                propagate(cur)
                if start_belief in solved:
                    return solved[start_belief]
                continue
            if max_depth is not None and depth >= max_depth:
                continue
            for action in belief_actions(problem, cur):
                outcomes = po_results(problem, cur, action)
                action_outcomes[(cur, action)] = outcomes
                for _, nb in outcomes:
                    dependents[nb].append((cur, action))
                    if nb not in visited:
                        visited.add(nb)
                        frontier.append((nb, depth + 1))
                if all(nb in solved for _, nb in outcomes):
                    if len(outcomes) == 1:
                        solved[cur] = [action] + solved[outcomes[0][1]]
                    else:
                        solved[cur] = [action, {p: solved[nb] for p, nb in outcomes}]
                    propagate(cur)
                    if start_belief in solved:
                        return solved[start_belief]
                    break
        return solved.get(start_belief)

    init_groups = percept_groups(problem, problem.initial_belief)
    if not init_groups:
        return None
    if len(init_groups) == 1:
        return bfs_single(init_groups[0][1])
    branches: dict[Any, Any] = {}
    for percept, belief in init_groups:
        sub = bfs_single(belief)
        if sub is None:
            return None
        branches[percept] = sub
    return [branches]
