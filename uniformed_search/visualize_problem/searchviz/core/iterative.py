"""DLS và IDS KHÔNG đệ quy: dùng ba mảng ``frontier`` (ngăn xếp), ``explored`` và ``seen``, có ghi vết từng dòng.

Đây là bản "giống BFS / DFS" của DLS và IDS: một vòng ``while frontier`` thay cho lời gọi đệ quy.

  frontier  ngăn xếp các nút chờ xét (push / pop ở đỉnh), mỗi nút mang theo ``depth`` của nó.
  seen      trạng thái đang CHỜ trong frontier -> tầng của nó (tra cứu O(1) thay cho việc quét frontier).
  explored  trạng thái đã XÉT XONG (đã pop; mở rộng, hoặc bị cắt vì chạm giới hạn) -> tầng nhỏ nhất.

Child chỉ bị bỏ khi đã có trong explored hoặc seen ở tầng ``<= child.depth``. Phải so cả TẦNG chứ không chỉ "đã có
mặt", vì DLS là DFS nên hay gặp một trạng thái bằng đường dài trước: nếu chỉ cần "đã thấy" là bỏ thì đường ngắn hơn
tới cùng trạng thái đó bị chặn và có thể mất lời giải trong giới hạn. Gặp đường ngắn hơn thì nhận lại (mở lại).

Vì frontier là ngăn xếp nên không bao giờ có hai bản của cùng một trạng thái nằm đồng thời trong frontier: khi một nút
đang chờ, mọi nút được mở rộng sau đó đều sâu hơn nó, nên không thể sinh ra đường ngắn hơn tới cùng trạng thái.

``graph_search`` = False là Tree Search: không có explored / seen, mọi nút con đều được push (đúng "chưa tối ưu").

Kết quả một lần DLS: nút đích (lời giải), ``CUTOFF`` (có nút chạm giới hạn mà chưa thấy đích) hoặc ``None`` (failure).
Giao diện: ``frontier_ids`` là ngăn xếp (đáy -> đỉnh), ``seen_ids`` là các nút đang chờ (cũng nằm trong ngăn xếp),
``explored_ids`` là các nút đã xét xong (mỗi trạng thái một nút, ở tầng nhỏ nhất). Với IDS, mỗi vòng làm lại từ gốc
với ba mảng rỗng và cùng một nút (cùng đường đi từ gốc) dùng lại cùng một ``id``; ``generated`` / ``expanded`` đếm đủ
mọi vòng.
"""

from __future__ import annotations

from itertools import count
from typing import Any

from .models import CUTOFF, MAX_TRACE_ELEMENTS, Domain, Node, Problem, is_goal
from .primitives import child_node, solution_node_ids
from .recorder import Recorder, build_result


class _Halt(Exception):
    """Dừng toàn bộ tìm kiếm khi chạm giới hạn an toàn."""


def iterative_lines(algorithm: str, graph_search: bool) -> list[dict[str, Any]]:
    """Các dòng mã giả hiển thị (chỉ đọc: không tắt / đổi chỗ dòng được)."""
    spec: list[tuple[str, str, int]] = []
    if algorithm == "ids_it":
        spec += [
            ("def", "def IDS_it(problem):", 0),
            ("ids_loop", "for limit in count():   # 0, 1, 2, ...", 1),
            ("ids_call", "result = DLS_it(problem, limit)", 2),
            ("ids_check", "if result is not cutoff: return result", 2),
            ("dls_def", "def DLS_it(problem, limit):", 0),
        ]
    else:
        spec.append(("def", "def DLS_it(problem, limit):", 0))
    spec += [
        ("init_root", "root = Node(problem.start_state)", 1),
        ("init_queue", "frontier = [root]   # ngăn xếp: push / pop ở đỉnh", 1),
    ]
    if graph_search:
        spec += [
            ("init_explored", "explored = {}   # trạng thái đã xét xong -> tầng", 1),
            ("init_seen", "seen = {root.state: 0}   # trạng thái đang chờ trong frontier -> tầng", 1),
        ]
    spec += [
        ("init_cutoff", "cutoff_occurred = False", 1),
        ("while_loop", "while frontier:", 1),
        ("dequeue", "cur_node = frontier.pop()", 2),
    ]
    if graph_search:
        spec.append(("leave_seen", "del seen[cur_node.state]   # đã rời frontier", 2))
    spec.append(("check_goal", "if is_goal(cur_node): return solution(cur_node)", 2))
    if graph_search:
        spec.append(("add_explored", "explored[cur_node.state] = cur_node.depth", 2))
    spec += [
        ("check_limit", "if cur_node.depth == limit: cutoff_occurred = True; continue", 2),
        ("for_move", "for move in reversed(actions(cur_node)):   # nước đầu tiên được pop trước", 2),
        ("make_child", "child = child_node(cur_node, move)", 3),
    ]
    if graph_search:
        spec += [
            ("check_explored", "if child.state in explored and explored[child.state] <= child.depth: continue", 3),
            ("check_seen", "if child.state in seen and seen[child.state] <= child.depth: continue", 3),
            ("update_seen", "seen[child.state] = child.depth", 3),
        ]
    spec += [
        ("enqueue_child", "frontier.append(child)", 3),
        ("return_end", "return cutoff if cutoff_occurred else failure", 1),
    ]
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


