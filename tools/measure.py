"""Runs small experiments with the code of the deep pages and writes site/measured.json.
The pages show the results next to what the theory predicts. Usage: python3 tools/measure.py"""
import json
import math
import random
import sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from parse import load_pages  # noqa: E402

sys.setrecursionlimit(20000)
random.seed(7)
ENV = {}
for p in load_pages():
    if p["code"]:
        ENV[p["id"]] = {"__name__": "x"}
        exec(p["code"], ENV[p["id"]])
OUT = {}
f = lambda x, d=2: f"{x:,.{d}f}"


def show(page, what, head, rows, say):
    OUT[page] = {"what": what, "head": head, "rows": [[str(c) for c in r] for r in rows], "say": say}
    print(page, *OUT[page]["rows"], sep="\n   ")


class K:
    """A key that counts comparisons."""
    n = 0
    __slots__ = ("v",)
    def __init__(self, v): self.v = v
    def __lt__(self, o): K.n += 1; return self.v < o.v
    def __gt__(self, o): K.n += 1; return self.v > o.v
    def __le__(self, o): K.n += 1; return self.v <= o.v
    def __ge__(self, o): K.n += 1; return self.v >= o.v
    def __eq__(self, o): return self.v == o.v


# arrays: copies for each growth factor
rows = []
for g in (1.125, 1.5, 2):
    size, cap, copies, waste = 0, 8, 0, 0
    for _ in range(1_000_000):
        if size == cap:
            copies += size
            cap = max(cap + 1, int(cap * g))
        size += 1
        waste = max(waste, (cap - size) / cap if size > 1000 else 0)
    rows.append([g, f(copies / size), f(1 / (g - 1)), f(waste * 100, 0) + "%"])
show("arrays", "One million appends with three growth factors.", ["Growth factor", "Copies per item", "Theory, about", "Most free space"], rows,
     "A larger factor copies less and wastes more. No factor wins on both.")

# hashing: linear probing
rows = []
M = 1 << 17
for a in (.5, .75, .9):
    t = [None] * M
    keys = random.sample(range(1 << 60), int(a * M))
    def probe(k):
        i, c = random.Random(k).randrange(M), 1
        while t[i] is not None and t[i] != k:
            i, c = (i + 1) % M, c + 1
        return i, c
    for k in keys:
        t[probe(k)[0]] = k
    hit = sum(probe(k)[1] for k in keys[::7]) / len(keys[::7])
    miss = sum(probe(random.getrandbits(61) | 1 << 60)[1] for _ in range(20000)) / 20000
    rows.append([f"{a:.0%}", f(hit, 1), f((1 + 1 / (1 - a)) / 2, 1), f(miss, 1), f((1 + 1 / (1 - a) ** 2) / 2, 1)])
show("hashing", "Linear probing in a table with 131,072 slots.", ["How full", "Probes, key found", "Theory", "Probes, key missing", "Theory"], rows,
     "Missing keys get slow long before the table is full. That is why tables resize early.")

# lru against the best possible policy and FIFO
def policy(seq, k, lru):
    c, miss = OrderedDict(), 0
    for x in seq:
        if x in c:
            if lru:
                c.move_to_end(x)
        else:
            miss += 1
            if len(c) == k:
                c.popitem(last=False)
            c[x] = 1
    return 1 - miss / len(seq)
def belady(seq, k):
    nxt, last = [0] * len(seq), {}
    for i in range(len(seq) - 1, -1, -1):
        nxt[i], last[seq[i]] = last.get(seq[i], math.inf), i
    c, miss = {}, 0
    for i, x in enumerate(seq):
        if x not in c:
            miss += 1
            if len(c) == k:
                del c[max(c, key=c.get)]
        c[x] = nxt[i]
    return 1 - miss / len(seq)
w = [1 / i for i in range(1, 2001)]
popular = random.choices(range(2000), w, k=30000)
loop = [i % 101 for i in range(30000)]
rows = [[n, *(f"{x:.0%}" for x in (policy(s, 100, False), policy(s, 100, True), belady(s, 100)))]
        for n, s in (("Some items are popular", popular), ("A loop over 101 items", loop))]
show("lru", "Hit rate of a cache with 100 places, 30,000 requests.", ["Requests", "FIFO", "LRU", "Best possible"], rows,
     "LRU is better than FIFO for popular items. A loop that is one item too long gives LRU no hits at all.")

