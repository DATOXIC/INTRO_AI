"""Tests for Local Beam Search and AND-OR Graph Search (BUOI11)."""

from __future__ import annotations

import json
import unittest
from typing import Any

from searchviz.core import (
    AND_OR_Graph_Search,
    Local_Beam_Search,
    Problem,
    get_source_lines,
    search_trace,
)
from searchviz.problems.npuzzle import (
    actions_npuzzle,
    cost_npuzzle,
    make_goal_board,
    make_npuzzle_domain,
    manhattan_distance,
    result_npuzzle,
)
from searchviz.problems.vacuum import (
    actions_vacuum,
    cost_vacuum,
    h_dirty,
    is_all_clean,
    make_vacuum_domain,
    result_vacuum,
    results_vacuum_erratic,
)
from searchviz.web.api import handle


def _verify_plan_tree(plan: dict[str, Any], nodes: list[dict[str, Any]]) -> None:
    """Every action node in the conditional plan must be solved with all branches valid."""
    if plan["type"] == "goal":
        node = nodes[plan["node_id"]]
        assert node["node_kind"] == "or"
        assert node["ao_status"] == "solved"
        return
    assert plan["type"] == "action"
    and_node = nodes[plan["node_id"]]
    assert and_node["node_kind"] == "and"
    assert and_node["ao_status"] == "solved"
    assert len(plan["branches"]) >= 1
    for branch in plan["branches"]:
        _verify_plan_tree(branch["plan"], nodes)


class TestLocalBeamSearch(unittest.TestCase):
    def test_pure_and_trace_are_deterministic_for_same_seed_vacuum(self) -> None:
        domain = make_vacuum_domain((0, True, True, True))
        r1 = search_trace(domain, algorithm="local_beam", heuristic="dirty", beam_k=3, beam_seed=7)
        r2 = search_trace(domain, algorithm="local_beam", heuristic="dirty", beam_k=3, beam_seed=7)
        self.assertEqual(r1["status"], r2["status"])
        self.assertEqual(r1["steps"], r2["steps"])
        self.assertEqual(r1["nodes"], r2["nodes"])
        self.assertEqual(r1["beam_config"], {"k": 3, "seed": 7})

        problem = Problem(domain.start_state, domain.goal, actions_vacuum, result_vacuum, cost_vacuum)
        path = Local_Beam_Search(
            problem,
            h_dirty,
            k=3,
            random_state=domain.random_state,
            seed=7,
        )
        self.assertTrue(is_all_clean(path[-1]))
        self.assertEqual(r1["status"], "solved")

    def test_npuzzle_beam_respects_size_and_selection_invariants(self) -> None:
        goal = make_goal_board(3)
        start = ((1, 2, 3), (4, 0, 6), (7, 5, 8))
        domain = make_npuzzle_domain(start, goal)
        res = search_trace(domain, algorithm="local_beam", heuristic="manhattan", beam_k=4, beam_seed=42, max_nodes=1200)
        self.assertIn(res["status"], ("solved", "local_max", "limit_reached"))
        self.assertTrue(res["local_search"])
        # Strict JSON check (no NaN / Infinity)
        json.dumps(res, allow_nan=False)

        for step in res["steps"]:
            self.assertLessEqual(len(step["frontier_ids"]), 4)
            if step["event_type"] == "beam_select":
                cands = step["local_panel"]["candidates"]
                kept = [c["value"] for c in cands if c.get("kept") is True]
                dropped = [c["value"] for c in cands if c.get("kept") is False]
                if kept and dropped:
                    self.assertGreaterEqual(min(kept), max(dropped))

        lines = get_source_lines("local_beam")
        tags = {item["tag"] for item in lines}
        for step in res["steps"]:
            self.assertIn(step["code_tag"], tags)

        # Pure function returns valid non-empty path
        problem = Problem(start, goal, actions_npuzzle, result_npuzzle, cost_npuzzle)
        path = Local_Beam_Search(problem, lambda s: manhattan_distance(s, goal), k=4, random_state=domain.random_state, seed=42)
        self.assertGreaterEqual(len(path), 1)


