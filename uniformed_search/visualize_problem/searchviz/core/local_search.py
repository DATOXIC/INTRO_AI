"""Hill-Climbing và Simulated Annealing (Local Search theo Russell & Norvig) có ghi vết từng dòng mã giả.

Cả hai thuật toán tối đa hóa hàm đánh giá ``VALUE(s) = -h(s)`` (với ``h`` là heuristic của bài toán;
càng gần đích thì ``VALUE`` càng lớn, đạt đích thì ``VALUE = 0``):

  Hill-Climbing        Duyệt mọi láng giềng của ``current``, chọn láng giềng có ``VALUE`` cao nhất.
                       Dừng khi ``VALUE(best_neighbor) <= VALUE(current)`` (cực trị địa phương / plateau).
  Simulated Annealing  Ở mỗi bước ``t``, tính nhiệt độ ``T = T₀ · α^t``; chọn NGẪU NHIÊN 1 láng giềng ``next``.
                       Nếu ``ΔE = VALUE(next) - VALUE(current) > 0`` thì nhận luôn; ngược lại nhận với xác suất
                       ``p = e^(ΔE / T)`` để có cơ hội thoát cực trị địa phương.

Ở giao diện:
  - ``frontier_ids`` chỉ chứa đúng ``[current.node_id]`` (bộ nhớ O(1) của Local Search).
  - ``explored_ids`` là quỹ đạo các trạng thái ``current`` đã đi qua.
  - ``local_panel`` mang dữ liệu trực quan riêng: danh sách láng giềng (Hill-Climbing) hoặc ``t, T, ΔE, p, u``
    (Simulated Annealing), kèm chuỗi điểm ``(step, value, temp)`` để vẽ biểu đồ leo đồi / nguội dần.
"""

from __future__ import annotations

import math
import random
from typing import Any

from .informed import _Halt, heuristic_meta, pack_lines, resolve_heuristic
from .models import (
    DEFAULT_BEAM_K,
    DEFAULT_BEAM_SEED,
    DEFAULT_SA_ALPHA,
    DEFAULT_SA_MIN_TEMP,
    DEFAULT_SA_SEED,
    DEFAULT_SA_T0,
    MAX_TRACE_ELEMENTS,
    Domain,
    Node,
    Problem,
    is_goal,
)
from .primitives import child_node, solution_node_ids
from .recorder import Recorder, build_result


def local_search_lines(algorithm: str) -> list[dict[str, Any]]:
    """Các dòng mã giả hiển thị (chỉ đọc) của Hill-Climbing hoặc Simulated Annealing."""
    if algorithm == "hill_climbing":
        spec: list[tuple[str, str, int]] = [
            ("def", "def Hill_Climbing(problem):   # VALUE(s) = -h(s), càng lớn càng gần đích", 0),
            ("init_cur", "current = Node(problem.start_state)   # value = -h(current)", 1),
            ("while_loop", "while True:", 1),
            ("init_best", "best_neighbor = None", 2),
            ("for_move", "for move in actions(current):", 2),
            ("make_child", "neighbor = child_node(current, move)", 3),
            ("eval_neighbor", "if best_neighbor is None or VALUE(neighbor) > VALUE(best_neighbor):", 3),
            ("set_best", "best_neighbor = neighbor", 4),
            ("check_stop", "if best_neighbor.value <= current.value: return current   # cực trị / plateau", 2),
            ("move_cur", "current = best_neighbor   # leo lên láng giềng tốt nhất", 2),
        ]
        return pack_lines(spec)
    if algorithm == "simulated_annealing":
        spec = [
            ("def", "def Simulated_Annealing(problem, schedule):   # VALUE(s) = -h(s)", 0),
            ("init_cur", "current = Node(problem.start_state)   # value = -h(current)", 1),
            ("for_t", "for t = 1 to max_steps:", 1),
            ("check_goal", "if is_goal(current): return current   # đã tới đích", 2),
            ("calc_temp", "T = schedule(t)   # T = T₀ · α^t", 2),
            ("check_temp", "if T <= min_temp: return current   # đã nguội hẳn", 2),
            ("pick_rand", "next = chọn NGẪU NHIÊN một láng giềng của current", 2),
            ("calc_delta", "ΔE = VALUE(next) - VALUE(current)", 2),
            ("accept_good", "if ΔE > 0: current = next   # tốt hơn → nhận luôn", 2),
            ("accept_prob", "else: nhận next với xác suất p = e^(ΔE / T)", 2),
            ("return_end", "return current", 1),
        ]
        return pack_lines(spec)
    if algorithm == "local_beam":
        spec = [
            ("def", "def Local_Beam_Search(problem, k):   # VALUE(s) = -h(s), giữ k trạng thái tốt nhất", 0),
            ("init_beam", "beam = khởi tạo k trạng thái ngẫu nhiên", 1),
            ("check_init", "if có node trong beam là đích: return solution(node)", 1),
            ("for_step", "for step = 1 to max_steps:", 1),
            ("init_succ", "successors = []   # gom láng giềng của cả k trạng thái", 2),
            ("for_beam", "for node in beam: for move in actions(node):", 2),
            ("make_child", "child = child_node(node, move)   # bỏ qua nếu trùng trong lượt", 3),
            ("check_goal", "if is_goal(child): return solution(child)", 3),
            ("select_k", "beam = top k node có VALUE cao nhất trong successors", 2),
            ("return_end", "return best(beam)", 1),
        ]
        return pack_lines(spec)
    raise ValueError(f"Thuật toán Local Search không hợp lệ: {algorithm!r}")


