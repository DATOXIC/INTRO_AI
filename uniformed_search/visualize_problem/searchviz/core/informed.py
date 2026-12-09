"""Greedy best-first search và A* (tìm kiếm có thông tin) có ghi vết từng dòng mã giả.

Cả hai là "best-first search" của AIMA: frontier là hàng đợi ưu tiên, ``reached`` ghi các trạng thái đã từng được sinh.
Chỉ khác nhau ở hàm xếp hạng f:

  Greedy BFS  f(n) = h(n)          chỉ nhìn "còn bao xa" nên nhanh nhưng KHÔNG đảm bảo tối ưu.
  A*          f(n) = g(n) + h(n)   cộng cả chi phí đã đi, tối ưu khi h chấp nhận được (admissible) và nhất quán.

  frontier  hàng đợi ưu tiên; ở giao diện ``frontier_ids`` được liệt kê theo thứ tự pop (đầu = f nhỏ nhất, hòa f thì
            nút vào trước ra trước).
  reached   Greedy: tập trạng thái đã sinh. A*: trạng thái -> g nhỏ nhất đã thấy (kèm nút giữ g đó). Hai thuật toán
            dùng chung khối ``seen`` ở giao diện: ``seen_ids`` là các nút đang giữ giá trị trong reached.
  explored  KHÔNG có trong mã giả; ``explored_ids`` chỉ là các nút đã được mở rộng, để người xem theo dõi thứ tự.

A* không xóa nút cũ khỏi hàng đợi (heapq không sửa được phần tử đang nằm trong đống). Khi tìm thấy đường rẻ hơn tới một
trạng thái, nút mới được thêm, nút cũ bị đánh dấu ``superseded`` và bị bỏ qua khi pop (``reached[state] < g``).

``graph_search`` = False là Tree Search: không có reached (và không có kiểm tra nút cũ), mọi nút con đều được thêm.
Greedy ở chế độ này lặp vô tận trên các trạng thái cũ cho tới khi chạm giới hạn an toàn.
"""

from __future__ import annotations

from bisect import insort
from itertools import count
from typing import Any

from .models import MAX_TRACE_ELEMENTS, Domain, Node, Problem, is_goal
from .primitives import child_node, solution_node_ids
from .recorder import Recorder, build_result


class _Halt(Exception):
    """Dừng tìm kiếm khi chạm giới hạn an toàn."""


def pack_lines(spec: list[tuple[str, str, int]]) -> list[dict[str, Any]]:
    """Đóng gói (tag, code, thụt lề) thành các dòng mã giả chỉ đọc."""
    return [
        {
            "line": i,
            "tag": tag,
            "code": "  " * indent + code,
            "block": None,
            "unit": False,
            "locked": True,
            "disabled": False,
            "can_up": False,
            "can_down": False,
        }
        for i, (tag, code, indent) in enumerate(spec, start=1)
    ]


def resolve_heuristic(domain: Domain, name: str | None) -> tuple[str, Any]:
    """Trả về (tên, hàm h) của heuristic được chọn; mặc định là heuristic mặc định của bài toán."""
    if not domain.heuristics:
        raise ValueError("Bài toán này chưa có heuristic nên không chạy được Greedy / A* / RBFS.")
    chosen = name or domain.default_heuristic
    if chosen not in domain.heuristics:
        raise ValueError(f"Heuristic phải thuộc {tuple(domain.heuristics)}, nhận được: {chosen!r}")
    return chosen, domain.heuristics[chosen]


def heuristic_meta(domain: Domain, name: str) -> dict[str, Any]:
    info = domain.heuristic_info.get(name, {})
    return {
        "id": name,
        "label": info.get("label", name),
        "description": info.get("description", ""),
        "admissible": info.get("admissible"),
    }


