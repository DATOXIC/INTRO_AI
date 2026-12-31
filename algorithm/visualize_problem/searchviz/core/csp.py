"""CSP tracer theo giáo trình Russell & Norvig (Chapter 6): Backtracking, Forward Checking, AC-3 (MAC).

Ghi vết từng bước gán biến, xung đột, cắt tỉa miền giá trị, hàng đợi cung AC-3, rỗng miền (domain wipeout),
và quay lui + khôi phục miền.
"""

from __future__ import annotations

from collections import deque
from typing import Any

from .informed import _Halt, pack_lines
from .models import MAX_TRACE_ELEMENTS, Domain
from .recorder import build_result


def csp_lines(algorithm: str) -> list[dict[str, Any]]:
    if algorithm == "csp_bt":
        spec = [
            ("def", "def Backtracking_Search(csp):", 0),
            ("goal", "if len(assignment) == len(csp.variables): return assignment", 1),
            ("select", "var = select_unassigned_variable(assignment, csp)", 1),
            ("for", "for value in csp.choices(var):", 1),
            ("conflict", "if nconflicts(var, value, assignment) == 0:", 2),
            ("assign", "assign(var, value, assignment)", 3),
            ("recurse", "result = backtrack(assignment); if result: return result", 3),
            ("unassign", "restore(removals)  # gỡ giá trị vừa thử, thử giá trị kế", 2),
            ("backtrack", "unassign(var); nbacktracks += 1  # hết giá trị: quay lui", 1),
            ("fail", "return None", 1),
        ]
    elif algorithm == "csp_fc":
        spec = [
            ("def", "def Backtracking_FC(csp):", 0),
            ("goal", "if len(assignment) == len(csp.variables): return assignment", 1),
            ("select", "var = select_unassigned_variable(assignment, csp)", 1),
            ("for", "for value in csp.choices(var):", 1),
            ("conflict", "if nconflicts(var, value, assignment) == 0:", 2),
            ("assign", "assign(var, value); removals = suppose(var, value)", 3),
            ("fc_prune", "for B in neighbors[var]: prune incompatible b in D[B]", 3),
            ("fc_wipeout", "if D[B] is empty: restore(removals)  # quay lui sớm", 3),
            ("recurse", "result = backtrack(assignment); if result: return result", 3),
            ("restore", "restore(removals)  # gỡ giá trị vừa thử, thử giá trị kế", 2),
            ("backtrack", "unassign(var); nbacktracks += 1  # hết giá trị: quay lui", 1),
            ("fail", "return None", 1),
        ]
    elif algorithm == "csp_ac3":
        spec = [
            ("def", "def AC3_then_Backtracking(csp):", 0),
            ("ac3_pop", "while queue: (Xi, Xj) = queue.popleft()  # tiền xử lý AC-3", 1),
            ("ac3_revise", "if revise(Xi, Xj): prune unsupported values in D[Xi]", 2),
            ("ac3_wipeout", "if D[Xi] is empty: return None  # vô nghiệm sớm", 2),
            ("goal", "if len(assignment) == len(csp.variables): return assignment", 1),
            ("select", "var = select_unassigned_variable(assignment, csp)", 1),
            ("for", "for value in csp.choices(var):", 1),
            ("conflict", "if nconflicts(var, value, assignment) == 0:", 2),
            ("assign", "assign(var, value, assignment)", 3),
            ("recurse", "result = backtrack(assignment); if result: return result", 3),
            ("unassign", "restore(removals)  # gỡ giá trị vừa thử, thử giá trị kế", 2),
            ("backtrack", "unassign(var); nbacktracks += 1  # hết giá trị: quay lui", 1),
            ("fail", "return None", 1),
        ]
    else:  # csp_mac
        spec = [
            ("def", "def Backtracking_MAC(csp):  # AC-3 khi Backtrack", 0),
            ("goal", "if len(assignment) == len(csp.variables): return assignment", 1),
            ("select", "var = select_unassigned_variable(assignment, csp)", 1),
            ("for", "for value in csp.choices(var):", 1),
            ("conflict", "if nconflicts(var, value, assignment) == 0:", 2),
            ("assign", "assign(var, value); removals = suppose(var, value)", 3),
            ("ac3_pop", "while queue: (Xi, Xj) = queue.popleft()", 3),
            ("ac3_revise", "if revise(Xi, Xj): prune unsupported values in D[Xi]", 4),
            ("ac3_wipeout", "if D[Xi] is empty: return False  # rỗng miền", 4),
            ("recurse", "result = backtrack(assignment); if result: return result", 3),
            ("restore", "restore(removals)  # gỡ giá trị vừa thử, thử giá trị kế", 2),
            ("backtrack", "unassign(var); nbacktracks += 1  # hết giá trị: quay lui", 1),
            ("fail", "return None", 1),
        ]
    return pack_lines(spec)