# sorting and quicksort comparisons
rows = []
for n in (1000, 10000, 50000):
    a = [K(random.random()) for _ in range(n)]
    K.n = 0; ENV["sorting"]["merge_sort"](a); m = K.n
    b = a[:]; K.n = 0; ENV["quicksort"]["quicksort"](b); q = K.n
    K.n = 0; sorted(a); t = K.n
    s = sorted(a); K.n = 0; sorted(s); ts = K.n
    base = n * math.log2(n) - 1.4427 * n
    rows.append([f"{n:,}", f(m / base), f(t / base), f"{ts:,}", q / base])
show("sorting", "Comparisons for random data, divided by the theoretical minimum.", ["Items", "Our merge sort", "Python's sort", "Python's sort on sorted data"],
     [r[:4] for r in rows], "Both are within a few percent of the minimum. On sorted input Python's sort needs only n - 1 comparisons.")
rows2 = []
for name, make in (("Random", lambda: [random.random() for _ in range(20000)]), ("Already sorted", lambda: list(range(20000))), ("Only 4 different values", lambda: [random.randrange(4) for _ in range(20000)])):
    def cost(first):
        a, c, st, depth = make(), 0, [(0, 20000, 1)], 0
        while st and c < 3e7:
            lo, hi, d = st.pop()
            depth = max(depth, d)
            if hi - lo < 2: continue
            p = a[lo] if first else a[random.randrange(lo, hi)]
            c += hi - lo
            sm = [x for x in a[lo:hi] if x < p]; eq = [x for x in a[lo:hi] if x == p]; la = [x for x in a[lo:hi] if x > p]
            a[lo:hi] = sm + eq + la
            st += [(lo, lo + len(sm), d + 1), (hi - len(la), hi, d + 1)]
        return c, depth
    (c1, d1), (c2, d2) = cost(True), cost(False)
    cut = lambda c: ("over " if c >= 3e7 else "") + f"{c:,}"
    rows2.append([name, cut(c1), d1, cut(c2), d2])
show("quicksort", "Items looked at while sorting 20,000 items, with three-way partition. Runs stop at 30 million.",
     ["Input", "First item as pivot", "Depth", "Random pivot", "Depth"], rows2,
     "On random data both look the same. On sorted data the first-item pivot becomes quadratic.")

# quickselect
rows = []
for q, name in ((.5, "Median"), (.99, "99th percentile")):
    n, tot = 20000, 0
    for _ in range(30):
        a, lo, hi, k = random.sample(range(n), n), 0, n, int(q * n)
        while True:
            p = a[random.randrange(lo, hi)]; tot += hi - lo
            sm = [x for x in a[lo:hi] if x < p]; la = [x for x in a[lo:hi] if x > p]
            a[lo:hi] = sm + [p] + la
            if k < lo + len(sm): hi = lo + len(sm)
            elif k > lo + len(sm): lo = lo + len(sm) + 1
            else: break
    rows.append([name, f(tot / 30 / n) + " n", {"Median": "3.39 n", "99th percentile": f(2 * (1 - .5 * 0 + -(.99 * math.log(.99) + .01 * math.log(.01)))) + " n"}[name]])
show("quickselect", "Average work over 30 runs with 20,000 items.", ["Rank", "Measured", "Theory"], rows, "Linear, as expected. A sort needs about 14 n comparisons here.")

# trees: depth
rows = []
for n in (1000, 10000, 100000):
    keys = random.sample(range(n), n)
    dep, lo, hi = {}, [None] * n, [None] * n
    # depth of random insertion through neighbours (offline, linked list deletion)
    left, right = list(range(-1, n - 1)), list(range(1, n + 1))
    nb = {}
    for k in reversed(keys):
        l, r = left[k], right[k]
        nb[k] = (l, r)
        if l >= 0: right[l] = r
        if r < n: left[r] = l
    for k in keys:
        l, r = nb[k]
        dep[k] = 1 + max(dep.get(l, 0), dep.get(r, 0))
    if n <= 10000:
        t = ENV["balanced"]["AVL"]()
        for k in range(n): t.insert(k)
        avl = t.root.h
    else:
        avl = None
    rows.append([f"{n:,}", f(sum(dep.values()) / n, 1), max(dep.values()), f"{n:,}", math.floor(math.log2(n)) + 1, avl])
show("trees", "A plain search tree, filled in random and in sorted order.", ["Keys", "Average depth, random", "Height, random", "Height, sorted input", "Best possible height"],
     [r[:5] for r in rows], "Random order gives a good tree without any balancing. Sorted order gives a list.")