class _LocalSearchBase:
    """Phần dùng chung giữa Hill-Climbing và Simulated Annealing khi ghi vết."""

    def __init__(
        self,
        domain: Domain,
        algorithm: str,
        heuristic: str,
        max_nodes: int,
        source_lines: list[dict[str, Any]],
    ) -> None:
        self.domain = domain
        self.algorithm = algorithm
        self.heuristic_name, self.h = resolve_heuristic(domain, heuristic)
        self.max_nodes = max_nodes
        self.puzzle = Problem(domain.start_state, domain.goal, domain.get_moves, domain.apply_move, domain.step_cost)

        self.current: Node | None = None
        self.next_id = 0
        self.status = "local_max"
        self.solution_ids: list[int] | None = None

        tag_to_line = {item["tag"]: item["line"] for item in source_lines}
        self.rec = Recorder(domain, tag_to_line, self.current_ids)
        self.nodes = self.rec.nodes
        self.steps = self.rec.steps
        self.metrics = self.rec.metrics
        self.metrics["accepted_worse"] = 0
        self.metrics["rejected_moves"] = 0

    def current_ids(self) -> list[int]:
        return [self.current.node_id] if self.current is not None else []

    def value_of(self, state: Any) -> int:
        return -int(self.h(state))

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
        record["value"] = -h
        record["f"] = h
        record["local_rejected"] = False
        return node

    def halt_if_needed(self, tag: str) -> None:
        m = self.metrics
        if m["expanded"] >= self.max_nodes or self.rec.budget_used > MAX_TRACE_ELEMENTS:
            self.status = "limit_reached"
            reason = (
                f"Chạm giới hạn an toàn {self.max_nodes} vòng lặp → dừng tìm kiếm."
                if m["expanded"] >= self.max_nodes
                else "Dữ liệu từng bước đã quá lớn để hiển thị → dừng tìm kiếm."
            )
            self.record_local(
                "limit_reached",
                tag,
                reason,
                True,
                self.current.node_id if self.current is not None else None,
                panel=self.build_panel(),
                local_vars={"max_nodes": self.max_nodes},
            )
            raise _Halt

    def build_panel(self) -> dict[str, Any]:
        raise NotImplementedError

    def record_local(
        self,
        event: str,
        tag: str,
        message: str,
        macro: bool,
        cur_id: int | None,
        *,
        panel: dict[str, Any],
        **kw: Any,
    ) -> int:
        self.rec.budget_used += len(panel.get("neighbors", [])) + 2
        return self.rec.record_step(
            event_type=event,
            code_tag=tag,
            message=message,
            is_macro=macro,
            cur_id=cur_id,
            extra={"local_panel": panel},
            **kw,
        )


