"""CLI - Smart City Fiber-Optic & Telecom Network Planner."""
import argparse
import json
import os

from src import graph, greedy, huffman, repeaters, traffic

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "results")


def data(name):
    return os.path.join(DATA, name)


def save(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(content, f, indent=2, ensure_ascii=False)


def run_graph(args):
    names, edges = graph.load_csv(args.conduits)
    n = len(names)
    if not graph.is_connected(n, edges):
        raise SystemExit("Erreur : le graphe de la ville n'est pas connexe.")
    tree = graph.prim_matrix(n, edges) if args.matrix else graph.prim_list(n, edges)

    def label(e):
        u, v, cost, km = edges[e]
        return f"{names[u]}-{names[v]} ({cost:.0f} $, {km} km)"

    total = sum(edges[e][2] for e in tree)
    city = graph.find_bridges(n, edges)
    backups, redundant = graph.suggest_backups(n, edges, tree)
    left = graph.find_bridges(n, edges, redundant)
    print(f"{n} jonctions, {len(edges)} conduits")
    print(f"Cout MST : {total:.0f} $ ({len(tree)} conduits)")
    print("Ponts du graphe complet (aucun secours existant, nouveau conduit requis) :")
    for e in city:
        print("   ", label(e))
    print("Secours proposes pour les ponts du MST :")
    for bridge, backup in backups:
        if isinstance(backup, int):
            status = label(backup)
        elif backup is None:
            status = "aucun conduit de secours"
        else:
            status = backup
        print(f"    {label(bridge)}  ->  {status}")
    print(f"Ponts restants dans le reseau redondant : {len(left)}")
    result = {
        "total_trenching_cost_usd": total,
        "mst": [label(e) for e in tree],
        "city_bridges": [label(e) for e in city],
        "mst_bridge_backups": [
            {"bridge": label(b), "backup": label(s) if isinstance(s, int) else s}
            for b, s in backups],
        "redundant_cost_usd": sum(edges[e][2] for e in redundant),
        "redundant_bridges": [label(e) for e in left],
    }
    save("graph.json", result)
    return result


def run_huffman(args):
    with open(args.log, "rb") as f:
        raw = f.read()
    stats = huffman.analyse(raw)
    save("huffman.json", stats)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "log.huf"), "wb") as f:
        f.write(huffman.compress(raw))
    print("Symbole  Frequence  Code Huffman")
    for sym, code in stats["codes"].items():
        print(f"    {sym:6} {stats['frequencies'][sym]:9}  {code}")
    print(f"{stats['original_bytes']} -> {stats['compressed_bytes']} octets "
          f"({stats['compression_ratio_percent']:.2f} % de gain)")
    print(f"Bits/symbole : {stats['avg_bits_per_symbol']:.4f}  "
          f"Entropie : {stats['entropy_bits']:.4f}")
    print("Decodage sans perte :", "OUI" if stats["lossless"] else "NON")
    return stats


def run_districts(args):
    chosen, spent, served = greedy.select_districts(
        greedy.load_districts(data("districts.csv")), args.budget)
    print(f"Quartiers : {', '.join(chosen)}")
    print(f"Depense : {spent:.0f} $ / {args.budget:.0f} $ ; abonnes : {served}")
    result = {"districts": chosen, "spent_usd": spent, "subscribers": served}
    save("districts.json", result)
    return result


def run_repeaters(args):
    answer = repeaters.place_repeaters(
        repeaters.load_positions(args.manholes), args.length, args.dmax)
    if answer is None:
        print("INFAISABLE : perte de signal (un trou depasse Dmax).")
        result = {"feasible": False, "length_km": args.length, "dmax_km": args.dmax}
    else:
        cost, path = answer
        print(f"Cout minimal : {cost:.0f} $ avec {len(path)} repeteurs")
        for i, x, c in path:
            print(f"    manhole #{i:3}  x = {x:7.2f} km  {c:.0f} $")
        result = {"feasible": True, "length_km": args.length, "dmax_km": args.dmax, "cost_usd": cost,
                  "repeaters": [{"manhole": i, "km": x, "cost_usd": c} for i, x, c in path]}
    save("repeaters.json", result)
    return result


def run_traffic(args):
    records = traffic.load_traffic(args.traffic)
    top = traffic.top_k(records, args.k)
    check = traffic.merge_sort(records)[:len(top)]
    ok = top == check
    print(f"{len(records)} liens ; top-{len(top)} congestionnes :")
    for rank, (link, mbps, loss) in enumerate(top, 1):
        print(f"    {rank:2}. {link}  {mbps:9.3f} Mbps  perte {loss:.5f}")
    print("Verification Merge Sort / Quickselect :", "OK" if ok else "ECHEC")
    result = [{"link_id": a, "bandwidth_mbps": b, "packet_loss": c} for a, b, c in top]
    save("traffic.json", result)
    return result


def parser():
    p = argparse.ArgumentParser(description="Smart City Fiber Planner")
    p.add_argument("command", nargs="?", default="menu",
                   choices=["menu", "graph", "huffman", "districts", "repeaters", "traffic", "all"])
    p.add_argument("--conduits", default=data("city_conduits.csv"))
    p.add_argument("--matrix", action="store_true", help="Prim sur matrice d'adjacence")
    p.add_argument("--log", default=data("router.log"))
    p.add_argument("--manholes", default=data("manholes.csv"))
    p.add_argument("--length", type=float, default=500.0, help="L en km")
    p.add_argument("--dmax", type=float, default=80.0, help="Dmax en km")
    p.add_argument("--budget", type=float, default=600000)
    p.add_argument("--traffic", default=data("traffic.csv"))
    p.add_argument("-k", type=int, default=10)
    return p


COMMANDS = {"graph": run_graph, "huffman": run_huffman, "districts": run_districts,
            "repeaters": run_repeaters, "traffic": run_traffic}


def run_all(args):
    summary = {}
    for name, function in COMMANDS.items():
        print(f"\n=== {name.upper()} ===")
        summary[name] = function(args)
    save("summary.json", summary)
    print("\nResume exporte : results/summary.json")


def main():
    args = parser().parse_args()
    if args.command == "all":
        run_all(args)
    elif args.command != "menu":
        COMMANDS[args.command](args)
    else:
        choices = list(COMMANDS)
        while True:
            print("\n1.Graphe 2.Huffman 3.Quartiers 4.Repeteurs 5.Trafic 6.Tout 0.Quitter")
            c = input("Choix : ").strip()
            if c == "0":
                break
            if c == "6":
                run_all(args)
            elif c in ("1", "2", "3", "4", "5"):
                COMMANDS[choices[int(c) - 1]](args)


if __name__ == "__main__":
    main()
