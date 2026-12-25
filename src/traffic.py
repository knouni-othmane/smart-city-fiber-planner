"""Module diviser pour regner : Merge Sort et Quickselect randomise."""
import csv
import random


def load_traffic(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [(r["link_id"], float(r["bandwidth_mbps"]), float(r["packet_loss"]))
                for r in csv.DictReader(f)]


def bandwidth(record):
    return record[1]


def merge_sort(items, key=bandwidth, reverse=True):
    """Tri fusion stable, O(M log M)."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key, reverse)
    right = merge_sort(items[mid:], key, reverse)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        a, b = key(left[i]), key(right[j])
        # a egalite on prend l'element de gauche : stabilite
        if (b > a) if reverse else (b < a):
            out.append(right[j])
            j += 1
        else:
            out.append(left[i])
            i += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def quickselect(items, k, key=bandwidth):
    """k-ieme plus grand element (k = 1 : maximum). O(M) en moyenne."""
    if not 1 <= k <= len(items):
        raise ValueError("k hors limites")
    pool = items
    while True:
        pivot = key(random.choice(pool))
        greater = [r for r in pool if key(r) > pivot]
        if k <= len(greater):
            pool = greater
            continue
        equal = [r for r in pool if key(r) == pivot]
        if k <= len(greater) + len(equal):
            return equal[k - len(greater) - 1]
        k -= len(greater) + len(equal)
        pool = [r for r in pool if key(r) < pivot]


def top_k(items, k, key=bandwidth):
    """O(M) moyen pour selectionner + O(k log k) pour ordonner les k."""
    k = min(k, len(items))
    if k <= 0:
        return []
    threshold = key(quickselect(items, k, key))
    slots = k - sum(1 for r in items if key(r) > threshold)
    result = []
    for r in items:
        value = key(r)
        if value > threshold:
            result.append(r)
        elif value == threshold and slots > 0:
            result.append(r)
            slots -= 1
    return merge_sort(result, key)