class HillClimbingTrace(_LocalSearchBase):
    """Ghi vết từng bước cho Steepest-Ascent Hill-Climbing."""

    def __init__(
        self,
        domain: Domain,
        heuristic: str,
        max_nodes: int,
        source_lines: list[dict[str, Any]],
    ) -> None:
        super().__init__(domain, "hill_climbing", heuristic, max_nodes, source_lines)
        self.neighbors: list[dict[str, Any]] = []
        self.best_id: int | None = None
        self.best_val: int | None = None

    def build_panel(self) -> dict[str, Any]:
        cur = self.current
        cur_val = self.nodes[cur.node_id]["value"] if cur is not None else None
        cur_h = self.nodes[cur.node_id]["h"] if cur is not None else None
        return {
            "kind": "hill_climbing",
            "current_id": cur.node_id if cur is not None else None,
            "value": cur_val,
            "h": cur_h,
            "best_id": self.best_id,
            "best_value": self.best_val,
            "neighbors": [dict(item) for item in self.neighbors],
        }

    def run(self) -> None:
        try:
            self._search()
        except _Halt:
            pass

    def _search(self) -> None:
        root = self.make_node(None, None)
        self.current = root
        rid = root.node_id
        r_val = self.nodes[rid]["value"]
        r_h = self.nodes[rid]["h"]
        step0 = self.record_local(
            "init_root",
            "init_cur",
            f"Khởi tạo current = #{rid}: VALUE = -h = {r_val} (h = {r_h}).",
            True,
            rid,
            panel=self.build_panel(),
            local_vars={"current": f"#{rid}", "VALUE": r_val, "h": r_h},
        )
        self.nodes[rid]["resolved_step"] = step0

        while True:
            self.halt_if_needed("while_loop")
            assert self.current is not None
            cur = self.current
            cid = cur.node_id
            cur_val = self.nodes[cid]["value"]
            cur_h = self.nodes[cid]["h"]
            self.neighbors = []
            self.best_id = None
            self.best_val = None

            self.metrics["expanded"] += 1
            self.metrics["current_depth"] = cur.depth
            exp_step = self.record_local(
                "init_best",
                "init_best",
                f"Đang ở current = #{cid} (VALUE = {cur_val}): chuẩn bị duyệt mọi láng giềng để tìm best_neighbor.",
                False,
                cid,
                panel=self.build_panel(),
                local_vars={"current": f"#{cid}", "VALUE(current)": cur_val, "best_neighbor": "None"},
            )
            if self.nodes[cid]["expanded_step"] is None:
                self.nodes[cid]["expanded_step"] = exp_step

            moves = self.puzzle.get_moves(cur.state)
            best_node: Node | None = None
            if not moves:
                self._finish_stop(cur, None, cur_val, cur_h, "Không còn hành động hợp lệ nào.")
                return

            for idx, move in enumerate(moves, start=1):
                neighbor = self.make_node(cur, move)
                nid = neighbor.node_id
                n_val = self.nodes[nid]["value"]
                n_h = self.nodes[nid]["h"]
                self.neighbors.append({"id": nid, "action": move, "value": n_val, "h": n_h})
                self.record_local(
                    "gen_child",
                    "make_child",
                    f"Thử nước '{move}' ({idx}/{len(moves)}) → láng giềng #{nid} có VALUE = {n_val} (h = {n_h}).",
                    False,
                    cid,
                    candidate_id=nid,
                    panel=self.build_panel(),
                    local_vars={
                        "current": f"#{cid}",
                        "move": move,
                        "neighbor": f"#{nid}",
                        "VALUE(neighbor)": n_val,
                        "lượt": f"{idx}/{len(moves)}",
                    },
                )

                if best_node is None or n_val > (self.best_val if self.best_val is not None else -10**9):
                    prev_text = "None" if best_node is None else f"#{best_node.node_id} (VALUE = {self.best_val})"
                    self.record_local(
                        "hc_better",
                        "eval_neighbor",
                        f"VALUE(#{nid}) = {n_val} tốt hơn best_neighbor cũ ({prev_text}) → cập nhật best_neighbor.",
                        False,
                        cid,
                        candidate_id=nid,
                        panel=self.build_panel(),
                        local_vars={
                            "neighbor": f"#{nid}",
                            "VALUE(neighbor)": n_val,
                            "best_neighbor": prev_text,
                        },
                    )
                    if best_node is not None:
                        self.nodes[best_node.node_id]["local_rejected"] = True
                    best_node = neighbor
                    self.best_id = nid
                    self.best_val = n_val
                    self.record_local(
                        "hc_set_best",
                        "set_best",
                        f"best_neighbor = #{nid} (VALUE = {n_val}).",
                        False,
                        cid,
                        candidate_id=nid,
                        panel=self.build_panel(),
                        local_vars={"best_neighbor": f"#{nid}", "VALUE(best)": n_val},
                    )
                else:
                    self.nodes[nid]["local_rejected"] = True
                    self.metrics["rejected_moves"] += 1
                    st = self.record_local(
                        "hc_not_better",
                        "eval_neighbor",
                        f"VALUE(#{nid}) = {n_val} ≤ VALUE(best_neighbor #{self.best_id}) = {self.best_val} → giữ nguyên best_neighbor.",
                        False,
                        cid,
                        candidate_id=nid,
                        collision_id=self.best_id,
                        panel=self.build_panel(),
                        local_vars={
                            "neighbor": f"#{nid}",
                            "VALUE(neighbor)": n_val,
                            "VALUE(best)": self.best_val,
                        },
                    )
                    self.nodes[nid]["resolved_step"] = st

            assert best_node is not None and self.best_val is not None
            if self.best_val <= cur_val:
                self.nodes[best_node.node_id]["local_rejected"] = True
                self._finish_stop(cur, best_node, cur_val, cur_h, None)
                return

            self.record_local(
                "hc_improve",
                "check_stop",
                f"VALUE(best_neighbor #{best_node.node_id}) = {self.best_val} > VALUE(current #{cid}) = {cur_val} → tiếp tục leo đồi!",
                False,
                cid,
                candidate_id=best_node.node_id,
                panel=self.build_panel(),
                local_vars={"VALUE(best)": self.best_val, "VALUE(current)": cur_val},
            )
            self.rec.explored_order.append(cid)
            self.current = best_node
            self.neighbors = []
            self.best_id = None
            self.best_val = None
            move_step = self.record_local(
                "hc_move",
                "move_cur",
                f"Di chuyển current → #{best_node.node_id} (nước '{best_node.action}', VALUE: {cur_val} → {self.nodes[best_node.node_id]['value']}).",
                True,
                best_node.node_id,
                candidate_id=best_node.node_id,
                panel=self.build_panel(),
                local_vars={
                    "current": f"#{best_node.node_id}",
                    "VALUE": self.nodes[best_node.node_id]["value"],
                    "h": self.nodes[best_node.node_id]["h"],
                },
            )
            self.nodes[best_node.node_id]["resolved_step"] = move_step

    def _finish_stop(
        self, cur: Node, best_node: Node | None, cur_val: int, cur_h: int, extra_reason: str | None
    ) -> None:
        cid = cur.node_id
        bid = best_node.node_id if best_node is not None else None
        bval = self.best_val
        if is_goal(self.puzzle, cur.state):
            sol = solution_node_ids(cur)
            self.status, self.solution_ids = "solved", sol
            self.record_local(
                "goal_late",
                "check_stop",
                f"Không còn láng giềng nào tốt hơn (best = {bval} ≤ current = {cur_val}) và #{cid} LÀ ĐÍCH! "
                f"Lời giải {len(sol) - 1} bước, chi phí g = {cur.path_cost}.",
                True,
                cid,
                candidate_id=bid,
                solution_ids=sol,
                panel=self.build_panel(),
                local_vars={"current": f"#{cid}", "VALUE": cur_val, "is_goal": True},
            )
        else:
            self.status = "local_max"
            kind = "bình nguyên (plateau)" if bval is not None and bval == cur_val else "cực trị địa phương (local maximum)"
            detail = extra_reason or (
                f"VALUE(best_neighbor #{bid}) = {bval} ≤ VALUE(current #{cid}) = {cur_val} → kẹt ở {kind}! "
                f"Dừng tại #{cid} (còn h = {cur_h})."
            )
            self.record_local(
                "hc_local_max",
                "check_stop",
                detail,
                True,
                cid,
                candidate_id=bid,
                panel=self.build_panel(),
                local_vars={
                    "current": f"#{cid}",
                    "VALUE(current)": cur_val,
                    "VALUE(best)": bval if bval is not None else "—",
                    "is_goal": False,
                },
            )


