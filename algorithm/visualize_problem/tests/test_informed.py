"""Greedy BFS, A* và RBFS: khớp bản chạy thuần, tối ưu khi heuristic chấp nhận được, và từng bước ghi vết nhất quán."""

from __future__ import annotations

import heapq
import json
import unittest
from typing import Any

from searchviz.core import A_Star, Domain, Greedy_BFS, Problem, RBFS, UCS_fast, is_goal, search_trace
from searchviz.problems import get_presets
from searchviz.problems.npuzzle import make_goal_board, make_npuzzle_domain, shuffle_solvable
from searchviz.problems.vacuum import make_vacuum_domain, validate_vacuum_state
from searchviz.web.api import handle

BIG = 3000
ALGOS = ("greedy", "astar", "rbfs")


def domains() -> list[tuple[str, Any]]:
    out = []
    goal = make_goal_board(3)
    for seed, steps in ((1, 3), (2, 6), (3, 8), (4, 10)):
        out.append((f"npuzzle{seed}", make_npuzzle_domain(shuffle_solvable(goal, steps=steps, seed=seed), goal)))
    for preset in get_presets():
        if preset["problem"] == "vacuum" and preset["rooms"] <= 3:
            out.append((preset["id"], make_vacuum_domain(validate_vacuum_state(preset["start_state"]))))
    return out


def pure_problem(domain: Any) -> Problem:
    return Problem(domain.start_state, domain.goal, domain.get_moves, domain.apply_move, domain.step_cost)


def states_of(trace: dict[str, Any]) -> list[Any]:
    return [trace["nodes"][i]["state"] for i in trace["solution_ids"]]


def cost_of(trace: dict[str, Any]) -> int:
    return trace["summary"]["solution_cost"]


def run_pure(algo: str, domain: Any, heuristic: str, graph: bool = True) -> Any:
    fn = {"greedy": Greedy_BFS, "astar": A_Star, "rbfs": RBFS}[algo]
    return fn(pure_problem(domain), domain.heuristics[heuristic], graph)


def optimal_cost(domain: Any, start: Any | None = None) -> int | None:
    """Chi phí tối ưu bằng UCS thuần (Dijkstra), làm chuẩn so sánh."""
    problem = pure_problem(domain)
    root = start if start is not None else domain.start_state
    best = {root: 0}
    heap = [(0, 0, root)]
    n = 0
    while heap:
        cost, _, state = heapq.heappop(heap)
        if best[state] < cost:
            continue
        if is_goal(problem, state):
            return cost
        for move in domain.get_moves(state):
            nxt = domain.apply_move(state, move)
            new = cost + domain.step_cost(state, move)
            if nxt not in best or new < best[nxt]:
                best[nxt] = new
                n += 1
                heapq.heappush(heap, (new, n, nxt))
    return None


class MatchesPureAlgorithm(unittest.TestCase):
    def test_trace_equals_pure_run(self) -> None:
        for name, domain in domains():
            for algo in ALGOS:
                for heuristic in domain.heuristics:
                    with self.subTest(case=name, algo=algo, heuristic=heuristic):
                        trace = search_trace(domain, algorithm=algo, heuristic=heuristic, max_nodes=BIG)
                        pure = run_pure(algo, domain, heuristic)
                        self.assertEqual(trace["status"], "solved")
                        self.assertEqual([domain.state_to_json(s) for s in pure], states_of(trace))

    def test_astar_and_rbfs_are_optimal_with_admissible_heuristics(self) -> None:
        for name, domain in domains():
            best = optimal_cost(domain)
            for algo in ("astar", "rbfs"):
                for heuristic in domain.heuristics:
                    with self.subTest(case=name, algo=algo, heuristic=heuristic):
                        trace = search_trace(domain, algorithm=algo, heuristic=heuristic, max_nodes=BIG)
                        self.assertEqual(cost_of(trace), best)

    def test_greedy_can_be_worse_than_optimal_but_never_better(self) -> None:
        for name, domain in domains():
            best = optimal_cost(domain)
            trace = search_trace(domain, algorithm="greedy", max_nodes=BIG)
            self.assertGreaterEqual(cost_of(trace), best, name)

    def test_default_heuristic_is_used_when_none_is_given(self) -> None:
        domain = domains()[0][1]
        default = search_trace(domain, algorithm="astar", max_nodes=BIG)
        named = search_trace(domain, algorithm="astar", heuristic=domain.default_heuristic, max_nodes=BIG)
        self.assertEqual(default["summary"], named["summary"])
        self.assertEqual(default["heuristic"]["id"], domain.default_heuristic)


