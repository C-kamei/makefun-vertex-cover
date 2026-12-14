"""Minimum vertex cover, exact, fast.

Reads one batch from /input/<id>.in (or $MAKEFUN_INPUT_DIR) and writes one
answer per graph to /output/<id>.out (or $MAKEFUN_OUTPUT_DIR).

Method (frozen spec): per graph, deduplicate edges, split into connected
components, repeatedly apply the leaf rule for vertex cover (a leaf's
neighbour is in some minimum cover), then solve the remaining core as a
maximum independent set via a Tomita-style max-clique branch and bound with
a greedy-colouring bound over Python-int bitsets on the complement graph.
Cover size = vertices left - max independent set size. Exact, no heuristics
in the answer, only in the search order.
"""
import os
import sys


def max_clique_size(n, cadj):
    """Size of a maximum clique. cadj[i] is the bitmask of i's neighbours
    (excluding i) in the graph searched. n <= 40."""
    best = [0]

    def greedy_seed(p):
        # Lower bound: greedily grow a clique inside p.
        size = 0
        m = p
        while m:
            # vertex of max degree inside m
            bv, bd = -1, -1
            mm = m
            while mm:
                b = mm & -mm
                v = b.bit_length() - 1
                mm ^= b
                d = (m & cadj[v]).bit_count()
                if d > bd:
                    bd, bv = d, v
            size += 1
            m &= cadj[bv]
        return size

    def expand(size, p):
        # Colour-sort p: vertices sharing a colour are pairwise
        # non-adjacent, so colour[v] bounds the clique size reachable
        # through v.
        verts = []
        m = p
        while m:
            b = m & -m
            verts.append(b.bit_length() - 1)
            m ^= b
        order = []
        colours = []
        rest = verts
        c = 0
        while rest:
            c += 1
            taken = []
            nxt = []
            for v in rest:
                ok = True
                for u in taken:
                    if (cadj[v] >> u) & 1:
                        ok = False
                        break
                if ok:
                    taken.append(v)
                else:
                    nxt.append(v)
            for v in taken:
                order.append(v)
                colours.append(c)
            rest = nxt
        for i in range(len(order) - 1, -1, -1):
            if size + colours[i] <= best[0]:
                return
            v = order[i]
            newp = p & cadj[v]
            if newp:
                expand(size + 1, newp)
            elif size + 1 > best[0]:
                best[0] = size + 1
            p &= ~(1 << v)

    if n == 0:
        return 0
    full = (1 << n) - 1
    best[0] = greedy_seed(full)
    expand(0, full)
    return best[0]


def mvc_component(n, adj):
    """Minimum vertex cover size of one connected component.
    adj[i]: bitmask of neighbours in the original graph."""
    # Leaf rule: a leaf's neighbour belongs to some minimum cover.
    cover = 0
    alive = (1 << n) - 1
    while True:
        found = False
        m = alive
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            nb = adj[v] & alive
            if nb and (nb & (nb - 1)) == 0:  # exactly one live neighbour
                u = nb.bit_length() - 1
                cover += 1
                alive &= ~(1 << v)
                alive &= ~(1 << u)
                found = True
                break
        if not found:
            break
    if not alive:
        return cover
    verts = []
    m = alive
    while m:
        b = m & -m
        verts.append(b.bit_length() - 1)
        m ^= b
    k = len(verts)
    pos = {v: i for i, v in enumerate(verts)}
    # Complement adjacency within the remaining vertices.
    full = (1 << k) - 1
    cadj = [0] * k
    for i, v in enumerate(verts):
        nb = 0
        mm = adj[v] & alive
        while mm:
            b = mm & -mm
            nb |= 1 << pos[b.bit_length() - 1]
            mm ^= b
        cadj[i] = full & ~nb & ~(1 << i)
    alpha = max_clique_size(k, cadj)
    return cover + (k - alpha)


def solve_graph(n, edges):
    adj = [0] * n
    for u, v in edges:
        if u == v:
            continue
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    seen = [False] * n
    total = 0
    for s in range(n):
        if seen[s]:
            continue
        comp = []
        stack = [s]
        seen[s] = True
        while stack:
            x = stack.pop()
            comp.append(x)
            m = adj[x]
            while m:
                b = m & -m
                y = b.bit_length() - 1
                m ^= b
                if not seen[y]:
                    seen[y] = True
                    stack.append(y)
        k = len(comp)
        pos = {v: i for i, v in enumerate(comp)}
        ladj = [0] * k
        for v in comp:
            mm = 0
            m = adj[v]
            while m:
                b = m & -m
                mm |= 1 << pos[b.bit_length() - 1]
                m ^= b
            ladj[pos[v]] = mm
        total += mvc_component(k, ladj)
    return total


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(fn for fn in os.listdir(in_dir) if fn.endswith(".in"))
    if not names:
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "r") as f:
        data = f.read().split()
    it = iter(data)
    t = int(next(it))
    answers = []
    for _ in range(t):
        n = int(next(it))
        m = int(next(it))
        edges = []
        for _ in range(m):
            u = int(next(it))
            v = int(next(it))
            edges.append((u, v))
        answers.append(str(solve_graph(n, edges)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
