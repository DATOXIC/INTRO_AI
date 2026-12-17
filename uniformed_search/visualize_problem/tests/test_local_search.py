"""Hill-Climbing và Simulated Annealing: khớp bản chạy thuần, bất biến O(1) bộ nhớ / lịch nguội, và kiểm thử API."""

from __future__ import annotations

import json
import math
import unittest
from typing import Any

from searchviz.core import (
    Domain,
    Hill_Climbing,
    Problem,
    Simulated_Annealing,
    search_trace,
)
from searchviz.problems.npuzzle import make_goal_board, make_npuzzle_domain
from searchviz.problems.vacuum import make_vacuum_domain
from searchviz.web.api import handle

ALGOS = ("hill_climbing", "simulated_annealing")


def pure_problem(domain: Domain) -> Problem:
    return Problem(domain.start_state, domain.goal, domain.get_moves, domain.apply_move, domain.step_cost)


def final_states(trace: dict[str, Any]) -> list[Any]:
    return [trace["nodes"][i]["state"] for i in trace["final_path_ids"]]


def toy_graph(
    edges: dict[str, list[str]], h: dict[str, int], start: str = "S", goal: str = "G"
) -> Domain:
    return Domain(
        kind="graph",
        start_state=start,
        goal=goal,
        get_moves=lambda s: list(edges[s]),
        apply_move=lambda s, m: m,
        state_to_json=lambda s: s,
        node_extras=lambda s, p, m: {},
        solvability={},
        goal_description=goal,
        result_fields={},
        heuristics={"h": lambda s: h[s]},
        default_heuristic="h",
    )


class MatchesPureAlgorithm(unittest.TestCase):
    def test_hill_climbing_matches_pure_on_8puzzle_and_vacuum(self) -> None:
        goal = make_goal_board(3)
        cases = [
            ("8puzzle_slide", make_npuzzle_domain(((1, 2, 3), (4, 0, 6), (7, 5, 8)), goal), "manhattan"),
            ("8puzzle_already_goal", make_npuzzle_domain(goal, goal), "manhattan"),
            ("vacuum_plateau", make_vacuum_domain((0, True, True)), "dirty"),
            ("vacuum_exact", make_vacuum_domain((0, True, True)), "dirty_travel"),
        ]
        for name, domain, heuristic in cases:
            with self.subTest(case=name):
                trace = search_trace(domain, algorithm="hill_climbing", heuristic=heuristic, max_nodes=300)
                pure = Hill_Climbing(pure_problem(domain), domain.heuristics[heuristic], max_steps=300)
                self.assertEqual([domain.state_to_json(s) for s in pure], final_states(trace))

    def test_simulated_annealing_matches_pure_deterministically_for_same_seed(self) -> None:
        goal = make_goal_board(3)
        cases = [
            ("8puzzle_slide", make_npuzzle_domain(((1, 2, 3), (4, 0, 6), (7, 5, 8)), goal), "manhattan"),
            ("vacuum_both", make_vacuum_domain((0, True, True)), "dirty"),
            ("vacuum_already_clean", make_vacuum_domain((0, False, False)), "dirty"),
        ]
        for name, domain, heuristic in cases:
            for seed in (42, 7, 123):
                with self.subTest(case=name, seed=seed):
                    trace = search_trace(
                        domain,
                        algorithm="simulated_annealing",
                        heuristic=heuristic,
                        max_nodes=300,
                        sa_t0=2.0,
                        sa_alpha=0.98,
                        sa_seed=seed,
                    )
                    pure = Simulated_Annealing(
                        pure_problem(domain),
                        domain.heuristics[heuristic],
                        t0=2.0,
                        alpha=0.98,
                        max_steps=300,
                        seed=seed,
                    )
                    self.assertEqual([domain.state_to_json(s) for s in pure], final_states(trace))


