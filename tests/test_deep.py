"""Runs the code of every Level 400 page. Most of it is compared with brute force on random input,
and numbers that the pages claim in worked examples are computed again."""
import heapq
import itertools
import math
import random
import signal
import sys
import threading
from collections import Counter, defaultdict
from functools import reduce
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from parse import load_pages  # noqa: E402

PAGES = {p["id"]: p for p in load_pages()}
TESTS = {}
INF = float("inf")


def covers(page):
    def wrap(f):
        TESTS[page] = f
        return f
    return wrap


def ints(n, lo, hi):
    return [random.randint(lo, hi) for _ in range(n)]


def digraph(n, m, lo=1, hi=9):
    return [(random.randrange(n), random.randrange(n), random.randint(lo, hi)) for _ in range(m)]


def brute_dist(n, edges):
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
    for k, i, j in itertools.product(range(n), repeat=3):
        d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return d


@covers("arrays")
def _(g):
    for _ in range(100):
        a, model, ops = g["ShrinkingArray"](), [], random.randint(1, 400)
        for _ in range(ops):
            if model and random.random() < random.choice((.3, .5, .7)):
                assert a.pop() == model.pop()
            else:
                a.append(ops), model.append(ops)
            assert a.block[:a.size] == model and a.size <= len(a.block)
        assert a.copies <= 4 * ops


@covers("prefix")
def _(g):
    for _ in range(100):
        r, c = random.randint(1, 5), random.randint(1, 5)
        m = [ints(c, -5, 5) for _ in range(r)]
        G = g["Grid"](m)
        for r1, c1 in itertools.product(range(r), range(c)):
            for r2, c2 in itertools.product(range(r1, r), range(c1, c)):
                assert G.total(r1, c1, r2, c2) == sum(sum(x[c1:c2 + 1]) for x in m[r1:r2 + 1])
        n, want = 8, [0] * 8
        ups = [(*sorted(ints(2, 0, 7)), random.randint(-5, 5)) for _ in range(5)]
        for l, rr, v in ups:
            for i in range(l, rr + 1):
                want[i] += v
        assert g["apply_updates"](n, ups) == want
    a = [3, 4, -7, 1, 3, 3]
    assert [a[i:j] for i in range(6) for j in range(i + 1, 7) if sum(a[i:j]) == 7] == [[3, 4], a, [1, 3, 3]]


@covers("hashing")
def _(g):
    for _ in range(60):
        h, model = g["OpenHashMap"](), {}
        for _ in range(500):
            k = random.randint(0, 60) * random.choice((1, 8))
            if random.random() < .45:
                assert h.remove(k) == (model.pop(k, None) is not None)
            else:
                v = random.randint(1, 99)
                h.put(k, v)
                model[k] = v
            k = random.randint(0, 90)
            assert h.get(k) == model.get(k) and h.live == len(model)
            assert any(s is h.EMPTY for s in h.slots)
        assert all(h.get(k) == v for k, v in model.items())


@covers("twoptr")
def _(g):
    for _ in range(300):
        a = sorted(ints(random.randint(0, 9), 0, 6))
        b = a[:]
        assert b[:g["dedupe_sorted"](b)] == sorted(set(a))
        x, y = sorted(ints(random.randint(0, 6), 0, 9)), sorted(ints(random.randint(0, 6), 0, 9))
        t = x + [None] * len(y)
        g["merge_into"](t, len(x), y)
        assert t == sorted(x + y)
    assert sum(x + y < 10 for x, y in itertools.combinations([1, 3, 5, 6, 8], 2)) == 6


@covers("windows")
def _(g):
    for _ in range(200):
        a, k = ints(random.randint(1, 9), 1, 4), random.randint(0, 4)
        want = sum(len(set(a[i:j])) == k for i in range(len(a)) for j in range(i + 1, len(a) + 1))
        assert g["count_exactly_k"](a, k) == want
        s, w = [random.choice("abc") for _ in range(30)], random.randint(1, 6)
        W = g["WindowAggregate"](lambda x, y: x + y)          # joining text is not commutative
        for i, x in enumerate(s):
            W.push(x)
            if i >= w:
                W.pop()
            assert W.value() == "".join(s[max(0, i - w + 1):i + 1])


@covers("lists")
def _(g):
    N = g["ListNode"]
    def out(h):
        r = []
        while h:
            r.append(h.val)
            h = h.next
        return r
    for n in range(12):
        for k in range(1, 6):
            h = None
            for v in range(n, 0, -1):
                h = N(v, h)
            a = list(range(1, n + 1))
            want = sum((a[i:i + k][::-1] if i + k <= n else a[i:] for i in range(0, n, k)), [])
            assert out(g["reverse_groups"](h, k)) == want


@covers("fastslow")
def _(g):
    for _ in range(300):
        n = random.randint(1, 12)
        d = random.randint(1, n)
        a = random.sample([x for x in range(1, n + 1) if x != d], random.randint(0, n - 1))
        a += [d] * (n + 1 - len(a))
        random.shuffle(a)
        assert g["find_duplicate"](a) == d
        f, x, seen = ints(n, 0, n - 1), 0, {}
        while x not in seen:
            seen[x] = len(seen)
            x = f[x]
        assert g["cycle_shape"](lambda v: f[v], 0) == (seen[x], len(seen) - seen[x])
    assert g["find_duplicate"]([1, 3, 4, 2, 2]) == 2


@covers("lru")
def _(g):
    for _ in range(200):
        cap = random.randint(0, 4)
        c, val, cnt, last = g["LFUCache"](cap), {}, {}, {}
        for t in range(120):
            k = random.randint(0, 7)
            if random.random() < .5:
                assert c.get(k) == val.get(k)
                if k in val:
                    cnt[k] += 1
                    last[k] = t
            elif cap:
                c.put(k, t)
                if k not in val and len(val) == cap:
                    old = min(val, key=lambda x: (cnt[x], last[x]))
                    for m in (val, cnt, last):
                        del m[old]
                cnt[k] = cnt.get(k, 0) + 1
                val[k], last[k] = t, t
            else:
                c.put(k, t)
            assert c.value == val


@covers("stacks")
def _(g):
    def make(d):
        if d == 0 or random.random() < .3:
            return str(random.randint(1, 9))
        x = make(d - 1) + random.choice("+-*/") + make(d - 1)
        return f"({x})" if random.random() < .5 else x
    n = 0
    while n < 400:
        s = make(4)
        try:
            want = eval(s)
        except ZeroDivisionError:
            continue
        assert math.isclose(g["evaluate"](s), want, abs_tol=1e-9), s
        n += 1
    assert g["evaluate"]("2 + 3 * (4 - 1)") == 11
    st, model = g["MinStack"](), []
    for _ in range(500):
        if model and random.random() < .45:
            assert st.pop() == model.pop()
        else:
            x = random.randint(0, 20)
            st.push(x), model.append(x)
        assert not model or st.minimum() == min(model)


@covers("queue")
def _(g):
    from collections import deque
    for _ in range(100):
        q, model = g["RingDeque"](4), deque()
        for i in range(300):
            op = random.randint(0, 4)
            if op == 0 and model:
                assert q.pop_front() == model.popleft()
            elif op == 1 and model:
                assert q.pop_back() == model.pop()
            elif op == 2:
                q.push_front(i), model.appendleft(i)
            else:
                q.push_back(i), model.append(i)
            assert q.size == len(model) and [q.block[q._slot(j)] for j in range(q.size)] == list(model)


@covers("monostack")
def _(g):
    for _ in range(400):
        a = ints(random.randint(0, 9), 0, 6)
        assert g["sum_of_minimums"](a) == sum(min(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1))
        want = sum(max(0, min(max(a[:i + 1]), max(a[i:])) - a[i]) for i in range(len(a)))
        assert g["trapped_water"](a) == want


@covers("bsearch")
def _(g):
    import statistics
    for _ in range(600):
        a, b = sorted(ints(random.randint(0, 7), 0, 9)), sorted(ints(random.randint(0, 7), 0, 9))
        if a or b:
            assert g["median_two_sorted"](a, b) == statistics.median(a + b), (a, b)


@covers("sorting")
def _(g):
    for _ in range(300):
        a = [(random.randint(0, 5), i) for i in range(random.randint(0, 20))]
        assert g["merge_sort"](a, key=lambda x: x[0]) == sorted(a, key=lambda x: x[0])     # stable
        b = ints(random.randint(0, 30), 0, 50)
        assert list(g["external_sort"](iter(b), random.randint(1, 6))) == sorted(b)
    a = [2, 6, 8, 1, 5, 7]
    assert sum(x > y for x, y in itertools.combinations(a, 2)) == 6


@covers("quicksort")
def _(g):
    for _ in range(300):
        a = ints(random.randint(0, 120), 0, random.choice((1, 5, 1000)))
        b = a[:]
        g["quicksort"](b)
        assert b == sorted(a)
    for a in (list(range(5000)), list(range(5000, 0, -1)), [7] * 5000):
        b = a[:]
        g["quicksort"](b)
        assert b == sorted(a)


