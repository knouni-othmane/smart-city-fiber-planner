"""Dessine le reseau et les repeteurs. Lancer : python visualize.py"""
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src import graph, repeaters


def layout(n, edges, steps=400):
    """Disposition par forces. Les positions sont schematiques (pas de GPS)."""
    rng = random.Random(3)
    pos = [[rng.random(), rng.random()] for _ in range(n)]
    k = 1 / math.sqrt(n)
    for step in range(steps):
        move = [[0.0, 0.0] for _ in range(n)]
        forces = [(i, j, False) for i in range(n) for j in range(i + 1, n)]
        forces += [(u, v, True) for u, v, _, _ in edges]
        for i, j, linked in forces:
            dx, dy = pos[i][0] - pos[j][0], pos[i][1] - pos[j][1]
            d = math.hypot(dx, dy) or 1e-6
            f = -d * d / k if linked else k * k / d
            for axis, delta in enumerate((dx, dy)):
                move[i][axis] += delta / d * f
                move[j][axis] -= delta / d * f
        limit = 0.1 * (1 - step / steps)
        for i in range(n):
            d = math.hypot(*move[i]) or 1e-6
            for axis in (0, 1):
                pos[i][axis] += move[i][axis] / d * min(d, limit) - 0.01 * (pos[i][axis] - 0.5)
    return pos


def draw_network():
    names, edges = graph.load_csv("data/city_conduits.csv")
    n = len(names)
    tree = graph.prim_list(n, edges)
    city = set(graph.find_bridges(n, edges))
    _, redundant = graph.suggest_backups(n, edges, tree)
    pos = layout(n, edges)
    plt.figure(figsize=(12, 9))

    def lines(ids, label, **style):
        for i, e in enumerate(ids):
            u, v = edges[e][0], edges[e][1]
            plt.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                     label=label if i == 0 else None, **style)

    lines(range(len(edges)), "Conduit candidat", color="lightgray", lw=0.8)
    lines(tree, "Backbone MST (Prim)", color="tab:blue", lw=2.2)
    lines(set(redundant) - set(tree), "Cable de secours", color="tab:green", lw=2, ls="--")
    lines(city, "Pont sans alternative", color="tab:red", lw=3)
    for i, (x, y) in enumerate(pos):
        plt.scatter(x, y, s=260, color="white", edgecolors="black", zorder=3)
        plt.text(x, y, names[i], ha="center", va="center", fontsize=6, zorder=4)
    plt.legend()
    plt.title("Reseau fibre optique (disposition schematique)")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig("results/reseau.png", dpi=160)
    plt.close()


def draw_repeaters(length=500, dmax=80):
    cands = repeaters.load_positions("data/manholes.csv")
    answer = repeaters.place_repeaters(cands, length, dmax)
    if answer is None:
        print("Placement infaisable")
        return
    cost, path = answer
    plt.figure(figsize=(12, 3))
    plt.plot([0, length], [0, 0], color="black")
    plt.scatter([x for x, _ in cands], [0] * len(cands), s=15, color="gray", label="Manhole")
    xs = [x for _, x, _ in path]
    plt.scatter(xs, [0] * len(xs), s=150, marker="^", color="tab:red", zorder=3, label="Repeteur")
    for x in xs:
        plt.text(x, 0.3, f"{x:.0f} km", ha="center")
    plt.ylim(-1, 1)
    plt.yticks([])
    plt.xlabel("Distance (km)")
    plt.title(f"Repeteurs : {len(path)}, cout {cost:.0f} $, Dmax = {dmax} km")
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig("results/repeteurs.png", dpi=160)
    plt.close()


if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    draw_network()
    draw_repeaters()
    print("Images : results/reseau.png et results/repeteurs.png")
    