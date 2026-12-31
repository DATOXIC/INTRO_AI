"""Tests for Adversarial Search visualization (Minimax, Alpha-Beta Pruning, Expectimax)."""

from __future__ import annotations

import json
import unittest

from searchviz.core import get_source_lines, search_trace
from searchviz.problems.game_tree import make_adversarial_domain, presets
from searchviz.web.api import handle


class TestAdversarialSearch(unittest.TestCase):
    def test_aima_figure_52_minimax_alphabeta_expectimax(self) -> None:
        domain = make_adversarial_domain("aima_52")
        mm = search_trace(domain, algorithm="minimax")
        ab = search_trace(domain, algorithm="alpha_beta")
        ex = search_trace(domain, algorithm="expectimax")

        for algo, res in (("minimax", mm), ("alpha_beta", ab), ("expectimax", ex)):
            self.assertEqual(res["status"], "solved", msg=algo)
            self.assertTrue(res["adversarial"])
            json.dumps(res, allow_nan=False)
            tags = {item["tag"] for item in get_source_lines(algo)}
            for step in res["steps"]:
                self.assertIn(step["code_tag"], tags)

        self.assertEqual(mm["root_value"], 3)
        self.assertEqual(ab["root_value"], 3)
        self.assertEqual(mm["best_action"], ab["best_action"])
        self.assertEqual(mm["adv_stats"]["leaves"], 9)
        self.assertEqual(ab["adv_stats"]["leaves"], 7)
        self.assertEqual(ab["adv_stats"]["pruned"], 2)
        self.assertAlmostEqual(ex["root_value"], 7.67, places=2)

    def test_ab_deep_triggers_both_alpha_and_beta_cutoffs(self) -> None:
        domain = make_adversarial_domain("ab_deep")
        mm = search_trace(domain, algorithm="minimax")
        ab = search_trace(domain, algorithm="alpha_beta")
        self.assertEqual(mm["root_value"], ab["root_value"])
        self.assertLess(ab["adv_stats"]["leaves"], mm["adv_stats"]["leaves"])
        cutoffs = {s["adv_panel"].get("cutoff") for s in ab["steps"] if s["event_type"] == "adv_prune"}
        self.assertEqual(cutoffs, {"alpha", "beta"})

    def test_tictactoe_endgame_and_tactical_alpha_beta_prunes_significantly(self) -> None:
        for gid in ("ttt_endgame", "ttt_tactical"):
            domain = make_adversarial_domain(gid)
            mm = search_trace(domain, algorithm="minimax")
            ab = search_trace(domain, algorithm="alpha_beta")
            self.assertEqual(mm["root_value"], ab["root_value"], msg=gid)
            self.assertEqual(mm["best_action"], ab["best_action"], msg=gid)
            self.assertLess(ab["adv_stats"]["leaves"], mm["adv_stats"]["leaves"], msg=gid)
            self.assertGreater(ab["adv_stats"]["pruned"], 0, msg=gid)
            json.dumps(ab, allow_nan=False)

    def test_api_validation_and_presets(self) -> None:
        self.assertEqual(len(presets()), 4)
        st, body = handle("POST", "/api/solve", {"problem": "adversarial", "algorithm": "alpha_beta", "game_id": "aima_52"})
        self.assertEqual(st, 200)
        self.assertEqual(body["root_value"], 3)

        st_bad_prob, _ = handle("POST", "/api/solve", {"problem": "vacuum", "algorithm": "minimax", "start_state": {"robot": 0, "dirt": [True, True]}})
        self.assertEqual(st_bad_prob, 400)

        st_bad_algo, _ = handle("POST", "/api/solve", {"problem": "adversarial", "algorithm": "bfs", "game_id": "aima_52"})
        self.assertEqual(st_bad_algo, 400)

        st_bad_game, _ = handle("POST", "/api/solve", {"problem": "adversarial", "algorithm": "minimax", "game_id": "chess"})
        self.assertEqual(st_bad_game, 400)


if __name__ == "__main__":
    unittest.main()
