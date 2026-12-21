"""AND-OR Graph Search (Russell & Norvig, Figure 4.11) có ghi vết từng dòng mã giả.

Dùng cho môi trường **bất định (nondeterministic)** — ví dụ Erratic Vacuum World — nơi một hành động có thể tạo ra
nhiều kết quả khác nhau, nên lời giải là **kế hoạch có điều kiện (conditional plan)** thay vì chuỗi tuyến tính.
Với bài toán tất định (như n-Puzzle), mỗi nút AND chỉ có đúng 1 nhánh kết quả.

Cấu trúc cây trực quan:
  - Nút **OR** (``node_kind = "or"``): một trạng thái vật lý — chỉ cần chọn MỘT hành động thành công.
  - Nút **AND** (``node_kind = "and"``): một hành động được thử — phải giải được TẤT CẢ các trạng thái kết quả.
"""

from __future__ import annotations

from typing import Any

from .informed import _Halt, pack_lines
from .models import MAX_TRACE_ELEMENTS, Domain, Node, Problem, is_goal
from .recorder import Recorder, build_result


def and_or_lines() -> list[dict[str, Any]]:
    """Các dòng mã giả hiển thị (chỉ đọc) của AND-OR-GRAPH-SEARCH."""
    spec: list[tuple[str, str, int]] = [
        ("def", "def AND_OR_Graph_Search(problem):", 0),
        ("call_root", "return OR_Search(problem.start_state, path = ∅)", 1),
        ("or_def", "def OR_Search(state, path):   # chọn 1 hành động thành công", 0),
        ("or_goal", "if is_goal(state): return []   # đã đạt đích", 1),
        ("or_cycle", "if state in path: return failure   # tránh chu trình", 1),
        ("or_limit", "if len(path) >= max_depth: return failure", 1),
        ("or_for", "for action in actions(state):", 1),
        ("or_and", "plan = AND_Search(RESULTS(state, action), path ∪ {state})", 2),
        ("or_ok", "if plan != failure: return [action, plan]", 2),
        ("or_fail", "return failure", 1),
        ("and_def", "def AND_Search(states, path):   # phải giải ĐỦ mọi kết quả", 0),
        ("and_for", "for s in states:", 1),
        ("and_or", "plan[s] = OR_Search(s, path)", 2),
        ("and_fail", "if plan[s] == failure: return failure", 2),
        ("and_ok", "return {s: plan[s] for s in states}", 1),
    ]
    return pack_lines(spec)


def _plan_depth(plan: dict[str, Any] | None) -> int:
    if not plan or plan.get("type") == "goal":
        return 0
    branches = plan.get("branches", [])
    if not branches:
        return 1
    return 1 + max(_plan_depth(b["plan"]) for b in branches)


def _plan_node_ids(plan: dict[str, Any] | None) -> list[int]:
    if not plan:
        return []
    if plan.get("type") == "goal":
        return [plan["node_id"]]
    ids = [plan["state_id"], plan["node_id"]]
    for b in plan.get("branches", []):
        ids.extend(_plan_node_ids(b["plan"]))
    return list(dict.fromkeys(ids))