def best_first_lines(algorithm: str, graph_search: bool) -> list[dict[str, Any]]:
    """Các dòng mã giả hiển thị (chỉ đọc: không tắt / đổi chỗ dòng được)."""
    astar = algorithm == "astar"
    name = "A_Star" if astar else "Greedy_BFS"
    f_text = "g + h" if astar else "h"
    spec: list[tuple[str, str, int]] = [
        ("def", f"def {name}(problem):   # f(n) = {f_text}", 0),
        ("init_root", "root = Node(problem.start_state)   # g = 0", 1),
        ("init_queue", f"frontier = PriorityQueue(); push(frontier, root, key = {f_text} của root)", 1),
    ]
    if graph_search:
        spec.append(
            (
                "init_reached",
                "reached = {root.state: 0}   # trạng thái -> g nhỏ nhất đã thấy" if astar
                else "reached = {root.state}   # các trạng thái đã từng được sinh",
                1,
            )
        )
    spec += [
        ("while_loop", "while frontier:", 1),
        ("dequeue", f"cur_node = pop(frontier)   # f = {f_text} nhỏ nhất", 2),
    ]
    if astar and graph_search:
        spec.append(("check_stale", "if reached[cur_node.state] < cur_node.g: continue   # nút cũ", 2))
    spec += [
        ("check_goal", "if is_goal(cur_node): return solution(cur_node)", 2),
        ("for_move", "for move in actions(cur_node):", 2),
        ("make_child", "child = child_node(cur_node, move)", 3),
    ]
    if graph_search:
        if astar:
            spec += [
                ("check_reached", "if child.state in reached and reached[child.state] <= child.g: continue", 3),
                ("update_reached", "reached[child.state] = child.g", 3),
            ]
        else:
            spec += [
                ("check_reached", "if child.state in reached: continue", 3),
                ("update_reached", "reached.add(child.state)", 3),
            ]
    spec += [
        ("enqueue_child", f"push(frontier, child, key = {'child.g + h(child)' if astar else 'h(child)'})", 3),
        ("return_end", "return failure", 1),
    ]
    return pack_lines(spec)