class CspTrace:
    """Ghi vết từng bước cho CSP (Backtracking, Forward Checking, MAC/AC-3)."""

    def __init__(
        self,
        domain: Domain,
        algorithm: str,
        *,
        var_order: str = "static",
        max_nodes: int = 300,
    ) -> None:
        if not domain.csp_spec:
            raise ValueError("Bài toán hiện tại không có đặc tả CSP (chỉ hỗ trợ Map Coloring).")
        self.domain = domain
        self.spec = domain.csp_spec
        self.algorithm = algorithm
        self.var_order = var_order
        self.max_nodes = max_nodes
        self.variables: list[str] = list(self.spec["variables"])
        self.orig_domains: dict[str, list[str]] = {v: list(self.spec["domains"][v]) for v in self.variables}
        self.curr_domains: dict[str, list[str]] = {v: list(self.spec["domains"][v]) for v in self.variables}
        self.neighbors: dict[str, list[str]] = {v: list(self.spec["neighbors"][v]) for v in self.variables}
        self.constraints = self.spec["constraints"]
        self.fixed: dict[str, str] = dict(self.spec.get("fixed") or {})

        self.source_lines = csp_lines(algorithm)
        self.tag_to_line = {item["tag"]: item["line"] for item in self.source_lines}
        self.nodes: list[dict[str, Any]] = []
        self.steps: list[dict[str, Any]] = []
        self.stack: list[int] = []
        self.explored_order: list[int] = []
        self.macro_counter = 0
        self.budget_used = 0
        self.status = "failure"
        self.solution_ids: list[int] | None = None
        self.final_assignment: dict[str, str] | None = None
        self.metrics: dict[str, int] = {
            "expanded": 0,
            "generated": 0,
            "skipped_explored": 0,
            "skipped_frontier": 0,
            "skipped_stale": 0,
            "replaced": 0,
            "max_frontier_size": 0,
            "current_depth": 0,
            "assigns": 0,
            "backtracks": 0,
            "checks": 0,
            "pruned": 0,
        }

    def _state_json(self, assignment: dict[str, str]) -> dict[str, Any]:
        return {
            "kind": "csp",
            "assignment": dict(assignment),
            "assigned_count": len(assignment),
            "total_vars": len(self.variables),
            "palette": self.spec["palette"],
        }

    def _register(
        self,
        assignment: dict[str, str],
        parent_id: int | None,
        action: str | None,
        depth: int,
        *,
        is_duplicate: bool = False,
        duplicate_reason: str | None = None,
    ) -> int:
        nid = len(self.nodes)
        rec = {
            "id": nid,
            "state": self._state_json(assignment),
            "parent_id": parent_id,
            "action": action,
            "depth": depth,
            "path_cost": depth,
            "step_cost": 1 if parent_id is not None else 0,
            "actions": [],
            "changed": [],
            "is_duplicate": is_duplicate,
            "duplicate_of": None,
            "duplicate_reason": duplicate_reason,
            "created_step": len(self.steps),
            "resolved_step": None,
            "expanded_step": None,
            "replaces": None,
            "superseded_by": None,
            "superseded_step": None,
            "discarded_step": None,
        }
        self.nodes.append(rec)
        self.metrics["generated"] += 1
        return nid

    def _panel(
        self,
        assignment: dict[str, str],
        *,
        active_var: str | None = None,
        active_val: str | None = None,
        active_arc: tuple[str, str] | None = None,
        conflict_edge: tuple[str, str] | None = None,
        wipeout_var: str | None = None,
        pruned_now: dict[str, str] | None = None,
        arc_queue: list[tuple[str, str]] | None = None,
    ) -> dict[str, Any]:
        return {
            "assignment": dict(assignment),
            "domains": {v: list(self.curr_domains[v]) for v in self.variables},
            "original_domains": {v: list(self.orig_domains[v]) for v in self.variables},
            "active_var": active_var,
            "active_val": active_val,
            "active_arc": list(active_arc) if active_arc else None,
            "conflict_edge": list(conflict_edge) if conflict_edge else None,
            "wipeout_var": wipeout_var,
            "pruned_now": pruned_now,
            "arc_queue": [[a, b] for a, b in (arc_queue or [])[:18]],
            "arc_queue_total": len(arc_queue) if arc_queue is not None else 0,
            "stats": {
                "assigns": self.metrics["assigns"],
                "backtracks": self.metrics["backtracks"],
                "checks": self.metrics["checks"],
                "pruned": self.metrics["pruned"],
            },
        }

    def _record(
        self,
        event_type: str,
        code_tag: str,
        message: str,
        is_macro: bool,
        cur_id: int | None,
        assignment: dict[str, str],
        *,
        candidate_id: int | None = None,
        solution_ids: list[int] | None = None,
        local_vars: dict[str, Any] | None = None,
        active_var: str | None = None,
        active_val: str | None = None,
        active_arc: tuple[str, str] | None = None,
        conflict_edge: tuple[str, str] | None = None,
        wipeout_var: str | None = None,
        pruned_now: dict[str, str] | None = None,
        arc_queue: list[tuple[str, str]] | None = None,
    ) -> None:
        if is_macro:
            self.macro_counter += 1
        self.metrics["max_frontier_size"] = max(self.metrics["max_frontier_size"], len(self.stack))
        self.budget_used += len(self.stack) + len(self.explored_order) + 2
        if self.budget_used > MAX_TRACE_ELEMENTS:
            raise _Halt("Dữ liệu vết CSP vượt giới hạn an toàn trình duyệt.")
        self.steps.append(
            {
                "index": len(self.steps),
                "macro_index": self.macro_counter,
                "is_macro": is_macro,
                "event_type": event_type,
                "code_tag": code_tag,
                "line": self.tag_to_line.get(code_tag, 1),
                "cur_id": cur_id,
                "candidate_id": candidate_id,
                "collision_id": None,
                "frontier_ids": list(self.stack),
                "explored_ids": list(self.explored_order),
                "solution_ids": solution_ids,
                "vars": local_vars or {},
                "message": message,
                "metrics": {
                    **self.metrics,
                    "frontier_size": len(self.stack),
                    "explored_size": len(self.explored_order),
                },
                "csp_panel": self._panel(
                    assignment,
                    active_var=active_var,
                    active_val=active_val,
                    active_arc=active_arc,
                    conflict_edge=conflict_edge,
                    wipeout_var=wipeout_var,
                    pruned_now=pruned_now,
                    arc_queue=arc_queue,
                ),
            }
        )

    def _select_var(self, assignment: dict[str, str]) -> str:
        unassigned = [v for v in self.variables if v not in assignment]
        if self.var_order == "mrv":
            return min(unassigned, key=lambda v: (len(self.curr_domains[v]), -len(self.neighbors[v])))
        return unassigned[0]

    def _find_conflict(self, var: str, val: str, assignment: dict[str, str]) -> str | None:
        """Như ``nconflicts`` trong notebook: kiểm tra *mọi* hàng xóm đã gán, trả về hàng xóm xung đột đầu tiên."""
        first: str | None = None
        for nb in self.neighbors[var]:
            if nb in assignment:
                self.metrics["checks"] += 1
                if not self.constraints(var, val, nb, assignment[nb]) and first is None:
                    first = nb
        return first

    def _suppose(self, var: str, val: str) -> list[tuple[str, str]]:
        removals = [(var, a) for a in self.curr_domains[var] if a != val]
        self.curr_domains[var] = [val]
        return removals

    def _restore(self, removals: list[tuple[str, str]]) -> None:
        for v, val in removals:
            if val not in self.curr_domains[v]:
                self.curr_domains[v].append(val)

    def _forward_check(
        self,
        var: str,
        val: str,
        assignment: dict[str, str],
        removals: list[tuple[str, str]],
        cur_id: int,
    ) -> bool:
        for nb in self.neighbors[var]:
            if nb in assignment:
                continue
            for b in self.curr_domains[nb][:]:
                self.metrics["checks"] += 1
                if not self.constraints(var, val, nb, b):
                    self.curr_domains[nb].remove(b)
                    removals.append((nb, b))
                    self.metrics["pruned"] += 1
                    self._record(
                        "csp_prune",
                        "fc_prune",
                        f"Forward Checking: vì {var}={val}, loại màu '{b}' khỏi miền của {nb} (còn {len(self.curr_domains[nb])}).",
                        False,
                        cur_id,
                        assignment,
                        local_vars={"var": var, "neighbor": nb, "pruned": b},
                        active_var=var,
                        active_val=val,
                        active_arc=(nb, var),
                        pruned_now={"var": nb, "val": b},
                    )
            if not self.curr_domains[nb]:
                self._record(
                    "csp_wipeout",
                    "fc_wipeout",
                    f"Rỗng miền (Domain Wipeout)! {nb} không còn màu hợp lệ → quay lui sớm.",
                    True,
                    cur_id,
                    assignment,
                    local_vars={"wipeout": nb},
                    active_var=var,
                    active_val=val,
                    wipeout_var=nb,
                )
                return False
        return True

    def _ac3_queue(
        self,
        initial_arcs: list[tuple[str, str]],
        assignment: dict[str, str],
        removals: list[tuple[str, str]] | None,
        cur_id: int,
    ) -> bool:
        queue: deque[tuple[str, str]] = deque(initial_arcs)
        while queue:
            xi, xj = queue.popleft()
            self._record(
                "csp_arc",
                "ac3_pop",
                f"AC-3 xét cung ({xi} → {xj}) (còn {len(queue)} cung trong hàng đợi).",
                False,
                cur_id,
                assignment,
                local_vars={"arc": f"{xi}→{xj}", "queue": len(queue)},
                active_var=xi,
                active_arc=(xi, xj),
                arc_queue=list(queue),
            )
            revised = False
            for x in self.curr_domains[xi][:]:
                supported = False
                for y in self.curr_domains[xj]:
                    self.metrics["checks"] += 1
                    if self.constraints(xi, x, xj, y):
                        supported = True
                        break
                if not supported:
                    self.curr_domains[xi].remove(x)
                    if removals is not None:
                        removals.append((xi, x))
                    self.metrics["pruned"] += 1
                    revised = True
                    self._record(
                        "csp_prune",
                        "ac3_revise",
                        f"AC-3 REVISE({xi}, {xj}): màu '{x}' của {xi} không có giá trị hỗ trợ ở {xj} → loại bỏ!",
                        False,
                        cur_id,
                        assignment,
                        local_vars={"Xi": xi, "Xj": xj, "pruned": x},
                        active_var=xi,
                        active_arc=(xi, xj),
                        pruned_now={"var": xi, "val": x},
                        arc_queue=list(queue),
                    )
            if revised:
                if not self.curr_domains[xi]:
                    self._record(
                        "csp_wipeout",
                        "ac3_wipeout",
                        f"AC-3 phát hiện rỗng miền tại {xi} (D[{xi}] = ∅) → cắt nhánh ngay!",
                        True,
                        cur_id,
                        assignment,
                        local_vars={"wipeout": xi},
                        active_var=xi,
                        active_arc=(xi, xj),
                        wipeout_var=xi,
                        arc_queue=list(queue),
                    )
                    return False
                for xk in self.neighbors[xi]:
                    if xk != xj:
                        queue.append((xk, xi))
        return True

    def _mac(
        self,
        var: str,
        val: str,
        assignment: dict[str, str],
        removals: list[tuple[str, str]],
        cur_id: int,
    ) -> bool:
        arcs = [(nb, var) for nb in self.neighbors[var] if nb not in assignment]
        return self._ac3_queue(arcs, assignment, removals, cur_id)

    def _path_ids(self, nid: int) -> list[int]:
        ids: list[int] = []
        cur: int | None = nid
        while cur is not None:
            ids.append(cur)
            cur = self.nodes[cur]["parent_id"]
        return ids[::-1]

    def run(self) -> None:
        assignment: dict[str, str] = {}
        for v, val in self.fixed.items():
            assignment[v] = val
            self.curr_domains[v] = [val]
        root_id = self._register(assignment, None, None, 0)
        self.stack.append(root_id)
        self._record(
            "init_root",
            "def",
            f"Bắt đầu giải CSP ({len(self.variables)} vùng, {len(self.orig_domains[self.variables[0]])} màu).",
            True,
            root_id,
            assignment,
            local_vars={"vars": len(self.variables), "order": self.var_order.upper()},
        )

        try:
            sol_nid = None
            pre_ok = True
            if self.algorithm == "csp_ac3":
                all_arcs = [(xi, xj) for xi in self.variables for xj in self.neighbors[xi]]
                pre_ok = self._ac3_queue(all_arcs, assignment, None, root_id)
            if pre_ok:
                sol_nid = self._backtrack(assignment, root_id, 0)
        except _Halt as exc:
            self.status = "limit_reached"
            self._record("limit_reached", "fail", str(exc), True, root_id, assignment)
            return

        if sol_nid is not None:
            self.status = "solved"
            self.solution_ids = self._path_ids(sol_nid)
            self.final_assignment = dict(self.nodes[sol_nid]["state"]["assignment"])
            self._record(
                "goal_late",
                "goal",
                f"Đã tô màu hợp lệ toàn bộ {len(self.variables)} vùng ({self.metrics['assigns']} phép gán, {self.metrics['backtracks']} lần quay lui)!",
                True,
                sol_nid,
                self.final_assignment,
                solution_ids=self.solution_ids,
                local_vars={"assigns": self.metrics["assigns"], "backtracks": self.metrics["backtracks"]},
            )
        else:
            self.status = "failure"
            self._record(
                "failure",
                "fail",
                f"Vô nghiệm! Không thể tô màu bản đồ ({self.metrics['assigns']} phép gán, {self.metrics['backtracks']} lần quay lui).",
                True,
                root_id,
                assignment,
                local_vars={"assigns": self.metrics["assigns"], "backtracks": self.metrics["backtracks"]},
            )

    def _backtrack(self, assignment: dict[str, str], cur_id: int, depth: int) -> int | None:
        if len(assignment) == len(self.variables):
            return cur_id

        self.metrics["expanded"] += 1
        self.metrics["current_depth"] = depth
        self.nodes[cur_id]["expanded_step"] = len(self.steps)
        if self.metrics["expanded"] > self.max_nodes:
            raise _Halt(f"Đạt giới hạn an toàn {self.max_nodes} nút mở rộng.")

        var = self._select_var(assignment)
        choices = list(self.curr_domains[var])
        self._record(
            "csp_select",
            "select",
            f"Chọn biến chưa gán '{var}' (miền còn {len(choices)} màu: {', '.join(choices) if choices else '∅'}).",
            True,
            cur_id,
            assignment,
            local_vars={"var": var, "|D|": len(choices)},
            active_var=var,
        )

        for val in choices:
            conflict_nb = self._find_conflict(var, val, assignment)
            if conflict_nb is not None:
                self._record(
                    "csp_conflict",
                    "conflict",
                    f"Thử {var} = {val} → XUNG ĐỘT với {conflict_nb} = {assignment[conflict_nb]}!",
                    False,
                    cur_id,
                    assignment,
                    local_vars={"var": var, "val": val, "conflict": conflict_nb},
                    active_var=var,
                    active_val=val,
                    conflict_edge=(var, conflict_nb),
                )
                continue

            assignment[var] = val
            self.metrics["assigns"] += 1
            cid = self._register(assignment, cur_id, f"{var}={val}", depth + 1)
            self.stack.append(cid)
            removals = self._suppose(var, val)  # notebook luôn gọi suppose(), kể cả khi không suy diễn
            self._record(
                "csp_assign",
                "assign",
                f"Gán {var} = {val} (hợp lệ, nút #{cid}).",
                True,
                cid,
                assignment,
                candidate_id=cid,
                local_vars={"var": var, "val": val, "assigns": self.metrics["assigns"]},
                active_var=var,
                active_val=val,
            )

            ok = True
            if self.algorithm == "csp_fc":
                ok = self._forward_check(var, val, assignment, removals, cid)
            elif self.algorithm == "csp_mac":
                ok = self._mac(var, val, assignment, removals, cid)

            if ok:
                res = self._backtrack(assignment, cid, depth + 1)
                if res is not None:
                    return res

            del assignment[var]
            if removals:
                self._restore(removals)
            self.stack.pop()
            self.explored_order.append(cid)
            self.nodes[cid]["resolved_step"] = len(self.steps)
            self._record(
                "csp_undo",
                "unassign" if self.algorithm in ("csp_bt", "csp_ac3") else "restore",
                f"Gỡ {var} = {val} (#{cid})" + (" & khôi phục miền đã cắt." if self.algorithm in ("csp_fc", "csp_mac") else ", thử giá trị kế."),
                True,
                cur_id,
                assignment,
                candidate_id=cid,
                local_vars={"unassign": var, "val": val},
                active_var=var,
            )

        # Hết giá trị cho biến này: đây mới là một lần quay lui (nbacktracks trong notebook)
        self.metrics["backtracks"] += 1
        self._record(
            "csp_backtrack",
            "backtrack",
            f"'{var}' đã thử hết giá trị mà không hoàn tất được → quay lui (lần {self.metrics['backtracks']}).",
            True,
            cur_id,
            assignment,
            local_vars={"var": var, "backtracks": self.metrics["backtracks"]},
            active_var=var,
        )
        return None