class AndOrSearchTrace:
    """Ghi vết từng bước chạy đệ quy OR_Search / AND_Search trên cây AND-OR."""

    def __init__(
        self,
        domain: Domain,
        max_depth: int,
        max_nodes: int,
        source_lines: list[dict[str, Any]],
    ) -> None:
        self.domain = domain
        self.max_depth = max_depth
        self.max_nodes = max_nodes
        self.nondeterministic = domain.get_results is not None
        self.puzzle = Problem(domain.start_state, domain.goal, domain.get_moves, domain.apply_move, domain.step_cost)

        self.stack: list[dict[str, Any]] = []
        self.next_id = 0
        self.status = "failure"
        self.plan: dict[str, Any] | None = None
        self.solution_ids: list[int] | None = None

        tag_to_line = {item["tag"]: item["line"] for item in source_lines}
        self.rec = Recorder(domain, tag_to_line, self.stack_ids)
        self.nodes = self.rec.nodes
        self.steps = self.rec.steps
        self.metrics = self.rec.metrics
        self.metrics["and_nodes"] = 0
        self.metrics["cycles"] = 0
        self.metrics["cutoffs"] = 0

    def stack_ids(self) -> list[int]:
        return [frame["id"] for frame in self.stack]

    def results_of(self, state: Any, action: str) -> list[Any]:
        if self.domain.get_results is not None:
            return list(dict.fromkeys(self.domain.get_results(state, action)))
        return [self.puzzle.apply_move(state, action)]

    def _register(
        self,
        state: Any,
        parent: Node | None,
        action: str | None,
        depth: int,
        *,
        node_kind: str,
        outcome_index: int | None = None,
        outcome_total: int | None = None,
    ) -> Node:
        nid = self.next_id
        self.next_id += 1
        cost = parent.path_cost if parent is not None else 0
        if node_kind == "and" and parent is not None and action is not None:
            cost = parent.path_cost + self.puzzle.step_cost(parent.state, action)
        node = Node(state, parent=parent, action=action, depth=depth, node_id=nid, path_cost=cost)
        self.metrics["generated"] += 1
        if node_kind == "and":
            self.metrics["and_nodes"] += 1
        rec = self.rec.register_node(
            node, parent_state=None if parent is None else parent.state, created_step=len(self.steps)
        )
        rec["node_kind"] = node_kind
        rec["outcome_index"] = outcome_index
        rec["outcome_total"] = outcome_total
        rec["ao_status"] = "pending"
        return node

    def _panel(self, outcomes: list[dict[str, Any]] | None = None, path_len: int = 0) -> dict[str, Any]:
        return {
            "kind": "and_or",
            "stack": [dict(f) for f in self.stack],
            "outcomes": [dict(o) for o in (outcomes or [])],
            "nondeterministic": self.nondeterministic,
            "max_depth": self.max_depth,
            "path_len": path_len,
            "conditional_plan": self.plan,
        }

    def _record(
        self,
        event: str,
        tag: str,
        message: str,
        macro: bool,
        cur_id: int | None,
        *,
        outcomes: list[dict[str, Any]] | None = None,
        path_len: int = 0,
        **kw: Any,
    ) -> int:
        panel = self._panel(outcomes=outcomes, path_len=path_len)
        self.rec.budget_used += len(self.stack) + len(panel["outcomes"]) + 2
        return self.rec.record_step(
            event_type=event,
            code_tag=tag,
            message=message,
            is_macro=macro,
            cur_id=cur_id,
            extra={"and_or_panel": panel},
            **kw,
        )

    def _halt_if_needed(self, tag: str, cur_id: int | None, path_len: int) -> None:
        if self.metrics["expanded"] >= self.max_nodes or self.rec.budget_used > MAX_TRACE_ELEMENTS:
            self.status = "limit_reached"
            reason = (
                f"Chạm giới hạn an toàn {self.max_nodes} nút mở rộng → dừng tìm kiếm."
                if self.metrics["expanded"] >= self.max_nodes
                else "Dữ liệu từng bước đã quá lớn để hiển thị → dừng tìm kiếm."
            )
            self._record("limit_reached", tag, reason, True, cur_id, path_len=path_len)
            raise _Halt

    def run(self) -> None:
        try:
            root = self._register(self.puzzle.start_state, None, None, 0, node_kind="or")
            self._record(
                "init_root",
                "call_root",
                f"Bắt đầu AND_OR_Graph_Search tại trạng thái gốc #{root.node_id} (max_depth = {self.max_depth}).",
                True,
                root.node_id,
                path_len=0,
                local_vars={"node": f"#{root.node_id}", "max_depth": self.max_depth},
            )
            plan = self._or_search(root, set(), [])
            if plan is not None:
                self.plan = plan
                self.status = "solved"
                self.solution_ids = _plan_node_ids(plan)
                self._record(
                    "goal_late",
                    "call_root",
                    f"Tìm thấy kế hoạch có điều kiện hoàn chỉnh (độ sâu tệ nhất = {_plan_depth(plan)} hành động)!",
                    True,
                    root.node_id,
                    solution_ids=self.solution_ids,
                    path_len=0,
                    local_vars={"plan_depth": _plan_depth(plan), "status": "solved"},
                )
            else:
                self.status = "failure"
                self._record(
                    "failure",
                    "call_root",
                    f"Không tìm thấy kế hoạch có điều kiện nào trong giới hạn độ sâu {self.max_depth}.",
                    True,
                    root.node_id,
                    path_len=0,
                    local_vars={"status": "failure"},
                )
        except _Halt:
            pass

    def _or_search(self, node: Node, path: set[Any], path_ids: list[int]) -> dict[str, Any] | None:
        nid = node.node_id
        self._halt_if_needed("or_def", nid, len(path))
        self.stack.append({"id": nid, "node_kind": "or", "label": f"OR #{nid}"})
        self.metrics["current_depth"] = max(self.metrics["current_depth"], node.depth)
        self._record(
            "ao_or_call",
            "or_def",
            f"Gọi OR_Search(#{nid}) — độ sâu {len(path)}/{self.max_depth}.",
            True,
            nid,
            path_len=len(path),
            local_vars={"node": f"#{nid}", "depth": len(path), "stack": len(self.stack)},
        )

        if is_goal(self.puzzle, node.state):
            self.nodes[nid]["ao_status"] = "solved"
            self.nodes[nid]["resolved_step"] = len(self.steps)
            self._record(
                "ao_goal",
                "or_goal",
                f"#{nid} LÀ ĐÍCH → return [] (hoàn tất nhánh này).",
                True,
                nid,
                path_len=len(path),
                local_vars={"node": f"#{nid}", "is_goal": True},
            )
            self.stack.pop()
            self.rec.explored_order.append(nid)
            return {"type": "goal", "node_id": nid, "state": self.domain.state_to_json(node.state)}

        if node.state in path:
            self.metrics["cycles"] += 1
            self.metrics["skipped_explored"] += 1
            holder = next((pid for pid in reversed(path_ids) if self.nodes[pid]["state"] == self.domain.state_to_json(node.state)), None)
            self.nodes[nid]["is_duplicate"] = True
            self.nodes[nid]["duplicate_of"] = holder
            self.nodes[nid]["duplicate_reason"] = "cycle"
            self.nodes[nid]["ao_status"] = "failed"
            self.nodes[nid]["resolved_step"] = len(self.steps)
            self._record(
                "skip_cycle",
                "or_cycle",
                f"#{nid} trùng tổ tiên trên đường đi hiện tại → return failure (chặn chu trình).",
                False,
                nid,
                collision_id=holder,
                path_len=len(path),
                local_vars={"node": f"#{nid}", "in_path": True},
            )
            self.stack.pop()
            self.rec.explored_order.append(nid)
            return None

        if len(path) >= self.max_depth:
            self.metrics["cutoffs"] += 1
            self.nodes[nid]["ao_status"] = "cutoff"
            self.nodes[nid]["resolved_step"] = len(self.steps)
            self._record(
                "cutoff",
                "or_limit",
                f"#{nid} chạm giới hạn độ sâu max_depth = {self.max_depth} → return failure.",
                False,
                nid,
                path_len=len(path),
                local_vars={"node": f"#{nid}", "len(path)": len(path), "max_depth": self.max_depth},
            )
            self.stack.pop()
            self.rec.explored_order.append(nid)
            return None

        self.metrics["expanded"] += 1
        if self.nodes[nid]["expanded_step"] is None:
            self.nodes[nid]["expanded_step"] = len(self.steps) - 1
        new_path = path | {node.state}
        new_path_ids = path_ids + [nid]

        for action in self.puzzle.get_moves(node.state):
            outcomes_states = self.results_of(node.state, action)
            and_node = self._register(
                node.state,
                node,
                action,
                node.depth + 1,
                node_kind="and",
                outcome_total=len(outcomes_states),
            )
            aid = and_node.node_id
            self._record(
                "ao_try_action",
                "or_for",
                f"Tại #{nid} thử hành động '{action}' → tạo nút AND #{aid} ({len(outcomes_states)} kết quả có thể).",
                False,
                nid,
                candidate_id=aid,
                path_len=len(new_path),
                local_vars={"OR": f"#{nid}", "action": action, "kết_quả": len(outcomes_states)},
            )
            plan = self._and_search(and_node, action, outcomes_states, new_path, new_path_ids)
            if plan is not None:
                plan["state_id"] = nid
                self.nodes[nid]["ao_status"] = "solved"
                self.nodes[nid]["resolved_step"] = len(self.steps)
                self._record(
                    "ao_or_solved",
                    "or_ok",
                    f"Hành động '{action}' tại #{nid} GIẢI ĐƯỢC mọi nhánh kết quả → return [{action}, plan]!",
                    True,
                    nid,
                    candidate_id=aid,
                    path_len=len(path),
                    local_vars={"OR": f"#{nid}", "action": action, "ok": True},
                )
                self.stack.pop()
                self.rec.explored_order.append(nid)
                return plan

        self.nodes[nid]["ao_status"] = "failed"
        self.nodes[nid]["resolved_step"] = len(self.steps)
        self._record(
            "ao_or_fail",
            "or_fail",
            f"Mọi hành động từ #{nid} đều thất bại → return failure.",
            False,
            nid,
            path_len=len(path),
            local_vars={"OR": f"#{nid}", "result": "failure"},
        )
        self.stack.pop()
        self.rec.explored_order.append(nid)
        return None

    def _and_search(
        self,
        and_node: Node,
        action: str,
        states: list[Any],
        path: set[Any],
        path_ids: list[int],
    ) -> dict[str, Any] | None:
        aid = and_node.node_id
        self.stack.append({"id": aid, "node_kind": "and", "label": f"AND '{action}' #{aid}"})
        outcome_nodes = [
            self._register(
                s,
                and_node,
                action,
                and_node.depth + 1,
                node_kind="or",
                outcome_index=idx,
                outcome_total=len(states),
            )
            for idx, s in enumerate(states, start=1)
        ]
        outcome_meta = [{"id": n.node_id, "state": self.domain.state_to_json(n.state), "status": "pending"} for n in outcome_nodes]
        self._record(
            "ao_and_call",
            "and_def",
            f"Gọi AND_Search('{action}', {len(states)} trạng thái) — phải giải ĐỦ tất cả.",
            False,
            aid,
            outcomes=outcome_meta,
            path_len=len(path),
            local_vars={"AND": f"#{aid}", "action": action, "branches": len(states)},
        )

        branches: list[dict[str, Any]] = []
        for idx, (child_node, meta) in enumerate(zip(outcome_nodes, outcome_meta), start=1):
            self._record(
                "ao_and_branch",
                "and_for",
                f"Xét nhánh kết quả {idx}/{len(outcome_nodes)} (#{child_node.node_id}) của nút AND '{action}'.",
                False,
                aid,
                candidate_id=child_node.node_id,
                outcomes=outcome_meta,
                path_len=len(path),
                local_vars={"AND": f"#{aid}", "nhánh": f"{idx}/{len(outcome_nodes)}", "state": f"#{child_node.node_id}"},
            )
            sub_plan = self._or_search(child_node, path, path_ids)
            if sub_plan is None:
                meta["status"] = "failed"
                self.nodes[aid]["ao_status"] = "failed"
                self.nodes[aid]["resolved_step"] = len(self.steps)
                self._record(
                    "ao_and_fail",
                    "and_fail",
                    f"Nhánh #{child_node.node_id} thất bại → toàn bộ nút AND '{action}' (#{aid}) trả về failure!",
                    True,
                    aid,
                    candidate_id=child_node.node_id,
                    outcomes=outcome_meta,
                    path_len=len(path),
                    local_vars={"AND": f"#{aid}", "failed_branch": f"#{child_node.node_id}"},
                )
                self.stack.pop()
                self.rec.explored_order.append(aid)
                return None
            meta["status"] = "solved"
            branches.append(
                {
                    "state": self.domain.state_to_json(child_node.state),
                    "node_id": child_node.node_id,
                    "plan": sub_plan,
                }
            )

        self.nodes[aid]["ao_status"] = "solved"
        self.nodes[aid]["resolved_step"] = len(self.steps)
        self._record(
            "ao_and_solved",
            "and_ok",
            f"Tất cả {len(branches)} nhánh của nút AND '{action}' (#{aid}) đều đã giải được!",
            False,
            aid,
            outcomes=outcome_meta,
            path_len=len(path),
            local_vars={"AND": f"#{aid}", "branches_solved": len(branches)},
        )
        self.stack.pop()
        self.rec.explored_order.append(aid)
        return {
            "type": "action",
            "action": action,
            "node_id": aid,
            "branches": branches,
        }


def and_or_trace(
    domain: Domain,
    *,
    max_depth: int,
    max_nodes: int,
) -> dict[str, Any]:
    source_lines = and_or_lines()
    search = AndOrSearchTrace(domain, max_depth=max_depth, max_nodes=max_nodes, source_lines=source_lines)
    search.run()
    plan_depth = _plan_depth(search.plan) if search.plan is not None else None
    result = build_result(
        domain=domain,
        algorithm="and_or",
        status=search.status,
        graph_search=True,
        early_goal_test=False,
        max_nodes=max_nodes,
        source_lines=source_lines,
        nodes=search.nodes,
        steps=search.steps,
        solution_ids=search.solution_ids,
        extra={
            "and_or": True,
            "nondeterministic": search.nondeterministic,
            "depth_limit": max_depth,
            "conditional_plan": search.plan,
            "plan_depth": plan_depth,
        },
    )
    if plan_depth is not None:
        result["summary"]["solution_length"] = plan_depth
    return result