class BestFirstSearch:
    def __init__(
        self,
        domain: Domain,
        algorithm: str,
        graph_search: bool,
        heuristic: str,
        max_nodes: int,
        source_lines: list[dict[str, Any]],
    ) -> None:
        self.domain = domain
        self.algorithm = algorithm
        self.astar = algorithm == "astar"
        self.graph_search = graph_search
        self.heuristic_name, self.h = resolve_heuristic(domain, heuristic)
        self.max_nodes = max_nodes
        self.puzzle = Problem(domain.start_state, domain.goal, domain.get_moves, domain.apply_move, domain.step_cost)

        self.frontier: list[tuple[int, int, Node]] = []
        self.arrival = count()
        self.reached: dict[Any, tuple[int, int]] = {}
        self.waiting: set[int] = set()
        self.next_id = 0
        self.status = "failure"
        self.solution_ids: list[int] | None = None

        tag_to_line = {item["tag"]: item["line"] for item in source_lines}
        self.rec = Recorder(domain, tag_to_line, self.frontier_ids)
        self.nodes = self.rec.nodes
        self.steps = self.rec.steps
        self.metrics = self.rec.metrics

    def frontier_ids(self) -> list[int]:
        return [node.node_id for _, _, node in self.frontier]

    def key_of(self, node: Node) -> int:
        h = int(self.nodes[node.node_id]["h"])
        return node.path_cost + h if self.astar else h

    def describe(self, node: Node) -> str:
        rec = self.nodes[node.node_id]
        if self.astar:
            return f"f = g + h = {node.path_cost} + {rec['h']} = {rec['f']}"
        return f"h = {rec['h']}"

    def record(self, event: str, tag: str, message: str, macro: bool, cur_id: int | None, **kw: Any) -> int:
        extra: dict[str, Any] = {}
        if self.graph_search:
            extra["seen_ids"] = [nid for _, nid in self.reached.values()]
            self.rec.budget_used += len(self.reached)
        return self.rec.record_step(
            event_type=event, code_tag=tag, message=message, is_macro=macro, cur_id=cur_id, extra=extra, **kw,
        )

    def make_node(self, parent: Node | None, move: str | None) -> Node:
        nid = self.next_id
        self.next_id += 1
        if parent is None:
            node = Node(self.puzzle.start_state, None, None, 0, nid)
        else:
            assert move is not None
            node = child_node(self.puzzle, parent, move, node_id=nid)
        self.metrics["generated"] += 1
        record = self.rec.register_node(
            node, parent_state=None if parent is None else parent.state, created_step=len(self.steps)
        )
        h = int(self.h(node.state))
        record["h"] = h
        record["f"] = node.path_cost + h if self.astar else h
        return node

    def push(self, node: Node) -> None:
        insort(self.frontier, (self.key_of(node), next(self.arrival), node))
        self.waiting.add(node.node_id)

    def halt_if_needed(self) -> None:
        m = self.metrics
        if m["expanded"] >= self.max_nodes or self.rec.budget_used > MAX_TRACE_ELEMENTS:
            self.status = "limit_reached"
            reason = (
                f"Chạm giới hạn an toàn {self.max_nodes} nút mở rộng → dừng tìm kiếm."
                if m["expanded"] >= self.max_nodes
                else "Dữ liệu từng bước đã quá lớn để hiển thị → dừng tìm kiếm."
            )
            self.record(
                "limit_reached", "while_loop", reason, True, None,
                local_vars={"max_nodes": self.max_nodes, "frontier_len": len(self.frontier)},
            )
            raise _Halt

    def prune(self, child: Node, holder: int, message: str, cur_id: int, **vars_: Any) -> None:
        kid = child.node_id
        rec = self.nodes[kid]
        rec["is_duplicate"], rec["duplicate_of"], rec["duplicate_reason"] = True, holder, "reached"
        self.metrics["skipped_explored"] += 1
        step = self.record(
            "skip_reached", "check_reached", message, False, cur_id, candidate_id=kid, collision_id=holder,
            local_vars={"child": f"#{kid}", **vars_},
        )
        if rec["resolved_step"] is None:
            rec["resolved_step"] = step

    def check_reached(self, cur: Node, child: Node) -> bool:
        """Hai dòng lọc theo reached. Trả về True nếu child bị bỏ (continue)."""
        cid, kid, g = cur.node_id, child.node_id, child.path_cost
        old = self.reached.get(child.state)

        if old is None:
            self.record(
                "check_pass", "check_reached", f"#{kid} có trạng thái MỚI (chưa có trong reached).", False, cid,
                candidate_id=kid, local_vars={"child": f"#{kid}", "in_reached": False},
            )
        elif not self.astar:
            self.prune(
                child, old[1], f"#{kid} có trạng thái đã có trong reached (do #{old[1]} sinh trước) → bỏ qua. "
                "Greedy không so chi phí g nên không bao giờ nhận lại.",
                cid, in_reached=True,
            )
            return True
        elif old[0] <= g:
            self.prune(
                child, old[1],
                f"#{kid} (g = {g}) đã có trong reached với g = {old[0]} ≤ {g} (nút #{old[1]}) → bỏ qua.",
                cid, in_reached=True, **{"reached[child]": old[0], "child.g": g},
            )
            return True
        else:
            holder = old[1]
            step = self.record(
                "cheaper", "check_reached",
                f"#{kid} có trong reached nhưng với g = {old[0]} > {g}: đường này RẺ hơn → nhận lại, ghi đè reached.",
                False, cid, candidate_id=kid, collision_id=holder,
                local_vars={"child": f"#{kid}", "reached[child]": old[0], "child.g": g},
            )
            if holder in self.waiting:
                self.nodes[holder]["superseded_by"] = kid
                self.nodes[holder]["superseded_step"] = step
                self.nodes[kid]["replaces"] = holder

        self.reached[child.state] = (g, kid)
        self.record(
            "update_reached", "update_reached",
            f"reached[trạng thái của #{kid}] = {g}." if self.astar else f"Thêm trạng thái của #{kid} vào reached.",
            False, cid, candidate_id=kid,
            local_vars={"child": f"#{kid}", "reached_len": len(self.reached), **({"g": g} if self.astar else {})},
        )
        return False

    def run(self) -> None:
        try:
            self.search()
        except _Halt:
            pass

    def search(self) -> None:
        graph, astar = self.graph_search, self.astar
        root = self.make_node(None, None)
        rid = root.node_id
        self.record(
            "init_root", "init_root", f"Tạo nút gốc #{rid}: g = 0, h = {self.nodes[rid]['h']}.", True, rid,
            local_vars={"root": f"#{rid}", "g": 0, "h": self.nodes[rid]["h"]},
        )
        self.push(root)
        step = self.record(
            "init", "init_queue",
            f"Tạo hàng đợi ưu tiên frontier và thêm nút gốc #{rid} ({self.describe(root)}).", True, rid,
            candidate_id=rid, local_vars={"root": f"#{rid}", "frontier_len": 1},
        )
        self.nodes[rid]["resolved_step"] = step
        if graph:
            self.reached[root.state] = (0, rid)
            self.record(
                "init_reached", "init_reached",
                "Tạo reached = {trạng thái gốc: 0}: ghi g nhỏ nhất đã thấy của từng trạng thái."
                if astar else "Tạo reached = {trạng thái gốc}: các trạng thái đã từng được sinh.",
                False, rid, local_vars={"reached_len": 1},
            )

        while self.frontier:
            self.halt_if_needed()
            cur = self.frontier.pop(0)[2]
            self.waiting.discard(cur.node_id)
            cid = cur.node_id
            self.metrics["current_depth"] = cur.depth
            dq = self.record(
                "dequeue", "dequeue",
                f"Pop nút #{cid} ở ĐẦU hàng đợi ưu tiên ({self.describe(cur)}, nhỏ nhất frontier) → cur_node.",
                True, cid,
                local_vars={
                    "cur_node": f"#{cid}", "g": cur.path_cost, "h": self.nodes[cid]["h"], "f": self.nodes[cid]["f"],
                    "frontier_len": len(self.frontier),
                },
            )

            if astar and graph:
                best = self.reached[cur.state][0]
                if best < cur.path_cost:
                    self.metrics["skipped_stale"] += 1
                    holder = self.reached[cur.state][1]
                    st = self.record(
                        "skip_stale", "check_stale",
                        f"#{cid} là nút CŨ: reached[trạng thái] = {best} < g = {cur.path_cost} (đã có #{holder} rẻ hơn) "
                        "→ bỏ qua (continue).",
                        True, cid, collision_id=holder,
                        local_vars={"cur_node": f"#{cid}", "reached[cur]": best, "g": cur.path_cost},
                    )
                    self.nodes[cid]["discarded_step"] = st
                    continue
                self.record(
                    "check_stale", "check_stale",
                    f"reached[trạng thái] = {best} = g → #{cid} không phải nút cũ.", False, cid,
                    local_vars={"cur_node": f"#{cid}", "reached[cur]": best, "g": cur.path_cost},
                )

            if is_goal(self.puzzle, cur.state):
                sol = solution_node_ids(cur)
                self.status, self.solution_ids = "solved", sol
                st = self.record(
                    "goal_late", "check_goal",
                    f"#{cid} là ĐÍCH! return solution(cur_node): {len(sol) - 1} bước, chi phí g = {cur.path_cost}.",
                    True, cid, solution_ids=sol,
                    local_vars={"cur_node": f"#{cid}", "is_goal": True, "g": cur.path_cost},
                )
                if self.nodes[cid]["resolved_step"] is None:
                    self.nodes[cid]["resolved_step"] = st
                return

            self.metrics["expanded"] += 1
            self.rec.explored_order.append(cid)
            if self.nodes[cid]["expanded_step"] is None:
                self.nodes[cid]["expanded_step"] = dq
            self.record(
                "check_late", "check_goal", f"#{cid} chưa phải đích → mở rộng #{cid}.", False, cid,
                local_vars={"cur_node": f"#{cid}", "is_goal": False},
            )

            moves = self.puzzle.get_moves(cur.state)
            for idx, move in enumerate(moves, start=1):
                child = self.make_node(cur, move)
                kid = child.node_id
                self.record(
                    "gen_child", "make_child",
                    f"Thử nước '{move}' ({idx}/{len(moves)}) → sinh nút con #{kid}: g = {child.path_cost}, "
                    f"{self.describe(child)}.",
                    False, cid, candidate_id=kid,
                    local_vars={
                        "cur_node": f"#{cid}", "move": move, "child": f"#{kid}", "g": child.path_cost,
                        "h": self.nodes[kid]["h"], "f": self.nodes[kid]["f"], "lượt": f"{idx}/{len(moves)}",
                    },
                )

                if graph and self.check_reached(cur, child):
                    continue

                self.push(child)
                where = self.frontier_ids().index(kid) + 1
                st = self.record(
                    "enqueue", "enqueue_child",
                    f"Thêm #{kid} vào hàng đợi ưu tiên theo {'f' if astar else 'h'} = {self.nodes[kid]['f']} "
                    f"(đứng thứ {where}/{len(self.frontier)}).",
                    False, cid, candidate_id=kid,
                    local_vars={"child": f"#{kid}", "f": self.nodes[kid]["f"], "frontier_len": len(self.frontier)},
                )
                if self.nodes[kid]["resolved_step"] is None:
                    self.nodes[kid]["resolved_step"] = st

        self.status = "failure"
        self.record(
            "failure", "return_end", "Frontier rỗng mà chưa thấy đích → return failure.", True, None,
            local_vars={"result": "failure"},
        )


def informed_trace(
    domain: Domain,
    *,
    algorithm: str,
    graph_search: bool,
    max_nodes: int,
    heuristic: str | None,
) -> dict[str, Any]:
    source_lines = best_first_lines(algorithm, graph_search)
    search = BestFirstSearch(domain, algorithm, graph_search, heuristic or "", max_nodes, source_lines)
    search.run()
    return build_result(
        domain=domain,
        algorithm=algorithm,
        status=search.status,
        graph_search=graph_search,
        early_goal_test=False,
        max_nodes=max_nodes,
        source_lines=source_lines,
        nodes=search.nodes,
        steps=search.steps,
        solution_ids=search.solution_ids,
        extra={"informed": True, "heuristic": heuristic_meta(domain, search.heuristic_name)},
    )
