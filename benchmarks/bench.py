"""Mesures empiriques + courbes. Lancer : python -m benchmarks.bench"""
import json
import os
import platform
import random
import time
import tracemalloc

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src import graph, repeaters, traffic

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")


def timed(function, *args, repeat=3):
    """Meilleur temps (secondes) sur plusieurs essais."""
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        function(*args)
        best = min(best, time.perf_counter() - start)
    return best


def memory(function, *args):
    """Pic memoire (Mo) pour construire la structure."""
    tracemalloc.start()
    keep = function(*args)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    del keep
    return peak / 1e6


def random_graph(n, m, rng):
    pairs = {(rng.randrange(i), i) for i in range(1, n)}
    while len(pairs) < m:
        a, b = rng.sample(range(n), 2)
        pairs.add((min(a, b), max(a, b)))
    return [(a, b, rng.uniform(1, 1000), 1) for a, b in pairs]


def bench_graphs():
    rng, rows = random.Random(7), []
    for kind in ("creux", "dense"):
        for n in (100, 200, 400, 800):
            edges = random_graph(n, 2 * n if kind == "creux" else n * n // 4, rng)
            rows.append({
                "type": kind, "V": n, "E": len(edges),
                "prim_liste": timed(graph.prim_list, n, edges),
                "prim_matrice": timed(graph.prim_matrix, n, edges),
                "kruskal": timed(graph.kruskal, n, edges),
                "mem_liste": memory(graph.adjacency_list, n, edges),
                "mem_matrice": memory(graph.adjacency_matrix, n, edges),
            })
            print(rows[-1])
    return rows


def bench_traffic():
    rng, rows = random.Random(8), []
    for m in (1000, 10_000, 100_000, 1_000_000):
        items = [(i, rng.random(), 0) for i in range(m)]
        repeat = 1 if m > 100_000 else 3
        rows.append({"M": m,
                     "merge_sort": timed(traffic.merge_sort, items, repeat=repeat),
                     "quickselect": timed(traffic.top_k, items, 50, repeat=repeat)})
        print(rows[-1])
    return rows


def bench_dp():
    rng, rows = random.Random(9), []
    for n in (1000, 4000, 16000, 64000):
        cands = [(i + 1, rng.randint(1, 100)) for i in range(n)]
        rows.append({"n": n, **{f"R{r}": timed(repeaters.place_repeaters, cands, n + 1, r)
                                for r in (10, 40)}})
        print(rows[-1])
    return rows


def plot(name, title, x_label, series):
    plt.figure(figsize=(6, 3.5))
    for label, xs, ys in series:
        plt.loglog(xs, ys, marker="o", label=label)
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel("temps (s)")
    plt.legend()
    plt.grid(True, which="both", alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, name), dpi=150)
    plt.close()


def main():
    os.makedirs(OUT, exist_ok=True)
    random.seed(8)
    res = {"environment": {"python": platform.python_version(), "system": platform.system(),
                           "machine": platform.machine()},
           "graphs": bench_graphs(), "traffic": bench_traffic(), "dp": bench_dp()}
    for kind in ("creux", "dense"):
        rows = [r for r in res["graphs"] if r["type"] == kind]
        plot(f"graph_{kind}.png", f"Graphes {kind}s", "V",
             [(k, [r["V"] for r in rows], [r[k] for r in rows])
              for k in ("prim_liste", "prim_matrice", "kruskal")])
    t = res["traffic"]
    plot("traffic.png", "Top-50 : tri complet vs selection", "M",
         [(k, [r["M"] for r in t], [r[k] for r in t]) for k in ("merge_sort", "quickselect")])
    d = res["dp"]
    plot("dp.png", "DP repeteurs", "n",
         [(k, [r["n"] for r in d], [r[k] for r in d]) for k in ("R10", "R40")])
    with open(os.path.join(OUT, "benchmarks.json"), "w") as f:
        json.dump(res, f, indent=2)


if __name__ == "__main__":
    main()