def csp_trace(
    domain: Domain,
    *,
    algorithm: str,
    var_order: str = "static",
    max_nodes: int = 300,
) -> dict[str, Any]:
    tracer = CspTrace(domain, algorithm, var_order=var_order, max_nodes=max_nodes)
    tracer.run()
    spec = domain.csp_spec or {}
    return build_result(
        domain=domain,
        algorithm=algorithm,
        status=tracer.status,
        graph_search=True,
        early_goal_test=False,
        max_nodes=max_nodes,
        source_lines=tracer.source_lines,
        nodes=tracer.nodes,
        steps=tracer.steps,
        solution_ids=tracer.solution_ids,
        extra={
            "csp": True,
            "csp_var_order": var_order,
            "csp_map": {
                "variables": spec.get("variables", []),
                "labels": spec.get("labels", {}),
                "positions": spec.get("positions", {}),
                "edges": spec.get("edges", []),
                "palette": spec.get("palette", {}),
                "colors": spec.get("colors", []),
                "title": spec.get("title", "Map Coloring"),
            },
            "csp_stats": {
                "assigns": tracer.metrics["assigns"],
                "backtracks": tracer.metrics["backtracks"],
                "checks": tracer.metrics["checks"],
                "pruned": tracer.metrics["pruned"],
            },
        },
    )
