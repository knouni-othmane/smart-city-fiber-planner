"""Genere results/rapport.pdf. Lancer après : python main.py all et python -m benchmarks.bench"""
import json

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Table, TableStyle

AUTEURS = "[Noms des membres]"
GITHUB = "[URL du dépôt GitHub]"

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
p("R = nombre maximal de candidats situés dans une fenêtre de longueur Dmax.")

h("2. Résultats sur les données de test (synthétiques)")
g, hf, r = s["graph"], s["huffman"], s["repeaters"]
p(f"MST : {g['total_trenching_cost_usd']:.0f} $. Ponts du graphe complet : "
  f"{len(g['city_bridges'])}. Ponts restants après ajout des secours : {len(g['redundant_bridges'])} "
  f"(coût du réseau redondant : {g['redundant_cost_usd']:.0f} $). Ces ponts restants n'ont aucun "
  "chemin alternatif : un nouveau conduit est nécessaire.")
p(f"Huffman : {hf['compression_ratio_percent']:.2f} % de gain (en-tête inclus), "
  f"{hf['avg_bits_per_symbol']:.4f} bits/symbole pour une entropie H = {hf['entropy_bits']:.4f}. "
  "On vérifie H &lt;= L &lt; H + 1. Décodage sans perte confirmé.")
if r["feasible"]:
    p(f"Repeteurs (L = 500 km, Dmax = 80 km) : {r['cost_usd']:.0f} $, positions (km) : "
      + ", ".join(str(x["km"]) for x in r["repeaters"]) + ".")
p("Recurrence : dp[0] = 0 ; dp[i] = c_i + min dp[j] avec j &lt; i et x_i - x_j &lt;= Dmax. "
  "Chaque solution optimale qui finit en i prolonge une solution optimale qui finit au "
  "predecesseur j (sous-structure optimale).")

h("3. Prim contre Kruskal, liste contre matrice")
table([["Type", "V", "E", "Prim liste (ms)", "Prim matrice (ms)", "Kruskal (ms)",
        "Mem. liste (Mo)", "Mem. matrice (Mo)"]] +
      [[x["type"], x["V"], x["E"], f"{1000*x['prim_liste']:.2f}", f"{1000*x['prim_matrice']:.2f}",
        f"{1000*x['kruskal']:.2f}", f"{x['mem_liste']:.2f}", f"{x['mem_matrice']:.2f}"]
       for x in b["graphs"]])
figure("graph_creux.png")
figure("graph_dense.png")
p("Sur graphes creux, la liste d'adjacence est préférable en temps et en mémoire. Sur graphes "
  "denses (E = V^2/4), Prim sur matrice, en O(V^2), dépasse la version avec tas. Kruskal reste "
  "competitif car le tri de Python est exécuté en C : les constantes comptent autant que "
  "l'ordre de grandeur. Les temps de Prim et Kruskal incluent la construction de leurs "
  "structures.")

h("4. Merge Sort contre Quickselect (top-50)")
table([["M", "Merge Sort (s)", "Quickselect (s)"]] +
      [[x["M"], f"{x['merge_sort']:.4f}", f"{x['quickselect']:.4f}"] for x in b["traffic"]])
figure("traffic.png")
p("Quickselect croît de façon quasi linéaire et évite de trier tout le jeu de données. Le top-k "
  "est ensuite ordonné en O(k log k).")

h("5. Programmation dynamique")
table([["n", "R = 10 (s)", "R = 40 (s)"]] +
      [[x["n"], f"{x['R10']:.4f}", f"{x['R40']:.4f}"] for x in b["dp"]])
figure("dp.png")
p("Le temps croît linéairement avec n, et augmente avec R, conformément a O(nR).")

h("6. Validation et limites")
p("Tests aléatoires : Prim, Kruskal et Tarjan comparés a la force brute ; DP comparée a "
  "l'enumeration des sous-ensembles ; tri et sélection comparés a la référence Python. "
  "La sélection gloutonne des quartiers (ratio abonnés/coût) est une heuristique, pas "
  "forcement optimale. Les mesures dépendent de la machine utilisée.")

SimpleDocTemplate("results/rapport.pdf").build(story)
print("results/rapport.pdf cree")
