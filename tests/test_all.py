import itertools
import random
import unittest

from src import graph, greedy, huffman, repeaters, traffic


class Tests(unittest.TestCase):
    def test_mst_and_bridges(self):
        rng = random.Random(1)
        for _ in range(200):
            n = rng.randint(2, 9)
            edges = [(rng.randrange(i), i, rng.randint(1, 20), 1) for i in range(1, n)]
            edges += [(*rng.sample(range(n), 2), rng.randint(1, 20), 1)
                      for _ in range(rng.randint(0, 10))]
            costs = {sum(edges[e][2] for e in t) for t in (
                graph.prim_list(n, edges), graph.prim_matrix(n, edges), graph.kruskal(n, edges))}
            self.assertEqual(len(costs), 1)
            brute = [e for e in range(len(edges))
                     if not graph.is_connected(n, edges[:e] + edges[e + 1:])]
            self.assertEqual(sorted(graph.find_bridges(n, edges)), brute)

    def test_backups(self):
        edges = [(0, 1, 1, 1), (1, 2, 1, 1), (0, 2, 3, 1), (2, 3, 1, 1)]
        tree = graph.prim_list(4, edges)
        _, redundant = graph.suggest_backups(4, edges, tree)
        self.assertEqual(graph.find_bridges(4, edges, redundant), [3])

    def test_greedy_districts(self):
        districts = [("A", 10, 40), ("B", 20, 60), ("C", 10, 10)]
        self.assertEqual(greedy.select_districts(districts, 20), (["A", "C"], 20, 50))

    def test_huffman_lossless(self):
        for data in (b"", b"a", b"aaaa", b"abracadabra", bytes(range(256)) * 3):
            self.assertEqual(huffman.decompress(huffman.compress(data)), data)

    def test_dp_against_brute_force(self):
        rng = random.Random(2)
        for _ in range(200):
            cands = [(x, rng.randint(1, 9)) for x in sorted(rng.sample(range(1, 30), 7))]
            best = None
            for r in range(len(cands) + 1):
                for sub in itertools.combinations(cands, r):
                    pts = [0] + [x for x, _ in sub] + [30]
                    if all(b - a <= 8 for a, b in zip(pts, pts[1:])):
                        cost = sum(c for _, c in sub)
                        best = cost if best is None else min(best, cost)
            answer = repeaters.place_repeaters(cands, 30, 8)
            self.assertEqual(None if answer is None else answer[0], best)

    def test_sort_and_select(self):
        rng = random.Random(3)
        for _ in range(200):
            items = [(i, rng.randint(0, 8), 0) for i in range(rng.randint(1, 30))]
            expected = sorted(items, key=lambda r: r[1], reverse=True)  # reference stable
            self.assertEqual(traffic.merge_sort(items), expected)
            k = rng.randint(1, len(items))
            self.assertEqual(traffic.quickselect(items, k)[1], expected[k - 1][1])
            self.assertEqual(traffic.top_k(items, k), expected[:k])


if __name__ == "__main__":
    unittest.main()
