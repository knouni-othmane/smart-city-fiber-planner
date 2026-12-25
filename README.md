# Smart City Fiber-Optic & Telecom Network Planner

Projet 2 — Algorithmes et complexité, Pr. Khalid BOUKHDIR.

Membres du groupe : CHOKRI MOUAD et OTHMANE KNOUNI.

## Installation

Python 3.9 ou plus récent. Ouvrir le terminal dans le dossier du projet.

```sh
python -m venv .venv
```

Sous Windows :

```powershell
.venv\Scripts\activate
```

Sous Linux/macOS :

```sh
source .venv/bin/activate
```

```sh
python -m pip install -r requirements.txt
```

## Exécution

Les données synthétiques sont déjà fournies dans `data/`.

```sh
python main.py                         # Menu interactif
python main.py all                     # Tous les algorithmes
python main.py graph --matrix          # Prim sur matrice
python main.py repeaters --length 500 --dmax 80
python main.py huffman --log data/router.log
python main.py districts --budget 600000
python main.py traffic -k 10
python -m unittest discover -s tests -t .
```

Pour recréer les jeux de données : `python data/generate.py`.

## Benchmark

```sh
python main.py all
python -m benchmarks.bench
```

Le benchmark peut prendre quelques dizaines de secondes. Les mesures JSON, les
courbes et les résultats des algorithmes sont générés dans `results/`.
Ces fichiers peuvent servir à rédiger le rapport de complexité demandé.

## Organisation

- `src/` : Prim, Kruskal, Tarjan, Huffman, sélection gloutonne, DP, Merge Sort et Quickselect.
- `data/` : fichiers CSV, journal et générateur de données.
- `tests/` : tests unitaires.
- `benchmarks/` : mesures de temps, mémoire et génération des courbes.
- `main.py` : interface en ligne de commande.

## Hypothèses

- Le réseau redondant est construit à partir du MST et des conduits de secours.
  Un pont du graphe complet n'a pas de détour existant.
- La sélection des quartiers par ratio abonnés/coût est une heuristique.
- Huffman compresse les octets, y compris l'ASCII.
- La congestion est classée selon la bande passante en Mbps.
