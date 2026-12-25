"""Genere les jeux de donnees (graine fixe : resultats reproductibles)."""
import csv
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))


def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    rng = random.Random(42)
    nodes = [f"J{i:02d}" for i in range(40)]
    pairs, rows = set(), []

    def add(a, b):
        if a != b and frozenset((a, b)) not in pairs:
            pairs.add(frozenset((a, b)))
            km = round(rng.uniform(0.2, 3.0), 2)
            rows.append((a, b, round(km * rng.uniform(8000, 15000)), km))

    for i in range(1, 37):              # arbre couvrant : graphe connexe
        add(nodes[i], nodes[rng.randrange(i)])
    for _ in range(45):                 # conduits redondants
        add(*rng.sample(nodes[:37], 2))
    for i in range(37, 40):             # 3 impasses : vrais ponts
        add(nodes[i], nodes[rng.randrange(37)])
    write("city_conduits.csv", ["junction_u", "junction_v", "cost_usd", "length_km"], rows)

    x, manholes = 0.0, []
    while True:
        x += rng.uniform(3, 12)
        if x >= 500:
            break
        manholes.append((round(x, 2), rng.randint(1000, 5000)))
    write("manholes.csv", ["position_km", "cost_usd"], manholes)

    write("traffic.csv", ["link_id", "bandwidth_mbps", "packet_loss"],
          ((f"L{i:06d}", round(rng.uniform(1, 10000), 3), round(rng.uniform(0, 0.05), 5))
           for i in range(100_000)))

    write("districts.csv", ["district", "cost_usd", "subscribers"],
          ((f"Quartier-{c}", rng.randint(40, 200) * 1000, rng.randint(200, 3000))
           for c in "ABCDEFGHIJ"))

    with open(os.path.join(HERE, "router.log"), "w", encoding="ascii") as f:
        for i in range(3000):
            f.write(f"2026-12-23T{i // 3600:02d}:{i // 60 % 60:02d}:{i % 60:02d} "
                    f"router-{rng.randint(1, 20):02d} {rng.choice(['INFO'] * 8 + ['WARN', 'ERROR'])} "
                    f"rx={rng.randint(0, 9999)} tx={rng.randint(0, 9999)} status=OK\n")
    print("Donnees generees dans", HERE)


if __name__ == "__main__":
    main()
