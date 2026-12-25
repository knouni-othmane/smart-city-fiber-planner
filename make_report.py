"""Genere results/rapport.pdf. Lancer après : python main.py all et python -m benchmarks.bench"""
import json
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Table, TableStyle

AUTEURS = "Othmane KNOUNI et Mouad CHOKRI"
GITHUB = "https://github.com/knouni-othmane/smart-city-fiber-planner"

# Toujours travailler dans le dossier qui contient ce script
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Vérifier les fichiers nécessaires avant de commencer
NECESSAIRES = ["benchmarks.json", "summary.json", "graph_creux.png",
               "graph_dense.png", "traffic.png", "dp.png"]
manquants = [n for n in NECESSAIRES if not os.path.isfile(os.path.join("results", n))]
if manquants:
    print("Fichiers manquants dans le dossier results :", ", ".join(manquants))
    print("Lancez d'abord : python main.py all")
    print("Puis          : python -m benchmarks.bench")
    sys.exit(1)

with open("results/benchmarks.json") as f:
    b = json.load(f)
with open("results/summary.json", encoding="utf-8") as f:
    s = json.load(f)
st = getSampleStyleSheet()
story = []


def h(text):
    story.append(Paragraph(text, st["Heading2"]))


def p(text):
    story.append(Paragraph(text, st["BodyText"]))


def table(rows):
    t = Table(rows, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                           ("FONTSIZE", (0, 0), (-1, -1), 8)]))
    story.append(t)


def figure(name):
    story.append(Image(f"results/{name}", width=390, height=227))


story.append(Paragraph("Smart City Fiber-Optic &amp; Telecom Network Planner", st["Title"]))
p(f"Projet 2 - Pr. Khalid BOUKHDIR<br/>Auteurs : {AUTEURS}<br/>Code : {GITHUB}")

h("1. Algorithmes et complexité")
table([["Algorithme", "Temps", "Espace"],
       ["BFS (connexité)", "O(V+E)", "O(V+E)"],
       ["Prim, tas + liste (suppression paresseuse)", "O(E log E) = O(E log V)", "O(V+E)"],
       ["Prim, matrice", "O(V^2)", "O(V^2)"],
       ["Kruskal + Union-Find", "O(E log E)", "O(V+E)"],
       ["Tarjan itératif", "O(V+E)", "O(V+E)"],
       ["Secours (parcours par pont)", "O(V (V+E))", "O(V+E)"],
       ["Arbre de Huffman (k symboles)", "O(k log k)", "O(k)"],
       ["Encodage et décodage (N octets)", "O(N x longueur des codes)", "O(N x longueur des codes)"],
       ["DP répéteurs (tri + transitions)", "O(n log n + n R)", "O(n)"],
       ["Merge Sort", "O(M log M)", "O(M)"],
       ["Quickselect", "O(M) moyen, O(M^2) pire", "O(M)"]])
p("V = jonctions, E = conduits, N = taille du fichier, k = nombre de symboles, n = sites de "
  "répéteurs, M = liens de trafic. R = nombre maximal de sites à moins de Dmax en arrière.")

h("2. Résultats sur les données de test (synthétiques)")
g, hf, r = s["graph"], s["huffman"], s["repeaters"]
p(f"<b>Réseau.</b> L'arbre couvrant minimal (MST) relie toutes les jonctions pour "
  f"{g['total_trenching_cost_usd']:.0f} $. Le graphe complet contient {len(g['city_bridges'])} "
  "pont(s). Un pont est un câble dont la coupure sépare le réseau en deux.")
p(f"<b>Secours.</b> Après l'ajout des câbles de secours, il reste {len(g['redundant_bridges'])} "
  f"pont(s), pour un réseau redondant de {g['redundant_cost_usd']:.0f} $. Aucun autre chemin "
  "n'existe pour ces ponts : il faudrait creuser un nouveau conduit.")
p(f"<b>Huffman.</b> Les symboles fréquents reçoivent les codes les plus courts. Le gain est de "
  f"{hf['compression_ratio_percent']:.2f} % (en-tête compris). La longueur moyenne est "
  f"L = {hf['avg_bits_per_symbol']:.4f} bits/symbole et l'entropie H = {hf['entropy_bits']:.4f} : "
  "on a bien H &lt;= L &lt; H + 1. Le fichier décodé est identique à l'original.")
if r["feasible"]:
    p(f"<b>Répéteurs</b> (L = 500 km, Dmax = 80 km). Coût minimal : {r['cost_usd']:.0f} $. "
      "Positions (km) : " + ", ".join(str(x["km"]) for x in r["repeaters"]) + ".")
p("Récurrence : dp[0] = 0 et dp[i] = c_i + min dp[j], avec j &lt; i et x_i - x_j &lt;= Dmax. "
  "dp[i] est le coût minimal si l'on place un répéteur au site i. On choisit le meilleur "
  "répéteur précédent j, encore à portée. La meilleure solution jusqu'à i contient donc la "
  "meilleure solution jusqu'à j : c'est la sous-structure optimale.")

h("3. Prim contre Kruskal, liste contre matrice")
table([["Type", "V", "E", "Prim liste (ms)", "Prim matrice (ms)", "Kruskal (ms)",
        "Mem. liste (Mo)", "Mem. matrice (Mo)"]] +
      [[x["type"], x["V"], x["E"], f"{1000*x['prim_liste']:.2f}", f"{1000*x['prim_matrice']:.2f}",
        f"{1000*x['kruskal']:.2f}", f"{x['mem_liste']:.2f}", f"{x['mem_matrice']:.2f}"]
       for x in b["graphs"]])
figure("graph_creux.png")
figure("graph_dense.png")
p("En théorie, la liste d'adjacence convient aux graphes creux (peu d'arêtes), car elle ne "
  "stocke que les arêtes existantes. Pour les graphes denses (E = V^2/4), la matrice devient "
  "intéressante : Prim y coûte O(V^2). Kruskal reste rapide en pratique, car le tri de Python "
  "est écrit en C. Les temps incluent la construction des structures.")

h("4. Merge Sort contre Quickselect (top-50)")
table([["M", "Merge Sort (s)", "Quickselect (s)"]] +
      [[x["M"], f"{x['merge_sort']:.4f}", f"{x['quickselect']:.4f}"] for x in b["traffic"]])
figure("traffic.png")
p("Merge Sort trie toutes les données, en O(M log M). Quickselect ne cherche que la frontière "
  "des 50 plus grandes valeurs, en O(M) en moyenne. Les 50 valeurs sont ensuite triées, en "
  "O(k log k).")

h("5. Programmation dynamique")
table([["n", "R = 10 (s)", "R = 40 (s)"]] +
      [[x["n"], f"{x['R10']:.4f}", f"{x['R40']:.4f}"] for x in b["dp"]])
figure("dp.png")
p("Le temps augmente à peu près proportionnellement au nombre de sites n. Il augmente aussi "
  "quand R est plus grand, car chaque site compare plus de prédécesseurs. Cela correspond à O(nR).")

h("6. Validation et limites")
p("Sur des exemples aléatoires, Prim, Kruskal et Tarjan sont comparés à la force brute. La DP "
  "est comparée à tous les choix possibles, et le tri et la sélection à ceux de Python.")
p("Limites : le choix des quartiers (ratio abonnés/coût) est une heuristique gloutonne, qui "
  "n'est pas toujours optimale. Les données sont synthétiques et les temps mesurés dépendent "
  "de la machine.")

SimpleDocTemplate("results/rapport.pdf").build(story)
print("results/rapport.pdf cree")