class HeuristicsAreAdmissible(unittest.TestCase):
    def check(self, domain: Any, states: list[Any]) -> None:
        for name, h in domain.heuristics.items():
            for state in states:
                true = optimal_cost(domain, state)
                with self.subTest(heuristic=name, state=state):
                    self.assertIsNotNone(true)
                    self.assertGreaterEqual(true, h(state))

    def test_vacuum_heuristics_never_overestimate_and_are_zero_at_goal(self) -> None:
        for rooms in (2, 3, 4):
            states = [
                (robot, *dirt)
                for robot in range(rooms)
                for mask in range(2 ** rooms)
                for dirt in [tuple(bool(mask >> i & 1) for i in range(rooms))]
            ]
            domain = make_vacuum_domain(states[0])
            self.check(domain, states)
            for name, h in domain.heuristics.items():
                for state in states:
                    if not any(state[1:]):
                        self.assertEqual(h(state), 0, (name, state))

    def test_vacuum_dirty_travel_is_exact(self) -> None:
        domain = make_vacuum_domain((0, True, True, True))
        for state in [(0, True, False, True), (2, True, False, False), (1, False, True, True)]:
            self.assertEqual(domain.heuristics["dirty_travel"](state), optimal_cost(domain, state))

    def test_npuzzle_heuristics_never_overestimate(self) -> None:
        goal = make_goal_board(3)
        states = [shuffle_solvable(goal, steps=steps, seed=seed) for seed in range(1, 5) for steps in (3, 6, 9)]
        domain = make_npuzzle_domain(states[0], goal)
        self.check(domain, states)
        self.assertEqual({name: h(goal) for name, h in domain.heuristics.items()}, {k: 0 for k in domain.heuristics})

    def test_weighted_manhattan_is_at_least_plain_manhattan(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(goal, goal)
        for seed in range(1, 6):
            board = shuffle_solvable(goal, steps=9, seed=seed)
            self.assertGreaterEqual(domain.heuristics["manhattan_w"](board), domain.heuristics["manhattan"](board))


def weighted_graph(
    edges: dict[str, dict[str, int]], h: dict[str, int], start: str = "S", goal: str = "G"
) -> Domain:
    return Domain(
        kind="graph", start_state=start, goal=goal, get_moves=lambda s: list(edges[s]), apply_move=lambda s, m: m,
        state_to_json=lambda s: s, node_extras=lambda s, p, m: {}, solvability={}, goal_description=goal,
        result_fields={}, step_cost=lambda s, m: edges[s][m],
        heuristics={"h": lambda s: h[s]}, default_heuristic="h",
    )


class BestFirstSteps(unittest.TestCase):
    # S -> X (5), S -> Y (1), Y -> X (1), X -> G (10): X được sinh ra trước với g = 5, rồi có đường rẻ hơn g = 2.
    edges = {"S": {"X": 5, "Y": 1}, "Y": {"X": 1}, "X": {"G": 10}, "G": {}}
    h = {"S": 0, "X": 0, "Y": 0, "G": 0}

    def trace(self, algo: str, **kw: Any) -> dict[str, Any]:
        return search_trace(weighted_graph(self.edges, self.h), algorithm=algo, max_nodes=BIG, **kw)

    def test_astar_accepts_cheaper_path_and_skips_the_stale_node(self) -> None:
        trace = self.trace("astar")
        self.assertEqual(trace["status"], "solved")
        self.assertEqual(cost_of(trace), 12)
        cheaper = [s for s in trace["steps"] if s["event_type"] == "cheaper"]
        self.assertEqual(len(cheaper), 1)
        nodes = trace["nodes"]
        new, old = nodes[cheaper[0]["candidate_id"]], nodes[cheaper[0]["collision_id"]]
        self.assertEqual((old["state"], old["path_cost"], new["path_cost"]), ("X", 5, 2))
        self.assertEqual(old["superseded_by"], new["id"])
        self.assertEqual(new["replaces"], old["id"])
        self.assertIn(old["id"], cheaper[0]["frontier_ids"])
        stale = [s for s in trace["steps"] if s["event_type"] == "skip_stale"]
        self.assertEqual([s["cur_id"] for s in stale], [old["id"]])
        self.assertEqual(trace["summary"]["skipped_stale"], 1)
        self.assertEqual(old["discarded_step"], stale[0]["index"])

    def test_astar_skips_a_costlier_duplicate(self) -> None:
        # X (g = 1) được sinh trước; sau đó Y sinh lại X với g = 6 (đắt hơn) nên bị reached chặn.
        trace = search_trace(
            weighted_graph({"S": {"X": 1, "Y": 1}, "X": {"G": 1}, "Y": {"X": 5}, "G": {}}, self.h),
            algorithm="astar", max_nodes=BIG,
        )
        skips = [s for s in trace["steps"] if s["event_type"] == "skip_reached"]
        self.assertTrue(skips)
        blocked = trace["nodes"][skips[0]["candidate_id"]]
        self.assertTrue(blocked["is_duplicate"])
        self.assertEqual(blocked["duplicate_reason"], "reached")
        self.assertEqual(trace["summary"]["solution_length"], 2)

    def test_greedy_never_replaces_a_reached_state(self) -> None:
        trace = self.trace("greedy")
        self.assertEqual(trace["status"], "solved")
        self.assertFalse([s for s in trace["steps"] if s["event_type"] in ("cheaper", "skip_stale")])
        self.assertTrue([s for s in trace["steps"] if s["event_type"] == "skip_reached"])

    def test_greedy_can_follow_a_worse_path_than_astar(self) -> None:
        # Greedy bị h đánh lừa đi qua A (rẻ về h nhưng đắt về g), A* chọn đường B rẻ hơn.
        edges = {"S": {"A": 1, "B": 2}, "A": {"G": 10}, "B": {"G": 2}, "G": {}}
        h = {"S": 3, "A": 1, "B": 2, "G": 0}
        domain = weighted_graph(edges, h)
        greedy = search_trace(domain, algorithm="greedy", max_nodes=BIG)
        astar = search_trace(domain, algorithm="astar", max_nodes=BIG)
        self.assertEqual((cost_of(greedy), cost_of(astar)), (11, 4))

    def test_tree_search_has_no_reached_and_no_stale_check(self) -> None:
        for algo in ("greedy", "astar"):
            trace = self.trace(algo, graph_search=False)
            with self.subTest(algo=algo):
                self.assertFalse([s for s in trace["steps"] if "seen_ids" in s])
                self.assertFalse(
                    [s for s in trace["steps"] if s["event_type"] in ("skip_reached", "cheaper", "skip_stale")]
                )
                tags = {line["tag"] for line in trace["source_lines"]}
                self.assertFalse(tags & {"init_reached", "check_reached", "update_reached", "check_stale"})

    def test_greedy_tree_search_loops_until_the_safety_limit(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(shuffle_solvable(goal, steps=10, seed=4), goal)
        graph = search_trace(domain, algorithm="greedy", max_nodes=60)
        tree = search_trace(domain, algorithm="greedy", graph_search=False, max_nodes=60)
        self.assertEqual(graph["status"], "solved")
        self.assertEqual(tree["status"], "limit_reached")


class StepsAreConsistent(unittest.TestCase):
    def test_frontier_is_listed_in_pop_order(self) -> None:
        for name, domain in domains():
            for algo in ("greedy", "astar"):
                trace = search_trace(domain, algorithm=algo, max_nodes=BIG)
                nodes = trace["nodes"]
                for step in trace["steps"]:
                    keys = [nodes[i]["f"] for i in step["frontier_ids"]]
                    with self.subTest(case=name, algo=algo, step=step["index"]):
                        self.assertEqual(keys, sorted(keys))

    def test_pop_takes_the_smallest_key_and_the_frontier_head_is_next(self) -> None:
        for name, domain in domains():
            trace = search_trace(domain, algorithm="astar", max_nodes=BIG)
            nodes, steps = trace["nodes"], trace["steps"]
            for prev, step in zip(steps, steps[1:]):
                if step["event_type"] == "dequeue":
                    with self.subTest(case=name, step=step["index"]):
                        self.assertEqual(step["cur_id"], prev["frontier_ids"][0])
                        self.assertNotIn(step["cur_id"], step["frontier_ids"])
                        self.assertLessEqual(
                            nodes[step["cur_id"]]["f"], min([nodes[i]["f"] for i in step["frontier_ids"]] or [10 ** 9])
                        )

    def test_nodes_carry_g_h_f(self) -> None:
        domain = domains()[1][1]
        for algo, expected in (("astar", lambda n: n["path_cost"] + n["h"]), ("greedy", lambda n: n["h"]), ("rbfs", lambda n: n["path_cost"] + n["h"])):
            trace = search_trace(domain, algorithm=algo, max_nodes=BIG)
            for n in trace["nodes"]:
                with self.subTest(algo=algo, node=n["id"]):
                    self.assertEqual(n["f"], expected(n))
                    self.assertEqual(n["h"], domain.heuristics[domain.default_heuristic](domain.start_state) if n["id"] == 0 else n["h"])

    def test_reached_holds_exactly_one_node_per_state(self) -> None:
        for name, domain in domains():
            for algo in ("greedy", "astar"):
                trace = search_trace(domain, algorithm=algo, max_nodes=BIG)
                nodes = trace["nodes"]
                for step in trace["steps"]:
                    if "seen_ids" not in step or step["event_type"] == "init":
                        continue
                    states = [json.dumps(nodes[i]["state"]) for i in step["seen_ids"]]
                    with self.subTest(case=name, algo=algo, step=step["index"]):
                        self.assertEqual(len(states), len(set(states)))
                        for waiting in step["frontier_ids"]:
                            if algo == "greedy":
                                self.assertIn(waiting, step["seen_ids"])

    def test_pruned_nodes_are_marked_and_counted(self) -> None:
        domain = domains()[1][1]
        trace = search_trace(domain, algorithm="astar", max_nodes=BIG)
        pruned = [n for n in trace["nodes"] if n["is_duplicate"]]
        self.assertTrue(pruned)
        self.assertEqual(trace["summary"]["skipped_explored"], len(pruned))
        for n in pruned:
            self.assertEqual(n["duplicate_reason"], "reached")
            self.assertEqual(trace["nodes"][n["duplicate_of"]]["state"], n["state"])

    def test_astar_expands_fewer_nodes_with_a_better_heuristic(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(shuffle_solvable(goal, steps=12, seed=7), goal)
        expanded = {
            h: search_trace(domain, algorithm="astar", heuristic=h, max_nodes=BIG)["summary"]["nodes_expanded"]
            for h in ("misplaced", "manhattan", "manhattan_w")
        }
        self.assertLessEqual(expanded["manhattan"], expanded["misplaced"])
        self.assertLessEqual(expanded["manhattan_w"], expanded["manhattan"])

    def test_vacuum_exact_heuristic_makes_astar_go_straight(self) -> None:
        domain = make_vacuum_domain((0, True, True, True))
        trace = search_trace(domain, algorithm="astar", heuristic="dirty_travel", max_nodes=BIG)
        self.assertEqual(trace["summary"]["nodes_expanded"], trace["summary"]["solution_length"])


class RbfsSteps(unittest.TestCase):
    def test_frames_match_the_call_stack(self) -> None:
        for name, domain in domains():
            trace = search_trace(domain, algorithm="rbfs", max_nodes=BIG)
            for step in trace["steps"]:
                with self.subTest(case=name, step=step["index"]):
                    self.assertEqual([f["id"] for f in step["rbfs_frames"]], step["frontier_ids"])

    def test_child_limit_is_min_of_parent_limit_and_alternative(self) -> None:
        for name, domain in domains():
            trace = search_trace(domain, algorithm="rbfs", max_nodes=BIG)
            steps = trace["steps"]
            for i, step in enumerate(steps):
                if step["event_type"] != "dequeue" or len(step["rbfs_frames"]) < 2:
                    continue
                parent, child = step["rbfs_frames"][-2], step["rbfs_frames"][-1]
                inf = float("inf")
                value = lambda x: inf if x == "∞" else x  # noqa: E731
                with self.subTest(case=name, step=i):
                    self.assertEqual(value(child["f_limit"]), min(value(parent["f_limit"]), value(parent["alt"])))
                    self.assertEqual(child["f"], next(s["f"] for s in parent["succ"] if s["id"] == child["id"]))

    def test_backed_up_f_never_decreases_along_a_path(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(shuffle_solvable(goal, steps=10, seed=4), goal)
        trace = search_trace(domain, algorithm="rbfs", max_nodes=BIG)
        for step in trace["steps"]:
            for frame in step["rbfs_frames"]:
                for s in frame["succ"]:
                    if s["f"] is not None and frame["f"] != "∞" and s["f"] != "∞":
                        self.assertGreaterEqual(s["f"], frame["f"])

    def test_rbfs_forgets_and_regenerates_nodes(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(shuffle_solvable(goal, steps=10, seed=4), goal)
        rbfs = search_trace(domain, algorithm="rbfs", max_nodes=BIG)
        astar = search_trace(domain, algorithm="astar", max_nodes=BIG)
        self.assertTrue([s for s in rbfs["steps"] if s["event_type"] == "backup"])
        self.assertGreater(rbfs["summary"]["nodes_generated"], len(rbfs["nodes"]))
        self.assertGreaterEqual(rbfs["summary"]["nodes_expanded"], astar["summary"]["nodes_expanded"])
        self.assertEqual(cost_of(rbfs), cost_of(astar))
        self.assertLessEqual(max(len(s["frontier_ids"]) for s in rbfs["steps"]), rbfs["solution_ids"].__len__() + 12)

    def test_trace_is_strict_json(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(shuffle_solvable(goal, steps=8, seed=3), goal)
        for algo in ALGOS:
            json.dumps(search_trace(domain, algorithm=algo, max_nodes=BIG), allow_nan=False)

    def test_dead_end_returns_infinity(self) -> None:
        domain = weighted_graph({"S": {"A": 1}, "A": {}, "G": {}}, {"S": 1, "A": 1, "G": 0})
        trace = search_trace(domain, algorithm="rbfs", max_nodes=BIG)
        self.assertEqual(trace["status"], "failure")
        self.assertTrue([s for s in trace["steps"] if s["event_type"] == "dead_end"])
        failed = [s for s in trace["steps"] if s["event_type"] == "update_f"]
        self.assertEqual(failed[-1]["rbfs_frames"][-1]["succ"][0]["f"], "∞")

    def test_cycle_check_toggle(self) -> None:
        domain = make_vacuum_domain((0, True, True))
        on = search_trace(domain, algorithm="rbfs", graph_search=True, max_nodes=BIG)
        off = search_trace(domain, algorithm="rbfs", graph_search=False, max_nodes=BIG)
        self.assertTrue([s for s in on["steps"] if s["event_type"] == "skip_cycle"])
        self.assertFalse([s for s in off["steps"] if s["event_type"] == "skip_cycle"])
        self.assertNotIn("check_cycle", {line["tag"] for line in off["source_lines"]})
        self.assertGreaterEqual(off["summary"]["nodes_generated"], on["summary"]["nodes_generated"])

    def test_safety_limit_stops_a_runaway_search(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(shuffle_solvable(goal, steps=12, seed=7), goal)
        trace = search_trace(domain, algorithm="rbfs", graph_search=False, max_nodes=40)
        self.assertIn(trace["status"], ("limit_reached", "solved"))
        self.assertLessEqual(trace["summary"]["nodes_expanded"], 40)


class SourceLinesAndApi(unittest.TestCase):
    def test_source_lines_are_read_only_and_cover_every_step(self) -> None:
        domain = domains()[1][1]
        for algo in ALGOS:
            for graph in (True, False):
                trace = search_trace(domain, algorithm=algo, graph_search=graph, max_nodes=BIG)
                tags = {line["tag"] for line in trace["source_lines"]}
                with self.subTest(algo=algo, graph=graph):
                    self.assertTrue(all(line["locked"] and not line["can_up"] for line in trace["source_lines"]))
                    self.assertTrue({s["code_tag"] for s in trace["steps"]} <= tags)

    def test_api_lists_algorithms_and_heuristics(self) -> None:
        status, data = handle("GET", "/api/presets")
        self.assertEqual(status, 200)
        for algo in ALGOS:
            self.assertIn(algo, data["algorithms"])
        self.assertEqual([h["id"] for h in data["heuristics"]["npuzzle"]], ["manhattan", "manhattan_w", "misplaced"])
        self.assertEqual([h["id"] for h in data["heuristics"]["vacuum"]], ["dirty", "dirty_travel"])

    def test_api_solves_and_validates_the_heuristic(self) -> None:
        payload = {"problem": "vacuum", "algorithm": "astar", "start_state": {"robot": 0, "dirt": [True, True]}}
        status, data = handle("POST", "/api/solve", {**payload, "heuristic": "dirty_travel"})
        self.assertEqual((status, data["status"], data["heuristic"]["id"]), (200, "solved", "dirty_travel"))
        self.assertTrue(data["informed"])
        status, data = handle("POST", "/api/solve", {**payload, "heuristic": "nope"})
        self.assertEqual(status, 400)
        status, data = handle("POST", "/api/solve", {**payload, "heuristic": 5})
        self.assertEqual(status, 400)

    def test_unsolvable_board_is_blocked_for_the_new_algorithms(self) -> None:
        board = [[1, 2, 3], [4, 5, 6], [8, 7, 0]]
        for algo in ALGOS:
            status, data = handle("POST", "/api/solve", {"problem": "npuzzle", "algorithm": algo, "start_board": board})
            self.assertEqual((status, data["status"]), (200, "unsolvable_blocked"))
            self.assertTrue(data["source_lines"])

    def test_old_algorithms_are_unaffected(self) -> None:
        domain = domains()[1][1]
        pure = UCS_fast(pure_problem(domain))
        trace = search_trace(domain, algorithm="ucs_fast", max_nodes=BIG)
        self.assertEqual([domain.state_to_json(s) for s in pure], states_of(trace))
        self.assertNotIn("informed", trace)


if __name__ == "__main__":
    unittest.main()
