"""Adversarial Search tracer theo giáo trình Russell & Norvig (Chapter 5): Minimax, Alpha-Beta & Expectimax.

Ghi vết từng bước đệ quy MAX / MIN / CHANCE, giá trị utility tại lá, cập nhật (v, α, β),
cắt tỉa α-cutoff / β-cutoff (đánh dấu toàn bộ nhánh bị cắt bằng ``pruned=True``), và đường đi tối ưu (PV).
"""

from __future__ import annotations

from typing import Any

from .informed import _Halt, pack_lines
from .models import MAX_TRACE_ELEMENTS, Domain
from .recorder import build_result


def _fmt_bound(val: float) -> str:
    if val == float("-inf"):
        return "−∞"
    if val == float("inf"):
        return "+∞"
    if val == int(val):
        return str(int(val))
    return f"{val:.2f}".rstrip("0").rstrip(".")


def _clean_num(val: float) -> int | float:
    if val == int(val):
        return int(val)
    return round(val, 2)


def adversarial_lines(algorithm: str) -> list[dict[str, Any]]:
    if algorithm == "minimax":
        spec = [
            ("def", "def Minimax_Decision(state):", 0),
            ("term", "if is_terminal(state): return utility(state)", 1),
            ("max_init", "def Max_Value(state): v = -∞", 0),
            ("max_for", "for action, s' in successors(state):", 1),
            ("max_upd", "v = max(v, Min_Value(s'))", 2),
            ("max_ret", "return v", 1),
            ("min_init", "def Min_Value(state): v = +∞", 0),
            ("min_for", "for action, s' in successors(state):", 1),
            ("min_upd", "v = min(v, Max_Value(s'))", 2),
            ("min_ret", "return v", 1),
        ]
    elif algorithm == "alpha_beta":
        spec = [
            ("def", "def Alpha_Beta_Search(state):  # α=-∞, β=+∞", 0),
            ("term", "if is_terminal(state): return utility(state)", 1),
            ("max_init", "def Max_Value(s, α, β): v = -∞", 0),
            ("max_for", "for action, s' in successors(s):", 1),
            ("max_upd", "v = max(v, Min_Value(s', α, β))", 2),
            ("beta_cut", "if v >= β: return v   # ✂ β-cutoff", 2),
            ("alpha_upd", "α = max(α, v)", 2),
            ("max_ret", "return v", 1),
            ("min_init", "def Min_Value(s, α, β): v = +∞", 0),
            ("min_for", "for action, s' in successors(s):", 1),
            ("min_upd", "v = min(v, Max_Value(s', α, β))", 2),
            ("alpha_cut", "if v <= α: return v   # ✂ α-cutoff", 2),
            ("beta_upd", "β = min(β, v)", 2),
            ("min_ret", "return v", 1),
        ]
    else:  # expectimax
        spec = [
            ("def", "def Expectimax_Decision(state):", 0),
            ("term", "if is_terminal(state): return utility(state)", 1),
            ("max_init", "def Max_Value(state): v = -∞", 0),
            ("max_for", "for action, s' in successors(state):", 1),
            ("max_upd", "v = max(v, Chance_Value(s'))", 2),
            ("max_ret", "return v", 1),
            ("ch_init", "def Chance_Value(state): v = 0", 0),
            ("ch_for", "for action, s', p in chance_outcomes(state):", 1),
            ("ch_upd", "v += p * Max_Value(s')", 2),
            ("ch_ret", "return v", 1),
        ]
    return pack_lines(spec)


