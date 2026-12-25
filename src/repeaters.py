"""Module programmation dynamique : placement optimal des repeteurs."""
import csv


def load_positions(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [(float(r["position_km"]), float(r["cost_usd"])) for r in csv.DictReader(f)]


def place_repeaters(candidates, length, dmax):
    """dp[i] = c_i + min dp[j], avec x_i - x_j <= dmax. O(n*R).
    Retourne (cout, [(numero, position, cout)]) ou None si infaisable."""
    cands = sorted((x, c) for x, c in candidates if 0 < x < length)
    x = [0.0] + [p for p, _ in cands] + [length]
    c = [0.0] + [k for _, k in cands] + [0.0]
    n = len(x)
    dp, prev = [float("inf")] * n, [-1] * n
    dp[0] = 0.0
    for i in range(1, n):
        j = i - 1
        while j >= 0 and x[i] - x[j] <= dmax + 1e-9:
            if dp[j] + c[i] < dp[i]:
                dp[i], prev[i] = dp[j] + c[i], j
            j -= 1
    if dp[-1] == float("inf"):
        return None
    path, i = [], prev[-1]
    while i > 0:
        path.append((i, x[i], c[i]))
        i = prev[i]
    return dp[-1], path[::-1]