class SimulatedAnnealingTrace(_LocalSearchBase):
    """Ghi vết từng bước cho Simulated Annealing (tất định theo ``seed``)."""

    def __init__(
        self,
        domain: Domain,
        heuristic: str,
        max_nodes: int,
        source_lines: list[dict[str, Any]],
        *,
        t0: float = DEFAULT_SA_T0,
        alpha: float = DEFAULT_SA_ALPHA,
        min_temp: float = DEFAULT_SA_MIN_TEMP,
        seed: int = DEFAULT_SA_SEED,
    ) -> None:
        super().__init__(domain, "simulated_annealing", heuristic, max_nodes, source_lines)
        self.t0 = t0
        self.alpha = alpha
        self.min_temp = min_temp
        self.seed = seed
        self.rng = random.Random(seed)

        self.t = 0
        self.temp: float | None = t0
        self.delta_e: int | None = None
        self.prob: float | None = None
        self.roll: float | None = None
        self.accepted: bool | None = None

    def build_panel(self) -> dict[str, Any]:
        cur = self.current
        return {
            "kind": "simulated_annealing",
            "current_id": cur.node_id if cur is not None else None,
            "value": self.nodes[cur.node_id]["value"] if cur is not None else None,
            "h": self.nodes[cur.node_id]["h"] if cur is not None else None,
            "t": self.t,
            "temp": round(self.temp, 6) if self.temp is not None else None,
            "t0": self.t0,
            "alpha": self.alpha,
            "seed": self.seed,
            "delta_e": self.delta_e,
            "prob": round(self.prob, 4) if self.prob is not None else None,
            "roll": round(self.roll, 4) if self.roll is not None else None,
            "accepted": self.accepted,
        }

    def run(self) -> None:
        try:
            self._search()
        except _Halt:
            pass

    def _search(self) -> None:
        root = self.make_node(None, None)
        self.current = root
        rid = root.node_id
        r_val = self.nodes[rid]["value"]
        r_h = self.nodes[rid]["h"]
        step0 = self.record_local(
            "init_root",
            "init_cur",
            f"Khởi tạo current = #{rid}: VALUE = -h = {r_val} (h = {r_h}), T₀ = {self.t0}, α = {self.alpha}, seed = {self.seed}.",
            True,
            rid,
            panel=self.build_panel(),
            local_vars={"current": f"#{rid}", "VALUE": r_val, "T₀": self.t0, "α": self.alpha},
        )
        self.nodes[rid]["resolved_step"] = step0

        for t in range(1, self.max_nodes + 1):
            assert self.current is not None
            cur = self.current
            cid = cur.node_id
            cur_val = self.nodes[cid]["value"]
            cur_h = self.nodes[cid]["h"]

            if is_goal(self.puzzle, cur.state):
                sol = solution_node_ids(cur)
                self.status, self.solution_ids = "solved", sol
                self.record_local(
                    "goal_late",
                    "check_goal",
                    f"#{cid} LÀ ĐÍCH! Trả về lời giải {len(sol) - 1} bước (chi phí g = {cur.path_cost}) sau {self.t} vòng lặp.",
                    True,
                    cid,
                    solution_ids=sol,
                    panel=self.build_panel(),
                    local_vars={"current": f"#{cid}", "t": self.t, "is_goal": True},
                )
                return

            self.halt_if_needed("for_t")

            self.t = t
            self.delta_e = None
            self.prob = None
            self.roll = None
            self.accepted = None
            self.temp = self.t0 * (self.alpha ** t)

            self.record_local(
                "sa_temp",
                "calc_temp",
                f"Vòng t = {t}: nhiệt độ T = {self.t0} × {self.alpha}^{t} = {self.temp:.4f}.",
                False,
                cid,
                panel=self.build_panel(),
                local_vars={"t": t, "T": round(self.temp, 4), "VALUE(current)": cur_val},
            )

            if self.temp <= self.min_temp:
                self.status = "cooled"
                self.record_local(
                    "sa_cooled",
                    "check_temp",
                    f"Nhiệt độ T = {self.temp:.2e} ≤ {self.min_temp:.0e}: hệ đã nguội hẳn → dừng tại #{cid} (VALUE = {cur_val}, h = {cur_h}).",
                    True,
                    cid,
                    panel=self.build_panel(),
                    local_vars={"t": t, "T": round(self.temp, 6), "is_goal": False},
                )
                return

            moves = self.puzzle.get_moves(cur.state)
            if not moves:
                self.status = "local_max"
                self.record_local(
                    "hc_local_max",
                    "return_end",
                    f"#{cid} không có hành động hợp lệ nào → dừng tại #{cid}.",
                    True,
                    cid,
                    panel=self.build_panel(),
                    local_vars={"current": f"#{cid}", "VALUE": cur_val},
                )
                return

            self.metrics["expanded"] += 1
            self.metrics["current_depth"] = cur.depth

            move = self.rng.choice(moves)
            nxt = self.make_node(cur, move)
            nid = nxt.node_id
            nxt_val = self.nodes[nid]["value"]
            nxt_h = self.nodes[nid]["h"]
            pick_step = self.record_local(
                "gen_child",
                "pick_rand",
                f"Chọn ngẫu nhiên nước '{move}' → next = #{nid} có VALUE = {nxt_val} (h = {nxt_h}).",
                False,
                cid,
                candidate_id=nid,
                panel=self.build_panel(),
                local_vars={"t": t, "move": move, "next": f"#{nid}", "VALUE(next)": nxt_val},
            )
            if self.nodes[cid]["expanded_step"] is None:
                self.nodes[cid]["expanded_step"] = pick_step

            delta_e = nxt_val - cur_val
            self.delta_e = delta_e
            self.record_local(
                "sa_delta",
                "calc_delta",
                f"ΔE = VALUE(#{nid}) - VALUE(#{cid}) = ({nxt_val}) - ({cur_val}) = {delta_e:+d}"
                + (" (tốt hơn)" if delta_e > 0 else " (ngang bằng)" if delta_e == 0 else " (xấu hơn)"),
                False,
                cid,
                candidate_id=nid,
                panel=self.build_panel(),
                local_vars={"ΔE": delta_e, "VALUE(next)": nxt_val, "VALUE(current)": cur_val, "T": round(self.temp, 4)},
            )

            if delta_e > 0:
                self.prob = 1.0
                self.accepted = True
                self.rec.explored_order.append(cid)
                self.current = nxt
                st = self.record_local(
                    "sa_accept",
                    "accept_good",
                    f"ΔE = +{delta_e} > 0 → NHẬN luôn #{nid} làm current (VALUE: {cur_val} → {nxt_val}).",
                    True,
                    nid,
                    candidate_id=nid,
                    panel=self.build_panel(),
                    local_vars={"ΔE": delta_e, "current": f"#{nid}", "VALUE": nxt_val},
                )
                self.nodes[nid]["resolved_step"] = st
            else:
                prob = math.exp(delta_e / self.temp)
                roll = self.rng.random()
                self.prob = prob
                self.roll = roll
                if roll < prob:
                    self.accepted = True
                    self.metrics["accepted_worse"] += 1
                    self.rec.explored_order.append(cid)
                    self.current = nxt
                    st = self.record_local(
                        "sa_accept_worse",
                        "accept_prob",
                        f"ΔE = {delta_e} ≤ 0: p = e^({delta_e}/{self.temp:.3f}) = {prob:.3f}, ngẫu nhiên u = {roll:.3f} < p → "
                        f"CHẤP NHẬN bước {'đi ngang' if delta_e == 0 else 'xấu hơn'} sang #{nid}!",
                        True,
                        nid,
                        candidate_id=nid,
                        panel=self.build_panel(),
                        local_vars={"ΔE": delta_e, "p": round(prob, 4), "u": round(roll, 4), "nhận": True},
                    )
                    self.nodes[nid]["resolved_step"] = st
                else:
                    self.accepted = False
                    self.metrics["rejected_moves"] += 1
                    self.nodes[nid]["local_rejected"] = True
                    st = self.record_local(
                        "sa_reject",
                        "accept_prob",
                        f"ΔE = {delta_e} ≤ 0: p = e^({delta_e}/{self.temp:.3f}) = {prob:.3f}, ngẫu nhiên u = {roll:.3f} ≥ p → "
                        f"TỪ CHỐI #{nid}, giữ nguyên current = #{cid}.",
                        False,
                        cid,
                        candidate_id=nid,
                        panel=self.build_panel(),
                        local_vars={"ΔE": delta_e, "p": round(prob, 4), "u": round(roll, 4), "nhận": False},
                    )
                    self.nodes[nid]["resolved_step"] = st

        assert self.current is not None
        if is_goal(self.puzzle, self.current.state):
            sol = solution_node_ids(self.current)
            self.status, self.solution_ids = "solved", sol
            self.record_local(
                "goal_late",
                "check_goal",
                f"#{self.current.node_id} LÀ ĐÍCH! Lời giải {len(sol) - 1} bước, chi phí g = {self.current.path_cost}.",
                True,
                self.current.node_id,
                solution_ids=sol,
                panel=self.build_panel(),
                local_vars={"current": f"#{self.current.node_id}", "is_goal": True},
            )
            return

        self.status = "limit_reached"
        self.record_local(
            "limit_reached",
            "return_end",
            f"Đã chạy đủ {self.max_nodes} vòng lặp mà chưa đạt đích → dừng tại #{self.current.node_id} "
            f"(VALUE = {self.nodes[self.current.node_id]['value']}, h = {self.nodes[self.current.node_id]['h']}).",
            True,
            self.current.node_id,
            panel=self.build_panel(),
            local_vars={"max_nodes": self.max_nodes, "current": f"#{self.current.node_id}"},
        )


