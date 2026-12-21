"""Tests for Sensorless & Partial-Observable belief-state search (BUOI12)."""

from __future__ import annotations

import json
import unittest

from searchviz.core import (
    BeliefProblem,
    Partial_Observable_BFS,
    Partial_Observable_DFS,
    Sensorless_BFS,
    Sensorless_DFS,
    get_source_lines,
    search_trace,
)
from searchviz.problems.npuzzle import (
    actions_npuzzle_all,
    make_goal_board,
    make_npuzzle_belief,
    make_npuzzle_domain,
    percept_npuzzle_blank,
    percept_npuzzle_blank_right,
    result_npuzzle_wall,
)
from searchviz.problems.vacuum import (
    actions_vacuum,
    is_all_clean,
    make_vacuum_belief,
    make_vacuum_domain,
    percept_vacuum,
    result_vacuum,
)
from searchviz.web.api import handle


class TestSensorlessSearch(unittest.TestCase):
    def test_vacuum_sensorless_bfs_and_dfs_solve_full_belief(self) -> None:
        all_states = make_vacuum_belief((0, True, True), "all")
        self.assertEqual(len(all_states), 8)
        domain = make_vacuum_domain((0, True, True), initial_belief=all_states)

        bfs = search_trace(domain, algorithm="sensorless_bfs", depth_limit=6, max_nodes=300)
        self.assertEqual(bfs["status"], "solved")
        self.assertEqual(bfs["initial_belief_size"], 8)
        self.assertEqual(bfs["summary"]["solution_length"], 4)
        self.assertEqual(bfs["nodes"][bfs["solution_ids"][-1]]["belief_size"], 1)
        json.dumps(bfs, allow_nan=False)

        dfs = search_trace(domain, algorithm="sensorless_dfs", depth_limit=6, max_nodes=300)
        self.assertEqual(dfs["status"], "solved")
        self.assertEqual(dfs["nodes"][dfs["solution_ids"][-1]]["belief_size"], 1)
        json.dumps(dfs, allow_nan=False)

        # Pure functions agree
        bp = BeliefProblem(all_states, is_all_clean, actions_vacuum, result_vacuum)
        self.assertEqual(len(Sensorless_BFS(bp)) - 1, 4)
        self.assertIsNotNone(Sensorless_DFS(bp, max_depth=6))

        # Source lines tags match every step
        for algo, res in (("sensorless_bfs", bfs), ("sensorless_dfs", dfs)):
            tags = {item["tag"] for item in get_source_lines(algo)}
            for step in res["steps"]:
                self.assertIn(step["code_tag"], tags)

    def test_npuzzle_sensorless_diff_blank_solves_in_two_steps(self) -> None:
        goal = make_goal_board(3)
        b0 = make_npuzzle_belief(goal, goal, "diff_blank")
        domain = make_npuzzle_domain(b0[0], goal, initial_belief=b0)
        res = search_trace(domain, algorithm="sensorless_bfs", depth_limit=6, max_nodes=300)
        self.assertEqual(res["status"], "solved")
        self.assertEqual(res["summary"]["solution_length"], 2)
        self.assertTrue(any(s["event_type"] == "belief_shrink" for s in res["steps"]))
        json.dumps(res, allow_nan=False)

        bp = BeliefProblem(b0, goal, actions_npuzzle_all, result_npuzzle_wall)
        self.assertEqual(len(Sensorless_BFS(bp)) - 1, 2)


