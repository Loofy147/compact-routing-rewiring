"""Regression tests for compact-routing and controlled-rewiring primitives."""
from __future__ import annotations

import itertools
import random
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import routing_frontier as rf
from rewiring_dose import swap_rewire, swap_rewire_doses


def brute_min_runs(seq: list[int]) -> int:
    """Dynamic-programming optimum for contiguous segments with nonempty intersection."""
    n = len(seq)
    dp = [0] + [n + 1] * n
    for end in range(1, n + 1):
        common = (1 << 30) - 1
        for start in range(end - 1, -1, -1):
            common &= seq[start]
            if common:
                dp[end] = min(dp[end], dp[start] + 1)
    return dp[n]


def edge_set(adj: list[list[int]]) -> set[tuple[int, int]]:
    return {(min(u, v), max(u, v)) for u, nbrs in enumerate(adj) for v in nbrs if u < v}


class RoutingPrimitiveTests(unittest.TestCase):
    def assert_simple_undirected(self, adj: list[list[int]]) -> None:
        n = len(adj)
        for u, nbrs in enumerate(adj):
            self.assertEqual(nbrs, sorted(nbrs))
            self.assertEqual(len(nbrs), len(set(nbrs)))
            self.assertNotIn(u, nbrs)
            for v in nbrs:
                self.assertIn(u, adj[v])
        self.assertTrue(rf.connected(adj))
        self.assertEqual(len(adj), n)

    def test_graph_generators_and_shortest_path_masks(self) -> None:
        for n in (16, 32):
            rng = random.Random(700 + n)
            tree = rf.gen_tree3(n, rng)
            cubic = rf.gen_cubic(n, rng)
            prism = rf.gen_prism(n)
            mst, gabriel = rf.gen_geometric(n, rng)

            for name, graph in (
                ("tree", tree), ("cubic", cubic), ("prism", prism),
                ("MST", mst), ("Gabriel", gabriel),
            ):
                with self.subTest(n=n, graph=name):
                    self.assert_simple_undirected(graph)
                    distances = rf.apsp(graph)
                    self.assertTrue(np.array_equal(distances, distances.T))
                    self.assertTrue(np.all(np.diag(distances) == 0))
                    self.assertTrue(np.all(distances >= 0))
                    masks = rf.allowed_masks(graph, distances)
                    for u in range(n):
                        for t in range(n):
                            if u == t:
                                self.assertEqual(int(masks[u][t]), 0)
                                continue
                            expected = 0
                            for port, v in enumerate(graph[u]):
                                if distances[v, t] == distances[u, t] - 1:
                                    expected |= 1 << port
                            self.assertEqual(int(masks[u][t]), expected)
                            self.assertNotEqual(expected, 0)

            self.assertEqual([len(x) for x in cubic], [3] * n)
            self.assertEqual([len(x) for x in prism], [3] * n)
            self.assertTrue(edge_set(mst).issubset(edge_set(gabriel)))

    def test_invalid_graph_sizes_fail_fast(self) -> None:
        for n in (1, 2, 3, 5):
            with self.subTest(generator="cubic", n=n):
                with self.assertRaises(ValueError):
                    rf.gen_cubic(n, random.Random(1))
        for n in (1, 2, 4, 5):
            with self.subTest(generator="prism", n=n):
                with self.assertRaises(ValueError):
                    rf.gen_prism(n)
        with self.assertRaises(ValueError):
            rf.gen_geometric(1, random.Random(1))

    def test_greedy_run_partition_matches_dynamic_programming_optimum(self) -> None:
        # Exhaust all sequences of nonempty three-bit port masks through length 5.
        for length in range(1, 6):
            for seq in itertools.product(range(1, 8), repeat=length):
                with self.subTest(length=length, sequence=seq):
                    self.assertEqual(rf.count_runs(list(seq)), brute_min_runs(list(seq)))
                    runs = rf.greedy_runs(list(seq))
                    self.assertEqual(len(runs), brute_min_runs(list(seq)))
                    for start, run_len, common in runs:
                        self.assertNotEqual(common, 0)
                        intersection = (1 << 30) - 1
                        for mask in seq[start:start + run_len]:
                            intersection &= mask
                        self.assertNotEqual(intersection, 0)

    def test_full_run_budget_routes_every_pair_on_shortest_paths(self) -> None:
        n = 12
        adj = rf.gen_prism(n)
        distances = rf.apsp(adj)
        allowed = rf.allowed_masks(adj, distances)
        order = np.arange(n)
        data = rf.node_data(adj, allowed, order)
        budget = max(len(runs) for _, runs in data)
        policy = rf.build_policy(adj, allowed, data, budget)
        pairs = [(s, t) for s in range(n) for t in range(n) if s != t]
        validity, success, stretch = rf.evaluate(policy, distances, pairs)
        self.assertEqual(validity, 1.0)
        self.assertEqual(success, 1.0)
        self.assertEqual(stretch, 1.0)

    def test_lossy_policy_still_selects_a_real_neighbor(self) -> None:
        n = 16
        adj = rf.gen_prism(n)
        distances = rf.apsp(adj)
        allowed = rf.allowed_masks(adj, distances)
        order = np.arange(n)
        data = rf.node_data(adj, allowed, order)
        policy = rf.build_policy(adj, allowed, data, r=1)
        for u in range(n):
            for t in range(n):
                if u != t:
                    self.assertIn(policy[u][t], adj[u])


class ProgressiveRewiringTests(unittest.TestCase):
    def assert_cubic_connected(self, adj: list[list[int]]) -> None:
        self.assertTrue(rf.connected(adj))
        self.assertEqual([len(nbrs) for nbrs in adj], [3] * len(adj))
        self.assertEqual(len(edge_set(adj)), 3 * len(adj) // 2)
        for u, nbrs in enumerate(adj):
            self.assertNotIn(u, nbrs)
            self.assertEqual(len(nbrs), len(set(nbrs)))
            for v in nbrs:
                self.assertIn(u, adj[v])

    def test_doses_are_progressive_deterministic_and_degree_preserving(self) -> None:
        base = rf.gen_prism(30)
        doses = (0, 1, 2, 5, 10)
        first = swap_rewire_doses(base, doses, random.Random(123))
        second = swap_rewire_doses(base, doses, random.Random(123))
        self.assertEqual(first, second)
        self.assertEqual(first[0], (base, 0))
        for dose, (graph, accepted) in first.items():
            with self.subTest(dose=dose):
                self.assertEqual(accepted, dose)
                self.assert_cubic_connected(graph)

    def test_compatibility_wrapper_reports_accepted_count(self) -> None:
        graph, accepted = swap_rewire(rf.gen_prism(30), 7, random.Random(99))
        self.assertEqual(accepted, 7)
        self.assert_cubic_connected(graph)

    def test_invalid_doses_are_rejected(self) -> None:
        base = rf.gen_prism(12)
        for doses in ([-1], [1.5], [True]):
            with self.subTest(doses=doses):
                with self.assertRaises(ValueError):
                    swap_rewire_doses(base, doses, random.Random(1))


if __name__ == "__main__":
    unittest.main()