class LocalBeamTrace(_LocalSearchBase):
    """Ghi vết từng bước cho Local Beam Search (giữ k trạng thái song song, tất định theo ``seed``)."""

    def __init__(
        self,
        domain: Domain,
        heuristic: str,
        max_nodes: int,
        source_lines: list[dict[str, Any]],
        *,
        beam_k: int = DEFAULT_BEAM_K,
        beam_seed: int = DEFAULT_BEAM_SEED,
    ) -> None:
        super().__init__(domain, "local_beam", heuristic, max_nodes, source_lines)
        self.beam_k = beam_k
        self.beam_seed = beam_seed
        self.rng = random.Random(beam_seed)
        self.beam: list[Node] = []
        self.candidates: list[dict[str, Any]] = []
        self.step_num = 0
        self.metrics["beam_selected"] = 0

    def current_ids(self) -> list[int]:
        return [node.node_id for node in self.beam]

    def _stats(self) -> tuple[int, float, int]:
        if not self.beam:
            return 0, 0.0, 0
        vals = [int(self.nodes[n.node_id]["value"]) for n in self.beam]
        return max(vals), round(sum(vals) / len(vals), 2), min(vals)

    def build_panel(self) -> dict[str, Any]:
        best_v, mean_v, worst_v = self._stats()
        return {
            "kind": "local_beam",
            "step": self.step_num,
            "k": self.beam_k,
            "seed": self.beam_seed,
            "beam": [
                {
                    "id": n.node_id,
                    "value": self.nodes[n.node_id]["value"],
                    "h": self.nodes[n.node_id]["h"],
                }
                for n in self.beam
            ],
            "candidates": [dict(c) for c in self.candidates],
            "value": best_v,
            "mean_value": mean_v,
            "worst_value": worst_v,
            "h": -best_v,
        }

    def _make_initial_node(self, state: Any) -> Node:
        nid = self.next_id
        self.next_id += 1
        node = Node(state, None, None, 0, nid)
        self.metrics["generated"] += 1
        rec = self.rec.register_node(node, parent_state=None, created_step=len(self.steps))
        h = int(self.h(state))
        rec["h"] = h
        rec["value"] = -h
        rec["f"] = h
        rec["local_rejected"] = False
        return node

    def _init_states(self) -> list[Any]:
        states: list[Any] = []
        if self.domain.random_state is not None:
            seen: set[Any] = set()
            attempts = 0
            while len(states) < self.beam_k and attempts < self.beam_k * 30:
                attempts += 1
                s = self.domain.random_state(self.rng)
                if s not in seen:
                    seen.add(s)
                    states.append(s)
        if not states:
            states = [self.puzzle.start_state]
        return states

    def run(self) -> None:
        try:
            self._search()
        except _Halt:
            pass

    def _record_beam(
        self,
        event: str,
        tag: str,
        message: str,
        macro: bool,
        cur_id: int | None,
        **kw: Any,
    ) -> int:
        panel = self.build_panel()
        self.rec.budget_used += len(panel["beam"]) + len(panel["candidates"]) + 2
        return self.rec.record_step(
            event_type=event,
            code_tag=tag,
            message=message,
            is_macro=macro,
            cur_id=cur_id,
            extra={"local_panel": panel},
            **kw,
        )

    def _search(self) -> None:
        init_states = self._init_states()
        self.beam = [self._make_initial_node(s) for s in init_states]
        self.beam.sort(key=lambda n: (-int(self.nodes[n.node_id]["value"]), n.node_id))
        self.current = self.beam[0]
        top_id = self.current.node_id
        best_v = self.nodes[top_id]["value"]
        s0 = self._record_beam(
            "beam_init",
            "init_beam",
            f"Khởi tạo beam gồm k = {len(self.beam)} trạng thái ngẫu nhiên (seed = {self.beam_seed}), VALUE tốt nhất = {best_v}.",
            True,
            top_id,
            local_vars={"k": self.beam_k, "seed": self.beam_seed, "best_VALUE": best_v},
        )
        for n in self.beam:
            self.nodes[n.node_id]["resolved_step"] = s0

        for n in self.beam:
            if is_goal(self.puzzle, n.state):
                self.current = n
                sol = solution_node_ids(n)
                self.status, self.solution_ids = "solved", sol
                self._record_beam(
                    "goal_late",
                    "check_init",
                    f"Trạng thái khởi tạo #{n.node_id} đã LÀ ĐÍCH (0 bước)!",
                    True,
                    n.node_id,
                    solution_ids=sol,
                    local_vars={"goal": f"#{n.node_id}", "is_goal": True},
                )
                return

        self._record_beam(
            "check_late",
            "check_init",
            f"Chưa có trạng thái đích trong beam ban đầu → bắt đầu lặp sinh láng giềng.",
            False,
            top_id,
            local_vars={"is_goal": False, "beam": len(self.beam)},
        )

        for step_num in range(1, self.max_nodes + 1):
            self.halt_if_needed("for_step")
            self.step_num = step_num
            self.candidates = []
            pool: list[tuple[int, int, Node]] = []
            seen: set[Any] = set()
            seq = 0

            self._record_beam(
                "beam_round",
                "init_succ",
                f"Vòng {step_num}: gom tất cả láng giềng không trùng từ {len(self.beam)} trạng thái trong beam.",
                False,
                self.beam[0].node_id,
                local_vars={"step": step_num, "beam": len(self.beam), "successors": 0},
            )

            for cur in self.beam:
                self.metrics["expanded"] += 1
                self.metrics["current_depth"] = max(self.metrics["current_depth"], cur.depth)
                cid = cur.node_id
                if self.nodes[cid]["expanded_step"] is None:
                    self.nodes[cid]["expanded_step"] = len(self.steps) - 1
                moves = self.puzzle.get_moves(cur.state)
                for move in moves:
                    nxt_state = self.puzzle.apply_move(cur.state, move)
                    if nxt_state in seen:
                        continue
                    seen.add(nxt_state)
                    child = self.make_node(cur, move)
                    nid = child.node_id
                    val = int(self.nodes[nid]["value"])
                    h = int(self.nodes[nid]["h"])
                    self.candidates.append(
                        {"id": nid, "parent_id": cid, "action": move, "value": val, "h": h, "kept": None}
                    )
                    pool.append((val, seq, child))
                    seq += 1
                    self._record_beam(
                        "gen_child",
                        "make_child",
                        f"Từ #{cid} đi '{move}' → ứng viên #{nid} có VALUE = {val} (h = {h}).",
                        False,
                        cid,
                        candidate_id=nid,
                        local_vars={"step": step_num, "from": f"#{cid}", "move": move, "child": f"#{nid}", "VALUE": val},
                    )
                    if is_goal(self.puzzle, child.state):
                        self.current = child
                        sol = solution_node_ids(child)
                        self.status, self.solution_ids = "solved", sol
                        for entry in self.candidates:
                            entry["kept"] = entry["id"] == nid
                        self._record_beam(
                            "goal_late",
                            "check_goal",
                            f"Ứng viên #{nid} LÀ ĐÍCH! Dừng sau {step_num} vòng ({len(sol) - 1} bước từ #{sol[0]}).",
                            True,
                            nid,
                            candidate_id=nid,
                            solution_ids=sol,
                            local_vars={"step": step_num, "child": f"#{nid}", "is_goal": True},
                        )
                        return

            if not pool:
                self.current = max(self.beam, key=lambda n: int(self.nodes[n.node_id]["value"]))
                self.status = "local_max"
                self._record_beam(
                    "hc_local_max",
                    "return_end",
                    f"Không còn láng giềng nào để mở rộng → dừng tại #{self.current.node_id} (VALUE = {self.nodes[self.current.node_id]['value']}).",
                    True,
                    self.current.node_id,
                    local_vars={"best": f"#{self.current.node_id}"},
                )
                return

            pool.sort(key=lambda item: (-item[0], item[1]))
            kept_nodes = [item[2] for item in pool[: self.beam_k]]
            kept_ids = {n.node_id for n in kept_nodes}
            dropped_count = len(pool) - len(kept_nodes)
            self.metrics["rejected_moves"] += dropped_count
            self.metrics["beam_selected"] += len(kept_nodes)

            for entry in self.candidates:
                entry["kept"] = entry["id"] in kept_ids
            self.candidates.sort(key=lambda c: (-c["value"], 0 if c["kept"] else 1, c["id"]))

            for n in self.beam:
                if n.node_id not in self.rec.explored_order:
                    self.rec.explored_order.append(n.node_id)
            for item in pool[self.beam_k :]:
                self.nodes[item[2].node_id]["local_rejected"] = True

            self.beam = kept_nodes
            self.current = self.beam[0]
            best_v, mean_v, worst_v = self._stats()
            sel_step = self._record_beam(
                "beam_select",
                "select_k",
                f"Vòng {step_num}: giữ top {len(kept_nodes)}/{len(pool)} ứng viên tốt nhất "
                f"(VALUE: tốt nhất = {best_v}, TB = {mean_v}, thấp nhất = {worst_v}; loại {dropped_count}).",
                True,
                self.current.node_id,
                local_vars={
                    "step": step_num,
                    "giữ": len(kept_nodes),
                    "loại": dropped_count,
                    "best_VALUE": best_v,
                },
            )
            for item in pool:
                if self.nodes[item[2].node_id]["resolved_step"] is None:
                    self.nodes[item[2].node_id]["resolved_step"] = sel_step

        self.current = max(self.beam, key=lambda n: int(self.nodes[n.node_id]["value"]))
        self.status = "limit_reached"
        self._record_beam(
            "limit_reached",
            "return_end",
            f"Đã chạy đủ {self.max_nodes} vòng lặp mà chưa đạt đích → trả về trạng thái tốt nhất #{self.current.node_id} "
            f"(VALUE = {self.nodes[self.current.node_id]['value']}).",
            True,
            self.current.node_id,
            local_vars={"max_nodes": self.max_nodes, "best": f"#{self.current.node_id}"},
        )