class LocalSearchBehavior(unittest.TestCase):
    def test_hill_climbing_solves_slide_8puzzle_in_2_steps(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(((1, 2, 3), (4, 0, 6), (7, 5, 8)), goal)
        trace = search_trace(domain, algorithm="hill_climbing", max_nodes=100)
        self.assertEqual(trace["status"], "solved")
        self.assertEqual(trace["summary"]["solution_length"], 2)
        self.assertEqual(trace["summary"]["max_frontier_size"], 1)

    def test_hill_climbing_stops_at_plateau_on_vacuum_dirty_and_solves_with_dirty_travel(self) -> None:
        domain = make_vacuum_domain((0, True, True))
        stuck = search_trace(domain, algorithm="hill_climbing", heuristic="dirty", max_nodes=100)
        self.assertEqual(stuck["status"], "local_max")
        self.assertIsNone(stuck["solution_ids"])
        self.assertEqual(len(stuck["final_path_ids"]), 2)
        self.assertTrue(any(s["event_type"] == "hc_local_max" for s in stuck["steps"]))

        solved = search_trace(domain, algorithm="hill_climbing", heuristic="dirty_travel", max_nodes=100)
        self.assertEqual(solved["status"], "solved")
        self.assertEqual(solved["summary"]["solution_length"], 3)

    def test_simulated_annealing_escapes_vacuum_plateau_and_reaches_goal(self) -> None:
        domain = make_vacuum_domain((0, True, True))
        trace = search_trace(
            domain, algorithm="simulated_annealing", heuristic="dirty", max_nodes=300, sa_t0=2.0, sa_alpha=0.98, sa_seed=42
        )
        self.assertEqual(trace["status"], "solved")
        self.assertIsNotNone(trace["solution_ids"])
        self.assertTrue(any(s["event_type"] == "sa_accept_worse" for s in trace["steps"]))

    def test_dead_end_stops_cleanly_for_both_algorithms(self) -> None:
        domain = toy_graph({"S": [], "G": []}, {"S": 3, "G": 0})
        for algo in ALGOS:
            with self.subTest(algo=algo):
                trace = search_trace(domain, algorithm=algo, max_nodes=50)
                self.assertEqual(trace["status"], "local_max")
                self.assertIsNone(trace["solution_ids"])

    def test_simulated_annealing_cools_to_min_temp_when_unreachable(self) -> None:
        # Đồ thị 2 đỉnh không chứa đích: T0 = 0.05, alpha = 0.5 -> nguội dưới 1e-6 sau ~16 vòng.
        domain = toy_graph({"S": ["A"], "A": ["S"], "G": []}, {"S": 5, "A": 5, "G": 0})
        trace = search_trace(
            domain, algorithm="simulated_annealing", max_nodes=200, sa_t0=0.05, sa_alpha=0.5, sa_seed=1
        )
        self.assertEqual(trace["status"], "cooled")
        self.assertTrue(any(s["event_type"] == "sa_cooled" for s in trace["steps"]))


class LocalSearchInvariants(unittest.TestCase):
    def test_memory_is_strictly_o1_and_hc_value_strictly_increases(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(((1, 2, 3), (4, 0, 6), (7, 5, 8)), goal)
        trace = search_trace(domain, algorithm="hill_climbing", max_nodes=100)
        nodes = trace["nodes"]
        last_val = nodes[0]["value"]
        for step in trace["steps"]:
            self.assertLessEqual(len(step["frontier_ids"]), 1)
            if step["event_type"] == "hc_move":
                cur_val = nodes[step["cur_id"]]["value"]
                self.assertGreater(cur_val, last_val)
                last_val = cur_val

    def test_sa_temperature_strictly_decreases_and_probability_matches(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(((1, 2, 3), (4, 0, 6), (7, 5, 8)), goal)
        trace = search_trace(
            domain, algorithm="simulated_annealing", max_nodes=300, sa_t0=2.0, sa_alpha=0.98, sa_seed=42
        )
        prev_t = None
        for step in trace["steps"]:
            self.assertLessEqual(len(step["frontier_ids"]), 1)
            panel = step["local_panel"]
            if step["event_type"] == "sa_temp":
                if prev_t is not None:
                    self.assertLess(panel["temp"], prev_t)
                prev_t = panel["temp"]
            if step["event_type"] in ("sa_accept_worse", "sa_reject"):
                expected_p = round(math.exp(panel["delta_e"] / panel["temp"]), 4)
                self.assertAlmostEqual(panel["prob"], expected_p, places=3)
                if step["event_type"] == "sa_accept_worse":
                    self.assertLess(panel["roll"], panel["prob"] + 1e-4)
                else:
                    self.assertGreaterEqual(panel["roll"], panel["prob"] - 1e-4)

    def test_source_lines_cover_all_steps_and_trace_is_strict_json(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(((1, 2, 3), (4, 0, 6), (7, 5, 8)), goal)
        for algo in ALGOS:
            with self.subTest(algo=algo):
                trace = search_trace(domain, algorithm=algo, max_nodes=200)
                tags = {line["tag"] for line in trace["source_lines"]}
                self.assertTrue(all(line["locked"] and not line["can_up"] for line in trace["source_lines"]))
                self.assertTrue({s["code_tag"] for s in trace["steps"]} <= tags)
                json.dumps(trace, allow_nan=False)


class LocalSearchApiTests(unittest.TestCase):
    def test_api_presets_lists_local_search_algorithms(self) -> None:
        status, data = handle("GET", "/api/presets")
        self.assertEqual(status, 200)
        for algo in ALGOS:
            self.assertIn(algo, data["algorithms"])

    def test_api_validates_sa_parameters(self) -> None:
        base = {"problem": "vacuum", "algorithm": "simulated_annealing", "start_state": {"robot": 0, "dirt": [True, True]}}
        status, data = handle("POST", "/api/solve", {**base, "sa_t0": 3.0, "sa_alpha": 0.95, "sa_seed": 7})
        self.assertEqual(status, 200)
        self.assertTrue(data["local_search"])
        self.assertEqual(data["sa_config"]["seed"], 7)

        for bad in (
            {"sa_t0": -1},
            {"sa_t0": True},
            {"sa_t0": float("nan")},
            {"sa_alpha": 1.5},
            {"sa_alpha": "0.9"},
            {"sa_seed": -5},
            {"sa_seed": True},
        ):
            with self.subTest(bad=bad):
                st, _ = handle("POST", "/api/solve", {**base, **bad})
                self.assertEqual(st, 400)


if __name__ == "__main__":
    unittest.main()
