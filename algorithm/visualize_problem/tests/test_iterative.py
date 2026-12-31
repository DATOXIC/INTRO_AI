"""DLS và IDS không đệ quy (frontier + explored + seen): khớp bản chạy thuần, khớp bản đệ quy về lời giải, và ba mảng
trong từng bước phải nhất quán (seen = đúng các trạng thái đang chờ trong frontier)."""

from __future__ import annotations

import unittest
from typing import Any

from searchviz.core import CUTOFF, DLS, DLS_iter, IDS, IDS_iter, Domain, Node, Problem, child_node, is_goal, search_trace
from searchviz.problems.npuzzle import make_goal_board, make_npuzzle_domain, shuffle_solvable
from searchviz.problems.vacuum import make_vacuum_domain, validate_vacuum_state
from searchviz.problems import get_presets
from searchviz.web.api import handle

BIG = 3000


def domains() -> list[tuple[str, Any]]:
    out = []
    goal = make_goal_board(3)
    for seed, steps in ((1, 3), (2, 5), (3, 6)):
        out.append((f"npuzzle{seed}", make_npuzzle_domain(shuffle_solvable(goal, steps=steps, seed=seed), goal)))
    for preset in get_presets():
        if preset["problem"] == "vacuum" and preset["rooms"] <= 3:
            out.append((preset["id"], make_vacuum_domain(validate_vacuum_state(preset["start_state"]))))
    return out


def pure_problem(domain: Any) -> Problem:
    return Problem(domain.start_state, domain.goal, domain.get_moves, domain.apply_move, domain.step_cost)


def states_of(trace: dict[str, Any]) -> list[Any]:
    return [trace["nodes"][i]["state"] for i in trace["solution_ids"]]


def outcome(trace: dict[str, Any]) -> str:
    return trace["status"]


class MatchesPureAlgorithm(unittest.TestCase):
    def test_dls_trace_equals_pure_run(self) -> None:
        for name, domain in domains():
            for graph in (True, False):
                for limit in range(0, 5):
                    with self.subTest(case=name, graph=graph, limit=limit):
                        trace = search_trace(
                            domain, algorithm="dls_it", graph_search=graph, depth_limit=limit, max_nodes=BIG
                        )
                        pure = DLS_iter(pure_problem(domain), limit, graph)
                        if pure == CUTOFF:
                            self.assertEqual(outcome(trace), "cutoff")
                        elif pure is None:
                            self.assertEqual(outcome(trace), "failure")
                        else:
                            self.assertEqual(outcome(trace), "solved")
                            self.assertEqual([domain.state_to_json(s) for s in pure], states_of(trace))

    def test_ids_trace_equals_pure_run(self) -> None:
        for name, domain in domains():
            for graph in (True, False):
                with self.subTest(case=name, graph=graph):
                    trace = search_trace(domain, algorithm="ids_it", graph_search=graph, max_nodes=BIG)
                    pure = IDS_iter(pure_problem(domain), graph_search=graph)
                    self.assertEqual(outcome(trace), "solved")
                    self.assertEqual(trace["summary"]["solution_length"], len(pure) - 1)


class AgreesWithRecursiveVersion(unittest.TestCase):
    """Cùng một bài, cùng giới hạn: bản lặp tìm ra lời giải khi và chỉ khi bản đệ quy tìm ra."""

    def test_dls_solves_exactly_when_recursive_does(self) -> None:
        for name, domain in domains():
            for limit in range(0, 6):
                with self.subTest(case=name, limit=limit):
                    pure = pure_problem(domain)
                    rec = DLS(pure, limit, True)
                    it = DLS_iter(pure, limit, True)
                    self.assertEqual(isinstance(rec, list), isinstance(it, list))
                    if isinstance(it, list):
                        self.assertLessEqual(len(it) - 1, limit)
                    if rec is None:
                        self.assertIsNone(it)

    def test_ids_finds_the_shallowest_solution(self) -> None:
        for name, domain in domains():
            with self.subTest(case=name):
                pure = pure_problem(domain)
                self.assertEqual(len(IDS_iter(pure)), len(IDS(pure)))

    def test_ids_same_depth_as_bfs_solution(self) -> None:
        for name, domain in domains():
            with self.subTest(case=name):
                bfs = search_trace(domain, algorithm="bfs", max_nodes=BIG)
                ids = search_trace(domain, algorithm="ids_it", max_nodes=BIG)
                self.assertEqual(ids["summary"]["solution_length"], bfs["summary"]["solution_length"])