class TestAndOrGraphSearch(unittest.TestCase):
    def test_erratic_vacuum_2_rooms_produces_conditional_plan(self) -> None:
        start = (0, True, True)
        domain = make_vacuum_domain(start)
        res = search_trace(domain, algorithm="and_or", depth_limit=6, max_nodes=1000)
        self.assertEqual(res["status"], "solved")
        self.assertTrue(res["and_or"])
        self.assertTrue(res["nondeterministic"])
        self.assertIsNotNone(res["conditional_plan"])
        self.assertIsNotNone(res["plan_depth"])
        _verify_plan_tree(res["conditional_plan"], res["nodes"])
        json.dumps(res, allow_nan=False)

        # Verify pure function agrees that a valid conditional plan exists
        problem = Problem(start, domain.goal, actions_vacuum, result_vacuum, cost_vacuum)
        plan = AND_OR_Graph_Search(problem, get_results=results_vacuum_erratic, max_depth=6)
        self.assertIsNotNone(plan)

        # Ensure nondeterministic split occurred in the recorded AND nodes
        and_nodes = [n for n in res["nodes"] if n["node_kind"] == "and"]
        self.assertTrue(any((n.get("outcome_total") or 0) > 1 for n in and_nodes))

    def test_erratic_vacuum_3_rooms_solves_with_depth_limit(self) -> None:
        domain = make_vacuum_domain((0, True, True, True))
        res = search_trace(domain, algorithm="and_or", depth_limit=8, max_nodes=2000)
        self.assertEqual(res["status"], "solved")
        _verify_plan_tree(res["conditional_plan"], res["nodes"])

    def test_depth_limit_stops_and_or_with_failure(self) -> None:
        domain = make_vacuum_domain((0, True, True, True))
        res = search_trace(domain, algorithm="and_or", depth_limit=1, max_nodes=500)
        self.assertEqual(res["status"], "failure")
        self.assertIsNone(res["conditional_plan"])
        events = [s["event_type"] for s in res["steps"]]
        self.assertIn("cutoff", events)

    def test_npuzzle_deterministic_and_or_solves_shallow_board(self) -> None:
        goal = make_goal_board(3)
        start = ((1, 2, 3), (4, 0, 6), (7, 5, 8))
        domain = make_npuzzle_domain(start, goal)
        res = search_trace(domain, algorithm="and_or", depth_limit=4, max_nodes=1000)
        self.assertEqual(res["status"], "solved")
        self.assertFalse(res["nondeterministic"])
        self.assertEqual(res["plan_depth"], 2)
        _verify_plan_tree(res["conditional_plan"], res["nodes"])

        lines = get_source_lines("and_or")
        tags = {item["tag"] for item in lines}
        for step in res["steps"]:
            self.assertIn(step["code_tag"], tags)


class TestBuoi11Api(unittest.TestCase):
    def test_local_beam_api_defaults_and_validation(self) -> None:
        status, res = handle(
            "POST",
            "/api/solve",
            {"problem": "vacuum", "algorithm": "local_beam", "beam_k": 3, "beam_seed": 11, "start_state": {"robot": 0, "dirt": [True, True]}},
        )
        self.assertEqual(status, 200)
        self.assertEqual(res["algorithm"], "local_beam")
        self.assertEqual(res["beam_config"], {"k": 3, "seed": 11})

        for bad in (
            {"beam_k": True},
            {"beam_k": 0},
            {"beam_k": 11},
            {"beam_k": "3"},
            {"beam_seed": True},
            {"beam_seed": -1},
        ):
            payload = {"problem": "vacuum", "algorithm": "local_beam", "start_state": {"robot": 0, "dirt": [True, True]}, **bad}
            st, body = handle("POST", "/api/solve", payload)
            self.assertEqual(st, 400, msg=repr(bad))
            self.assertIn("error", body)

    def test_and_or_api_default_depth_limit(self) -> None:
        status, res = handle(
            "POST",
            "/api/solve",
            {"problem": "vacuum", "algorithm": "and_or", "start_state": {"robot": 0, "dirt": [True, True]}},
        )
        self.assertEqual(status, 200)
        self.assertEqual(res["algorithm"], "and_or")
        self.assertEqual(res["depth_limit"], 6)
        self.assertEqual(res["status"], "solved")


if __name__ == "__main__":
    unittest.main()
