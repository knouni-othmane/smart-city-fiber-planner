"""Selection gloutonne des quartiers a deployer en priorite (hypothese du groupe)."""
import csv


def load_districts(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [(r["district"], float(r["cost_usd"]), int(r["subscribers"]))
                for r in csv.DictReader(f)]


def select_districts(districts, budget):
    """Choisit par ratio abonnes/cout decroissant tant que le budget le permet.
    Heuristique : pas forcement optimale (probleme du sac a dos)."""
    chosen, spent, served = [], 0.0, 0
    for name, cost, subs in sorted(districts, key=lambda d: d[2] / d[1], reverse=True):
        if spent + cost <= budget:
            chosen.append(name)
            spent += cost
            served += subs
    return chosen, spent, served