class SeenMustKeepSmallestDepth(unittest.TestCase):
    """Nếu seen chỉ nhớ "đã thấy" thì đường ngắn hơn bị chặn và mất lời giải trong giới hạn. Ở đây không được mất."""

    @staticmethod
    def problem(graph: dict[str, list[str]]) -> Problem:
        return Problem("S", "G", lambda s: list(graph[s]), lambda s, m: m)

    def test_shorter_path_found_later_is_accepted_again(self) -> None:
        # X được mở rộng trước Z (X nằm trên đỉnh ngăn xếp), nên T được thấy ở tầng 3 (S-X-Y-T) trước khi Z cho
        # T ở tầng 2. Với limit 3, T ở tầng 3 chỉ là cutoff; phải nhận lại T ở tầng 2 mới tới được G.
        p = self.problem({"S": ["X", "Z"], "X": ["Y"], "Y": ["T"], "Z": ["T"], "T": ["G"], "G": []})
        self.assertEqual(DLS_iter(p, 3, True), ["S", "Z", "T", "G"])
        self.assertEqual(IDS_iter(p, graph_search=True), ["S", "Z", "T", "G"])

    def test_without_reopening_the_solution_would_be_lost(self) -> None:
        # Bản "seen chỉ nhớ đã thấy": chặn mọi child có trạng thái đã thấy, bất kể tầng.
        def naive(p: Problem, limit: int) -> Any:
            root = Node(p.start_state)
            frontier, seen, cut = [root], {root.state}, False
            while frontier:
                cur = frontier.pop()
                if is_goal(p, cur.state):
                    return cur
                if cur.depth == limit:
                    cut = True
                    continue
                for move in reversed(p.get_moves(cur.state)):
                    child = child_node(p, cur, move)
                    if child.state not in seen:
                        seen.add(child.state)
                        frontier.append(child)
            return CUTOFF if cut else None

        p = self.problem({"S": ["X", "Z"], "X": ["Y"], "Y": ["T"], "Z": ["T"], "T": ["G"], "G": []})
        self.assertEqual(naive(p, 3), CUTOFF)
        self.assertIsInstance(DLS_iter(p, 3, True), list)

    def test_tree_search_needs_no_arrays_but_repeats_work(self) -> None:
        p = self.problem({"S": ["X", "Z"], "X": ["Y"], "Y": ["T"], "Z": ["T"], "T": ["G"], "G": []})
        self.assertEqual(DLS_iter(p, 3, False), ["S", "Z", "T", "G"])


def graph_domain(graph: dict[str, list[str]], goal: str = "G") -> Domain:
    return Domain(
        kind="graph", start_state="S", goal=goal, get_moves=lambda s: list(graph[s]), apply_move=lambda s, m: m,
        state_to_json=lambda s: s, node_extras=lambda s, p, m: {}, solvability={}, goal_description=goal, result_fields={},
    )


class WaitingStates(unittest.TestCase):
    """seen chặn child khi trạng thái của nó đang chờ sẵn trong frontier (ở tầng nông hơn)."""

    graph = {"S": ["X", "T"], "X": ["Y"], "Y": ["T"], "T": ["G"], "G": []}

    def test_child_equal_to_a_waiting_state_is_skipped_by_seen(self) -> None:
        # S đẩy T rồi X (X ở đỉnh). X -> Y -> T: T tầng 3 trùng T đang chờ ở tầng 1, nên bị seen chặn.
        trace = search_trace(graph_domain(self.graph), algorithm="dls_it", depth_limit=3, max_nodes=BIG)
        self.assertEqual(trace["status"], "solved")
        self.assertEqual(trace["summary"]["solution_length"], 2)
        skips = [s for s in trace["steps"] if s["event_type"] == "skip_seen"]
        self.assertEqual(len(skips), 1)
        nodes = trace["nodes"]
        blocked, holder = nodes[skips[0]["candidate_id"]], nodes[skips[0]["collision_id"]]
        self.assertEqual((blocked["state"], blocked["depth"], blocked["duplicate_reason"]), ("T", 3, "frontier"))
        self.assertEqual((holder["state"], holder["depth"]), ("T", 1))
        self.assertIn(skips[0]["collision_id"], skips[0]["frontier_ids"])
        self.assertIn(skips[0]["collision_id"], skips[0]["seen_ids"])

    def test_tree_search_has_no_such_gate(self) -> None:
        trace = search_trace(
            graph_domain(self.graph), algorithm="dls_it", graph_search=False, depth_limit=3, max_nodes=BIG
        )
        self.assertFalse([s for s in trace["steps"] if s["event_type"] in ("skip_seen", "skip_explored")])
        self.assertGreater(trace["summary"]["nodes_generated"], 4)