def local_search_trace(
    domain: Domain,
    *,
    algorithm: str,
    max_nodes: int,
    heuristic: str | None,
    sa_t0: float = DEFAULT_SA_T0,
    sa_alpha: float = DEFAULT_SA_ALPHA,
    sa_seed: int = DEFAULT_SA_SEED,
    beam_k: int = DEFAULT_BEAM_K,
    beam_seed: int = DEFAULT_BEAM_SEED,
) -> dict[str, Any]:
    """Chạy Hill-Climbing, Simulated Annealing hoặc Local Beam Search có ghi vết đầy đủ từng bước."""
    source_lines = local_search_lines(algorithm)
    if algorithm == "hill_climbing":
        search: _LocalSearchBase = HillClimbingTrace(domain, heuristic or "", max_nodes, source_lines)
    elif algorithm == "simulated_annealing":
        search = SimulatedAnnealingTrace(
            domain,
            heuristic or "",
            max_nodes,
            source_lines,
            t0=sa_t0,
            alpha=sa_alpha,
            seed=sa_seed,
        )
    elif algorithm == "local_beam":
        search = LocalBeamTrace(
            domain,
            heuristic or "",
            max_nodes,
            source_lines,
            beam_k=beam_k,
            beam_seed=beam_seed,
        )
    else:
        raise ValueError(f"Thuật toán Local Search không hợp lệ: {algorithm!r}")

    search.run()
    final_path_ids = solution_node_ids(search.current) if search.current is not None else []
    extra: dict[str, Any] = {
        "local_search": True,
        "heuristic": heuristic_meta(domain, search.heuristic_name),
        "final_path_ids": final_path_ids,
        "final_node_id": search.current.node_id if search.current is not None else None,
    }
    if algorithm == "simulated_annealing":
        extra["sa_config"] = {
            "t0": sa_t0,
            "alpha": sa_alpha,
            "seed": sa_seed,
            "min_temp": DEFAULT_SA_MIN_TEMP,
        }
    elif algorithm == "local_beam":
        extra["beam_config"] = {
            "k": beam_k,
            "seed": beam_seed,
        }
    return build_result(
        domain=domain,
        algorithm=algorithm,
        status=search.status,
        graph_search=False,
        early_goal_test=False,
        max_nodes=max_nodes,
        source_lines=source_lines,
        nodes=search.nodes,
        steps=search.steps,
        solution_ids=search.solution_ids,
        extra=extra,
    )