class IterativeSearch:
    def __init__(
        self,
        domain: Domain,
        algorithm: str,
        graph_search: bool,
        depth_limit: int,
        max_nodes: int,
        source_lines: list[dict[str, Any]],
    ) -> None:
        self.domain = domain
        self.algorithm = algorithm
        self.graph_search = graph_search
        self.depth_limit = depth_limit
        self.max_nodes = max_nodes
        self.puzzle = Problem(domain.start_state, domain.goal, domain.get_moves, domain.apply_move, domain.step_cost)

        self.frontier: list[Node] = []
        self.explored: dict[Any, tuple[int, int]] = {}
        self.seen: dict[Any, tuple[int, int]] = {}
        self.limit = depth_limit
        self.keys: dict[tuple[str, ...], int] = {}
        self.key_of: dict[int, tuple[str, ...]] = {}
        self.next_id = 0
        self.iterations = 0
        self.status = "failure"
        self.solution_ids: list[int] | None = None

        tag_to_line = {item["tag"]: item["line"] for item in source_lines}
        self.rec = Recorder(domain, tag_to_line, self.frontier_ids)
        self.nodes = self.rec.nodes
        self.steps = self.rec.steps
        self.metrics = self.rec.metrics

    def frontier_ids(self) -> list[int]:
        return [n.node_id for n in self.frontier]

    def record(self, event: str, tag: str, message: str, macro: bool, cur_id: int | None, **kw: Any) -> int:
        extra: dict[str, Any] = {"seen_ids": [nid for _, nid in self.seen.values()], "round_limit": self.limit}
        step = self.rec.record_step(
            event_type=event, code_tag=tag, message=message, is_macro=macro, cur_id=cur_id, extra=extra, **kw,
        )
        self.rec.budget_used += len(self.seen)
        return step

    def make_node(self, parent: Node | None, move: str | None) -> Node:
        key: tuple[str, ...] = () if parent is None else self.key_of[parent.node_id] + (str(move),)
        nid = self.keys.get(key)
        if nid is None:
            nid = self.next_id
            self.next_id += 1
            self.keys[key] = nid
            self.key_of[nid] = key
            is_new = True
        else:
            is_new = False
        if parent is None:
            node = Node(self.puzzle.start_state, None, None, 0, nid)
        else:
            assert move is not None
            node = child_node(self.puzzle, parent, move, node_id=nid)
        self.metrics["generated"] += 1
        if is_new:
            self.rec.register_node(
                node, parent_state=None if parent is None else parent.state, created_step=len(self.steps)
            )
        return node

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

    def reset_arrays(self) -> None:
        self.frontier = []
        self.explored.clear()
        self.seen.clear()
        self.rec.explored_order.clear()

    def prune(self, child: Node, holder: int, reason: str, event: str, tag: str, message: str, cur_id: int, **vars_: Any) -> None:
        kid = child.node_id
        rec = self.nodes[kid]
        rec["is_duplicate"], rec["duplicate_of"], rec["duplicate_reason"] = True, holder, reason
        self.metrics["skipped_explored" if reason == "explored" else "skipped_frontier"] += 1
        st = self.record(
            event, tag, message, False, cur_id, candidate_id=kid, collision_id=holder,
            local_vars={"child": f"#{kid}", **vars_},
        )
        if rec["resolved_step"] is None:
            rec["resolved_step"] = st

    def gate(self, cur: Node, child: Node) -> bool:
        """Hai dòng lọc trùng và dòng ghi seen. Trả về True nếu child bị bỏ (continue)."""
        cid, kid, d = cur.node_id, child.node_id, child.depth

        done = self.explored.get(child.state)
        if done is not None and done[0] <= d:
            self.prune(
                child, done[1], "explored", "skip_explored", "check_explored",
                f"#{kid} (tầng {d}) đã có trong explored: #{done[1]} xét xong ở tầng {done[0]} ≤ {d} → bỏ qua.",
                cid, in_explored=True, **{"explored[child]": done[0], "child.depth": d},
            )
            return True
        if done is None:
            self.record(
                "check_pass", "check_explored", f"#{kid} chưa có trong explored.", False, cid, candidate_id=kid,
                local_vars={"child": f"#{kid}", "in_explored": False},
            )
        else:
            self.record(
                "shorter", "check_explored",
                f"#{kid} có trong explored nhưng ở tầng {done[0]}, còn đường này chỉ tầng {d} < {done[0]} "
                "→ đường NGẮN hơn, nhận lại (sẽ mở lại).",
                False, cid, candidate_id=kid, collision_id=done[1],
                local_vars={"child": f"#{kid}", "in_explored": True, "explored[child]": done[0], "child.depth": d},
            )

        waiting = self.seen.get(child.state)
        if waiting is not None and waiting[0] <= d:
            self.prune(
                child, waiting[1], "frontier", "skip_seen", "check_seen",
                f"#{kid} (tầng {d}) đã có trong seen: #{waiting[1]} đang chờ ở tầng {waiting[0]} ≤ {d} → bỏ qua.",
                cid, in_seen=True, **{"seen[child]": waiting[0], "child.depth": d},
            )
            return True
        self.record(
            "check_pass", "check_seen",
            f"#{kid} chưa có trong seen" + ("." if waiting is None else f" ở tầng ≤ {d} (cái cũ ở tầng {waiting[0]})."),
            False, cid, candidate_id=kid, local_vars={"child": f"#{kid}", "in_seen": waiting is not None},
        )
        self.seen[child.state] = (d, kid)
        self.record(
            "update_seen", "update_seen", f"seen[trạng thái của #{kid}] = {d}.", False, cid, candidate_id=kid,
            local_vars={"child": f"#{kid}", "seen[child]": d, "seen_len": len(self.seen)},
        )
        return False

    def dls_pass(self, limit: int) -> Node | str | None:
        """Một lần DLS_it với giới hạn ``limit``. Trả về nút đích, ``CUTOFF`` hoặc ``None`` (failure)."""
        self.limit = limit
        graph = self.graph_search
        root = self.make_node(None, None)
        rid = root.node_id
        self.record(
            "init_root", "init_root", f"Tạo nút gốc #{rid} từ trạng thái xuất phát.", True, rid,
            local_vars={"root": f"#{rid}", "limit": limit},
        )
        self.frontier = [root]
        step = self.record(
            "init", "init_queue", f"Tạo ngăn xếp frontier và push nút gốc #{rid} vào.", True, rid,
            candidate_id=rid, local_vars={"root": f"#{rid}", "frontier_len": 1},
        )
        if self.nodes[rid]["resolved_step"] is None:
            self.nodes[rid]["resolved_step"] = step
        if graph:
            self.record(
                "init_explored", "init_explored", "Tạo explored rỗng: trạng thái đã xét xong -> tầng.", False, None,
                local_vars={"frontier_len": 1, "explored_len": 0},
            )
            self.seen[root.state] = (0, rid)
            self.record(
                "init_seen", "init_seen",
                f"Tạo seen = {{trạng thái gốc: 0}}: các trạng thái đang CHỜ trong frontier và tầng của chúng (hiện có #{rid}).",
                False, rid, local_vars={"seen_len": 1},
            )
        self.record(
            "init_cutoff", "init_cutoff", "cutoff_occurred = False: chưa nút nào bị cắt ở giới hạn.", False, None,
            local_vars={"cutoff_occurred": False, "limit": limit},
        )

        cutoff_occurred = False
        while self.frontier:
            self.halt_if_needed()
            cur = self.frontier.pop()
            cid = cur.node_id
            self.metrics["current_depth"] = cur.depth
            dq = self.record(
                "dequeue", "dequeue",
                f"Pop nút #{cid} (tầng {cur.depth}) khỏi ĐỈNH ngăn xếp → thành cur_node.", True, cid,
                local_vars={"cur_node": f"#{cid}", "tầng": cur.depth, "frontier_len": len(self.frontier)},
            )
            base = {"cur_node": f"#{cid}", "tầng": cur.depth, "limit": limit}

            if graph:
                del self.seen[cur.state]
                self.record(
                    "leave_seen", "leave_seen",
                    f"Xóa trạng thái của #{cid} khỏi seen: nút đã rời frontier (seen còn {len(self.seen)}).",
                    False, cid, local_vars={**base, "seen_len": len(self.seen)},
                )

            if is_goal(self.puzzle, cur.state):
                sol = solution_node_ids(cur)
                self.status, self.solution_ids = "solved", sol
                st = self.record(
                    "goal_late", "check_goal", f"#{cid} là ĐÍCH! return solution(cur_node): lời giải {len(sol) - 1} bước.",
                    True, cid, solution_ids=sol, local_vars={**base, "is_goal": True},
                )
                if self.nodes[cid]["resolved_step"] is None:
                    self.nodes[cid]["resolved_step"] = st
                return cur
            self.record(
                "check_late", "check_goal", f"#{cid} chưa phải đích → ghi explored rồi xét giới hạn.", False, cid,
                local_vars={**base, "is_goal": False},
            )

            if graph:
                old = self.explored.pop(cur.state, None)
                if old is not None and old[1] in self.rec.explored_order:
                    self.rec.explored_order.remove(old[1])
                self.explored[cur.state] = (cur.depth, cid)
                self.rec.explored_order.append(cid)
                self.record(
                    "explore", "add_explored",
                    f"explored[trạng thái của #{cid}] = {cur.depth}"
                    + (f" (trước đó ở tầng {old[0]}: nay có đường NGẮN hơn)." if old is not None else "."),
                    False, cid, local_vars={**base, "explored_len": len(self.explored)},
                )

            if cur.depth == limit:
                cutoff_occurred = True
                self.record(
                    "cutoff", "check_limit",
                    f"tầng {cur.depth} = limit {limit} mà #{cid} chưa phải đích → cutoff_occurred = True, "
                    "KHÔNG mở rộng (continue).",
                    False, cid, local_vars={**base, "tầng == limit": True, "cutoff_occurred": True},
                )
                continue

            self.metrics["expanded"] += 1
            if self.nodes[cid]["expanded_step"] is None:
                self.nodes[cid]["expanded_step"] = dq
            self.record(
                "limit_ok", "check_limit",
                f"tầng {cur.depth} < limit {limit} → còn đi sâu được, mở rộng #{cid} (còn {limit - cur.depth} lớp).",
                False, cid, local_vars={**base, "tầng == limit": False},
            )

            moves = self.puzzle.get_moves(cur.state)
            for idx, move in enumerate(reversed(moves), start=1):
                child = self.make_node(cur, move)
                kid = child.node_id
                self.record(
                    "gen_child", "make_child",
                    f"Thử nước '{move}' ({idx}/{len(moves)}, duyệt ngược) → sinh nút con #{kid} (tầng {child.depth}).",
                    False, cid, candidate_id=kid,
                    local_vars={"cur_node": f"#{cid}", "move": move, "child": f"#{kid}", "lượt": f"{idx}/{len(moves)}"},
                )

                if graph and self.gate(cur, child):
                    continue

                self.frontier.append(child)
                st = self.record(
                    "enqueue", "enqueue_child", f"Push #{kid} lên ĐỈNH ngăn xếp.", False, cid, candidate_id=kid,
                    local_vars={"cur_node": f"#{cid}", "move": move, "child": f"#{kid}", "frontier_len": len(self.frontier)},
                )
                if self.nodes[kid]["resolved_step"] is None:
                    self.nodes[kid]["resolved_step"] = st

        return CUTOFF if cutoff_occurred else None

    def run(self) -> None:
        try:
            if self.algorithm == "dls_it":
                self.run_dls()
            else:
                self.run_ids()
        except _Halt:
            pass

    def run_dls(self) -> None:
        result = self.dls_pass(self.depth_limit)
        if result is CUTOFF:
            self.status = "cutoff"
            self.record(
                "cutoff_result", "return_end",
                f"frontier rỗng và có nút bị cắt ở giới hạn l = {self.depth_limit} → DLS_it trả về CUTOFF. "
                "Chưa kết luận được vô nghiệm, hãy tăng giới hạn (hoặc dùng IDS).",
                True, None, local_vars={"result": "cutoff", "limit": self.depth_limit},
            )
        elif result is None:
            self.status = "failure"
            self.record(
                "failure", "return_end",
                f"frontier rỗng và không nút nào bị cắt ở giới hạn l = {self.depth_limit} → DLS_it trả về failure: "
                "chắc chắn không có lời giải.",
                True, None, local_vars={"result": "failure", "limit": self.depth_limit},
            )

    def run_ids(self) -> None:
        for limit in count():
            self.iterations = limit + 1
            self.limit = limit
            self.reset_arrays()
            self.record(
                "ids_iter", "ids_loop",
                f"Vòng lặp thứ {limit + 1}: đặt limit = {limit}, làm lại từ gốc và đi sâu tối đa {limit} bước.",
                True, None, local_vars={"limit": limit},
            )
            self.record(
                "ids_call", "ids_call",
                f"Gọi DLS_it(problem, limit = {limit}): frontier, explored, seen đều bắt đầu lại từ rỗng.",
                False, None, local_vars={"limit": limit},
            )
            result = self.dls_pass(limit)
            if result is CUTOFF:
                self.record(
                    "return_end", "return_end",
                    f"frontier rỗng và có nút bị cắt ở giới hạn {limit} → DLS_it trả về cutoff.", False, None,
                    local_vars={"result": "cutoff", "limit": limit},
                )
                self.record(
                    "ids_next", "ids_check",
                    f"result = cutoff → chưa kết luận, tăng limit lên {limit + 1}.", False, None,
                    local_vars={"result": "cutoff", "limit": limit},
                )
                continue
            if result is None:
                self.status = "failure"
                self.record(
                    "failure", "ids_check",
                    f"result = failure: ở limit = {limit} đã duyệt hết mà không nút nào bị cắt → chắc chắn không có lời giải.",
                    True, None, local_vars={"result": "failure", "limit": limit},
                )
                return
            assert self.solution_ids is not None
            self.record(
                "ids_done", "ids_check",
                f"result là lời giải → IDS_it return result: lời giải {len(self.solution_ids) - 1} bước, "
                f"tìm ra ở vòng limit = {limit}.",
                True, None, solution_ids=self.solution_ids, local_vars={"result": "lời giải", "limit": limit},
            )
            return


def iterative_trace(
    domain: Domain,
    *,
    algorithm: str,
    graph_search: bool,
    depth_limit: int,
    max_nodes: int,
) -> dict[str, Any]:
    source_lines = iterative_lines(algorithm, graph_search)
    search = IterativeSearch(domain, algorithm, graph_search, depth_limit, max_nodes, source_lines)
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
        extra={
            "iterative": True,
            "depth_limit": depth_limit if algorithm == "dls_it" else None,
            "iterations": search.iterations if algorithm == "ids_it" else None,
        },
    )