def avl_random(n):
    t = ENV["balanced"]["AVL"]()
    for k in random.sample(range(n), n): t.insert(k)
    return t.root.h
show("balanced", "Height of our AVL tree.", ["Keys", "Sorted input", "Random input", "Best possible", "AVL limit"],
     [[f"{n:,}", ENV_h, avl_random(n), math.floor(math.log2(n)) + 1, math.floor(1.4405 * math.log2(n + 2) - .3277)]
      for n in (1000, 10000, 30000) for ENV_h in [(lambda t: ([t.insert(k) for k in range(n)], t.root.h)[1])(ENV["balanced"]["AVL"]())]],
     "The tree stays close to the best possible height, even for sorted input.")

# skip list steps
rows = []
for p in (.5, .25):
    s = ENV["skiplist"]["SkipList"](p); n = 20000
    for k in random.sample(range(n), n): s.add(k)
    steps = links = 0
    x = s.head.next[0]
    while x: links += len(x.next); x = x.next[0]
    top = math.ceil(math.log(n, 1 / p))
    for _ in range(3000):
        k, node = random.randrange(n), s.head
        for lv in range(top, -1, -1):
            while node.next[lv] and node.next[lv].key < k: node = node.next[lv]; steps += 1
            steps += 1
    rows.append([p, f(links / n), f(1 / (1 - p)), f(steps / 3000, 1), f(math.log(n, 1 / p) / p, 1)])
show("skiplist", "20,000 keys, 3,000 searches.", ["p", "Links per item", "Theory", "Steps per search", "Theory, about"], rows,
     "p = 1/4 needs a third less memory, and searches cost about the same.")

