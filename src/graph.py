"""Module Graphes : chargement, BFS, Prim, Kruskal, Tarjan, cables de secours."""
import csv
import heapq
from collections import deque


def load_csv(path):
    """Lit le CSV. Retourne (noms des jonctions, aretes (u, v, cout, longueur))."""
    ids, names, edges = {}, [], []

    def node(name):
        if name not in ids:
            ids[name] = len(names)
            names.append(name)
        return ids[name]

    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cost, length = float(row["cost_usd"]), float(row["length_km"])
            if cost < 0 or length < 0:
                raise ValueError("Cout ou longueur negatif")
            u, v = node(row["junction_u"].strip()), node(row["junction_v"].strip())
            if u != v:
                edges.append((u, v, cost, length))
    return names, edges


def adjacency_list(n, edges):
    adj = [[] for _ in range(n)]
    for eid, (u, v, cost, _) in enumerate(edges):
        adj[u].append((v, cost, eid))
        adj[v].append((u, cost, eid))
    return adj


def adjacency_matrix(n, edges):
    """matrix[u][v] = id de l'arete la moins chere, ou -1."""
    m = [[-1] * n for _ in range(n)]
    for eid, (u, v, cost, _) in enumerate(edges):
        if m[u][v] == -1 or cost < edges[m[u][v]][2]:
            m[u][v] = m[v][u] = eid
    return m


def is_connected(n, edges):
    if n == 0:
        return True
    adj = adjacency_list(n, edges)
    seen, queue = {0}, deque([0])
    while queue:
        u = queue.popleft()
        for v, _, _ in adj[u]:
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return len(seen) == n


def prim_list(n, edges, adj=None):
    """Prim avec tas binaire : O(E log V). Retourne les ids des aretes."""
    if n == 0:
        return []
    adj = adj or adjacency_list(n, edges)
    visited = [False] * n
    heap, tree = [(0.0, 0, -1)], []
    while heap:
        _, u, eid = heapq.heappop(heap)
        if visited[u]:
            continue
        visited[u] = True
        if eid >= 0:
            tree.append(eid)
        for v, cost, e in adj[u]:
            if not visited[v]:
                heapq.heappush(heap, (cost, v, e))
    return tree


def prim_matrix(n, edges, matrix=None):
    """Prim sur matrice d'adjacence : O(V^2)."""
    if n == 0:
        return []
    matrix = matrix or adjacency_matrix(n, edges)
    inf = float("inf")
    best, link, visited = [inf] * n, [-1] * n, [False] * n
    best[0] = 0
    tree = []
    for _ in range(n):
        u, low = -1, inf
        for i in range(n):
            if not visited[i] and best[i] < low:
                u, low = i, best[i]
        if u < 0:
            break
        visited[u] = True
        if link[u] >= 0:
            tree.append(link[u])
        for v, eid in enumerate(matrix[u]):
            if eid >= 0 and not visited[v] and edges[eid][2] < best[v]:
                best[v], link[v] = edges[eid][2], eid
    return tree


def kruskal(n, edges):
    """Kruskal avec Union-Find : O(E log E)."""
    parent, rank = list(range(n)), [0] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    tree = []
    for eid in sorted(range(len(edges)), key=lambda i: edges[i][2]):
        a, b = find(edges[eid][0]), find(edges[eid][1])
        if a != b:
            if rank[a] < rank[b]:
                a, b = b, a
            parent[b] = a
            rank[a] += rank[a] == rank[b]
            tree.append(eid)
    return tree


def find_bridges(n, edges, ids=None):
    """Tarjan iteratif : O(V + E). ids = sous-ensemble d'aretes (optionnel)."""
    ids = range(len(edges)) if ids is None else ids
    adj = [[] for _ in range(n)]
    for e in ids:
        u, v = edges[e][0], edges[e][1]
        adj[u].append((v, e))
        adj[v].append((u, e))
    disc, low, timer, bridges = [-1] * n, [0] * n, 0, []
    for root in range(n):
        if disc[root] != -1:
            continue
        disc[root] = low[root] = timer
        timer += 1
        stack = [(root, -1, iter(adj[root]))]
        while stack:
            u, parent_edge, neighbours = stack[-1]
            for v, e in neighbours:
                if e == parent_edge:
                    continue
                if disc[v] == -1:
                    disc[v] = low[v] = timer
                    timer += 1
                    stack.append((v, e, iter(adj[v])))
                    break
                low[u] = min(low[u], disc[v])
            else:
                stack.pop()
                if stack:
                    p = stack[-1][0]
                    low[p] = min(low[p], low[u])
                    if low[u] > disc[p]:
                        bridges.append(parent_edge)
    return bridges


def suggest_backups(n, edges, network):
    """Pour chaque pont du reseau deploye, ajoute le conduit inutilise le moins
    cher qui le contourne. Retourne (liste (pont, secours|None), reseau redondant)."""
    deployed = set(network)
    result = []
    for bridge in find_bridges(n, edges, network):
        if bridge not in find_bridges(n, edges, list(deployed)):
            result.append((bridge, "deja couvert"))
            continue
        # cote du graphe deploye accessible sans le pont
        adj = [[] for _ in range(n)]
        for e in deployed - {bridge}:
            u, v = edges[e][0], edges[e][1]
            adj[u].append(v)
            adj[v].append(u)
        start = edges[bridge][0]
        side, stack = {start}, [start]
        while stack:
            for v in adj[stack.pop()]:
                if v not in side:
                    side.add(v)
                    stack.append(v)
        crossing = [e for e, (u, v, _, _) in enumerate(edges)
                    if e not in deployed and (u in side) != (v in side)]
        if crossing:
            backup = min(crossing, key=lambda e: edges[e][2])
            deployed.add(backup)
            result.append((bridge, backup))
        else:
            result.append((bridge, None))
    return result, sorted(deployed)
