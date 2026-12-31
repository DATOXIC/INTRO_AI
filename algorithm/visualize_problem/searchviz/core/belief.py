"""Sensorless & Partial-Observable belief-state search tracer (BUOI12, AIMA Ch. 4.4).

Ghi vết chi tiết cho 4 thuật toán:
  - ``sensorless_bfs``: BFS trên tập niềm tin (belief state) — tìm chuỗi hành động chắc chắn đạt đích.
  - ``sensorless_dfs``: DFS trên tập niềm tin kèm ``best_depth`` và giới hạn ``max_depth``.
  - ``po_dfs``: Partial-Observable DFS (AND-OR đệ quy trên belief state, có cảm biến).
  - ``po_bfs``: Partial-Observable BFS (mở rộng theo lớp + lan truyền ngược lời giải).

Mỗi nút lưu trạng thái dưới dạng JSON đặc trưng:
  ``{"kind": "belief", "states": [...], "labels": [...], "count": k, "goal_count": g, "percept": str|None}``
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Any

from .algorithms import BeliefProblem, belief_actions, is_goal_belief, is_goal_state, percept_groups, po_results, predict_belief
from .informed import _Halt, pack_lines
from .models import MAX_TRACE_ELEMENTS, Domain, Move
from .recorder import build_result


def belief_lines(algorithm: str) -> list[dict[str, Any]]:
    if algorithm == "sensorless_bfs":
        spec = [
            ("def", "def Sensorless_BFS(problem):", 0),
            ("init", "frontier = deque([Node(b0)]); explored = {b0}", 1),
            ("while", "while frontier:", 1),
            ("pop", "cur = frontier.popleft()", 2),
            ("goal", "if is_goal_belief(cur.belief): return path(cur)", 2),
            ("for", "for action in belief_actions(cur.belief):", 2),
            ("predict", "nxt = PREDICT(cur.belief, action)", 3),
            ("check", "if nxt not in explored:", 3),
            ("push", "explored.add(nxt); frontier.append(Node(nxt))", 4),
            ("fail", "return None", 1),
        ]
    elif algorithm == "sensorless_dfs":
        spec = [
            ("def", "def Sensorless_DFS(problem, max_depth):", 0),
            ("init", "frontier = [Node(b0)]; best_depth = {b0: 0}", 1),
            ("while", "while frontier:", 1),
            ("pop", "cur = frontier.pop()", 2),
            ("goal", "if is_goal_belief(cur.belief): return path(cur)", 2),
            ("limit", "if cur.depth >= max_depth: continue", 2),
            ("for", "for action in reversed(belief_actions(cur.belief)):", 2),
            ("predict", "nxt = PREDICT(cur.belief, action)", 3),
            ("check", "if nxt not in best_depth or d < best_depth[nxt]:", 3),
            ("push", "best_depth[nxt] = d; frontier.append(Node(nxt))", 4),
            ("fail", "return None", 1),
        ]
    elif algorithm == "po_dfs":
        spec = [
            ("def", "def Partial_Observable_DFS(problem, max_depth):", 0),
            ("init", "init_groups = group_by_percept(initial_belief)", 1),
            ("or_def", "def OR_Search(belief, path):", 0),
            ("or_goal", "if is_goal_belief(belief): return []", 1),
            ("or_cycle", "if belief in path: return failure", 1),
            ("or_limit", "if len(path) >= max_depth: return failure", 1),
            ("or_for", "for action in belief_actions(belief):", 1),
            ("or_and", "outcomes = po_results(belief, action)  # PREDICT + PERCEPT", 2),
            ("and_call", "plan = AND_Search(outcomes, path ∪ {belief})", 2),
            ("or_ok", "if plan != failure: return [action, plan]", 2),
            ("or_fail", "return failure", 1),
            ("and_def", "def AND_Search(outcomes, path):", 0),
            ("and_for", "for percept, nb in outcomes:", 1),
            ("and_or", "plan[percept] = OR_Search(nb, path)", 2),
            ("and_fail", "if plan[percept] == failure: return failure", 2),
            ("and_ok", "return {percept: plan[percept]}", 1),
        ]
    else:  # po_bfs
        spec = [
            ("def", "def Partial_Observable_BFS(problem, max_depth):", 0),
            ("init", "frontier = deque(init_groups); visited = set(init)", 1),
            ("while", "while frontier:", 1),
            ("pop", "cur, depth = frontier.popleft()", 2),
            ("skip_solved", "if cur in solved: continue", 2),
            ("goal", "if is_goal_belief(cur): solved[cur] = []; propagate(cur)", 2),
            ("limit", "if depth >= max_depth: continue", 2),
            ("for", "for action in belief_actions(cur):", 2),
            ("outcomes", "outcomes = po_results(cur, action)  # PREDICT + PERCEPT", 3),
            ("push", "register dependents & push unseen nb to frontier", 3),
            ("solved_act", "if all(nb in solved): solved[cur] = plan; propagate(cur)", 3),
            ("fail", "return solved.get(start_belief)", 1),
        ]
    return pack_lines(spec)


def _format_state_fallback(state: Any) -> str:
    return repr(state)


def _format_percept_fallback(percept: Any) -> str:
    return "không cảm biến" if percept is None else repr(percept)


def _make_problem(domain: Domain) -> BeliefProblem:
    init_states = domain.initial_belief if domain.initial_belief is not None else (domain.start_state,)
    get_moves = domain.belief_get_moves or domain.get_moves
    apply_move = domain.belief_apply_move or domain.apply_move
    return BeliefProblem(
        initial_belief=init_states,
        target_state=domain.goal,
        get_moves=get_moves,
        apply_move=apply_move,
        percept_fn=domain.percept_fn,
    )


def _belief_json(
    domain: Domain,
    problem: BeliefProblem,
    belief: frozenset[Any],
    *,
    percept_text: str | None = None,
) -> dict[str, Any]:
    ordered = sorted(belief)
    label_fn = domain.belief_state_label or _format_state_fallback
    goal_flags = [is_goal_state(problem, s) for s in ordered]
    return {
        "kind": "belief",
        "states": [domain.state_to_json(s) for s in ordered],
        "labels": [label_fn(s) for s in ordered],
        "goal_flags": goal_flags,
        "count": len(ordered),
        "goal_count": sum(1 for g in goal_flags if g),
        "percept": percept_text,
    }


def _transition_rows(
    domain: Domain,
    problem: BeliefProblem,
    belief: frozenset[Any],
    action: Move,
) -> list[dict[str, Any]]:
    label_fn = domain.belief_state_label or _format_state_fallback
    p_fn = domain.percept_fn
    p_lbl = domain.percept_label or _format_percept_fallback
    ordered = sorted(belief)
    targets: list[Any] = [problem.apply_move(s, action) for s in ordered]
    counts: dict[Any, int] = defaultdict(int)
    for t in targets:
        counts[t] += 1
    rows: list[dict[str, Any]] = []
    for i, (src, dst) in enumerate(zip(ordered, targets)):
        if dst == src:
            status = "wall"
        elif counts[dst] > 1:
            status = "merged"
        elif is_goal_state(problem, dst):
            status = "goal"
        else:
            status = "moved"
        rows.append(
            {
                "from_idx": i,
                "from_label": label_fn(src),
                "from_state": domain.state_to_json(src),
                "to_label": label_fn(dst),
                "to_state": domain.state_to_json(dst),
                "status": status,
                "merged_count": counts[dst],
                "is_goal": is_goal_state(problem, dst),
                "percept": p_lbl(p_fn(dst)) if p_fn is not None else None,
            }
        )
    return rows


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
    ids: list[int] = []
    if plan.get("state_id") is not None:
        ids.append(plan["state_id"])
    if plan.get("node_id") is not None:
        ids.append(plan["node_id"])
    for b in plan.get("branches", []):
        ids.extend(_plan_node_ids(b["plan"]))
    return list(dict.fromkeys(ids))


class _BaseBeliefTrace:
    def __init__(self, domain: Domain, algorithm: str, max_depth: int, max_nodes: int) -> None:
        self.domain = domain
        self.problem = _make_problem(domain)
        self.algorithm = algorithm
        self.max_depth = max_depth
        self.max_nodes = max_nodes
        self.source_lines = belief_lines(algorithm)
        self.tag_to_line = {item["tag"]: item["line"] for item in self.source_lines}
        self.nodes: list[dict[str, Any]] = []
        self.steps: list[dict[str, Any]] = []
        self.explored_order: list[int] = []
        self.macro_counter = 0
        self.budget_used = 0
        self.status = "failure"
        self.solution_ids: list[int] | None = None
        self.metrics: dict[str, int] = {
            "expanded": 0,
            "generated": 0,
            "skipped_explored": 0,
            "skipped_frontier": 0,
            "skipped_stale": 0,
            "replaced": 0,
            "max_frontier_size": 0,
            "current_depth": 0,
            "min_belief_size": len(self.problem.initial_belief),
            "initial_belief_size": len(self.problem.initial_belief),
            "propagations": 0,
        }

    def _percept_text(self, percept: Any) -> str:
        fn = self.domain.percept_label or _format_percept_fallback
        return fn(percept)

    def _register_belief(
        self,
        belief: frozenset[Any],
        parent_id: int | None,
        action: Move | None,
        depth: int,
        *,
        node_kind: str = "belief",
        percept_text: str | None = None,
        is_duplicate: bool = False,
        duplicate_of: int | None = None,
        duplicate_reason: str | None = None,
        ao_status: str | None = None,
    ) -> int:
        nid = len(self.nodes)
        actions = belief_actions(self.problem, belief) if node_kind in ("belief", "or") else []
        rec: dict[str, Any] = {
            "id": nid,
            "state": _belief_json(self.domain, self.problem, belief, percept_text=percept_text),
            "parent_id": parent_id,
            "action": action,
            "depth": depth,
            "path_cost": depth,
            "step_cost": 1 if parent_id is not None and node_kind in ("belief", "and") else 0,
            "actions": actions,
            "changed": [],
            "node_kind": node_kind,
            "belief_size": len(belief),
            "percept_text": percept_text,
            "ao_status": ao_status,
            "is_duplicate": is_duplicate,
            "duplicate_of": duplicate_of,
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
        if belief:
            self.metrics["min_belief_size"] = min(self.metrics["min_belief_size"], len(belief))
        return nid

    def _record(
        self,
        event_type: str,
        code_tag: str,
        message: str,
        is_macro: bool,
        cur_id: int | None,
        frontier_ids: list[int],
        *,
        candidate_id: int | None = None,
        collision_id: int | None = None,
        solution_ids: list[int] | None = None,
        local_vars: dict[str, Any] | None = None,
        belief_panel: dict[str, Any] | None = None,
    ) -> None:
        if is_macro:
            self.macro_counter += 1
        self.metrics["max_frontier_size"] = max(self.metrics["max_frontier_size"], len(frontier_ids))
        self.budget_used += len(frontier_ids) + len(self.explored_order) + 1
        if self.budget_used > MAX_TRACE_ELEMENTS:
            raise _Halt("Dữ liệu vết vượt giới hạn an toàn trình duyệt.")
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
                "collision_id": collision_id,
                "frontier_ids": list(frontier_ids),
                "explored_ids": list(self.explored_order),
                "solution_ids": solution_ids,
                "vars": local_vars or {},
                "message": message,
                "metrics": {
                    **self.metrics,
                    "frontier_size": len(frontier_ids),
                    "explored_size": len(self.explored_order),
                },
                "belief_panel": belief_panel or {},
            }
        )


class SensorlessTrace(_BaseBeliefTrace):
    def __init__(self, domain: Domain, algorithm: str, max_depth: int, max_nodes: int) -> None:
        super().__init__(domain, algorithm, max_depth, max_nodes)
        self.is_bfs = algorithm == "sensorless_bfs"

    def _path_ids(self, nid: int) -> list[int]:
        ids: list[int] = []
        cur: int | None = nid
        while cur is not None:
            ids.append(cur)
            cur = self.nodes[cur]["parent_id"]
        return ids[::-1]

    def run(self) -> None:
        b0 = self.problem.initial_belief
        if not b0:
            self._record("failure", "fail", "Tập niềm tin ban đầu rỗng.", True, None, [])
            return
        root_id = self._register_belief(b0, None, None, 0)
        frontier: deque[tuple[int, frozenset[Any]]] = deque([(root_id, b0)])
        f_ids = lambda: [item[0] for item in frontier]
        explored: dict[frozenset[Any], int] = {b0: root_id}
        best_depth: dict[frozenset[Any], int] = {b0: 0}

        self._record(
            "init_root",
            "init",
            f"Khởi tạo tập niềm tin b₀ gồm {len(b0)} trạng thái khả dĩ.",
            True,
            root_id,
            f_ids(),
            local_vars={"|b₀|": len(b0), "algo": "BFS" if self.is_bfs else "DFS"},
            belief_panel={"mode": "sensorless", "size": len(b0), "goal_count": self.nodes[root_id]["state"]["goal_count"], "transitions": []},
        )

        try:
            while frontier:
                cur_id, cur_b = frontier.popleft() if self.is_bfs else frontier.pop()
                depth = self.nodes[cur_id]["depth"]
                self.metrics["current_depth"] = depth
                self.metrics["expanded"] += 1
                self.nodes[cur_id]["expanded_step"] = len(self.steps)

                self._record(
                    "dequeue",
                    "pop",
                    f"Lấy belief #{cur_id} (|b|={len(cur_b)}, tầng {depth}) ra khỏi frontier.",
                    True,
                    cur_id,
                    f_ids(),
                    local_vars={"|b|": len(cur_b), "depth": depth},
                    belief_panel={"mode": "sensorless", "size": len(cur_b), "goal_count": self.nodes[cur_id]["state"]["goal_count"], "transitions": []},
                )

                if is_goal_belief(self.problem, cur_b):
                    sol = self._path_ids(cur_id)
                    self.status = "solved"
                    self.solution_ids = sol
                    self._record(
                        "goal_late",
                        "goal",
                        f"Mọi trạng thái ({len(cur_b)}) trong belief #{cur_id} đều là ĐÍCH! Lời giải {len(sol) - 1} bước.",
                        True,
                        cur_id,
                        f_ids(),
                        solution_ids=sol,
                        local_vars={"|b|": len(cur_b), "steps": len(sol) - 1},
                        belief_panel={"mode": "sensorless", "size": len(cur_b), "goal_count": len(cur_b), "transitions": []},
                    )
                    return

                if self.metrics["expanded"] > self.max_nodes:
                    self.status = "limit_reached"
                    self._record("limit_reached", "fail", f"Đạt giới hạn {self.max_nodes} belief mở rộng.", True, cur_id, f_ids())
                    return

                if not self.is_bfs and depth >= self.max_depth:
                    self.explored_order.append(cur_id)
                    self._record(
                        "cutoff",
                        "limit",
                        f"Belief #{cur_id} chạm giới hạn độ sâu max_depth = {self.max_depth} → cắt nhánh.",
                        False,
                        cur_id,
                        f_ids(),
                        local_vars={"depth": depth, "max_depth": self.max_depth},
                        belief_panel={"mode": "sensorless", "size": len(cur_b), "goal_count": self.nodes[cur_id]["state"]["goal_count"], "transitions": []},
                    )
                    continue

                actions = belief_actions(self.problem, cur_b)
                if not self.is_bfs:
                    actions = list(reversed(actions))

                for action in actions:
                    nxt_b = predict_belief(self.problem, cur_b, action)
                    rows = _transition_rows(self.domain, self.problem, cur_b, action)
                    delta = len(nxt_b) - len(cur_b)
                    delta_txt = f"{len(cur_b)} → {len(nxt_b)}" + (f" (giảm {-delta})" if delta < 0 else "")
                    merged_n = sum(1 for r in rows if r["status"] == "merged")
                    wall_n = sum(1 for r in rows if r["status"] == "wall")
                    panel = {
                        "mode": "sensorless",
                        "action": action,
                        "from_size": len(cur_b),
                        "to_size": len(nxt_b),
                        "size": len(nxt_b),
                        "delta": delta,
                        "merged_count": merged_n,
                        "wall_count": wall_n,
                        "goal_count": sum(1 for s in nxt_b if is_goal_state(self.problem, s)),
                        "transitions": rows,
                    }

                    if self.is_bfs:
                        dup = explored.get(nxt_b)
                        if dup is not None:
                            cid = self._register_belief(
                                nxt_b, cur_id, action, depth + 1,
                                is_duplicate=True, duplicate_of=dup, duplicate_reason="explored",
                            )
                            self.nodes[cid]["resolved_step"] = len(self.steps)
                            self.metrics["skipped_explored"] += 1
                            self._record(
                                "skip_explored",
                                "check",
                                f"PREDICT(#{cur_id}, '{action}'): {delta_txt} — trùng belief #{dup} đã xét → bỏ qua.",
                                False,
                                cur_id,
                                f_ids(),
                                candidate_id=cid,
                                collision_id=dup,
                                local_vars={"action": action, "|nxt|": len(nxt_b)},
                                belief_panel=panel,
                            )
                            continue
                        cid = self._register_belief(nxt_b, cur_id, action, depth + 1)
                        explored[nxt_b] = cid
                        frontier.append((cid, nxt_b))
                        self._record(
                            "belief_shrink" if delta < 0 else "enqueue",
                            "push",
                            f"PREDICT(#{cur_id}, '{action}'): {delta_txt} → thêm belief #{cid} vào hàng đợi.",
                            False,
                            cur_id,
                            f_ids(),
                            candidate_id=cid,
                            local_vars={"action": action, "|b|": len(cur_b), "|nxt|": len(nxt_b)},
                            belief_panel=panel,
                        )
                    else:
                        nd = depth + 1
                        prev_d = best_depth.get(nxt_b)
                        if prev_d is not None and nd >= prev_d:
                            cid = self._register_belief(
                                nxt_b, cur_id, action, nd,
                                is_duplicate=True, duplicate_of=explored.get(nxt_b), duplicate_reason="explored",
                            )
                            self.nodes[cid]["resolved_step"] = len(self.steps)
                            self.metrics["skipped_explored"] += 1
                            self._record(
                                "skip_explored",
                                "check",
                                f"PREDICT(#{cur_id}, '{action}'): {delta_txt} — đã tới với độ sâu {prev_d} ≤ {nd} → bỏ qua.",
                                False,
                                cur_id,
                                f_ids(),
                                candidate_id=cid,
                                local_vars={"action": action, "d": nd, "best_d": prev_d},
                                belief_panel=panel,
                            )
                            continue
                        cid = self._register_belief(nxt_b, cur_id, action, nd)
                        best_depth[nxt_b] = nd
                        explored[nxt_b] = cid
                        frontier.append((cid, nxt_b))
                        self._record(
                            "belief_shrink" if delta < 0 else "enqueue",
                            "push",
                            f"PREDICT(#{cur_id}, '{action}'): {delta_txt} → đẩy belief #{cid} lên đỉnh ngăn xếp.",
                            False,
                            cur_id,
                            f_ids(),
                            candidate_id=cid,
                            local_vars={"action": action, "|nxt|": len(nxt_b), "d": nd},
                            belief_panel=panel,
                        )

                self.explored_order.append(cur_id)
                self._record(
                    "explore",
                    "while",
                    f"Xét xong belief #{cur_id}, chuyển vào tập explored.",
                    False,
                    cur_id,
                    f_ids(),
                    belief_panel={"mode": "sensorless", "size": len(cur_b), "goal_count": self.nodes[cur_id]["state"]["goal_count"], "transitions": []},
                )
        except _Halt as exc:
            self.status = "limit_reached"
            self._record("limit_reached", "fail", str(exc), True, None, f_ids())
            return

        self._record(
            "failure",
            "fail",
            "Không tìm thấy chuỗi hành động đảm bảo đạt đích từ tập niềm tin ban đầu.",
            True,
            None,
            [],
        )


class PartialObservableDFSTrace(_BaseBeliefTrace):
    def __init__(self, domain: Domain, max_depth: int, max_nodes: int) -> None:
        super().__init__(domain, "po_dfs", max_depth, max_nodes)
        self.stack: list[int] = []
        self.plan: dict[str, Any] | None = None

    def run(self) -> None:
        init_groups = percept_groups(self.problem, self.problem.initial_belief)
        if not init_groups:
            self._record("failure", "or_fail", "Tập niềm tin ban đầu rỗng.", True, None, [])
            return

        try:
            if len(init_groups) == 1:
                percept, belief = init_groups[0]
                p_txt = self._percept_text(percept)
                self.plan = self._or_search(belief, set(), None, None, 0, p_txt)
            else:
                root_id = self._register_belief(
                    self.problem.initial_belief, None, None, 0, node_kind="and", ao_status="pending"
                )
                self.stack.append(root_id)
                group_meta = [
                    {"percept": self._percept_text(p), "size": len(b), "status": "pending"}
                    for p, b in init_groups
                ]
                self._record(
                    "init_root",
                    "init",
                    f"Bật cảm biến ban đầu: tách {len(self.problem.initial_belief)} trạng thái thành {len(init_groups)} nhóm cảm biến.",
                    True,
                    root_id,
                    self.stack,
                    belief_panel={"mode": "po", "percept_groups": group_meta, "path_len": 0, "max_depth": self.max_depth},
                )
                branches: list[dict[str, Any]] = []
                for idx, (percept, belief) in enumerate(init_groups):
                    p_txt = self._percept_text(percept)
                    sub = self._or_search(belief, set(), root_id, f"Thấy {p_txt}", 0, p_txt)
                    if sub is None:
                        group_meta[idx]["status"] = "failed"
                        self.nodes[root_id]["ao_status"] = "failed"
                        self.plan = None
                        self._record(
                            "ao_and_fail",
                            "and_fail",
                            f"Nhóm cảm biến ban đầu '{p_txt}' thất bại → toàn bộ kế hoạch thất bại.",
                            True,
                            root_id,
                            self.stack,
                            belief_panel={"mode": "po", "percept_groups": group_meta, "path_len": 0, "max_depth": self.max_depth},
                        )
                        self.stack.pop()
                        break
                    group_meta[idx]["status"] = "solved"
                    branches.append({"percept": p_txt, "node_id": sub["node_id"] if sub["type"] == "goal" else sub["state_id"], "plan": sub})
                else:
                    self.nodes[root_id]["ao_status"] = "solved"
                    self.plan = {"type": "percept_split", "node_id": root_id, "branches": branches}
                    self.stack.pop()
        except _Halt as exc:
            self.status = "limit_reached"
            self._record("limit_reached", "or_fail", str(exc), True, None, self.stack)
            return

        if self.plan is not None:
            self.status = "solved"
            self.solution_ids = _plan_node_ids(self.plan)
            self._record(
                "goal_late",
                "or_ok",
                "Đã tìm thấy kế hoạch có điều kiện (Partial-Observable DFS) cho mọi nhóm cảm biến!",
                True,
                self.solution_ids[0] if self.solution_ids else None,
                [],
                solution_ids=self.solution_ids,
                belief_panel={"mode": "po", "conditional_plan": self.plan, "path_len": 0, "max_depth": self.max_depth},
            )
        else:
            self._record(
                "failure",
                "or_fail",
                f"Không tìm thấy kế hoạch có điều kiện trong giới hạn max_depth = {self.max_depth}.",
                True,
                None,
                [],
                belief_panel={"mode": "po", "path_len": 0, "max_depth": self.max_depth},
            )

    def _or_search(
        self,
        belief: frozenset[Any],
        path: set[frozenset[Any]],
        parent_id: int | None,
        action_lbl: str | None,
        depth: int,
        percept_text: str | None,
    ) -> dict[str, Any] | None:
        nid = self._register_belief(
            belief, parent_id, action_lbl, depth, node_kind="or", percept_text=percept_text, ao_status="pending"
        )
        self.stack.append(nid)
        self.metrics["expanded"] += 1
        self.nodes[nid]["expanded_step"] = len(self.steps)
        if self.metrics["expanded"] > self.max_nodes:
            raise _Halt(f"Đạt giới hạn {self.max_nodes} belief mở rộng.")

        self._record(
            "ao_or_call",
            "or_def",
            f"OR_Search(#{nid}, |b|={len(belief)}, cảm biến='{percept_text or '—'}', path={len(path)}).",
            True,
            nid,
            self.stack,
            local_vars={"|b|": len(belief), "path": len(path)},
            belief_panel={"mode": "po", "size": len(belief), "percept": percept_text, "path_len": len(path), "max_depth": self.max_depth},
        )

        if is_goal_belief(self.problem, belief):
            self.nodes[nid]["ao_status"] = "solved"
            self.nodes[nid]["resolved_step"] = len(self.steps)
            self._record(
                "ao_goal",
                "or_goal",
                f"Mọi trạng thái ({len(belief)}) trong belief #{nid} đều là ĐÍCH → []",
                False,
                nid,
                self.stack,
                belief_panel={"mode": "po", "size": len(belief), "percept": percept_text, "path_len": len(path), "max_depth": self.max_depth},
            )
            self.stack.pop()
            self.explored_order.append(nid)
            return {"type": "goal", "node_id": nid}

        if belief in path:
            self.nodes[nid]["ao_status"] = "cycle"
            self.nodes[nid]["resolved_step"] = len(self.steps)
            self._record(
                "skip_cycle",
                "or_cycle",
                f"Belief #{nid} đã xuất hiện trên đường đi → tránh chu trình, trả về failure.",
                False,
                nid,
                self.stack,
                belief_panel={"mode": "po", "size": len(belief), "path_len": len(path), "max_depth": self.max_depth},
            )
            self.stack.pop()
            self.explored_order.append(nid)
            return None

        if len(path) >= self.max_depth:
            self.nodes[nid]["ao_status"] = "cutoff"
            self.nodes[nid]["resolved_step"] = len(self.steps)
            self._record(
                "cutoff",
                "or_limit",
                f"Độ sâu path ({len(path)}) chạm max_depth ({self.max_depth}) → trả về failure.",
                False,
                nid,
                self.stack,
                belief_panel={"mode": "po", "size": len(belief), "path_len": len(path), "max_depth": self.max_depth},
            )
            self.stack.pop()
            self.explored_order.append(nid)
            return None

        new_path = path | {belief}
        for action in belief_actions(self.problem, belief):
            outcomes = po_results(self.problem, belief, action)
            rows = _transition_rows(self.domain, self.problem, belief, action)
            aid = self._register_belief(
                predict_belief(self.problem, belief, action), nid, action, depth + 1, node_kind="and", ao_status="pending"
            )
            group_meta = [
                {"percept": self._percept_text(p), "size": len(nb), "status": "pending"}
                for p, nb in outcomes
            ]
            self.stack.append(aid)
            self._record(
                "ao_and_call",
                "or_and",
                f"Thử '{action}' từ #{nid} → cảm biến chia thành {len(outcomes)} nhóm belief (AND #{aid}).",
                False,
                nid,
                self.stack,
                candidate_id=aid,
                belief_panel={
                    "mode": "po",
                    "action": action,
                    "percept_groups": group_meta,
                    "transitions": rows,
                    "path_len": len(new_path),
                    "max_depth": self.max_depth,
                },
            )

            branches: list[dict[str, Any]] = []
            failed = False
            for idx, (p, nb) in enumerate(outcomes):
                p_txt = self._percept_text(p)
                sub = self._or_search(nb, new_path, aid, f"Thấy {p_txt}", depth + 1, p_txt)
                if sub is None:
                    group_meta[idx]["status"] = "failed"
                    failed = True
                    self.nodes[aid]["ao_status"] = "failed"
                    self.nodes[aid]["resolved_step"] = len(self.steps)
                    self._record(
                        "ao_and_fail",
                        "and_fail",
                        f"Nhánh cảm biến '{p_txt}' thất bại → hành động '{action}' (AND #{aid}) thất bại.",
                        False,
                        aid,
                        self.stack,
                        belief_panel={"mode": "po", "action": action, "percept_groups": group_meta, "path_len": len(new_path), "max_depth": self.max_depth},
                    )
                    break
                group_meta[idx]["status"] = "solved"
                branches.append({"percept": p_txt, "node_id": sub["node_id"] if sub["type"] == "goal" else sub["state_id"], "plan": sub})

            self.stack.pop()
            self.explored_order.append(aid)
            if not failed:
                self.nodes[aid]["ao_status"] = "solved"
                self.nodes[aid]["resolved_step"] = len(self.steps)
                self.nodes[nid]["ao_status"] = "solved"
                self.nodes[nid]["resolved_step"] = len(self.steps)
                self._record(
                    "ao_and_solved",
                    "and_ok",
                    f"Mọi nhánh cảm biến ({len(branches)}) của '{action}' đều solved → OR #{nid} thành công!",
                    False,
                    nid,
                    self.stack,
                    candidate_id=aid,
                    belief_panel={"mode": "po", "action": action, "percept_groups": group_meta, "path_len": len(new_path), "max_depth": self.max_depth},
                )
                self.stack.pop()
                self.explored_order.append(nid)
                return {"type": "action", "action": action, "state_id": nid, "node_id": aid, "branches": branches}

        self.nodes[nid]["ao_status"] = "failed"
        self.nodes[nid]["resolved_step"] = len(self.steps)
        self._record(
            "ao_or_fail",
            "or_fail",
            f"Mọi hành động từ belief #{nid} đều thất bại.",
            False,
            nid,
            self.stack,
            belief_panel={"mode": "po", "path_len": len(path), "max_depth": self.max_depth},
        )
        self.stack.pop()
        self.explored_order.append(nid)
        return None


class PartialObservableBFSTrace(_BaseBeliefTrace):
    def __init__(self, domain: Domain, max_depth: int, max_nodes: int) -> None:
        super().__init__(domain, "po_bfs", max_depth, max_nodes)
        self.plan: dict[str, Any] | None = None

    def _solve_single(self, start_belief: frozenset[Any], parent_id: int | None, p_txt: str | None) -> dict[str, Any] | None:
        start_id = self._register_belief(
            start_belief, parent_id, f"Thấy {p_txt}" if parent_id is not None and p_txt else None, 0,
            node_kind="or", percept_text=p_txt, ao_status="pending",
        )
        frontier: deque[tuple[frozenset[Any], int, int]] = deque([(start_belief, start_id, 0)])
        f_ids = lambda: [item[1] for item in frontier]
        visited: dict[frozenset[Any], int] = {start_belief: start_id}
        solved: dict[frozenset[Any], dict[str, Any]] = {}
        action_meta: dict[tuple[frozenset[Any], Move], tuple[int, list[tuple[Any, frozenset[Any]]]]] = {}
        dependents: dict[frozenset[Any], list[tuple[frozenset[Any], Move]]] = defaultdict(list)

        def build_plan(cur_b: frozenset[Any], cur_id: int, aid: int, action: Move, outcomes: list[tuple[Any, frozenset[Any]]]) -> dict[str, Any]:
            branches = [
                {
                    "percept": self._percept_text(p),
                    "node_id": visited[nb],
                    "plan": solved[nb],
                }
                for p, nb in outcomes
            ]
            return {"type": "action", "action": action, "state_id": cur_id, "node_id": aid, "branches": branches}

        def propagate(seed_b: frozenset[Any]) -> None:
            prop = deque([seed_b])
            unlocked: list[int] = []
            while prop:
                child_b = prop.popleft()
                for par_b, act in dependents[child_b]:
                    if par_b in solved:
                        continue
                    aid, outcomes = action_meta[(par_b, act)]
                    if all(nb in solved for _, nb in outcomes):
                        par_id = visited[par_b]
                        solved[par_b] = build_plan(par_b, par_id, aid, act, outcomes)
                        self.nodes[aid]["ao_status"] = "solved"
                        self.nodes[par_id]["ao_status"] = "solved"
                        self.nodes[par_id]["resolved_step"] = len(self.steps)
                        unlocked.append(par_id)
                        self.metrics["propagations"] += 1
                        prop.append(par_b)
            if unlocked:
                self._record(
                    "po_propagate",
                    "solved_act",
                    f"Lan truyền ngược lời giải: mở khóa {len(unlocked)} belief tổ tiên {['#' + str(u) for u in unlocked]}!",
                    False,
                    visited[seed_b],
                    f_ids(),
                    local_vars={"solved_total": len(solved), "unlocked": len(unlocked)},
                    belief_panel={"mode": "po", "solved_count": len(solved), "propagated_ids": unlocked, "max_depth": self.max_depth},
                )

        if is_goal_belief(self.problem, start_belief):
            solved[start_belief] = {"type": "goal", "node_id": start_id}
            self.nodes[start_id]["ao_status"] = "solved"
            self._record(
                "ao_goal",
                "goal",
                f"Nhóm khởi đầu #{start_id} đã hoàn toàn là ĐÍCH!",
                True,
                start_id,
                f_ids(),
                belief_panel={"mode": "po", "solved_count": 1, "max_depth": self.max_depth},
            )
            return solved[start_belief]

        while frontier:
            cur_b, cur_id, depth = frontier.popleft()
            if cur_b in solved:
                continue
            self.metrics["current_depth"] = depth
            self.metrics["expanded"] += 1
            self.nodes[cur_id]["expanded_step"] = len(self.steps)
            if self.metrics["expanded"] > self.max_nodes:
                raise _Halt(f"Đạt giới hạn {self.max_nodes} belief mở rộng.")

            self._record(
                "dequeue",
                "pop",
                f"BFS lấy belief #{cur_id} (|b|={len(cur_b)}, tầng {depth}, cảm biến='{self.nodes[cur_id]['percept_text'] or '—'}').",
                True,
                cur_id,
                f_ids(),
                local_vars={"|b|": len(cur_b), "depth": depth, "solved": len(solved)},
                belief_panel={"mode": "po", "size": len(cur_b), "percept": self.nodes[cur_id]["percept_text"], "solved_count": len(solved), "max_depth": self.max_depth},
            )

            if is_goal_belief(self.problem, cur_b):
                solved[cur_b] = {"type": "goal", "node_id": cur_id}
                self.nodes[cur_id]["ao_status"] = "solved"
                self.nodes[cur_id]["resolved_step"] = len(self.steps)
                self._record(
                    "ao_goal",
                    "goal",
                    f"Belief #{cur_id} là ĐÍCH → đánh dấu solved & lan truyền ngược!",
                    False,
                    cur_id,
                    f_ids(),
                    belief_panel={"mode": "po", "solved_count": len(solved), "max_depth": self.max_depth},
                )
                propagate(cur_b)
                if start_belief in solved:
                    return solved[start_belief]
                continue

            if depth >= self.max_depth:
                self.explored_order.append(cur_id)
                self._record(
                    "cutoff",
                    "limit",
                    f"Belief #{cur_id} chạm max_depth = {self.max_depth}.",
                    False,
                    cur_id,
                    f_ids(),
                    belief_panel={"mode": "po", "solved_count": len(solved), "max_depth": self.max_depth},
                )
                continue

            for action in belief_actions(self.problem, cur_b):
                outcomes = po_results(self.problem, cur_b, action)
                rows = _transition_rows(self.domain, self.problem, cur_b, action)
                aid = self._register_belief(
                    predict_belief(self.problem, cur_b, action), cur_id, action, depth + 1, node_kind="and", ao_status="pending"
                )
                action_meta[(cur_b, action)] = (aid, outcomes)
                group_meta: list[dict[str, Any]] = []
                for p, nb in outcomes:
                    p_txt_nb = self._percept_text(p)
                    dependents[nb].append((cur_b, action))
                    if nb not in visited:
                        nb_id = self._register_belief(
                            nb, aid, f"Thấy {p_txt_nb}", depth + 1, node_kind="or", percept_text=p_txt_nb, ao_status="pending"
                        )
                        visited[nb] = nb_id
                        frontier.append((nb, nb_id, depth + 1))
                    else:
                        nb_id = visited[nb]
                    group_meta.append(
                        {"percept": p_txt_nb, "size": len(nb), "node_id": nb_id, "status": "solved" if nb in solved else "pending"}
                    )

                self._record(
                    "enqueue",
                    "outcomes",
                    f"Từ #{cur_id} thử '{action}' → {len(outcomes)} nhóm cảm biến (AND #{aid}).",
                    False,
                    cur_id,
                    f_ids(),
                    candidate_id=aid,
                    belief_panel={
                        "mode": "po",
                        "action": action,
                        "percept_groups": group_meta,
                        "transitions": rows,
                        "solved_count": len(solved),
                        "max_depth": self.max_depth,
                    },
                )

                if all(nb in solved for _, nb in outcomes):
                    solved[cur_b] = build_plan(cur_b, cur_id, aid, action, outcomes)
                    self.nodes[aid]["ao_status"] = "solved"
                    self.nodes[cur_id]["ao_status"] = "solved"
                    self.nodes[cur_id]["resolved_step"] = len(self.steps)
                    self._record(
                        "ao_and_solved",
                        "solved_act",
                        f"Mọi nhánh cảm biến của '{action}' tại #{cur_id} đã solved!",
                        False,
                        cur_id,
                        f_ids(),
                        candidate_id=aid,
                        belief_panel={"mode": "po", "action": action, "percept_groups": group_meta, "solved_count": len(solved), "max_depth": self.max_depth},
                    )
                    propagate(cur_b)
                    if start_belief in solved:
                        return solved[start_belief]
                    break

            self.explored_order.append(cur_id)

        return solved.get(start_belief)

    def run(self) -> None:
        init_groups = percept_groups(self.problem, self.problem.initial_belief)
        if not init_groups:
            self._record("failure", "fail", "Tập niềm tin ban đầu rỗng.", True, None, [])
            return
        try:
            if len(init_groups) == 1:
                p, b = init_groups[0]
                self.plan = self._solve_single(b, None, self._percept_text(p))
            else:
                root_id = self._register_belief(
                    self.problem.initial_belief, None, None, 0, node_kind="and", ao_status="pending"
                )
                group_meta = [{"percept": self._percept_text(p), "size": len(b), "status": "pending"} for p, b in init_groups]
                self._record(
                    "init_root",
                    "init",
                    f"Bật cảm biến ban đầu: tách {len(self.problem.initial_belief)} trạng thái thành {len(init_groups)} nhóm cảm biến.",
                    True,
                    root_id,
                    [],
                    belief_panel={"mode": "po", "percept_groups": group_meta, "max_depth": self.max_depth},
                )
                branches: list[dict[str, Any]] = []
                for idx, (p, b) in enumerate(init_groups):
                    p_txt = self._percept_text(p)
                    sub = self._solve_single(b, root_id, p_txt)
                    if sub is None:
                        group_meta[idx]["status"] = "failed"
                        self.nodes[root_id]["ao_status"] = "failed"
                        self.plan = None
                        break
                    group_meta[idx]["status"] = "solved"
                    branches.append({"percept": p_txt, "node_id": sub["node_id"] if sub["type"] == "goal" else sub["state_id"], "plan": sub})
                else:
                    self.nodes[root_id]["ao_status"] = "solved"
                    self.plan = {"type": "percept_split", "node_id": root_id, "branches": branches}
        except _Halt as exc:
            self.status = "limit_reached"
            self._record("limit_reached", "fail", str(exc), True, None, [])
            return

        if self.plan is not None:
            self.status = "solved"
            self.solution_ids = _plan_node_ids(self.plan)
            self._record(
                "goal_late",
                "solved_act",
                "Đã tìm thấy kế hoạch có điều kiện ngắn nhất (Partial-Observable BFS)!",
                True,
                self.solution_ids[0] if self.solution_ids else None,
                [],
                solution_ids=self.solution_ids,
                belief_panel={"mode": "po", "conditional_plan": self.plan, "max_depth": self.max_depth},
            )
        else:
            self._record(
                "failure",
                "fail",
                f"Không tìm thấy kế hoạch có điều kiện trong giới hạn max_depth = {self.max_depth}.",
                True,
                None,
                [],
                belief_panel={"mode": "po", "max_depth": self.max_depth},
            )


def belief_trace(
    domain: Domain,
    *,
    algorithm: str,
    max_depth: int,
    max_nodes: int,
) -> dict[str, Any]:
    if algorithm in ("sensorless_bfs", "sensorless_dfs"):
        tracer = SensorlessTrace(domain, algorithm, max_depth=max_depth, max_nodes=max_nodes)
        tracer.run()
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
                "belief_search": True,
                "belief_mode_kind": "sensorless",
                "depth_limit": max_depth,
                "initial_belief_size": len(tracer.problem.initial_belief),
            },
        )
    if algorithm == "po_dfs":
        tracer_po: PartialObservableDFSTrace | PartialObservableBFSTrace = PartialObservableDFSTrace(
            domain, max_depth=max_depth, max_nodes=max_nodes
        )
    else:
        tracer_po = PartialObservableBFSTrace(domain, max_depth=max_depth, max_nodes=max_nodes)
    tracer_po.run()
    plan_depth = _plan_depth(tracer_po.plan) if tracer_po.plan is not None else None
    result = build_result(
        domain=domain,
        algorithm=algorithm,
        status=tracer_po.status,
        graph_search=True,
        early_goal_test=False,
        max_nodes=max_nodes,
        source_lines=tracer_po.source_lines,
        nodes=tracer_po.nodes,
        steps=tracer_po.steps,
        solution_ids=tracer_po.solution_ids,
        extra={
            "belief_search": True,
            "belief_mode_kind": "po",
            "and_or": True,
            "depth_limit": max_depth,
            "initial_belief_size": len(tracer_po.problem.initial_belief),
            "conditional_plan": tracer_po.plan,
            "plan_depth": plan_depth,
        },
    )
    if plan_depth is not None:
        result["summary"]["solution_length"] = plan_depth
    return result