class TestPartialObservableSearch(unittest.TestCase):
    def test_vacuum_po_obs_current_and_full_all(self) -> None:
        obs = make_vacuum_belief((0, True, True), "obs_current")
        self.assertEqual(len(obs), 2)
        domain_obs = make_vacuum_domain((0, True, True), initial_belief=obs)
        for algo in ("po_bfs", "po_dfs"):
            res = search_trace(domain_obs, algorithm=algo, depth_limit=6, max_nodes=300)
            self.assertEqual(res["status"], "solved", msg=algo)
            self.assertIsNotNone(res["conditional_plan"])
            json.dumps(res, allow_nan=False)

        all_states = make_vacuum_belief((0, True, True), "all")
        domain_all = make_vacuum_domain((0, True, True), initial_belief=all_states)
        res_all_dfs = search_trace(domain_all, algorithm="po_dfs", depth_limit=6, max_nodes=300)
        self.assertEqual(res_all_dfs["status"], "solved")
        self.assertEqual(res_all_dfs["conditional_plan"]["type"], "percept_split")
        self.assertEqual(len(res_all_dfs["conditional_plan"]["branches"]), 4)

        bp_obs = BeliefProblem(obs, is_all_clean, actions_vacuum, result_vacuum, percept_fn=percept_vacuum)
        self.assertIsNotNone(Partial_Observable_BFS(bp_obs))
        self.assertIsNotNone(Partial_Observable_DFS(bp_obs))

    def test_npuzzle_same_blank_fails_with_blank_only_and_solves_with_blank_right(self) -> None:
        goal = make_goal_board(3)
        b0 = make_npuzzle_belief(goal, goal, "same_blank")

        d_fail = make_npuzzle_domain(b0[0], goal, initial_belief=b0, sensor_mode="blank")
        r_fail = search_trace(d_fail, algorithm="po_dfs", depth_limit=5, max_nodes=600)
        self.assertEqual(r_fail["status"], "failure")
        self.assertIsNone(r_fail["conditional_plan"])

        d_ok = make_npuzzle_domain(b0[0], goal, initial_belief=b0, sensor_mode="blank_right")
        r_ok = search_trace(d_ok, algorithm="po_bfs", depth_limit=5, max_nodes=600)
        self.assertEqual(r_ok["status"], "solved")
        self.assertEqual(r_ok["conditional_plan"]["type"], "percept_split")
        self.assertEqual(len(r_ok["conditional_plan"]["branches"]), 2)
        json.dumps(r_ok, allow_nan=False)

        bp_fail = BeliefProblem(b0, goal, actions_npuzzle_all, result_npuzzle_wall, percept_fn=percept_npuzzle_blank)
        bp_ok = BeliefProblem(b0, goal, actions_npuzzle_all, result_npuzzle_wall, percept_fn=percept_npuzzle_blank_right)
        self.assertIsNone(Partial_Observable_DFS(bp_fail, max_depth=5))
        self.assertIsNotNone(Partial_Observable_BFS(bp_ok, max_depth=4))


class TestBuoi12Api(unittest.TestCase):
    def test_api_validation_and_defaults(self) -> None:
        st, body = handle(
            "POST",
            "/api/solve",
            {"problem": "vacuum", "algorithm": "sensorless_bfs", "belief_mode": "all", "start_state": {"robot": 0, "dirt": [True, True]}},
        )
        self.assertEqual(st, 200)
        self.assertEqual(body["depth_limit"], 6)
        self.assertEqual(body["status"], "solved")

        st_bad_mode, _ = handle(
            "POST",
            "/api/solve",
            {"problem": "vacuum", "algorithm": "sensorless_bfs", "belief_mode": "nope", "start_state": {"robot": 0, "dirt": [True, True]}},
        )
        self.assertEqual(st_bad_mode, 400)

        st_bad_sensor, _ = handle(
            "POST",
            "/api/solve",
            {"problem": "npuzzle", "algorithm": "po_bfs", "sensor_mode": "laser", "size": 3, "start_board": [[1, 2, 3], [4, 5, 6], [7, 0, 8]]},
        )
        self.assertEqual(st_bad_sensor, 400)

        st_4rooms, _ = handle(
            "POST",
            "/api/solve",
            {"problem": "vacuum", "algorithm": "sensorless_bfs", "belief_mode": "all", "start_state": {"robot": 0, "dirt": [True, True, True, True]}},
        )
        self.assertEqual(st_4rooms, 400)


if __name__ == "__main__":
    unittest.main()