@covers("quickselect")
def _(g):
    for _ in range(300):
        a = ints(random.randint(1, 60), 0, random.choice((3, 100)))
        k = random.randrange(len(a))
        assert g["select_guaranteed"](a, k) == sorted(a)[k]
        b = a[:]
        assert g["quickselect"](b, k) == sorted(a)[k]
        assert sorted(b) == sorted(a) and max(b[:k], default=-1) <= b[k] <= min(b[k + 1:], default=999)
    assert sorted([7, 2, 9, 4, 1, 8])[2] == 4 and sorted([7, 2, 9, 4, 1, 8])[4] == 8


@covers("countsort")
def _(g):
    for _ in range(300):
        a = [(random.randint(0, 6), i) for i in range(random.randint(0, 20))]
        assert g["counting_sort"](a, lambda x: x[0], 7) == sorted(a, key=lambda x: x[0])
        b = ints(random.randint(0, 40), -10 ** 6, 10 ** 6)
        assert g["radix_sort"](b, random.choice((1, 4, 8, 11))) == sorted(b)
    a = [170, 45, 75, 90, 802, 24, 2, 66]
    steps = [[170, 90, 802, 2, 24, 45, 75, 66], [802, 2, 24, 45, 66, 170, 75, 90], sorted(a)]
    for d, want in enumerate(steps):
        a = g["counting_sort"](a, lambda x: x // 10 ** d % 10, 10)
        assert a == want


@covers("backtracking")
def _(g):
    text = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"
    hard = "800000000003600000070090200050007000000045700000100030001000068008500010090000400"
    for t in (text, hard):
        b = [[int(t[9 * r + c]) for c in range(9)] for r in range(9)]
        start = [r[:] for r in b]
        assert g["solve_sudoku"](b)
        full = set(range(1, 10))
        assert all(set(r) == full for r in b) and all(set(c) == full for c in zip(*b))
        assert all({b[r + i][c + j] for i in range(3) for j in range(3)} == full for r in (0, 3, 6) for c in (0, 3, 6))
        assert all(start[r][c] in (0, b[r][c]) for r in range(9) for c in range(9))
    bad = [[0] * 9 for _ in range(9)]
    bad[0][0] = bad[0][5] = 4
    assert not g["solve_sudoku"](bad)
    # the page's trace: queens placed for n = 4 until the first solution
    placed = []
    def go(q):
        if len(q) == 4:
            return True
        for c in range(4):
            if all(c != x and abs(c - x) != len(q) - r for r, x in enumerate(q)):
                placed.append(c)
                if go(q + [c]):
                    return True
        return False
    go([])
    assert placed == [0, 2, 3, 1, 1, 3, 0, 2]


@covers("trees")
def _(g):
    def check(n, lo=-INF, hi=INF):
        if not n:
            return 0
        assert lo < n.key < hi
        s = 1 + check(n.left, lo, n.key) + check(n.right, n.key, hi)
        assert n.size == s
        return s
    for _ in range(150):
        t, model = g["BST"](), set()
        for _ in range(60):
            k = random.randint(0, 25)
            if random.random() < .4:
                t.delete(k), model.discard(k)
            else:
                t.insert(k), model.add(k)
            check(t.root)
            assert list(t) == sorted(model)
        for i, k in enumerate(sorted(model)):
            assert t.kth(i) == k


@covers("balanced")
def _(g):
    def check(n, lo=-INF, hi=INF):
        if not n:
            return 0, []
        assert lo < n.key < hi
        (a, x), (b, y) = check(n.left, lo, n.key), check(n.right, n.key, hi)
        assert abs(a - b) <= 1 and n.h == 1 + max(a, b)
        return n.h, x + [n.key] + y
    for _ in range(150):
        t, model = g["AVL"](), set()
        for _ in range(80):
            k = random.randint(0, 40)
            if random.random() < .45:
                t.delete(k), model.discard(k)
            else:
                t.insert(k), model.add(k)
            assert check(t.root)[1] == sorted(model)
    t = g["AVL"]()
    for k in (10, 20, 30, 25, 27):
        t.insert(k)
    r = t.root
    assert (r.key, r.left.key, r.right.key, r.right.left.key, r.right.right.key) == (20, 10, 27, 25, 30)


@covers("skiplist")
def _(g):
    for _ in range(100):
        s, model = g["SkipList"](random.choice((.25, .5))), set()
        for _ in range(120):
            k = random.randint(0, 40)
            if random.random() < .45:
                assert s.remove(k) == (k in model)
                model.discard(k)
            else:
                assert s.add(k) == (k not in model)
                model.add(k)
            k = random.randint(0, 40)
            assert (k in s) == (k in model)
        a, b = sorted(ints(2, 0, 41))
        assert list(s.range(a, b)) == [x for x in sorted(model) if a <= x < b]


@covers("heaps")
def _(g):
    for _ in range(150):
        start = {i: random.randint(0, 50) for i in range(random.randint(0, 12))}
        h, model = g["IndexedHeap"](start.items()), dict(start)
        for _ in range(80):
            if model and random.random() < .4:
                item, p = h.pop()
                assert p == min(model.values()) == model.pop(item)
            else:
                i, p = random.randint(0, 15), random.randint(0, 50)
                h.set(i, p)
                model[i] = p
            assert all(h.heap[(i - 1) // 2][0] <= h.heap[i][0] for i in range(1, len(h.heap)))
            assert all(h.heap[i][1] == x for x, i in h.pos.items()) and len(h.pos) == len(model)
        a = ints(random.randint(0, 40), 0, 30)
        b = a[:]
        g["heapsort"](b)
        assert b == sorted(a)


@covers("tries")
def _(g):
    word = lambda: "".join(random.choice("ab/") for _ in range(random.randint(0, 5)))
    def size(n, end):
        return 1 + sum(size(v, end) for k, v in n.items() if k is not end)
    for _ in range(200):
        t, model = g["CleanTrie"](), {}
        for i in range(40):
            w = word()
            if random.random() < .4:
                assert t.delete(w) == (model.pop(w, None) is not None)
            else:
                t.insert(w, i)
                model[w] = i
            x = word() + word()
            fits = [p for p in model if x.startswith(p)]
            assert t.longest_prefix(x) == ((max(fits, key=len), model[max(fits, key=len)]) if fits else None)
            p = word()[:2]
            assert list(t.words(p)) == sorted(w for w in model if w.startswith(p))
        assert size(t.root, t.END) == len({w[:i] for w in model for i in range(len(w) + 1)} | {""})


@covers("btrees")
def _(g):
    def check(n, top, mx):
        assert n.keys == sorted(n.keys) and len(n.keys) <= mx and (top or len(n.keys) >= mx // 2), (n.keys, mx)
        if not n.kids:
            return 1
        assert len(n.kids) == len(n.keys) + 1
        d = {check(c, False, mx) for c in n.kids}
        assert len(d) == 1
        return d.pop() + 1
    for _ in range(100):
        mx = random.choice((3, 4, 5, 8))
        t, model = g["BTree"](mx), set()
        for _ in range(120):
            k = random.randint(0, 200)
            t.add(k), model.add(k)
            k = random.randint(0, 200)
            assert (k in t) == (k in model)
        check(t.root, True, mx)
        a, b = sorted(ints(2, -5, 210))
        assert list(t.scan(a, b)) == [x for x in sorted(model) if a <= x < b]
    t = g["BTree"](3)
    for k in (10, 20, 30, 40, 50):
        t.add(k)
    assert t.root.keys == [30] and [c.keys for c in t.root.kids] == [[10, 20], [40, 50]]
    t.add(60), t.add(70)
    assert t.root.keys == [30, 60] and [c.keys for c in t.root.kids] == [[10, 20], [40, 50], [70]]


@covers("lsm")
def _(g):
    for _ in range(200):
        t, model = g["TinyLSM"](random.randint(1, 5), random.randint(1, 4)), {}
        for i in range(150):
            k = random.randint(0, 12)
            if random.random() < .35:
                t.delete(k), model.pop(k, None)
            else:
                t.put(k, i)
                model[k] = i
            k = random.randint(0, 12)
            assert t.get(k) == model.get(k)
        t.flush(), t.compact()
        assert dict(zip(*t.runs[0])) == model if t.runs else not model
    t = g["TinyLSM"](2, 9)
    t.put("a", 1), t.put("b", 1), t.put("a", 2), t.put("c", 1), t.delete("b"), t.put("d", 1)
    assert [r[0] for r in t.runs] == [["a", "b"], ["a", "c"], ["b", "d"]] and t.get("a") == 2 and t.get("b") is None
    t.compact()
    assert t.runs == [(["a", "c", "d"], [2, 1, 1])]


@covers("ranges")
def _(g):
    for _ in range(150):
        a = ints(random.randint(1, 17), -9, 9)
        t = g["LazyTree"](a)
        for _ in range(40):
            l, r = sorted(ints(2, 0, len(a)))
            if random.random() < .5:
                v = random.randint(-5, 5)
                t.add(l, r, v)
                a[l:r] = [x + v for x in a[l:r]]
            else:
                assert t.query(l, r) == (sum(a[l:r]), min(a[l:r], default=INF))
    t = g["LazyTree"]([5, 3, 7, 1])
    t.add(0, 2, 2)
    assert t.query(1, 3)[1] == 5


@covers("fenwick")
def _(g):
    for _ in range(200):
        a = ints(random.randint(1, 20), 0, 6)
        f = g["FenwickPlus"](a)
        r, b = g["RangeFenwick"](len(a)), [0] * len(a)
        for _ in range(20):
            i, v = random.randrange(len(a)), random.randint(0, 5)
            f.add(i, v)
            a[i] += v
            c = random.randint(0, len(a))
            assert f.prefix(c) == sum(a[:c])
            if sum(a):
                t = random.randint(1, sum(a))
                assert f.find(t) == next(k for k in range(len(a) + 1) if sum(a[:k]) >= t)
            l, h = sorted(ints(2, 0, len(a) - 1))
            r.add(l, h, v)
            b[l:h + 1] = [x + v for x in b[l:h + 1]]
            l, h = sorted(ints(2, 0, len(a) - 1))
            assert r.total(l, h) == sum(b[l:h + 1])
    f = g["FenwickPlus"]([3, 2, 5, 1, 4, 6, 2, 7])
    assert f.t[1:] == [3, 5, 5, 11, 4, 10, 2, 30] and f.prefix(7) == 23
    f.add(2, 10)
    assert f.prefix(7) == 33


@covers("sparse")
def _(g):
    for _ in range(200):
        a = ints(random.randint(1, 20), 0, 60)
        s, m = g["SparseTable"](a), g["SparseTable"](a, math.gcd)
        d = g["DisjointTable"]([str(x) + "," for x in a], lambda x, y: x + y)
        for l in range(len(a)):
            for r in range(l, len(a)):
                assert s.query(l, r) == min(a[l:r + 1]) and m.query(l, r) == reduce(math.gcd, a[l:r + 1])
                assert d.query(l, r) == "".join(str(x) + "," for x in a[l:r + 1])
    t = g["SparseTable"]([5, 2, 4, 7, 1, 3]).t
    assert t[1] == [2, 2, 4, 1, 1] and t[2] == [2, 1, 1]


@covers("graphs")
def _(g):
    for _ in range(200):
        n = random.randint(1, 8)
        e = [(u, v) for u, v, _ in digraph(n, random.randint(0, 20))]
        c = g["CSR"](n, e)
        assert sorted(c.edges()) == sorted(e) and all(c.neighbours(u) == [v for a, v in e if a == u] for u in range(n))
        assert sorted(c.reverse().edges()) == sorted((v, u) for u, v in e)
    # jugs of 8, 5, 3: fewest pours to get 4 litres
    cap, seen, level, steps = (8, 5, 3), {(8, 0, 0)}, [(8, 0, 0)], 0
    while not any(4 in s for s in level):
        nxt = []
        for s in level:
            for i, j in itertools.permutations(range(3), 2):
                m = min(s[i], cap[j] - s[j])
                t = list(s)
                t[i] -= m
                t[j] += m
                if tuple(t) not in seen:
                    seen.add(tuple(t))
                    nxt.append(tuple(t))
        level, steps = nxt, steps + 1
    assert steps == 6 and (1, 4, 3) in level


@covers("bfs")
def _(g):
    for _ in range(300):
        n = random.randint(2, 9)
        e = digraph(n, random.randint(0, 14), 0, 1)
        und = [(u, v, 1) for a, b, _ in e for u, v in ((a, b), (b, a))]
        adj = defaultdict(list)
        for u, v, _ in und:
            adj[u].append(v)
        d = brute_dist(n, und)
        a, b = random.randrange(n), random.randrange(n)
        p = g["shortest_path"](lambda x: adj[x], a, b)
        assert (p is None) == (d[a][b] == INF)
        if p:
            assert len(p) - 1 == d[a][b] and p[0] == a and p[-1] == b and all(y in adj[x] for x, y in zip(p, p[1:]))
        assert g["bidirectional_distance"](lambda x: adj[x], a, b) == (-1 if d[a][b] == INF else d[a][b])
        w = defaultdict(list)
        for u, v, c in e:
            w[u].append((v, c))
        dd = brute_dist(n, e)
        z = g["zero_one_bfs"](w, a)
        assert [z.get(v, INF) for v in range(n)] == dd[a]


@covers("dfs")
def _(g):
    for _ in range(300):
        n = random.randint(1, 8)
        e = [(u, v) for u, v, _ in digraph(n, random.randint(0, 12))]
        adj = defaultdict(list)
        for u, v in e:
            adj[u].append(v)
        enter, leave, back = g["dfs_times"](adj, range(n))
        assert len(set(enter.values()) | set(leave.values())) == 2 * n
        for a, b in itertools.combinations(range(n), 2):
            (s, t), (x, y) = sorted([(enter[a], leave[a]), (enter[b], leave[b])])
            assert t < x or y < t
        d = brute_dist(n, [(u, v, 1) for u, v in e])
        assert bool(back) == any(d[v][u] < INF for u, v in e)
        e = [(u, v) for u, v in e if u != v]
        def parts(edges):
            p = list(range(n))
            for u, v in edges:
                p = [p[u] if x == p[v] else x for x in p]
            return len(set(p))
        want = [x for i, x in enumerate(e) if parts(e[:i] + e[i + 1:]) > parts(e)]
        assert sorted(g["bridges"](n, e)) == sorted(want)
    enter, leave, back = g["dfs_times"]({"A": "BD", "B": "CD", "C": "A"}, "A")
    assert [(enter[x], leave[x]) for x in "ABCD"] == [(0, 7), (1, 6), (2, 3), (4, 5)] and back == [("C", "A")]


@covers("topo")
def _(g):
    for _ in range(300):
        n = random.randint(1, 7)
        adj = {u: [] for u in range(n)}
        for u, v, _ in digraph(n, random.randint(0, 9)):
            adj[u].append(v)
        d = brute_dist(n, [(u, v, 1) for u in adj for v in adj[u]])
        cyclic = any(d[v][u] < INF for u in adj for v in adj[u])
        order, cycle = g["topo_or_cycle"](adj)
        assert cyclic == (order is None)
        if cyclic:
            assert cycle[0] == cycle[-1] and all(y in adj[x] for x, y in zip(cycle, cycle[1:]))
        else:
            assert sorted(order) == list(range(n)) and all(order.index(u) < order.index(v) for u in adj for v in adj[u])
            lay = {v: i for i, l in enumerate(g["layers"](adj)) for v in l}
            assert all(lay[v] == max([lay[u] + 1 for u in adj if v in adj[u]], default=0) for v in adj)


@covers("scc")
def _(g):
    for _ in range(400):
        n = random.randint(1, 8)
        adj = [[] for _ in range(n)]
        for u, v, _ in digraph(n, random.randint(0, 14)):
            adj[u].append(v)
        d = brute_dist(n, [(u, v, 1) for u in range(n) for v in adj[u]])
        got = g["components"](n, adj)
        want = {frozenset(v for v in range(n) if d[u][v] < INF and d[v][u] < INF) for u in range(n)}
        assert set(map(frozenset, got)) == want and sum(map(len, got)) == n
        where = {v: i for i, c in enumerate(got) for v in c}
        assert all(where[u] >= where[v] for u in range(n) for v in adj[u])          # reverse topological order
        k = random.randint(1, 5)
        lit = lambda: random.choice((lambda x: x, lambda x: ~x))(random.randrange(k))
        cl = [(lit(), lit()) for _ in range(random.randint(0, 12))]
        ok = lambda val: all((val[a] if a >= 0 else not val[~a]) or (val[b] if b >= 0 else not val[~b]) for a, b in cl)
        s = g["two_sat"](k, cl)
        assert (s is not None) == any(ok(v) for v in itertools.product((False, True), repeat=k)) and (s is None or ok(s))
    assert [set(c) for c in g["components"](5, [[1], [2], [0, 3], [4], [3]])] == [{3, 4}, {0, 1, 2}]


@covers("paths")
def _(g):
    for _ in range(300):
        n = random.randint(2, 7)
        e = digraph(n, random.randint(0, 16), 0, 9)
        adj = defaultdict(list)
        for u, v, w in e:
            adj[u].append((v, w))
        a, b = random.randrange(n), random.randrange(n)
        want, r = brute_dist(n, e)[a][b], g["route"](adj, a, b)
        assert (r is None) == (want == INF)
        if r:
            assert r[0] == want and r[1][0] == a and r[1][-1] == b
            assert sum(min(w for y, w in adj[u] if y == v) for u, v in zip(r[1], r[1][1:])) == want
        # fuel: Bellman-Ford over (city, fuel)
        tank, price = random.randint(1, 5), ints(n, 1, 5)
        dist = {(c, f): INF for c in range(n) for f in range(tank + 1)}
        dist[a, 0] = 0
        for _ in range(len(dist)):
            for (c, f), x in list(dist.items()):
                if f < tank:
                    dist[c, f + 1] = min(dist[c, f + 1], x + price[c])
                for v, w in adj[c]:
                    if w <= f:
                        dist[v, f - w] = min(dist[v, f - w], x)
        want = min(dist[b, f] for f in range(tank + 1))
        assert g["route_with_fuel"](adj, a, b, tank, price) == (None if want == INF else want)
    adj = {"S": [("A", 4), ("B", 1)], "B": [("A", 2), ("T", 6)], "A": [("T", 1)]}
    assert g["route"](adj, "S", "T") == (4, ["S", "B", "A", "T"])


@covers("astar")
def _(g):
    for _ in range(200):
        r, c = random.randint(1, 7), random.randint(1, 7)
        grid = [[random.choice("...#") for _ in range(c)] for _ in range(r)]
        cells = [(i, j) for i in range(r) for j in range(c) if grid[i][j] != "#"]
        if not cells:
            continue
        a, b = random.choice(cells), random.choice(cells)
        near = g["grid_neighbours"](grid)
        x = g["a_star"](near, a, b, lambda p: abs(p[0] - b[0]) + abs(p[1] - b[1]))
        y = g["a_star"](near, a, b, lambda p: 0)
        assert (x is None) == (y is None)
        if x:
            assert x[0] == y[0] == len(x[1]) - 1
    # admissible but not consistent estimates must still be right, because nodes are reopened
    for _ in range(300):
        n = random.randint(2, 7)
        e = digraph(n, 14)
        d, adj = brute_dist(n, e), defaultdict(list)
        for u, v, w in e:
            adj[u].append((v, w))
        h = [random.randint(0, int(min(d[u][n - 1], 30))) for u in range(n)]
        x = g["a_star"](lambda u: adj[u], 0, n - 1, h.__getitem__)
        assert (INF if x is None else x[0]) == d[0][n - 1]
    grid = ["..#.", "...."]
    b = (0, 3)
    assert g["a_star"](g["grid_neighbours"](grid), (0, 0), b, lambda p: abs(p[0] - b[0]) + abs(p[1] - b[1]))[0] == 5


@covers("bellman")
def _(g):
    for _ in range(400):
        n = random.randint(1, 6)
        e = digraph(n, random.randint(0, 12), -3, 9)
        d = [[INF] * n for _ in range(n)]
        for u, v, w in e:
            d[u][v] = min(d[u][v], w)
        for k, i, j in itertools.product(range(n), repeat=3):
            d[i][j] = min(d[i][j], d[i][k] + d[k][j])
        c = g["negative_cycle"](n, e)
        assert (c is not None) == any(d[i][i] < 0 for i in range(n))
        if c:
            assert sum(min(w for u, v, w in e if (u, v) == (x, y)) for x, y in zip(c, c[1:] + c[:1])) < 0
        rules = [(u, v, w) for u, v, w in e]
        s = g["schedule"](n, rules)
        if s is None:
            assert c is not None
        else:
            assert all(s[x] - s[y] <= w for x, y, w in rules) and c is None
    rate = [[1, .9, 1.2], [1.1, 1, 1.0], [.8, 1.0, 1]]            # 0 -> 2 -> 1 -> 0 earns 1.32
    c = g["arbitrage"](rate)
    assert math.prod(rate[a][b] for a, b in zip(c, c[1:] + c[:1])) > 1
    fair = [[b / a for b in (1, 2, 5)] for a in (1, 2, 5)]
    assert g["arbitrage"](fair) is None


@covers("floyd")
def _(g):
    for _ in range(200):
        n = random.randint(1, 7)
        e = [x for x in digraph(n, random.randint(0, 16)) if x[0] != x[1]]
        d, step = g["all_pairs"](n, e)
        for s in range(n):
            q = [0 if i == s else INF for i in range(n)]
            for _ in range(n):
                for u, v, w in e:
                    q[v] = min(q[v], q[u] + w)
            assert d[s] == q
            for t in range(n):
                p = g["path"](step, s, t)
                assert (p is None) == (q[t] == INF)
                if p:
                    assert sum(min(w for u, v, w in e if (u, v) == x) for x in zip(p, p[1:])) == q[t]
        row = g["closure"](n, [(u, v) for u, v, _ in e])
        assert all((row[i] >> j & 1) == (d[i][j] < INF) for i in range(n) for j in range(n))
    d, _ = g["all_pairs"](3, [(0, 1, 3), (1, 2, 4), (0, 2, 10), (2, 0, 2)])
    assert (d[0][2], d[2][1], d[1][0]) == (7, 5, 6)


@covers("unionfind")
def _(g):
    for _ in range(300):
        n = random.randint(2, 9)
        true, D, part = ints(n, -20, 20), g["DiffUnion"](n), list(range(n))
        for _ in range(15):
            a, b = random.randrange(n), random.randrange(n)
            if random.random() < .5:
                known = part[a] == part[b]
                lie = random.choice((0, 0, 3))
                assert D.add_fact(a, b, true[b] - true[a] + (lie if known else 0)) == (not known or not lie)
                part = [part[a] if x == part[b] else x for x in part]
            else:
                assert D.difference(a, b) == (true[b] - true[a] if part[a] == part[b] else None)
        U, hist, part = g["UndoUnion"](n), [], list(range(n))
        for _ in range(30):
            if hist and random.random() < .4:
                U.undo()
                part = hist.pop()
            else:
                a, b = random.randrange(n), random.randrange(n)
                hist.append(part)
                U.union(a, b)
                part = [part[a] if x == part[b] else x for x in part]
            assert all((U.find(x) == U.find(y)) == (part[x] == part[y]) for x in range(n) for y in range(n))


@covers("mst")
def _(g):
    def best(n, edges):
        out = INF
        for c in itertools.combinations(edges, n - 1):
            p = list(range(n))
            for _, u, v in c:
                p = [p[u] if x == p[v] else x for x in p]
            if len(set(p)) == 1:
                out = min(out, sum(e[0] for e in c))
        return out
    for _ in range(150):
        n = random.randint(2, 5)
        e = list({(random.randint(1, 9), *sorted(random.sample(range(n), 2))) for _ in range(random.randint(1, 8))})
        t, want = g["kruskal"](n, e), best(n, e)
        assert (t is None) == (want == INF) and (t is None or sum(x[0] for x in t) == want)
        if t:
            for x, extra in g["price_of_losing"](n, e).items():
                assert want + extra == best(n, [y for y in e if y != x])
    e = [(1, 0, 1), (2, 1, 2), (3, 0, 2), (4, 2, 3), (5, 1, 3)]
    assert sum(x[0] for x in g["kruskal"](4, e)) == 7
    lose = g["price_of_losing"](4, e)
    assert lose[4, 2, 3] == 1 and lose[1, 0, 1] == 2
    c = g["clusters"]([(0, 0), (0, 1), (9, 9), (9, 8), (20, 0)], 3)
    assert c[0] == c[1] and c[2] == c[3] and len(set(c)) == 3


@covers("maxflow")
def _(g):
    for _ in range(300):
        n = random.randint(2, 6)
        e = [x for x in digraph(n, random.randint(0, 12)) if x[0] != x[1]]
        F = g["Flow"](n)
        for u, v, w in e:
            F.edge(u, v, w)
        got = F.run(0, n - 1)
        cut = lambda S: sum(w for u, v, w in e if u in S and v not in S)
        want = min(cut({0, *c}) for r in range(n - 1) for c in itertools.combinations(range(1, n - 1), r))
        assert got == want == cut(F.cut_side(0))
        p, j = random.randint(1, 4), random.randint(1, 4)
        wants = list({(random.randrange(p), random.randrange(j)) for _ in range(random.randint(0, 9))})
        m = g["match"](p, j, wants)
        good = lambda c: len({a for a, _ in c}) == len({b for _, b in c}) == len(c)
        assert good(m) and set(m) <= set(wants)
        assert len(m) == max(r for r in range(5) if any(good(c) for c in itertools.combinations(wants, r)))
    assert sorted(g["match"](2, 2, [(0, 0), (0, 1), (1, 0)])) == [(0, 1), (1, 0)]


@covers("greedy")
def _(g):
    def on_time(order):
        t = n = 0
        for need, dl in order:
            if t + need <= dl:
                t += need
                n += 1
        return n
    for _ in range(150):
        jobs = [(random.randint(1, 5), random.randint(1, 12)) for _ in range(random.randint(0, 6))]
        assert g["most_on_time"](jobs) == max(on_time(p) for p in itertools.permutations(jobs))
        jobs = [(random.randint(1, 5), random.randint(1, 5)) for _ in range(random.randint(0, 5))]
        def cost(p):
            t = s = 0
            for a, w in p:
                t += a
                s += t * w
            return s
        assert g["weighted_wait"](jobs) == min(map(cost, itertools.permutations(jobs)))
        U = range(6)
        sets = {i: set(random.sample(U, random.randint(1, 4))) for i in range(6)}
        c = g["cover"](U, sets)
        full = [r for r in range(7) if any(set().union(*(sets[i] for i in k)) == set(U) for k in itertools.combinations(sets, r))]
        assert (c is None) == (not full)
        if c:
            assert set().union(*(sets[i] for i in c)) == set(U) and len(c) <= full[0] * (1 + math.log(6))
    assert g["most_on_time"]([(3, 4), (2, 5), (4, 7), (1, 8)]) == 3


@covers("huffman")
def _(g):
    def best(c):
        c = sorted(c)
        if len(c) == 1:
            return 0
        return min(a + b + best([x for k, x in enumerate(c) if k not in (i, j)] + [a + b])
                   for (i, a), (j, b) in itertools.combinations(enumerate(c), 2))
    for _ in range(120):
        s = "".join(random.choice("aaaaabbbccdef"[:random.randint(1, 13)]) for _ in range(random.randint(1, 25)))
        codes, bits = g["encode"](s)
        assert g["decode"](codes, bits) == s
        cs = list(codes.values())
        assert not any(a != b and b.startswith(a) for a in cs for b in cs) and len(set(cs)) == len(cs)
        if len(codes) > 1:
            assert len(bits) == best(list(Counter(s).values()))
    codes, bits = g["encode"]("aaaaabbcd")
    assert codes == {"a": "0", "b": "10", "c": "110", "d": "111"} and len(bits) == 15
    H = sum(-c / 9 * math.log2(c / 9) for c in (5, 2, 1, 1))
    assert round(H, 2) == 1.66 and round(9 * H, 1) == 14.9


@covers("dp1")
def _(g):
    for _ in range(200):
        items = [(s, s + random.randint(1, 5), random.randint(1, 9)) for s in ints(random.randint(0, 7), 0, 10)]
        ok = lambda c: all(a[1] <= b[0] or b[1] <= a[0] for a, b in itertools.combinations(c, 2))
        want = max(sum(x[2] for x in c) for r in range(len(items) + 1) for c in itertools.combinations(items, r) if ok(c))
        v, c = g["best_meetings"](items)
        assert v == want == sum(x[2] for x in c) and ok(c)
        p, k, fee = ints(random.randint(0, 7), 1, 9), random.randint(0, 3), random.randint(0, 2)
        def go(i, held, left):
            if i == len(p):
                return 0 if not held else -INF
            r = go(i + 1, held, left)
            if held:
                r = max(r, p[i] - fee + go(i + 1, False, left), (p[i] - fee - p[i] + go(i + 1, True, left - 1)) if left else -INF)
            elif left:
                r = max(r, -p[i] + go(i + 1, True, left - 1))
            return r
        assert g["best_trades"](p, k, fee) == go(0, False, k)
    a, b = 0, 1
    for n in range(200):
        assert g["fibonacci"](n) == a
        a, b = b, a + b
    for n, want in enumerate((1, 1, 2, 3, 4, 6)):
        assert want == sum(1 for r in range(n + 1) for m in itertools.product((1, 2), repeat=r)
                           if sum(m) == n and (2, 2) not in zip(m, m[1:]))


@covers("knapsack")
def _(g):
    for _ in range(250):
        items, W = [(random.randint(1, 6), random.randint(1, 9)) for _ in range(random.randint(0, 7))], random.randint(0, 15)
        subs = [c for r in range(len(items) + 1) for c in itertools.combinations(range(len(items)), r)]
        want = max(sum(items[i][1] for i in c) for c in subs if sum(items[i][0] for i in c) <= W)
        v, c = g["knapsack"](items, W)
        assert v == want == sum(items[i][1] for i in c) and sum(items[i][0] for i in c) <= W
        many = [(random.randint(1, 4), random.randint(1, 9), random.randint(0, 6)) for _ in range(3)]
        want = max(sum(k * m[1] for k, m in zip(t, many)) for t in itertools.product(*(range(m[2] + 1) for m in many))
                   if sum(k * m[0] for k, m in zip(t, many)) <= W)
        assert g["knapsack"](g["split_copies"](many), W)[0] == want
        nums, t = ints(random.randint(0, 9), 1, 10 ** 6), random.randint(0, 3 * 10 ** 6)
        assert g["closest_sum"](nums, t) == max(s for r in range(len(nums) + 1) for c in itertools.combinations(nums, r) if (s := sum(c)) <= t)
    assert g["knapsack"]([(2, 3), (3, 4), (4, 5)], 5) == (7, [0, 1])
    assert g["knapsack"]([(3, 5), (2, 3), (2, 3)], 4)[0] == 6


@covers("lis")
def _(g):
    def brute(a, less=lambda x, y: x < y):
        d = []
        for i, x in enumerate(a):
            d.append(1 + max([d[j] for j in range(i) if less(a[j], x)], default=0))
        return max(d, default=0)
    for _ in range(300):
        a = ints(random.randint(0, 12), 0, 12)
        s = g["longest_rising"](a)
        it = iter(a)
        assert len(s) == brute(a) and all(x < y for x, y in zip(s, s[1:])) and all(x in it for x in s)
        b = sorted((random.randint(1, 5), random.randint(1, 5)) for _ in range(random.randint(0, 8)))
        assert g["most_nested"](b) == brute(b, lambda x, y: x[0] < y[0] and x[1] < y[1])
        p = random.sample(range(6), 6)
        kept = max(r for r in range(7) for c in itertools.combinations(p, r) if list(c) == [x for x in range(6) if x in c])
        assert g["fewest_moves"](p, list(range(6))) == 6 - kept
    assert g["longest_rising"]([3, 1, 4, 1, 5, 2, 6]) == [1, 4, 5, 6]


@covers("dp2")
def _(g):
    def ed(a, b):
        p = list(range(len(b) + 1))
        for i, x in enumerate(a, 1):
            q = [i]
            for j, y in enumerate(b, 1):
                q.append(min(p[j - 1] + (x != y), p[j] + 1, q[-1] + 1))
            p = q
        return p[-1]
    def lcs(a, b):
        return max(r for r in range(len(a) + 1) for c in itertools.combinations(a, r) if all(x in it for it in [iter(b)] for x in c))
    word = lambda n: "".join(random.choice("abc") for _ in range(random.randint(0, n)))
    for _ in range(300):
        a, b, k = word(8), word(8), random.randint(0, 6)
        d = ed(a, b)
        assert g["within"](a, b, k) == (d if d <= k else None), (a, b, k)
        s = g["lcs_linear"](a, b)
        ia, ib = iter(a), iter(b)
        assert len(s) == lcs(a, b) and all(c in ia for c in s) and all(c in ib for c in s)
    assert ed("kit", "sits") == 2


@covers("intervaldp")
def _(g):
    def stones(p):
        if len(p) == 1:
            return 0
        return min(p[i] + p[i + 1] + stones(p[:i] + [p[i] + p[i + 1]] + p[i + 2:]) for i in range(len(p) - 1))
    def chain(s):
        if len(s) == 2:
            return 0
        return min(s[i - 1] * s[i] * s[i + 1] + chain(s[:i] + s[i + 1:]) for i in range(1, len(s) - 1))
    for _ in range(150):
        p = ints(random.randint(1, 7), 1, 20)
        assert g["merge_stones"](p) == stones(p), p
        s = ints(random.randint(2, 7), 1, 20)
        assert g["matrix_chain"](s)[0] == chain(s)
    assert g["matrix_chain"]([10, 30, 5, 60]) == (4500, "((AB)C)")
    assert math.comb(38, 19) // 20 == 1767263190


@covers("bitdp")
def _(g):
    for _ in range(80):
        n = random.randint(1, 6)
        c = [ints(n, 1, 20) for _ in range(n)]
        assert g["assign"](c) == min(sum(c[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)))
        w, lim = ints(random.randint(0, 6), 1, 9), 10
        def trips(rest):
            if not rest:
                return 0
            return min(1 + trips([x for i, x in enumerate(rest[1:]) if i not in c]) for r in range(len(rest))
                       for c in itertools.combinations(range(len(rest) - 1), r) if rest[0] + sum(rest[1:][i] for i in c) <= lim)
        assert g["fewest_trips"](w, lim) == trips(w)
        f = ints(16, -5, 5)
        assert g["subset_sums"](f) == [sum(f[s] for s in range(16) if s & m == s) for m in range(16)]
    assert g["assign"]([[4, 2, 8], [4, 3, 7], [3, 1, 6]]) == 12


@covers("treedp")
def _(g):
    for _ in range(300):
        n = random.randint(1, 10)
        t = [[] for _ in range(n)]
        e = [(random.randrange(i), i) for i in range(1, n)]
        for a, b in e:
            t[a].append(b), t[b].append(a)
        v = ints(n, 0, 9)
        assert g["best_party"](t, v) == max(sum(v[i] for i in range(n) if m >> i & 1) for m in range(1 << n)
                                            if not any(m >> a & 1 and m >> b & 1 for a, b in e))
        d = brute_dist(n, [(a, b, 1) for a, b in e] + [(b, a, 1) for a, b in e])
        assert g["diameter"](t) == max(map(max, d)) and g["distance_sums"](t) == list(map(sum, d))
    t = [[1, 2], [0, 3, 4], [0], [1], [1]]
    assert g["best_party"](t, [10, 8, 3, 5, 6]) == 21 and g["distance_sums"](t)[:2] == [6, 5]
    deep = [[1]] + [[i - 1, i + 1] for i in range(1, 4999)] + [[4998]]
    assert g["diameter"](deep) == 4999


@covers("bits")
def _(g):
    for _ in range(200):
        p = random.sample(range(300), random.randint(0, 80))
        b = g["RankBitmap"](p, 300)
        x = random.randrange(300)
        assert b.has(x) == (x in p) and b.rank(x) == sum(y < x for y in p)
        s = random.sample(range(100), 8)
        a = s[:2] + s[2:] * 2
        random.shuffle(a)
        assert g["two_singles"](a) == set(s[:2])
        a = s[:1] + s[1:] * 3
        random.shuffle(a)
        assert g["single_among_triples"](a) == s[0]
    assert g["two_singles"]([1, 3, 1, 5, 2, 2]) == {3, 5}


@covers("numbers")
def _(g):
    for _ in range(300):
        a, b = random.randint(0, 500), random.randint(1, 500)
        d, x, y = g["extended_gcd"](a, b)
        assert d == math.gcd(a, b) == a * x + b * y
        lo = random.randint(0, 3000)
        hi = lo + random.randint(0, 200)
        P = [n for n in range(lo, hi) if n > 1 and all(n % q for q in range(2, math.isqrt(n) + 1))]
        assert g["primes_between"](lo, hi) == P
    assert [n for n in range(3000) if g["is_prime"](n)] == g["primes_between"](0, 3000)
    assert g["is_prime"](2 ** 61 - 1) and not g["is_prime"](3215031751) and not g["is_prime"](2 ** 61 + 1)
    B = g["Binomials"](60, 10 ** 9 + 7)
    assert all(B.choose(n, k) == math.comb(n, k) % (10 ** 9 + 7) for n in range(60) for k in range(n + 1)) and B.choose(3, 5) == 0
    assert g["extended_gcd"](252, 105) == (21, -2, 5) and pow(3, 13, 7) == 3


@covers("strings")
def _(g):
    word = lambda n, lo=0: "".join(random.choice("ab") for _ in range(random.randint(lo, n)))
    for _ in range(500):
        s, p = word(14), word(4, 1)
        z = g["z_function"](s)
        assert z == [next((k for k in range(len(s) - i) if s[k] != s[i + k]), len(s) - i) for i in range(len(s))]
        want = [i for i in range(len(s)) if s.startswith(p, i)]
        assert g["z_search"](s, p) == want
        assert g["failure"](p) == [max(k for k in range(i + 1) if p[:i + 1].endswith(p[:k])) for i in range(len(p))]
        A, st, got = g["automaton"](p, "ab"), 0, []
        for i, c in enumerate(s):
            st = A[st][c]
            if st == len(p):
                got.append(i - len(p) + 1)
        assert got == want
        if s:
            assert g["smallest_unit"](s) == next(s[:k] for k in range(1, len(s) + 1) if len(s) % k == 0 and s[:k] * (len(s) // k) == s)
    assert g["failure"]("ababac") == [0, 0, 1, 2, 3, 0] and g["z_search"]("abababac", "ababac") == [2]


@covers("rabinkarp")
def _(g):
    word = lambda n: "".join(random.choice("ab") for _ in range(random.randint(0, n)))
    for _ in range(300):
        s, t = word(12), word(12)
        H = g["TextHash"](s)
        P = [(i, j) for i in range(len(s)) for j in range(i, len(s) + 1)]
        for _ in range(5):
            if P:
                a, b = random.choice(P), random.choice(P)
                assert (H.part(*a) == H.part(*b)) == (s[slice(*a)] == s[slice(*b)])
        x = g["longest_common_part"](s, t)
        assert x in s and x in t and len(x) == max((j - i for i, j in P if s[i:j] in t), default=0)
    r = random.Random(5)
    data = bytes(r.randrange(256) for _ in range(20000))
    a, b = g["chunks"](data), g["chunks"](b"X" + data)
    assert b"".join(a) == data and b"".join(b) == b"X" + data and len(set(a) & set(b)) >= len(a) - 3 and len(a) > 100
    assert [314 % 13, 141 % 13, 415 % 13, 145 % 13] == [2, 11, 12, 2]


@covers("ahocorasick")
def _(g):
    word = lambda n: "".join(random.choice("ab") for _ in range(random.randint(1, n)))
    for _ in range(400):
        ws, t = {word(4) for _ in range(random.randint(0, 6))}, word(20)
        want = sorted((i, w) for w in ws for i in range(len(t)) if t.startswith(w, i))
        assert sorted(g["WordFinder"](ws).find(t)) == want
    assert list(g["WordFinder"](["he", "she", "his", "hers"]).find("ushers")) == [(1, "she"), (2, "he"), (2, "hers")]


@covers("suffix")
def _(g):
    word = lambda n: "".join(random.choice("abc") for _ in range(random.randint(0, n)))
    for _ in range(300):
        s = word(14)
        o = g["suffix_array"](s)
        assert o == sorted(range(len(s)), key=lambda i: s[i:])
        l = g["lcp_array"](s, o)
        common = lambda a, b: next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        assert l[1:] == [common(s[a:], s[b:]) for a, b in zip(o, o[1:])]
        p = word(3) or "a"
        assert g["occurrences"](s, o, p) == [i for i in range(len(s)) if s.startswith(p, i)]
        parts = [s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)]
        assert g["count_different_parts"](s) == len(set(parts))
        r = g["longest_repeat"](s)
        assert len(r) == max([len(x) for x in parts if parts.count(x) > 1], default=0) and (not r or parts.count(r) > 1)
    assert g["suffix_array"]("banana") == [5, 3, 1, 0, 4, 2] and g["lcp_array"]("banana", [5, 3, 1, 0, 4, 2]) == [0, 1, 3, 0, 0, 2]
    assert g["count_different_parts"]("banana") == 15


@covers("palindrome")
def _(g):
    word = lambda n: "".join(random.choice("ab") for _ in range(random.randint(0, n)))
    for _ in range(400):
        s = word(11)
        parts = [s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)]
        pal = [x for x in parts if x == x[::-1]]
        x = g["longest_palindrome"](s)
        assert x == x[::-1] and x in s and len(x) == max(map(len, pal), default=0) and g["count_palindromes"](s) == len(pal)
        d = [0]
        for e in range(1, len(s) + 1):
            d.append(min(d[b] + 1 for b in range(e) if s[b:e] == s[b:e][::-1]))
        assert g["fewest_palindromes"](s) == d[-1]
    assert g["palindrome_lengths"]("abaab") == [0, 1, 0, 3, 0, 1, 4, 1, 0, 1, 0] and g["longest_palindrome"]("abaab") == "baab"


@covers("prob")
def _(g):
    a, b = g["SizedBloom"](2000, .01), g["SizedBloom"](2000, .01)
    for i in range(1000):
        a.add(i), b.add(1000 + i)
    a.merge(b)
    assert all(i in a for i in range(2000)) and sum(i in a for i in range(10 ** 5, 10 ** 5 + 20000)) / 20000 < .016
    assert abs(a.estimated_count() - 2000) < 120 and a.k == 7 and 9.5 < a.m / 2000 < 9.7
    c = g["CountingBloom"](500, .01)
    for i in range(500):
        c.add(i)
    for i in range(250):
        c.remove(i)
    assert all(i in c for i in range(250, 500)) and sum(i in c for i in range(250)) < 10
    for bits, k, p in ((4.8, 3, .1), (9.6, 7, .01), (14.4, 10, .001), (19.2, 13, .0001)):
        assert abs((1 - math.exp(-k / bits)) ** k / p - 1) < .05
    assert abs((1 - math.exp(-4 * 7 / 9.6)) ** 7 - .64) < .06
    assert ((4 % 10, 13 % 10), (7, 22 % 10), (5, 16 % 10), (14 % 10, 43 % 10)) == ((4, 3), (7, 2), (5, 6), (4, 3))


@covers("hll")
def _(g):
    H = g["HyperLogLog"]
    for n in (0, 10, 500, 5000, 60000):
        x = H(12)
        for i in range(n):
            x.add(f"u{i}"), x.add(f"u{i}") if i % 3 == 0 else None
        assert abs(x.count() - n) <= max(1, 5 * .0163 * n), (n, x.count())
    a, b, c = H(10), H(10), H(10)
    for i in range(6000):
        (a if i % 2 else b).add(i), c.add(i)
    a.merge(b)
    assert a.reg == c.reg
    regs = [0] * 4
    for h in ("00000110", "01100000", "10001011", "11010000", "00100101", "01011111"):
        rest = int(h[2:], 2)
        regs[int(h[:2], 2)] = max(regs[int(h[:2], 2)], 6 - rest.bit_length() + 1)
    assert regs == [4, 2, 3, 2] and abs(.53 * 16 / sum(2 ** -r for r in regs) - 12.4) < .1


@covers("cms")
def _(g):
    for _ in range(40):
        s = [min(int(random.paretovariate(1)), 200) for _ in range(800)]
        true, c = Counter(s), g["CountMinCU"](60, 4)
        for x in s:
            c.add(x)
        assert all(c.count(x) >= n for x, n in true.items())
        k = random.randint(1, 12)
        m = g["misra_gries"](s, k)
        assert all(x in m for x, n in true.items() if n > len(s) / (k + 1)) and all(m[x] <= true[x] for x in m)
        p = g["space_saving"](s, k)
        assert all(n - e <= true[x] <= n for x, (n, e) in p.items()) and all(x in p for x, n in true.items() if n > len(s) / k)
    assert math.ceil(math.e / .001) == 2719 and math.ceil(math.log(100)) == 5


@covers("reservoir")
def _(g):
    r = random.getstate()
    random.seed(11)
    T = 30000
    for f, args in (("sample_with_skips", lambda: iter(range(10))), ("weighted_sample", lambda: ((i, 1) for i in range(10)))):
        c = Counter()
        for _ in range(T):
            s = g[f](args(), 3)
            assert len(set(s)) == 3
            c.update(s)
        assert all(abs(c[i] / T - .3) < .015 for i in range(10)), (f, c)
        assert sorted(g[f](((i, 1) for i in range(2)) if f[0] == "w" else range(2), 3)) == [0, 1]
    c = Counter(g["weighted_sample"]([("a", 1), ("b", 3)], 1)[0] for _ in range(T))
    assert abs(c["b"] / T - .75) < .015
    c = Counter()
    for _ in range(T):
        a = [0, 1, 2]
        g["shuffle"](a)
        c[tuple(a)] += 1
    assert len(c) == 6 and all(abs(v / T - 1 / 6) < .015 for v in c.values())
    random.setstate(r)


@covers("ring")
def _(g):
    keys, S = [f"k{i}" for i in range(6000)], {f"s{i}": 1 for i in range(10)}
    own = {k: g["owners"](k, S)[0] for k in keys}
    c = Counter(own.values())
    assert all(abs(v / 600 - 1) < .2 for v in c.values())
    new = {k: g["owners"](k, {**S, "x": 1})[0] for k in keys}
    moved = [k for k in keys if new[k] != own[k]]
    assert all(new[k] == "x" for k in moved) and abs(len(moved) / 6000 - 1 / 11) < .02
    c = Counter(g["owners"](k, {"a": 1, "b": 3})[0] for k in keys)
    assert abs(c["b"] / 6000 - .75) < .03 and len(set(g["owners"]("z", S, 3))) == 3
    J = g["jump_hash"]
    h = [g["h"](k) for k in keys]
    for n in (1, 5, 10):
        a, b = [J(x, n) for x in h], [J(x, n + 1) for x in h]
        assert set(a) == set(range(n)) and all(x == y or y == n for x, y in zip(a, b))
        assert abs(sum(x != y for x, y in zip(a, b)) / 6000 - 1 / (n + 1)) < .03
    R = g["BoundedRing"]([f"s{i}" for i in range(8)], 5, 1.25)
    for i, k in enumerate(keys[:2000], 1):
        R.place(k)
    assert max(R.load.values()) <= 1.25 * 2000 / 8 + 1 and sum(R.load.values()) == 2000
    ring = [(10, "A"), (40, "B"), (80, "C")]
    f = lambda k, r: next((s for p, s in sorted(r) if p >= k), min(r)[1])
    assert [f(k, ring) for k in (5, 25, 60, 90)] == ["A", "B", "C", "A"]
    assert [f(k, ring + [(70, "D")]) for k in (5, 25, 60, 90)] == ["A", "B", "D", "A"]


@covers("ratelimit")
def _(g):
    for _ in range(100):
        rate, burst = random.choice((1, 2, 5)), random.randint(1, 6)
        G, tokens, last, t = g["GCRA"](rate, burst), burst, 0, 0
        for _ in range(150):
            t += random.choice((0, 0, .125, .25, 1))
            tokens, last = min(burst, tokens + (t - last) * rate), t
            ok, wait = G.allow("u", t)
            assert ok == (tokens >= 1 - 1e-9), (tokens, wait)
            if ok:
                tokens -= 1
            else:
                assert abs(wait - (1 - tokens) / rate) < 1e-6
    G = g["GCRA"](2, 3)
    got = [G.allow("u", t) for t in (0, 0, 0, .2, .5, 3)]
    assert [x[0] for x in got] == [True] * 3 + [False] + [True] * 2 and abs(got[3][1] - .3) < 1e-9
    C = g["SlidingCounter"](10, 60)
    assert sum(C.allow("u", 59.9) for _ in range(20)) == 10 and sum(C.allow("u", 60.1) for _ in range(20)) <= 1
    assert sum(C.allow("u", 300) for _ in range(20)) == 10
    q = {"a": [5] * 40, "b": [1] * 200, "c": []}
    seq = list(g["round_robin"](q, 5))
    assert Counter(seq) == {("a", 5): 40, ("b", 1): 200}
    half = Counter()
    for n, c in seq[:120]:
        half[n] += c
    assert abs(half["a"] - half["b"]) <= 10


@covers("concurrent")
def _(g):
    def run(f, n=8):
        ts = [threading.Thread(target=f) for _ in range(n)]
        [t.start() for t in ts]
        [t.join() for t in ts]
    old = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        m, v, c = g["ShardedMap"](4), g["Versioned"](0), g["CopyOnWriteMap"]()
        def work():
            for i in range(300):
                m.update(i % 7, lambda x: x + 1, 0)
                v.change(lambda x: x + 1)
        run(work)
        assert sum(m.snapshot().values()) == 2400 and v.read() == (2400, 2400)
        ids = itertools.count()
        def put():
            me = next(ids)
            for i in range(50):
                c.put((me, i), i)
        run(put)
        assert len(c._data) == 400
    finally:
        sys.setswitchinterval(old)
    ver, _ = v.read()
    assert v.swap(ver, 1) and not v.swap(ver, 2)


@covers("scale")
def _(g):
    for _ in range(100):
        files = [[random.choice("abcdefgh") for _ in range(random.randint(0, 30))] for _ in range(4)]
        want = sorted(Counter(w for f in files for w in f).items(), key=lambda x: (-x[1], x[0]))[:3]
        got, sent = g["top_words"](files, 3)
        assert got == want and sent <= sum(map(len, files))
        big = [(random.choice((1, 1, 1, 1, 2, 3, 4)), i) for i in range(100)]
        small = [(random.randint(1, 5), c) for c in "xyz"]
        out, load = g["skew_join"](big, small, 4, 20)
        assert sorted(out) == sorted((k, v, w) for k, v in big for j, w in small if j == k)
    big = [(1, i) for i in range(1000)]
    assert max(g["skew_join"](big, [(1, "x")], 4, 100)[1]) == 250 and max(g["skew_join"](big, [(1, "x")], 4, 10 ** 9)[1]) == 1000
    assert round(1 - .99 ** 100, 2) == .63


@covers("hashset")
def _(g):
    H = g["HashSet"]
    for _ in range(100):
        s, model = H(), set()
        for x in ints(200, -40, 40):
            if random.random() < .6:
                assert s.add(x) == (x not in model)
                model.add(x)
            else:
                assert s.remove(x) == (x in model)
                model.discard(x)
            assert len(s) == len(model) and (x in s) == (x in model)
        other = set(ints(30, -40, 40))
        assert sorted(s) == sorted(model) and set(s.common(H(other))) == model & other and set(s.without(H(other))) == model - other


@covers("matrix")
def _(g):
    assert g["spiral"]([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5]
    for n, m in itertools.product(range(1, 7), repeat=2):
        a = [[r * m + c for c in range(m)] for r in range(n)]
        want, rest = [], [row[:] for row in a]
        while rest:                              # take the first row, turn the rest to the left
            want += rest.pop(0)
            rest = [list(r) for r in zip(*rest)][::-1]
        assert g["spiral"](a) == want
        if n == m:
            b = [row[:] for row in a]
            g["rotate"](b)
            assert b == [list(r) for r in zip(*a[::-1])]
        rows = sorted(ints(n, 0, 9))
        cols = sorted(ints(m, 0, 9))
        s = [[x + y for y in cols] for x in rows]
        for x in range(-1, 20):
            at = g["find_sorted"](s, x)
            assert (at is None) == (not any(x in row for row in s)) and (at is None or s[at[0]][at[1]] == x)


@covers("text")
def _(g):
    for _ in range(300):
        words = ["".join(random.choices("abc", k=random.randint(1, 5))) for _ in range(random.randint(1, 6))]
        s = " ".join(words)
        assert g["reverse_words"](s) == " ".join(words[::-1])
        b = g["StringBuilder"]()
        for w in words * 5:
            b.add(w)
        assert b.build() == "".join(words * 5) and b.copies <= 2 * b.size
        t = "".join(random.choices("aA,b ", k=random.randint(0, 6)))
        clean = [c.lower() for c in t if c.isalnum()]
        assert g["is_palindrome"](t) == (clean == clean[::-1])
    assert g["reverse_words"]("the red car") == "car red the"
    assert len("\u00e9".encode()) == 2 and len("\u4e2d".encode()) == 3 and len("\U0001f600".encode()) == 4


@covers("dlist")
def _(g):
    for _ in range(100):
        d, model = g["DoublyLinkedList"](), []       # model holds (value, node)
        for x in range(80):
            op = random.random()
            if op < .3:
                model.insert(0, (x, d.push_front(x)))
            elif op < .6 or not model:
                model.append((x, d.push_back(x)))
            else:
                pair = model.pop(random.randrange(len(model)))
                if op < .8:
                    assert d.remove(pair[1]) == pair[0]
                    try:
                        d.remove(pair[1])
                        raise AssertionError("removed twice")
                    except ValueError:
                        pass
                else:
                    d.move_to_front(pair[1])
                    model.insert(0, pair)
            assert list(d) == [v for v, _ in model] and d.size == len(model)
            n = d.head
            while n is not d.tail:
                assert n.next.prev is n
                n = n.next


@covers("deque")
def _(g):
    from collections import deque
    for _ in range(200):
        d, model, ops = g["TwoStackDeque"](), deque(), 300
        for x in range(ops):
            op = random.randrange(4)
            if op < 2 or not model:
                (d.push_front, model.appendleft)[0](x) if op % 2 else d.push_back(x)
                model.appendleft(x) if op % 2 else model.append(x)
            elif op == 2:
                assert d.pop_front() == model.popleft()
            else:
                assert d.pop_back() == model.pop()
            assert len(d) == len(model)
        assert d.moved <= 3 * ops
        n = 6
        edges = digraph(n, 12, 0, 1)
        graph = defaultdict(list)
        for u, v, w in edges:
            graph[u].append((v, w))
        want = brute_dist(n, edges)[0]
        assert g["zero_one_bfs"](graph, 0) == {i: want[i] for i in range(n) if want[i] < INF}


@covers("treemap")
def _(g):
    for _ in range(100):
        m, model = g["SortedMap"](), {}
        for x in ints(60, 0, 30):
            if random.random() < .7:
                m.put(x, -x), model.update({x: -x})
            else:
                assert m.remove(x) == (model.pop(x, None) is not None)
            q = random.randint(-2, 32)
            pick = lambda f, keys: (f(keys), -f(keys)) if keys else None
            assert m.floor(q) == pick(max, [k for k in model if k <= q])
            assert m.lower(q) == pick(max, [k for k in model if k < q])
            assert m.ceiling(q) == pick(min, [k for k in model if k >= q])
            assert m.between(q, q + 9) == sorted((k, v) for k, v in model.items() if q <= k < q + 9)
        c, booked = g["Calendar"](), []
        for _ in range(40):
            a = random.randint(0, 40)
            b = a + random.randint(1, 6)
            free = all(b <= x or y <= a for x, y in booked)
            assert c.book(a, b) == free
            booked += [(a, b)] * free
    c = g["Calendar"]()
    assert [c.book(*x) for x in ((9, 10), (11, 12), (14, 15), (12, 13), (13, 15), (10, 11), (8, 16))] == [True] * 4 + [False, True, False]


@covers("bitset")
def _(g):
    B = g["Bitset"]
    for _ in range(100):
        limit = random.randint(1, 200)
        a, b = set(ints(40, 0, limit - 1)), set(ints(40, 0, limit - 1))
        x, y = B(limit, a), B(limit, b)
        assert list(x) == sorted(a) and len(x) == len(a) and list(x & y) == sorted(a & b)
        assert list(x | y) == sorted(a | b) and list(x - y) == sorted(a - b)
        for i in range(-1, limit + 1):
            assert (i in x) == (i in a)
        gone = random.choice(sorted(a))
        x.remove(gone)
        assert list(x) == sorted(a - {gone})
    x, y = B(8, [1, 3, 4]), B(8, [3, 4, 6])
    assert (x.words[0], y.words[0], (x & y).words[0], (x | y).words[0]) == (26, 88, 24, 90)


@covers("itree")
def _(g):
    T = g["IntervalTree"]
    for _ in range(400):
        rs = [(a, a + random.randint(0, 6)) for a in ints(random.randint(0, 25), 0, 25)]
        t = T(rs)
        a = random.randint(-2, 30)
        b = a + random.randint(0, 6)
        assert t.overlaps(a, b) == sorted(r for r in rs if r[0] <= b and a <= r[1])
    t = T([(1, 4), (3, 9), (6, 7), (10, 14), (12, 13)])
    assert t.top == [4, 9, 14, 14, 14] and t.overlaps(8, 11) == [(3, 9), (10, 14)] and t.overlaps(10, 11) == [(10, 14)]
    t.visited = 0
    assert t.overlaps(15, 20) == [] and t.visited == 1


@covers("spatial")
def _(g):
    for _ in range(60):
        grid, pts = g["Grid"](random.choice((.5, 1, 3))), {}
        for i in range(120):                          # some names move
            n = random.randrange(80)
            pts[n] = (random.uniform(-9, 9), random.uniform(-9, 9))
            grid.move(n, *pts[n])
        x, y, r = random.uniform(-9, 9), random.uniform(-9, 9), random.uniform(.1, 4)
        assert sorted(grid.near(x, y, r)) == sorted(n for n, (a, b) in pts.items() if math.hypot(a - x, b - y) <= r)
        q, ps = g["Quadtree"](0, 0, 16), [(random.randint(0, 15), random.randint(0, 15)) for _ in range(150)] + [(3, 3)] * 9
        for p in ps:
            q.add(*p)
        a, b, c, d = sorted(ints(2, 0, 16)) + sorted(ints(2, 0, 16))
        assert sorted(q.inside(a, c, b, d)) == sorted(p for p in ps if a <= p[0] <= b and c <= p[1] <= d)
    grid = g["Grid"](1)
    for n, p in {"Ana": (2.9, 1.9), "Ben": (3.1, .2), "Cho": (1.8, 2.3), "Dev": (7, 5)}.items():
        grid.move(n, *p)
    assert sorted(grid.near(2.4, 1.6, 1)) == ["Ana", "Cho"] and grid.checked == 3


@covers("basics")
def _(g):
    assert g["count_words"]("the cat and the dog") == {"the": 2, "cat": 1, "and": 1, "dog": 1} and g["countdown"](3) == [3, 2, 1, "go"]


@covers("sweep")
def _(g):
    for _ in range(300):
        rs = [(a, a + random.randint(1, 6)) for a in ints(random.randint(0, 8), 0, 15)]
        inside = [sum(a <= t < b for a, b in rs) for t in range(25)]
        assert g["busiest"](rs) == max(inside) and g["covered"](rs) == sum(x > 0 for x in inside)
        free = [t for a, b in g["free_times"]([rs[::2], rs[1::2]], 2, 18) for t in range(a, b)]
        assert free == [t for t in range(2, 18) if not inside[t]]
    assert g["busiest"]([(9, 12), (10, 11), (11, 14)]) == 2


@covers("euler")
def _(g):
    def possible(roads):
        def go(at, left):
            return not left or any(go(b if a == at else a, left[:i] + left[i + 1:]) for i, (a, b) in enumerate(left) if at in (a, b))
        return any(go(p, roads) for r in roads for p in r)
    for _ in range(400):
        roads = [tuple(ints(2, 0, 3)) for _ in range(random.randint(1, 6))]
        path = g["euler_path"](roads)
        assert (path is not None) == possible(roads), roads
        if path:
            assert Counter(tuple(sorted(e)) for e in zip(path, path[1:])) == Counter(tuple(sorted(r)) for r in roads)
    assert g["euler_path"]([("A", "B"), ("B", "C"), ("C", "A"), ("C", "D")]) == ["C", "A", "B", "C", "D"] and g["euler_path"]([]) == []


@covers("digitdp")
def _(g):
    for n in [0, 9, 10, 25, 325, *ints(12, 1, 6000)]:
        for s in (0, 5, 10):
            assert g["count_digit_sum"](n, s) == sum(sum(map(int, str(x))) == s for x in range(n + 1))
        for bad in (1, 4, 9):
            assert g["count_without"](n, bad) == sum(str(bad) not in str(x) for x in range(1, n + 1))
    assert g["count_digit_sum"](25, 5) == 3
    ways = [1] + [0] * 9
    for _ in range(12):                               # the claim about customer numbers
        ways = [sum(ways[(r - d) % 10] for d in range(10)) for r in range(10)]
    assert ways[0] == 10 ** 11


@covers("geometry")
def _(g):
    turn, hull = g["turn"], g["hull"]
    for _ in range(300):
        ps = [tuple(ints(2, 0, 8)) for _ in range(random.randint(3, 12))]
        h = hull(ps)
        if len(h) < 3:
            continue
        sides = list(zip(h, h[1:] + h[:1]))
        assert all(turn(a, b, p) >= 0 for a, b in sides for p in ps) and set(h) <= set(ps)
        assert all(turn(a, b, c) > 0 for (a, b), (_, c) in zip(sides, sides[1:] + sides[:1]))
        p = (random.uniform(-1, 9), random.uniform(-1, 9))
        assert g["inside"](h, p) == all(turn(a, b, p) > 0 for a, b in sides)
        assert abs(g["area"](h) - sum(turn(h[0], a, b) for a, b in sides) / 2) < 1e-9
    assert hull([(0, 0), (2, 1), (4, 0), (4, 4), (0, 4)]) == [(0, 0), (4, 0), (4, 4), (0, 4)]
    assert (turn((0, 0), (4, 0), (4, 3)), turn((0, 0), (4, 0), (4, -2))) == (12, -8)


def main():
    random.seed(2024)
    need = {i for i, p in PAGES.items() if p["code"] and not p.get("flow")}  # tests/test_design.py runs the design pages
    assert set(TESTS) == need, (need - set(TESTS), set(TESTS) - need)
    bad, only = 0, sys.argv[1:]
    def late(*_):
        raise TimeoutError("over 40 seconds")
    signal.signal(signal.SIGALRM, late)
    for name, test in TESTS.items():
        if only and name not in only:
            continue
        signal.alarm(40)
        env = {"__name__": "sample"}
        try:
            exec(compile(PAGES[name]["code"], name, "exec"), env)
            test(env)
        except Exception as e:
            bad += 1
            import traceback
            print(f"FAIL {name}: {type(e).__name__}: {str(e)[:200]}")
            print("   ", traceback.format_exc().strip().splitlines()[-3:-1])
        signal.alarm(0)
    wide = [(n, l) for n, p in PAGES.items() for l in p["code"].splitlines() if len(l) > 96]
    for n, l in wide:
        print("WIDE", n, len(l), l)
    print(f"{len(TESTS)} deep code samples, {bad} failures")
    return bad


if __name__ == "__main__":
    sys.exit(bool(main()))