class AdversarialTrace:
    """Ghi vết từng bước chạy Minimax, Alpha-Beta Pruning và Expectimax."""

    def __init__(self, domain: Domain, algorithm: str, *, max_nodes: int = 300) -> None:
        if not domain.game_spec:
            raise ValueError("Bài toán hiện tại không có đặc tả trò chơi đối kháng (Adversarial).")
        self.domain = domain
        self.spec = domain.game_spec
        self.algorithm = algorithm
        self.max_nodes = max_nodes
        self.is_terminal = self.spec["is_terminal"]
        self.utility = self.spec["utility"]
        self.successors = self.spec["successors"]
        self.player_of = self.spec["player_of"]
        self.state_to_json = self.spec["state_to_json"]

        self.source_lines = adversarial_lines(algorithm)
        self.tag_to_line = {item["tag"]: item["line"] for item in self.source_lines}
        self.nodes: list[dict[str, Any]] = []
        self.steps: list[dict[str, Any]] = []
        self.stack: list[int] = []
        self.explored_order: list[int] = []
        self.macro_counter = 0
        self.budget_used = 0
        self.status = "solved"
        self.root_value: int | float | None = None
        self.best_action: str | None = None
        self.solution_ids: list[int] | None = None
        self.best_child_map: dict[int, int] = {}
        self.metrics: dict[str, int] = {
            "expanded": 0,
            "generated": 0,
            "skipped_explored": 0,
            "skipped_frontier": 0,
            "skipped_stale": 0,
            "replaced": 0,
            "max_frontier_size": 0,
            "current_depth": 0,
            "leaves_eval": 0,
            "pruned_branches": 0,
        }

    def _node_kind_for(self, state: Any) -> str:
        if self.is_terminal(state):
            return "leaf"
        p = self.player_of(state)
        if p == "MAX":
            return "max"
        if self.algorithm == "expectimax":
            return "chance"
        return "min"

    def _register(
        self,
        state: Any,
        parent_id: int | None,
        action: str | None,
        depth: int,
        *,
        prob: float | None = None,
        pruned: bool = False,
    ) -> int:
        nid = len(self.nodes)
        nkind = self._node_kind_for(state)
        rec = {
            "id": nid,
            "state": self.state_to_json(state),
            "parent_id": parent_id,
            "action": action,
            "depth": depth,
            "path_cost": depth,
            "step_cost": 1 if parent_id is not None else 0,
            "actions": [],
            "changed": [],
            "node_kind": nkind,
            "prob": round(prob, 3) if prob is not None else None,
            "adv_value": None,
            "alpha_str": None,
            "beta_str": None,
            "pruned": pruned,
            "is_duplicate": pruned,
            "duplicate_of": None,
            "duplicate_reason": "pruned" if pruned else None,
            "created_step": len(self.steps),
            "resolved_step": len(self.steps) if pruned else None,
            "expanded_step": None,
            "replaces": None,
            "superseded_by": None,
            "superseded_step": None,
            "discarded_step": None,
        }
        self.nodes.append(rec)
        if not pruned:
            self.metrics["generated"] += 1
        return nid

    def _record(
        self,
        event_type: str,
        code_tag: str,
        message: str,
        is_macro: bool,
        cur_id: int | None,
        *,
        candidate_id: int | None = None,
        solution_ids: list[int] | None = None,
        local_vars: dict[str, Any] | None = None,
        adv_panel: dict[str, Any] | None = None,
    ) -> None:
        if is_macro:
            self.macro_counter += 1
        self.metrics["max_frontier_size"] = max(self.metrics["max_frontier_size"], len(self.stack))
        self.budget_used += len(self.stack) + len(self.explored_order) + 2
        if self.budget_used > MAX_TRACE_ELEMENTS:
            raise _Halt("Dữ liệu vết trò chơi vượt giới hạn an toàn trình duyệt.")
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
                "adv_panel": adv_panel or {},
            }
        )

    def _build_pv(self, root_id: int) -> list[int]:
        pv = [root_id]
        cur = root_id
        while cur in self.best_child_map:
            nxt = self.best_child_map[cur]
            pv.append(nxt)
            cur = nxt
        return pv

    def run(self) -> None:
        root_state = self.spec["root_state"]
        root_id = self._register(root_state, None, None, 0)
        self.stack.append(root_id)
        self._record(
            "init_root",
            "def",
            f"Bắt đầu {self.algorithm.upper()} tại gốc #{root_id} ({self.nodes[root_id]['node_kind'].upper()}).",
            True,
            root_id,
            local_vars={"algo": self.algorithm, "α": "−∞", "β": "+∞"} if self.algorithm == "alpha_beta" else {"algo": self.algorithm},
            adv_panel={"node_id": root_id, "kind": self.nodes[root_id]["node_kind"], "alpha": "−∞", "beta": "+∞"},
        )

        try:
            val = self._search(root_state, root_id, 0, float("-inf"), float("inf"))
        except _Halt as exc:
            self.status = "limit_reached"
            self._record("limit_reached", "def", str(exc), True, root_id)
            return

        self.root_value = _clean_num(val)
        self.solution_ids = self._build_pv(root_id)
        if len(self.solution_ids) >= 2:
            self.best_action = self.nodes[self.solution_ids[1]]["action"]
        self.stack.clear()

        self._record(
            "goal_late",
            "def",
            f"Hoàn tất! Giá trị gốc v* = {_fmt_bound(val)}"
            + (f" → chọn nước đi tối ưu '{self.best_action}'." if self.best_action else "."),
            True,
            root_id,
            solution_ids=self.solution_ids,
            local_vars={"v*": _fmt_bound(val), "best": self.best_action or "—"},
            adv_panel={
                "node_id": root_id,
                "kind": "max",
                "v": _fmt_bound(val),
                "best_action": self.best_action,
                "root_value": self.root_value,
                "leaves": self.metrics["leaves_eval"],
                "pruned": self.metrics["pruned_branches"],
            },
        )

    def _search(self, state: Any, nid: int, depth: int, alpha: float, beta: float) -> float:
        self.metrics["current_depth"] = depth
        if self.is_terminal(state):
            u = float(self.utility(state))
            self.metrics["leaves_eval"] += 1
            self.nodes[nid]["adv_value"] = _clean_num(u)
            self.nodes[nid]["resolved_step"] = len(self.steps)
            self._record(
                "adv_leaf",
                "term",
                f"Nút lá #{nid}: utility = {_fmt_bound(u)}.",
                False,
                nid,
                local_vars={"v": _fmt_bound(u)},
                adv_panel={"node_id": nid, "kind": "leaf", "v": _fmt_bound(u), "alpha": _fmt_bound(alpha), "beta": _fmt_bound(beta)},
            )
            return u

        self.metrics["expanded"] += 1
        self.nodes[nid]["expanded_step"] = len(self.steps)
        if self.metrics["expanded"] > self.max_nodes:
            raise _Halt(f"Đạt giới hạn an toàn {self.max_nodes} nút mở rộng.")

        nkind = self.nodes[nid]["node_kind"]
        succs = self.successors(state)
        self.nodes[nid]["actions"] = [act for act, _, _ in succs]
        self.nodes[nid]["alpha_str"] = _fmt_bound(alpha)
        self.nodes[nid]["beta_str"] = _fmt_bound(beta)

        if nkind == "max":
            v = float("-inf")
            self._record(
                "adv_call",
                "max_init",
                f"Gọi MAX(#{nid}, tầng {depth})"
                + (f" với [α={_fmt_bound(alpha)}, β={_fmt_bound(beta)}]." if self.algorithm == "alpha_beta" else "."),
                True,
                nid,
                local_vars={"v": "−∞", "α": _fmt_bound(alpha), "β": _fmt_bound(beta)} if self.algorithm == "alpha_beta" else {"v": "−∞"},
                adv_panel={"node_id": nid, "kind": "max", "v": "−∞", "alpha": _fmt_bound(alpha), "beta": _fmt_bound(beta)},
            )
            for idx, (act, nxt_s, prob) in enumerate(succs):
                cid = self._register(nxt_s, nid, act, depth + 1, prob=prob)
                self.stack.append(cid)
                child_v = self._search(nxt_s, cid, depth + 1, alpha, beta)
                self.stack.pop()
                self.explored_order.append(cid)
                if child_v > v:
                    v = child_v
                    self.best_child_map[nid] = cid
                self.nodes[nid]["adv_value"] = _clean_num(v)
                self._record(
                    "adv_update",
                    "max_upd",
                    f"MAX(#{nid}) nhận từ nhánh '{act}' (#{cid}) = {_fmt_bound(child_v)} → v = {_fmt_bound(v)}.",
                    False,
                    nid,
                    candidate_id=cid,
                    local_vars={"v": _fmt_bound(v), "child_v": _fmt_bound(child_v), "α": _fmt_bound(alpha), "β": _fmt_bound(beta)} if self.algorithm == "alpha_beta" else {"v": _fmt_bound(v), "child_v": _fmt_bound(child_v)},
                    adv_panel={"node_id": nid, "kind": "max", "v": _fmt_bound(v), "alpha": _fmt_bound(alpha), "beta": _fmt_bound(beta)},
                )
                if self.algorithm == "alpha_beta":
                    if v >= beta:
                        skipped = succs[idx + 1 :]
                        if skipped:
                            self.metrics["pruned_branches"] += len(skipped)
                            for s_act, s_state, s_prob in skipped:
                                self._register(s_state, nid, s_act, depth + 1, prob=s_prob, pruned=True)
                            self._record(
                                "adv_prune",
                                "beta_cut",
                                f"✂ β-cutoff tại MAX(#{nid}): v ({_fmt_bound(v)}) ≥ β ({_fmt_bound(beta)}) → cắt bỏ {len(skipped)} nhánh còn lại!",
                                True,
                                nid,
                                local_vars={"v": _fmt_bound(v), "β": _fmt_bound(beta), "cut": len(skipped)},
                                adv_panel={"node_id": nid, "kind": "max", "v": _fmt_bound(v), "alpha": _fmt_bound(alpha), "beta": _fmt_bound(beta), "cutoff": "beta"},
                            )
                        break
                    if v > alpha:
                        alpha = v
                        self.nodes[nid]["alpha_str"] = _fmt_bound(alpha)
            self.nodes[nid]["resolved_step"] = len(self.steps)
            self._record(
                "adv_return",
                "max_ret",
                f"MAX(#{nid}) trả về v = {_fmt_bound(v)}.",
                False,
                nid,
                local_vars={"return": _fmt_bound(v)},
                adv_panel={"node_id": nid, "kind": "max", "v": _fmt_bound(v), "alpha": _fmt_bound(alpha), "beta": _fmt_bound(beta)},
            )
            return v

        if nkind == "min":
            v = float("inf")
            self._record(
                "adv_call",
                "min_init",
                f"Gọi MIN(#{nid}, tầng {depth})"
                + (f" với [α={_fmt_bound(alpha)}, β={_fmt_bound(beta)}]." if self.algorithm == "alpha_beta" else "."),
                True,
                nid,
                local_vars={"v": "+∞", "α": _fmt_bound(alpha), "β": _fmt_bound(beta)} if self.algorithm == "alpha_beta" else {"v": "+∞"},
                adv_panel={"node_id": nid, "kind": "min", "v": "+∞", "alpha": _fmt_bound(alpha), "beta": _fmt_bound(beta)},
            )
            for idx, (act, nxt_s, prob) in enumerate(succs):
                cid = self._register(nxt_s, nid, act, depth + 1, prob=prob)
                self.stack.append(cid)
                child_v = self._search(nxt_s, cid, depth + 1, alpha, beta)
                self.stack.pop()
                self.explored_order.append(cid)
                if child_v < v:
                    v = child_v
                    self.best_child_map[nid] = cid
                self.nodes[nid]["adv_value"] = _clean_num(v)
                self._record(
                    "adv_update",
                    "min_upd",
                    f"MIN(#{nid}) nhận từ nhánh '{act}' (#{cid}) = {_fmt_bound(child_v)} → v = {_fmt_bound(v)}.",
                    False,
                    nid,
                    candidate_id=cid,
                    local_vars={"v": _fmt_bound(v), "child_v": _fmt_bound(child_v), "α": _fmt_bound(alpha), "β": _fmt_bound(beta)} if self.algorithm == "alpha_beta" else {"v": _fmt_bound(v), "child_v": _fmt_bound(child_v)},
                    adv_panel={"node_id": nid, "kind": "min", "v": _fmt_bound(v), "alpha": _fmt_bound(alpha), "beta": _fmt_bound(beta)},
                )
                if self.algorithm == "alpha_beta":
                    if v <= alpha:
                        skipped = succs[idx + 1 :]
                        if skipped:
                            self.metrics["pruned_branches"] += len(skipped)
                            for s_act, s_state, s_prob in skipped:
                                self._register(s_state, nid, s_act, depth + 1, prob=s_prob, pruned=True)
                            self._record(
                                "adv_prune",
                                "alpha_cut",
                                f"✂ α-cutoff tại MIN(#{nid}): v ({_fmt_bound(v)}) ≤ α ({_fmt_bound(alpha)}) → cắt bỏ {len(skipped)} nhánh còn lại!",
                                True,
                                nid,
                                local_vars={"v": _fmt_bound(v), "α": _fmt_bound(alpha), "cut": len(skipped)},
                                adv_panel={"node_id": nid, "kind": "min", "v": _fmt_bound(v), "alpha": _fmt_bound(alpha), "beta": _fmt_bound(beta), "cutoff": "alpha"},
                            )
                        break
                    if v < beta:
                        beta = v
                        self.nodes[nid]["beta_str"] = _fmt_bound(beta)
            self.nodes[nid]["resolved_step"] = len(self.steps)
            self._record(
                "adv_return",
                "min_ret",
                f"MIN(#{nid}) trả về v = {_fmt_bound(v)}.",
                False,
                nid,
                local_vars={"return": _fmt_bound(v)},
                adv_panel={"node_id": nid, "kind": "min", "v": _fmt_bound(v), "alpha": _fmt_bound(alpha), "beta": _fmt_bound(beta)},
            )
            return v

        # CHANCE node (Expectimax)
        v = 0.0
        self._record(
            "adv_call",
            "ch_init",
            f"Gọi CHANCE(#{nid}, tầng {depth}): tính giá trị kỳ vọng Σ p · v.",
            True,
            nid,
            local_vars={"v": "0"},
            adv_panel={"node_id": nid, "kind": "chance", "v": "0"},
        )
        uniform_p = 1.0 / len(succs) if succs else 1.0
        for act, nxt_s, prob in succs:
            p = uniform_p if prob is None else float(prob)
            cid = self._register(nxt_s, nid, act, depth + 1, prob=p)
            self.stack.append(cid)
            child_v = self._search(nxt_s, cid, depth + 1, alpha, beta)
            self.stack.pop()
            self.explored_order.append(cid)
            v += p * child_v
            self.nodes[nid]["adv_value"] = _clean_num(v)
            self._record(
                "adv_update",
                "ch_upd",
                f"CHANCE(#{nid}) cộng {p * 100:.0f}% × {_fmt_bound(child_v)} (nhánh '{act}') → kỳ vọng = {_fmt_bound(v)}.",
                False,
                nid,
                candidate_id=cid,
                local_vars={"p": f"{p * 100:.0f}%", "child_v": _fmt_bound(child_v), "E[v]": _fmt_bound(v)},
                adv_panel={"node_id": nid, "kind": "chance", "v": _fmt_bound(v)},
            )
        self.nodes[nid]["resolved_step"] = len(self.steps)
        self._record(
            "adv_return",
            "ch_ret",
            f"CHANCE(#{nid}) trả về giá trị kỳ vọng E[v] = {_fmt_bound(v)}.",
            False,
            nid,
            local_vars={"return": _fmt_bound(v)},
            adv_panel={"node_id": nid, "kind": "chance", "v": _fmt_bound(v)},
        )
        return v


def adversarial_trace(
    domain: Domain,
    *,
    algorithm: str,
    max_nodes: int = 300,
) -> dict[str, Any]:
    tracer = AdversarialTrace(domain, algorithm, max_nodes=max_nodes)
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
            "adversarial": True,
            "root_value": tracer.root_value,
            "best_action": tracer.best_action,
            "adv_stats": {
                "expanded": tracer.metrics["expanded"],
                "leaves": tracer.metrics["leaves_eval"],
                "pruned": tracer.metrics["pruned_branches"],
            },
        },
    )
