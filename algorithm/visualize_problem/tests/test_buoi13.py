"""Tests for CSP Map Coloring visualization (Backtracking, Forward Checking, AC-3/MAC — BUOI13)."""

from __future__ import annotations

import json
import unittest

from searchviz.core import get_source_lines, search_trace
from searchviz.problems.map_coloring import make_map_coloring_domain, presets
from searchviz.web.api import handle


def _assert_valid_coloring(res: dict) -> None:
    edges = res["csp_map"]["edges"]
    sol_id = res["solution_ids"][-1]
    asgn = res["nodes"][sol_id]["state"]["assignment"]
    self.assert_ok = True
    assert len(asgn) == len(res["csp_map"]["variables"])
    for u, v in edges:
        assert asgn[u] != asgn[v], f"Conflict on edge ({u}, {v}): {asgn[u]}"


class TestMapColoringCSP(unittest.TestCase):
    def test_australia_3_colors_solved_by_all_three_algorithms(self) -> None:
        domain = make_map_coloring_domain("australia", num_colors=3)
        for algo in ("csp_bt", "csp_fc", "csp_ac3", "csp_mac"):
            res = search_trace(domain, algorithm=algo, max_nodes=300)
            self.assertEqual(res["status"], "solved", msg=algo)
            self.assertTrue(res["csp"])
            json.dumps(res, allow_nan=False)
            sol_id = res["solution_ids"][-1]
            asgn = res["nodes"][sol_id]["state"]["assignment"]
            self.assertEqual(len(asgn), 7)
            for u, v in res["csp_map"]["edges"]:
                self.assertNotEqual(asgn[u], asgn[v], msg=f"{algo} ({u},{v})")
            tags = {item["tag"] for item in get_source_lines(algo)}
            for step in res["steps"]:
                self.assertIn(step["code_tag"], tags)

    def test_australia_2_colors_pruning_hierarchy(self) -> None:
        domain = make_map_coloring_domain("australia", num_colors=2)
        bt = search_trace(domain, algorithm="csp_bt")
        fc = search_trace(domain, algorithm="csp_fc")
        mac = search_trace(domain, algorithm="csp_mac")
        for res in (bt, fc, mac):
            self.assertEqual(res["status"], "failure")
            json.dumps(res, allow_nan=False)
        self.assertGreater(bt["csp_stats"]["assigns"], fc["csp_stats"]["assigns"])
        self.assertGreater(fc["csp_stats"]["assigns"], mac["csp_stats"]["assigns"])
        self.assertEqual(mac["csp_stats"]["assigns"], 2)

    def test_aus_trap_ac3_detects_inconsistency_with_zero_assignments(self) -> None:
        domain = make_map_coloring_domain("aus_trap", num_colors=3)
        ac3 = search_trace(domain, algorithm="csp_ac3")
        self.assertEqual(ac3["status"], "failure")
        self.assertEqual(ac3["csp_stats"]["assigns"], 0)
        self.assertEqual(ac3["csp_stats"]["backtracks"], 0)
        self.assertGreater(ac3["csp_stats"]["pruned"], 0)

    def test_six_regions_3_colors_mac_solves_without_backtracking(self) -> None:
        domain = make_map_coloring_domain("six_regions", num_colors=3)
        bt = search_trace(domain, algorithm="csp_bt")
        mac = search_trace(domain, algorithm="csp_mac")
        self.assertEqual(bt["status"], "solved")
        self.assertEqual(mac["status"], "solved")
        self.assertGreater(bt["csp_stats"]["backtracks"], 0)
        self.assertEqual(mac["csp_stats"]["backtracks"], 0)

    def test_api_validation_and_presets(self) -> None:
        self.assertGreaterEqual(len(presets()), 4)
        st, body = handle(
            "POST",
            "/api/solve",
            {"problem": "map_coloring", "algorithm": "csp_mac", "map_id": "australia", "csp_colors": 3, "csp_var_order": "mrv"},
        )
        self.assertEqual(st, 200)
        self.assertEqual(body["status"], "solved")
        self.assertEqual(body["csp_var_order"], "mrv")

        st_wrong_prob, _ = handle(
            "POST",
            "/api/solve",
            {"problem": "vacuum", "algorithm": "csp_bt", "start_state": {"robot": 0, "dirt": [True, True]}},
        )
        self.assertEqual(st_wrong_prob, 400)

        st_wrong_algo, _ = handle(
            "POST",
            "/api/solve",
            {"problem": "map_coloring", "algorithm": "bfs", "map_id": "australia"},
        )
        self.assertEqual(st_wrong_algo, 400)

        st_bad_colors, _ = handle(
            "POST",
            "/api/solve",
            {"problem": "map_coloring", "algorithm": "csp_fc", "map_id": "australia", "csp_colors": 1},
        )
        self.assertEqual(st_bad_colors, 400)


if __name__ == "__main__":
    unittest.main()