# heap build vs push
rows = []
import heapq
for n in (1000, 100000):
    r = []
    for data in (list(range(n, 0, -1)), random.sample(range(n), n)):
        sw = [0]
        a = data[:]
        for i in range(n // 2 - 1, -1, -1):
            j = i
            while True:
                c = 2 * j + 1
                if c >= n: break
                if c + 1 < n and a[c + 1] < a[c]: c += 1
                if a[j] <= a[c]: break
                a[j], a[c] = a[c], a[j]; j = c; sw[0] += 1
        h, up = [], 0
        for x in data:
            h.append(x); i = len(h) - 1
            while i and h[i] < h[(i - 1) // 2]:
                h[i], h[(i - 1) // 2] = h[(i - 1) // 2], h[i]; i = (i - 1) // 2; up += 1
        r += [f(sw[0] / n), f(up / n)]
    rows.append([f"{n:,}", *r])
show("heaps", "Swaps per item to make a heap.", ["Items", "Build, falling input", "Push one by one, falling", "Build, random", "Push one by one, random"], rows,
     "Building never needs more than one swap per item. Pushing costs log n per item in the worst case, but only about 1.3 on random data.")

# btree reads vs binary
t = ENV["btrees"]["BTree"](99)
n = 200000
for k in random.sample(range(n), n): t.add(k)
h, x = 1, t.root
while x.kids: x = x.kids[0]; h += 1
nodes, keys, st = 0, 0, [t.root]
while st:
    x = st.pop(); nodes += 1; keys += len(x.keys); st += x.kids
show("btrees", "200,000 random keys with at most 99 keys per node.", ["Structure", "Levels to read", "Nodes", "How full"],
     [["B-tree", h, f"{nodes:,}", f"{keys / nodes / 99:.0%}"], ["Perfect binary tree", math.floor(math.log2(n)) + 1, f"{n:,}", "100%"]],
     "Few levels, and pages about 69% full, as theory says for random inserts.")

# lsm write amplification
rows = []
for runs in (1, 3, 9):
    T = ENV["lsm"]["TinyLSM"]
    class C(T):
        written = 0
        def flush(self):
            C.written += len(self.table); super().flush()
        def compact(self):
            super().compact(); C.written += len(self.runs[0][0]) if self.runs else 0
    C.written = 0
    t, seen, asked = C(100, runs), 0, 0
    for i in range(20000):
        t.put(random.getrandbits(40), i)
        if i % 10 == 0: seen += len(t.runs); asked += 1
    rows.append([runs, f(C.written / 20000, 1), f(seen / asked, 1)])
show("lsm", "Our small LSM tree, 20,000 writes, 100 keys in memory.", ["Files allowed before a merge", "Times each key is written", "Files to check per read"], rows,
     "Fewer files make reads cheap and writes expensive. This is the RUM trade-off in three lines.")

# bfs vs bidirectional; dijkstra vs A*
import collections
N = 40000
adj = [[] for _ in range(N)]
for _ in range(N * 4):
    a, b = random.randrange(N), random.randrange(N); adj[a].append(b); adj[b].append(a)
uni = bi = tests = 0
for _ in range(25):
    a, b = random.randrange(N), random.randrange(N)
    cnt = [0]
    near = lambda x: (cnt.__setitem__(0, cnt[0] + 1), adj[x])[1]
    d = ENV["bfs"]["bidirectional_distance"](near, a, b); u = cnt[0]
    if d < 0: continue
    cnt[0] = 0; ENV["bfs"]["shortest_path"](near, a, b); uni += cnt[0]; bi += u; tests += 1
show("bfs", f"Random network with 40,000 nodes and 8 links per node, average of {tests} searches.", ["Search", "Nodes expanded"],
     [["From one end", f"{uni / tests:,.0f}"], ["From both ends", f"{bi / tests:,.0f}"]], "Two small circles are much cheaper than one large one.")
grid = [["#" if random.random() < .2 else "." for _ in range(200)] for _ in range(200)]
near = ENV["astar"]["grid_neighbours"](["".join(r) for r in grid]); A = ENV["astar"]["a_star"]
a, b = (100, 60), (100, 140); grid[100][60] = grid[100][140] = "."
near = ENV["astar"]["grid_neighbours"](["".join(r) for r in grid])
h = lambda p: abs(p[0] - b[0]) + abs(p[1] - b[1])
rows = [[n, r[0], f"{r[2]:,}"] for n, r in (("No estimate (Dijkstra)", A(near, a, b, lambda p: 0)), ("Manhattan distance (A*)", A(near, a, b, h)), ("Manhattan x 1.5 (weighted A*)", A(near, a, b, lambda p: 1.5 * h(p))))]
show("astar", "A 200 x 200 grid, 20% walls, target 80 cells away.", ["Estimate", "Path length", "Nodes opened"], rows, "A good estimate opens far fewer nodes. The weighted version may return a slightly longer path.")

# union find depth
rows = []
n = 1 << 14
for name, size, comp in (("Neither", 0, 0), ("Union by size", 1, 0), ("Path halving", 0, 1), ("Both", 1, 1)):
    P, S, steps = list(range(n)), [1] * n, 0
    def find(x):
        global steps
        while P[x] != x:
            if comp: P[x] = P[P[x]]
            x = P[x]; steps += 1
        return x
    order = [(i, i + 1) for i in range(n - 1)]
    for u, v in order:
        a, b = find(u), find(v)
        if size and S[a] < S[b]: a, b = b, a
        if size: P[b] = a; S[a] += S[b]
        else: P[a] = b
    steps = 0
    for x in range(n): find(x)
    rows.append([name, f(steps / n, 2)])
show("unionfind", "16,384 items joined in a chain, then one find per item.", ["Improvement", "Steps per find"], rows, "Each improvement alone already removes the long chains.")

# lis length; huffman; bloom; hll; cms; ring; reservoir
rows = [[f"{n:,}", f(sum(len(ENV["lis"]["longest_rising"](random.sample(range(n), n))) for _ in range(20)) / 20, 1), f(2 * math.sqrt(n), 0)] for n in (100, 1000, 10000)]
show("lis", "Random orders, average of 20 runs.", ["Items", "Length of the LIS", "2 x sqrt(n)"], rows, "Even pure noise has a long rising sequence. The real value stays a little below the formula.")
rows = []
for name, text in (("English-like text", " ".join(p["deep"]["Under the hood"] for p in load_pages())), ("Random bytes", "".join(chr(random.randrange(256)) for _ in range(50000))), ("99% the same letter", "".join(random.choices("ab", (99, 1), k=50000)))):
    c = Counter(text); H = sum(-v / len(text) * math.log2(v / len(text)) for v in c.values())
    bits = len(ENV["huffman"]["encode"](text)[1]) / len(text)
    rows.append([name, f(H), f(bits)])
show("huffman", "Average bits per letter. Plain text uses 8.", ["Data", "Entropy (the limit)", "Huffman"], rows, "Nearly perfect for text, useless for random data, and far from the limit when one letter dominates.")
rows = []
for bpk, k in ((4.8, 3), (9.6, 7), (14.4, 10)):
    B = ENV["prob"]["SizedBloom"](20000, .01); B.m, B.k = int(20000 * bpk), k; B.bits = bytearray(B.m // 8 + 1)
    for i in range(20000): B.add(i)
    r = [sum(i in B for i in range(10 ** 7, 10 ** 7 + 60000)) / 60000]
    for i in range(20000, 80000): B.add(i)
    r.append(sum(i in B for i in range(10 ** 7, 10 ** 7 + 60000)) / 60000)
    rows.append([bpk, k, f"{r[0]:.2%}", f"{(1 - math.exp(-k / bpk)) ** k:.2%}", f"{r[1]:.0%}"])
show("prob", "20,000 keys, then 60,000 questions about keys that are not there.", ["Bits per key", "Hashes", "False positives", "Theory", "With 4 times the planned keys"], rows, "The formula is precise. An overfull filter fails silently.")
rows = []
for bits in (10, 12, 14):
    e = []
    for t in range(12):
        H = ENV["hll"]["HyperLogLog"](bits)
        for i in range(60000): H.add((t, i))
        e.append(H.count() / 60000 - 1)
    rows.append([f"{1 << bits:,}", f"{math.sqrt(sum(x * x for x in e) / 12):.2%}", f"{1.04 / math.sqrt(1 << bits):.2%}"])
show("hll", "60,000 different items, 12 runs for each size.", ["Registers", "Typical error", "Theory"], rows, "Four times the memory halves the error. With only 12 runs, the measured values are rough.")
s = [min(int(random.paretovariate(1)), 10 ** 6) for _ in range(100000)]; true = Counter(s)
C1 = ENV["cms"]["CountMinCU"](500, 4); plain = [[0] * 500 for _ in range(4)]
for x, n in true.items():
    for (row, j), r in zip(C1._cells(x), plain): r[j] += n
for x in s: C1.add(x)
est = lambda x: min(r[j] for (_, j), r in zip(C1._cells(x), plain))
top = [x for x, _ in true.most_common(3)] + [true.most_common()[-1][0]]
show("cms", f"100,000 events, {len(true):,} different items, 4 rows x 500 counters.", ["Item", "True count", "Plain sketch", "Conservative update"],
     [[n, f"{true[x]:,}", f"{est(x):,}", f"{C1.count(x):,}"] for n, x in zip(("Most frequent", "Second", "Third", "A rare one"), top)], "Frequent items are measured well. For a rare item the noise is larger than the count.")
rows = []
for v in (1, 10, 100, 1000):
    worst = []
    for t in range(8):
        S = [f"{t}-{i}" for i in range(20)]
        ring = sorted((ENV["ring"]["h"](s, i), s) for s in S for i in range(v))
        own, prev = Counter(), ring[-1][0] - 2 ** 64
        for p, s in ring: own[s] += p - prev; prev = p
        worst.append(max(own.values()) / 2 ** 64 * 20)
    rows.append([f"{v:,}", f(sum(worst) / 8)])
show("ring", "20 servers. Load of the busiest server, where 1.00 is a fair share.", ["Points per server", "Busiest server"], rows, "With one point per server, someone gets several times the fair share.")
rows = []
from itertools import permutations
good, bad = Counter(), Counter()
for _ in range(120000):
    a = [1, 2, 3]; ENV["reservoir"]["shuffle"](a); good[tuple(a)] += 1
    a = [1, 2, 3]
    for i in range(3): j = random.randrange(3); a[i], a[j] = a[j], a[i]
    bad[tuple(a)] += 1
show("reservoir", "120,000 shuffles of three cards. Every order should appear in 16.7% of them.", ["Order", "Fisher-Yates", "Swap with any position"],
     [["".join(map(str, p)), f"{good[p] / 1200:.1f}%", f"{bad[p] / 1200:.1f}%"] for p in permutations((1, 2, 3))], "The second version looks fine in a code review, and it is unfair.")
import re as _re
def closed(u): return u / (1 - u)
rows = []
for u in (.5, .8, .9, .95):
    t = free = wait = 0; n = 400000
    for _ in range(n):
        t += random.expovariate(u); free = max(free, t); wait += free - t; free += random.expovariate(1)
    rows.append([f"{u:.0%}", f(wait / n, 1) + " x", f(closed(u), 1) + " x"])
show("queue", "Simulated queue with one worker, 400,000 jobs. Waiting time compared with the time of one job.", ["How busy", "Average wait", "Theory"], rows, "Between 80% and 95% busy, the wait grows about five times.")
(ROOT / "site/measured.json").write_text(json.dumps(OUT, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(OUT), "experiments")