class StepsAreConsistent(unittest.TestCase):
    @staticmethod
    def settled(step: dict[str, Any]) -> bool:
        """seen được tạo ở dòng sau ``frontier = [root]``, và vừa pop xong nút thì tạm lệch một bước."""
        return step["event_type"] not in ("init_root", "init", "init_explored", "dequeue")  # seen lệch frontier 1 bước

    def test_seen_is_exactly_the_states_waiting_in_the_frontier(self) -> None:
        for name, domain in domains():
            for algo in ("dls_it", "ids_it"):
                trace = search_trace(domain, algorithm=algo, depth_limit=4, max_nodes=BIG)
                nodes = trace["nodes"]
                for step in trace["steps"]:
                    if not self.settled(step):
                        continue
                    with self.subTest(case=name, algo=algo, step=step["index"]):
                        waiting = sorted((str(nodes[n]["state"]), nodes[n]["depth"]) for n in step["frontier_ids"])
                        seen = sorted((str(nodes[n]["state"]), nodes[n]["depth"]) for n in step["seen_ids"])
                        if step["event_type"] == "update_seen":  # đã ghi seen, chưa push
                            cand = nodes[step["candidate_id"]]
                            waiting = sorted(waiting + [(str(cand["state"]), cand["depth"])])
                        self.assertEqual(waiting, seen)
                        self.assertEqual(len({s for s, _ in waiting}), len(waiting), "một trạng thái chỉ chờ một lần")

    def test_depths_never_exceed_limit_and_explored_is_unique(self) -> None:
        for name, domain in domains():
            for algo in ("dls_it", "ids_it"):
                trace = search_trace(domain, algorithm=algo, depth_limit=3, max_nodes=BIG)
                nodes = trace["nodes"]
                for step in trace["steps"]:
                    with self.subTest(case=name, algo=algo, step=step["index"]):
                        limit = step["round_limit"]
                        for nid in step["frontier_ids"]:
                            self.assertLessEqual(nodes[nid]["depth"], limit)
                        explored_states = [str(nodes[n]["state"]) for n in step["explored_ids"]]
                        self.assertEqual(len(explored_states), len(set(explored_states)))

    def test_children_are_pruned_only_by_smaller_or_equal_depth(self) -> None:
        domain = make_vacuum_domain(validate_vacuum_state({"robot": 0, "dirt": [True, True]}))
        trace = search_trace(domain, algorithm="dls_it", depth_limit=5, max_nodes=BIG)
        pruned = [n for n in trace["nodes"] if n["is_duplicate"]]
        self.assertTrue(pruned)
        for n in pruned:
            self.assertIn(n["duplicate_reason"], ("explored", "frontier"))
            holder = trace["nodes"][n["duplicate_of"]]
            self.assertEqual(holder["state"], n["state"])
            self.assertLessEqual(holder["depth"], n["depth"])

    def test_shorter_path_is_taken_again(self) -> None:
        domain = make_vacuum_domain(validate_vacuum_state({"robot": 0, "dirt": [True, True, True]}))
        trace = search_trace(domain, algorithm="dls_it", depth_limit=5, max_nodes=BIG)
        self.assertEqual(trace["status"], "solved")
        shorter = [s for s in trace["steps"] if s["event_type"] == "shorter"]
        self.assertTrue(shorter)
        for s in shorter:
            self.assertLess(trace["nodes"][s["candidate_id"]]["depth"], trace["nodes"][s["collision_id"]]["depth"])

    def test_source_lines_follow_option_and_are_read_only(self) -> None:
        domain = make_vacuum_domain(validate_vacuum_state({"robot": 0, "dirt": [True, True]}))
        for algo in ("dls_it", "ids_it"):
            for graph in (True, False):
                trace = search_trace(domain, algorithm=algo, graph_search=graph, max_nodes=BIG)
                tags = [line["tag"] for line in trace["source_lines"]]
                for tag in ("init_explored", "init_seen", "leave_seen", "add_explored", "check_explored", "check_seen", "update_seen"):
                    self.assertEqual(tag in tags, graph, tag)
                self.assertTrue(all(line["locked"] and not line["unit"] for line in trace["source_lines"]))
                self.assertEqual([line["line"] for line in trace["source_lines"]], list(range(1, len(tags) + 1)))
                for step in trace["steps"]:
                    self.assertIn(step["code_tag"], tags)
                if not graph:
                    self.assertTrue(all(step["seen_ids"] == [] and step["explored_ids"] == [] for step in trace["steps"]))


