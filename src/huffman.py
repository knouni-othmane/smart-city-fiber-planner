"""Module glouton : codage de Huffman (tas min) et entropie de Shannon."""
import heapq
import json
import math


def frequencies(data):
    freq = {}
    for byte in data:
        freq[byte] = freq.get(byte, 0) + 1
    return freq


def build_codes(freq):
    """O(k log k) avec k symboles distincts."""
    # (frequence, numero d'ordre, arbre) : le numero departage les egalites
    heap = [(f, s, s) for s, f in sorted(freq.items())]
    heapq.heapify(heap)
    order = 256
    while len(heap) > 1:
        f1, _, left = heapq.heappop(heap)
        f2, _, right = heapq.heappop(heap)
        heapq.heappush(heap, (f1 + f2, order, (left, right)))
        order += 1
    codes = {}
    stack = [(heap[0][2], "")] if heap else []
    while stack:
        node, code = stack.pop()
        if isinstance(node, tuple):
            stack.append((node[0], code + "0"))
            stack.append((node[1], code + "1"))
        else:
            codes[node] = code or "0"  # cas d'un seul symbole
    return codes


def compress(data):
    """Format : table des frequences (JSON) + saut de ligne + bits compactes."""
    freq = frequencies(data)
    codes = build_codes(freq)
    bits = "".join(codes[b] for b in data)
    padding = -len(bits) % 8
    bits += "0" * padding
    body = int(bits, 2).to_bytes(len(bits) // 8, "big") if bits else b""
    header = json.dumps({"pad": padding, "freq": freq}, separators=(",", ":"))
    return header.encode() + b"\n" + body


def decompress(blob):
    header, body = blob.split(b"\n", 1)
    info = json.loads(header)
    freq = {int(k): v for k, v in info["freq"].items()}
    decode = {code: sym for sym, code in build_codes(freq).items()}
    bits = bin(int.from_bytes(body, "big"))[2:].zfill(len(body) * 8) if body else ""
    out, current = bytearray(), ""
    for bit in bits[:len(bits) - info["pad"]]:
        current += bit
        if current in decode:
            out.append(decode[current])
            current = ""
    return bytes(out)


def entropy(freq):
    total = sum(freq.values())
    return -sum(f / total * math.log2(f / total) for f in freq.values())


def analyse(data):
    freq = frequencies(data)
    codes = build_codes(freq)
    blob = compress(data)
    total = len(data)
    return {
        "original_bytes": total,
        "compressed_bytes": len(blob),
        "compression_ratio_percent": 100 * (1 - len(blob) / total) if total else 0,
        "avg_bits_per_symbol": sum(freq[s] * len(codes[s]) for s in freq) / total if total else 0,
        "entropy_bits": entropy(freq) if total else 0,
        "lossless": decompress(blob) == data,
        "frequencies": {repr(chr(s)): f for s, f in sorted(freq.items())},
        "codes": {repr(chr(s)): c for s, c in sorted(codes.items(), key=lambda x: len(x[1]))},
    }
