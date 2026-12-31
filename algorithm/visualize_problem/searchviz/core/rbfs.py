"""RBFS (Recursive Best-First Search) đúng như giáo trình (AIMA), có ghi vết từng dòng mã giả.

RBFS giống A* về thứ tự thăm nhưng chỉ giữ MỘT đường đi trong bộ nhớ (như DFS): ở mỗi nút nó đi xuống nhánh con có f nhỏ
nhất; khi f của nhánh đó vượt ``alternative`` (f tốt nhì ở các nhánh anh em, hoặc ``f_limit`` của tổ tiên) thì quay
lui, QUÊN cả nhánh nhưng ghi nhớ f tốt nhất của nó (giá trị được trả về và gán vào ``best.f``). Về sau nếu nhánh đó lại
là tốt nhất, nó bị sinh lại từ đầu. Nhờ vậy bộ nhớ chỉ O(b·d) nhưng tốn công sinh lại nút.

Ở giao diện, ``frontier_ids`` của mỗi bước là ngăn xếp lời gọi (gốc ở đáy, lời gọi đang chạy ở đỉnh), ``explored_ids`` là
các lời gọi đã quay lui (nhánh bị "quên"), và ``rbfs_frames`` là dữ liệu từng khung: f của nút, ``f_limit``, danh sách
``successors`` với f hiện tại, nút ``best`` và ``alt``. Nút được định danh theo đường đi từ gốc nên một nhánh bị quên rồi
sinh lại vẫn dùng cùng một ``id`` (``generated`` / ``expanded`` đếm đủ mọi lần sinh lại).

``graph_search`` = True thêm dòng ``if child.state in path: continue`` (bỏ nút con trùng trạng thái đang nằm trên đường
đi), như ``path_states`` trong notebook; False là đúng mã giả gốc, không kiểm tra gì.
"""

from __future__ import annotations

from typing import Any

from .informed import _Halt, heuristic_meta, pack_lines, resolve_heuristic
from .models import MAX_TRACE_ELEMENTS, Domain, Node, Problem, is_goal
from .primitives import child_node, solution_node_ids
from .recorder import Recorder, build_result

INF = float("inf")
MAX_STACK = 250


def rbfs_lines(graph_search: bool) -> list[dict[str, Any]]:
    """Các dòng mã giả hiển thị (chỉ đọc: không tắt / đổi chỗ dòng được)."""
    spec: list[tuple[str, str, int]] = [
        ("def", "def RBFS(problem):", 0),
        ("rbfs_call", "result, _ = rbfs(Node(problem.start_state), f_limit = ∞)   # root.f = h(root)", 1),
        ("rbfs_return", "return result", 1),
        ("rec_def", "def rbfs(node, f_limit):   # node.f = f đã ghi nhớ của nút này", 0),
        ("check_goal", "if is_goal(node): return solution(node), node.f", 1),
        ("init_succ", "successors = []", 1),
        ("for_move", "for move in actions(node):", 1),
        ("make_child", "child = child_node(node, move)", 2),
    ]
    if graph_search:
        spec.append(("check_cycle", "if child.state is on path: continue   # trùng nút trên đường đi", 2))
    spec += [
        ("add_succ", "successors.append(child)", 2),
        ("check_empty", "if not successors: return failure, ∞", 1),
        ("set_f", "for s in successors: s.f = max(s.g + s.h, node.f)", 1),
        ("while_loop", "while True:", 1),
        ("pick_best", "best = successor có f nhỏ nhất", 2),
        ("check_inf", "if best.f == ∞: return failure, ∞   # mọi nhánh đều bế tắc", 2),
        ("check_limit", "if best.f > f_limit: return failure, best.f", 2),
        ("get_alt", "alternative = f nhỏ thứ hai trong successors (∞ nếu chỉ có một)", 2),
        ("recurse", "result, best.f = rbfs(best, min(f_limit, alternative))", 2),
        ("check_found", "if result is not failure: return result, best.f", 2),
    ]
    return pack_lines(spec)


class Succ:
    """Một successor trong khung gọi: nút con và f đang ghi nhớ của nó (None khi chưa tính)."""

    def __init__(self, node: Node) -> None:
        self.node = node
        self.f: float | None = None


class Frame:
    def __init__(self, node: Node, f: float, f_limit: float) -> None:
        self.node = node
        self.f = f
        self.f_limit = f_limit
        self.succ: list[Succ] = []
        self.best: Succ | None = None
        self.alt: float | None = None


def show(value: float | None) -> int | str | None:
    """Giá trị f để hiển thị / xuất JSON (∞ thành chuỗi, chưa tính thành None)."""
    if value is None:
        return None
    return "∞" if value == INF else int(value)


