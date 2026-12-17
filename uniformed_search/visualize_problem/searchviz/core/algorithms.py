"""Các thuật toán chạy thuần (không ghi vết), bám sát mã giả: BFS, DFS, UCS, DLS, IDS, Greedy BFS, A*, RBFS, Hill-Climbing, Simulated Annealing."""

from __future__ import annotations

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
