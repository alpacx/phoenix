"""Contract an 8-connected grid and enumerate minimal sets of conflicting nets."""

from collections import defaultdict
from heapq import heappop, heappush
from itertools import count

import networkx as nx
import numpy as np
from skimage.measure import label


def encode(shape, obstacles, blocked):
    # Recode distinct sets after each union. Works with more than 64 nets.
    codes = np.zeros(shape, np.int32)
    lookup = {frozenset(): 0}
    names = [frozenset()]
    for n, ix in obstacles:
        prev, inv = np.unique(codes[ix], return_inverse=True)
        remap = []
        for i in prev:
            s = names[i] | {n}
            if s not in lookup:
                lookup[s] = len(names)
                names.append(s)
            remap.append(lookup[s])
        codes[ix] = np.asarray(remap, dtype=np.int32)[inv]
    codes[blocked] = -1
    return codes, names


def quotient(codes, names):
    ids, number = label(codes, background=-1, connectivity=2, return_num=True)
    colors = np.empty(number + 1, dtype=np.int32)
    colors[0] = 0
    colors[ids] = codes
    weights = [names[i] if j else frozenset() for j, i in enumerate(colors)]
    # Only faces between distinct traversable components contribute edges.
    adjacency = [set() for _ in weights]
    for a, b in [
        (ids[:, :-1], ids[:, 1:]),
        (ids[:-1], ids[1:]),
        (ids[:-1, :-1], ids[1:, 1:]),
        (ids[:-1, 1:], ids[1:, :-1]),
    ]:
        valid = (a != b) & (a != 0) & (b != 0)
        pairs = np.unique(a[valid].astype(np.int64) * (number + 1) + b[valid])
        for pair in pairs:
            i, j = divmod(int(pair), number + 1)
            adjacency[i].add(j)
            adjacency[j].add(i)
    return ids, weights, adjacency


def corridor(adjacency, a, b):
    # The vertex-block incidence graph is a forest. Keep only the blocks on
    # the path from a to b. Entering a side branch requires revisiting its cut vertex.
    g = nx.Graph()
    g.add_nodes_from(range(1, len(adjacency)))
    g.add_edges_from((i, j) for i, ns in enumerate(adjacency) for j in ns if i < j)
    if not nx.has_path(g, a, b):
        return set()
    blocks = list(nx.biconnected_components(g))
    tree = nx.Graph()
    tree.add_edges_from((i, -k) for k, block in enumerate(blocks, 1) for i in block)
    path = nx.shortest_path(tree, a, b)
    return set.union(*(blocks[-k - 1] for k in path if k < 0))


def fronts(weights, adjacency, a, b, extra=0, limit=50000):
    """Minimum distinct colours. 'truncated' invalidates any optimality claim."""
    if not a or not b:
        return [], 0, False
    if a == b:
        return [weights[a]], 1, False
    live = corridor(adjacency, a, b)
    if not live:
        return [], 0, False
    # Every singleton cut colour is mandatory. Mark it paid at the start.
    # This avoids reopening the same region on either side of multiple barriers.
    mandatory = set(weights[a] | weights[b])
    possible = set.union(*(set(weights[i]) for i in live))
    for color in sorted(possible - mandatory):
        visited = {a}
        pending = [a]
        while pending and b not in visited:
            for j in adjacency[pending.pop()]:
                if j in live and j not in visited and color not in weights[j]:
                    pending.append(j)
                    visited.add(j)
        if b not in visited:
            mandatory.add(color)
    best = defaultdict(list)
    serial = count()
    q = [(len(mandatory), next(serial), a, frozenset(mandatory))]
    examined = 0
    while q:
        size, _, u, seen = heappop(q)
        if best[b] and size > len(best[b][0]) + extra:
            break
        if any(s <= seen for s in best[u]) or any(s <= seen for s in best[b]):
            continue
        if examined >= limit:
            return best[b], examined, True
        examined += 1
        best[u].append(seen)
        if u == b:
            continue
        for v in sorted(adjacency[u] & live):
            new = seen | weights[v]
            if any(s <= new for s in best[v]):
                continue
            heappush(q, (len(new), next(serial), v, new))
    return best[b], examined, False


def solve(shape, obstacles, blocked, a, b, extra=0):
    ids, weights, adjacency = quotient(*encode(shape, obstacles, blocked))
    masks, n, truncated = fronts(weights, adjacency, int(ids[a]), int(ids[b]), extra)
    return {
        "components": len(weights) - 1,
        "states": n,
        "truncated": truncated,
        "minimum": len(masks[0]) if masks and not truncated else None,
        "options": sorted([sorted(s) for s in masks], key=lambda s: (len(s), s)),
    }