class Results(unittest.TestCase):
    def test_unreachable_goal(self) -> None:
        domain = make_vacuum_domain(validate_vacuum_state({"robot": 0, "dirt": [True, True]}))
        impossible = domain.__class__(**{**domain.__dict__, "goal": lambda s: False})
        graph = search_trace(impossible, algorithm="dls_it", graph_search=True, depth_limit=20, max_nodes=BIG)
        tree = search_trace(impossible, algorithm="dls_it", graph_search=False, depth_limit=4, max_nodes=BIG)
        ids = search_trace(impossible, algorithm="ids_it", graph_search=True, max_nodes=BIG)
        self.assertEqual(graph["status"], "failure")
        self.assertEqual(tree["status"], "cutoff")
        self.assertEqual(ids["status"], "failure")

    def test_seen_and_explored_cut_the_work(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(shuffle_solvable(goal, steps=5, seed=2), goal)
        with_arrays = search_trace(domain, algorithm="ids_it", graph_search=True, max_nodes=BIG)
        without = search_trace(domain, algorithm="ids_it", graph_search=False, max_nodes=BIG)
        self.assertEqual(with_arrays["summary"]["solution_length"], without["summary"]["solution_length"])
        self.assertLess(with_arrays["summary"]["nodes_generated"], without["summary"]["nodes_generated"])

    def test_ids_counts_every_round(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(shuffle_solvable(goal, steps=5, seed=2), goal)
        ids = search_trace(domain, algorithm="ids_it", max_nodes=BIG)
        self.assertEqual(ids["iterations"], ids["summary"]["solution_length"] + 1)
        self.assertGreaterEqual(ids["summary"]["nodes_generated"], len(ids["nodes"]))
        keys = {(n["parent_id"], n["action"]) for n in ids["nodes"]}
        self.assertEqual(len(keys), len(ids["nodes"]))

    def test_runaway_search_is_stopped(self) -> None:
        goal = make_goal_board(3)
        domain = make_npuzzle_domain(shuffle_solvable(goal, steps=30, seed=7), goal)
        trace = search_trace(domain, algorithm="dls_it", graph_search=False, depth_limit=30, max_nodes=50)
        self.assertEqual(trace["status"], "limit_reached")
        self.assertLessEqual(trace["summary"]["nodes_expanded"], 50)

    def test_edits_are_ignored(self) -> None:
        domain = make_vacuum_domain(validate_vacuum_state({"robot": 0, "dirt": [True, True]}))
        plain = search_trace(domain, algorithm="dls_it", depth_limit=3, max_nodes=BIG)
        edited = search_trace(
            domain, algorithm="dls_it", depth_limit=3, max_nodes=BIG, edits={"disabled": ["check_goal"], "order": {}}
        )
        self.assertEqual(plain["steps"], edited["steps"])


class Api(unittest.TestCase):
    payload = {"problem": "vacuum", "start_state": {"robot": 0, "dirt": [True, True]}}

    def test_available_through_the_api(self) -> None:
        for algo in ("dls_it", "ids_it"):
            status, body = handle("POST", "/api/solve", {**self.payload, "algorithm": algo, "depth_limit": 3})
            self.assertEqual(status, 200)
            self.assertEqual(body["algorithm"], algo)
            self.assertTrue(body["iterative"])
        status, body = handle("GET", "/api/presets", None)
        self.assertIn("dls_it", body["algorithms"])
        self.assertIn("ids_it", body["algorithms"])

    def test_depth_limit_is_validated(self) -> None:
        status, body = handle("POST", "/api/solve", {**self.payload, "algorithm": "dls_it", "depth_limit": 99})
        self.assertEqual(status, 400)


if __name__ == "__main__":
    unittest.main()