class RecursiveBestFirst:
    def __init__(
        self,
        domain: Domain,
        graph_search: bool,
        heuristic: str,
        max_nodes: int,
        source_lines: list[dict[str, Any]],
    ) -> None:
        self.domain = domain
        self.graph_search = graph_search
        self.heuristic_name, self.h = resolve_heuristic(domain, heuristic)
        self.max_nodes = max_nodes
        self.puzzle = Problem(domain.start_state, domain.goal, domain.get_moves, domain.apply_move, domain.step_cost)

        self.stack: list[Frame] = []
        self.keys: dict[tuple[str, ...], int] = {}
        self.key_of: dict[int, tuple[str, ...]] = {}
        self.next_id = 0
        self.status = "failure"
        self.solution_ids: list[int] | None = None

        tag_to_line = {item["tag"]: item["line"] for item in source_lines}
        self.rec = Recorder(domain, tag_to_line, self.frame_ids)
        self.nodes = self.rec.nodes
        self.steps = self.rec.steps
        self.metrics = self.rec.metrics

    def frame_ids(self) -> list[int]:
        return [frame.node.node_id for frame in self.stack]

    def frames_json(self) -> list[dict[str, Any]]:
        return [
            {
                "id": fr.node.node_id,
                "f": show(fr.f),
                "f_limit": show(fr.f_limit),
                "best": fr.best.node.node_id if fr.best else None,
                "alt": show(fr.alt),
                "succ": [{"id": s.node.node_id, "f": show(s.f)} for s in fr.succ],
            }
            for fr in self.stack
        ]

    def record(self, event: str, tag: str, message: str, macro: bool, cur_id: int | None, **kw: Any) -> int:
        frames = self.frames_json()
        self.rec.budget_used += sum(len(f["succ"]) for f in frames) + len(frames)
        return self.rec.record_step(
            event_type=event, code_tag=tag, message=message, is_macro=macro, cur_id=cur_id,
            extra={"rbfs_frames": frames}, **kw,
        )

    def make_node(self, parent: Node | None, move: str | None) -> Node:
        key: tuple[str, ...] = () if parent is None else self.key_of[parent.node_id] + (str(move),)
        nid = self.keys.get(key)
        is_new = nid is None
        if nid is None:
            nid = self.next_id
            self.next_id += 1
            self.keys[key] = nid
            self.key_of[nid] = key
        if parent is None:
            node = Node(self.puzzle.start_state, None, None, 0, nid)
        else:
            assert move is not None
            node = child_node(self.puzzle, parent, move, node_id=nid)
        self.metrics["generated"] += 1
        if is_new:
            record = self.rec.register_node(
                node, parent_state=None if parent is None else parent.state, created_step=len(self.steps)
            )
            h = int(self.h(node.state))
            record["h"] = h
            record["f"] = node.path_cost + h
        return node

    def halt(self, reason: str, tag: str) -> None:
        self.status = "limit_reached"
        self.record("limit_reached", tag, reason, True, None, local_vars={"max_nodes": self.max_nodes})
        raise _Halt

    def enter(self, node: Node, f: float, f_limit: float, tag: str) -> int:
        m = self.metrics
        if m["expanded"] >= self.max_nodes or self.rec.budget_used > MAX_TRACE_ELEMENTS:
            self.halt(
                f"Chạm giới hạn an toàn {self.max_nodes} nút mở rộng → dừng tìm kiếm."
                if m["expanded"] >= self.max_nodes
                else "Dữ liệu từng bước đã quá lớn để hiển thị → dừng tìm kiếm.",
                tag,
            )
        if len(self.stack) >= MAX_STACK:
            self.halt(f"Ngăn xếp lời gọi đã sâu {MAX_STACK} khung (đường đi quá dài) → dừng tìm kiếm.", tag)
        nid = node.node_id
        self.stack.append(Frame(node, f, f_limit))
        if nid in self.rec.explored_order:
            self.rec.explored_order.remove(nid)
        m["current_depth"] = node.depth
        if node.parent is None:
            msg = f"Gọi rbfs(gốc #{nid}, f_limit = ∞): khung đầu tiên, f = h = {show(f)}."
        else:
            msg = (
                f"Gọi đệ quy rbfs(#{nid}, f_limit = min(f_limit, alternative) = {show(f_limit)}): "
                f"thêm khung mới lên ĐỈNH ngăn xếp (f ghi nhớ = {show(f)}, đang sâu {len(self.stack)} lời gọi)."
            )
        return self.record(
            "dequeue", tag, msg, True, nid,
            local_vars={"node": f"#{nid}", "f": show(f), "f_limit": show(f_limit), "ngăn xếp": len(self.stack)},
        )

    def leave(self, failed: bool) -> None:
        frame = self.stack.pop()
        if failed:
            self.rec.explored_order.append(frame.node.node_id)

    def call(self, node: Node, f: float, f_limit: float, tag: str) -> tuple[Node | None, float]:
        enter_step = self.enter(node, f, f_limit, tag)
        result, f_back = self.run_call(self.stack[-1], enter_step)
        self.leave(result is None)
        return result, f_back

    def run_call(self, frame: Frame, enter_step: int) -> tuple[Node | None, float]:
        node, f_node, f_limit = frame.node, frame.f, frame.f_limit
        cur = node.node_id
        base = {"node": f"#{cur}", "f": show(f_node), "f_limit": show(f_limit)}

        if is_goal(self.puzzle, node.state):
            sol = solution_node_ids(node)
            self.status, self.solution_ids = "solved", sol
            step = self.record(
                "goal_late", "check_goal",
                f"#{cur} là ĐÍCH! return solution(node), node.f: {len(sol) - 1} bước, chi phí g = {node.path_cost}.",
                True, cur, solution_ids=sol, local_vars={**base, "is_goal": True},
            )
            if self.nodes[cur]["resolved_step"] is None:
                self.nodes[cur]["resolved_step"] = step
            return node, f_node
        self.metrics["expanded"] += 1
        if self.nodes[cur]["expanded_step"] is None:
            self.nodes[cur]["expanded_step"] = enter_step
        self.record(
            "check_late", "check_goal", f"#{cur} chưa phải đích → mở rộng #{cur}.", False, cur,
            local_vars={**base, "is_goal": False},
        )
        self.record(
            "init_succ", "init_succ", "successors = []: chuẩn bị gom các nút con.", False, cur, local_vars=base,
        )

        moves = self.puzzle.get_moves(node.state)
        for idx, move in enumerate(moves, start=1):
            child = self.make_node(node, move)
            kid = child.node_id
            self.record(
                "gen_child", "make_child",
                f"Thử nước '{move}' ({idx}/{len(moves)}) → sinh nút con #{kid}: g = {child.path_cost}, "
                f"h = {self.nodes[kid]['h']}.",
                False, cur, candidate_id=kid,
                local_vars={"node": f"#{cur}", "move": move, "child": f"#{kid}", "lượt": f"{idx}/{len(moves)}"},
            )

            if self.graph_search:
                anc = next((fr.node for fr in self.stack if fr.node.state == child.state), None)
                if anc is not None:
                    self.metrics["skipped_explored"] += 1
                    rec = self.nodes[kid]
                    rec["is_duplicate"], rec["duplicate_of"], rec["duplicate_reason"] = True, anc.node_id, "cycle"
                    step = self.record(
                        "skip_cycle", "check_cycle",
                        f"#{kid} cùng trạng thái với #{anc.node_id} đang nằm trên đường đi → bỏ qua (continue).",
                        False, cur, candidate_id=kid, collision_id=anc.node_id,
                        local_vars={"child": f"#{kid}", "on_path": True, "trùng": f"#{anc.node_id}"},
                    )
                    if rec["resolved_step"] is None:
                        rec["resolved_step"] = step
                    continue
                self.record(
                    "check_pass", "check_cycle",
                    f"#{kid} không trùng nút nào trên đường đi ({len(self.stack)} nút).", False, cur,
                    candidate_id=kid, local_vars={"child": f"#{kid}", "on_path": False},
                )

            frame.succ.append(Succ(child))
            self.record(
                "add_succ", "add_succ", f"Thêm #{kid} vào successors (hiện có {len(frame.succ)}).", False, cur,
                candidate_id=kid, local_vars={"child": f"#{kid}", "successors": len(frame.succ)},
            )

        if not frame.succ:
            self.record(
                "dead_end", "check_empty",
                f"#{cur} không có nút con nào → return failure, ∞ (cha sẽ ghi nhớ f = ∞ cho nhánh này).",
                False, cur, local_vars={**base, "successors": 0},
            )
            return None, INF

        for s in frame.succ:
            kid = s.node.node_id
            raw = s.node.path_cost + int(self.nodes[kid]["h"])
            s.f = max(raw, f_node)
            kept = " (giữ f đã ghi nhớ của cha)" if f_node > raw else ""
            self.record(
                "set_f", "set_f",
                f"#{kid}: f = max(g + h, node.f) = max({s.node.path_cost} + {self.nodes[kid]['h']}, {show(f_node)}) "
                f"= {show(s.f)}{kept}.",
                False, cur, candidate_id=kid,
                local_vars={"child": f"#{kid}", "g": s.node.path_cost, "h": self.nodes[kid]["h"], "f": show(s.f)},
            )

        while True:
            frame.succ.sort(key=lambda item: item.f if item.f is not None else INF)
            best = frame.succ[0]
            frame.best, frame.alt = best, None
            bid = best.node.node_id
            self.record(
                "pick_best", "pick_best",
                f"best = #{bid}, nút con có f nhỏ nhất ({show(best.f)}).", False, cur, candidate_id=bid,
                local_vars={**base, "best": f"#{bid}", "best.f": show(best.f)},
            )

            assert best.f is not None
            if best.f == INF:
                self.record(
                    "dead_end", "check_inf",
                    f"best.f = ∞: mọi nhánh con của #{cur} đều đã bế tắc → return failure, ∞ "
                    "(không có dòng này thì vòng while lặp mãi khi f_limit cũng là ∞).",
                    False, cur, candidate_id=bid, local_vars={**base, "best": f"#{bid}", "best.f": "∞"},
                )
                return None, INF
            if best.f > f_limit:
                self.record(
                    "backup", "check_limit",
                    f"best.f = {show(best.f)} > f_limit = {show(f_limit)} → return failure, {show(best.f)}: "
                    f"QUAY LUI, quên nhánh dưới #{cur} nhưng ghi nhớ f = {show(best.f)} cho nó.",
                    False, cur, candidate_id=bid,
                    local_vars={**base, "best": f"#{bid}", "best.f": show(best.f), "best.f > f_limit": True},
                )
                return None, best.f
            self.record(
                "limit_ok", "check_limit",
                f"best.f = {show(best.f)} ≤ f_limit = {show(f_limit)} → còn được đi tiếp xuống #{bid}.",
                False, cur, candidate_id=bid,
                local_vars={**base, "best": f"#{bid}", "best.f": show(best.f), "best.f > f_limit": False},
            )

            alternative = frame.succ[1].f if len(frame.succ) > 1 else INF
            frame.alt = alternative
            new_limit = min(f_limit, alternative)  # type: ignore[type-var]
            self.record(
                "get_alt", "get_alt",
                f"alternative = {show(alternative)}" + (
                    " (chỉ có một successor)" if len(frame.succ) == 1 else f" (f của #{frame.succ[1].node.node_id}, tốt nhì)"
                ) + f" → giới hạn truyền xuống = min(f_limit, alternative) = {show(new_limit)}.",
                False, cur, candidate_id=bid,
                local_vars={**base, "alternative": show(alternative), "min(f_limit, alt)": show(new_limit)},
            )

            result, f_back = self.call(best.node, best.f, new_limit, "recurse")
            old_f = best.f
            best.f = f_back
            if result is None:
                self.record(
                    "update_f", "recurse",
                    f"Lời gọi con #{bid} thất bại và trả về f = {show(f_back)} → best.f: {show(old_f)} → {show(f_back)} "
                    "(nhánh bị quên nhưng giữ lại f tốt nhất của nó).",
                    False, cur, candidate_id=bid,
                    local_vars={**base, "best": f"#{bid}", "best.f": show(f_back)},
                )
                self.record(
                    "got_failure", "check_found",
                    f"result là failure → lặp lại: chọn lại nút con tốt nhất trong {len(frame.succ)} successors.",
                    False, cur, candidate_id=bid, local_vars={**base, "result": "failure"},
                )
                continue
            self.record(
                "unwind", "check_found",
                f"Lời gọi con #{bid} trả về lời giải → return result, best.f: chuyển lời giải lên trên.",
                False, cur, candidate_id=bid, solution_ids=self.solution_ids, local_vars={**base, "result": "lời giải"},
            )
            return result, f_back

    def run(self) -> None:
        try:
            root = self.make_node(None, None)
            f0 = float(self.nodes[root.node_id]["h"])
            result, _ = self.call(root, f0, INF, "rbfs_call")
            if result is None:
                self.status = "failure"
                self.record(
                    "failure", "rbfs_return",
                    "Khung gốc trả về failure (mọi nhánh đều thất bại, f = ∞) → RBFS return failure.", True, None,
                    local_vars={"result": "failure"},
                )
        except _Halt:
            pass


def rbfs_trace(
    domain: Domain,
    *,
    graph_search: bool,
    max_nodes: int,
    heuristic: str | None,
) -> dict[str, Any]:
    source_lines = rbfs_lines(graph_search)
    search = RecursiveBestFirst(domain, graph_search, heuristic or "", max_nodes, source_lines)
    search.run()
    return build_result(
        domain=domain,
        algorithm="rbfs",
        status=search.status,
        graph_search=graph_search,
        early_goal_test=False,
        max_nodes=max_nodes,
        source_lines=source_lines,
        nodes=search.nodes,
        steps=search.steps,
        solution_ids=search.solution_ids,
        extra={"informed": True, "rbfs": True, "heuristic": heuristic_meta(domain, search.heuristic_name)},
    )
