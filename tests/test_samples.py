"""Runs every code sample in the lessons. Usage: python3 tests/test_samples.py"""
import itertools as it
import math
import random
import sys
import threading
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from parse import load_lessons

R = random.Random(7)
random.seed(7)
LESSONS = {l["id"]: l for l in load_lessons()}
NS = {}
for lid, lesson in LESSONS.items():
    NS[lid] = {}
    for p in lesson["problems"]:
        exec(compile(p["code"], f"{lid}: {p['name']}", "exec"), NS[lid])

TESTS = {}
def covers(lesson, *problems):
    def wrap(fn):
        for p in problems:
            TESTS[(lesson, p)] = fn
        return fn
    return wrap

def ints(n, lo, hi):
    return [R.randint(lo, hi) for _ in range(n)]

def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    return False

def subs(a):
    return [a[i:j] for i in range(len(a)) for j in range(i + 1, len(a) + 1)]

@covers("complexity", "Growable array")
def t(f):
    d = f["DynamicArray"]()
    for i in range(100): d.append(i)
    assert [d.get(i) for i in range(100)] == list(range(100)) and raises(IndexError, lambda: d.get(100))

@covers("arrays", "Maximum subarray", "Subarray sum equals k", "Product of all others")
def t(f):
    for _ in range(300):
        a = ints(R.randint(1, 9), -5, 5); k = R.randint(-5, 5)
        assert f["max_subarray"](a) == max(map(sum, subs(a)))
        assert f["subarrays_with_sum"](a, k) == sum(sum(s) == k for s in subs(a))
        assert f["product_except_self"](a) == [math.prod(a[:i] + a[i+1:]) for i in range(len(a))]

@covers("hashing", "Two sum", "Group anagrams", "Longest consecutive run")
def t(f):
    for _ in range(300):
        a = ints(R.randint(0, 9), -6, 6); t = R.randint(-9, 9)
        r = f["two_sum"](a, t); exists = any(x + y == t for x, y in it.combinations(a, 2))
        assert (r is not None) == exists and (r is None or (r[0] < r[1] and a[r[0]] + a[r[1]] == t))
        s = set(a)
        assert f["longest_consecutive"](a) == max((n for x in s for n in range(1, 15) if all(x + i in s for i in range(n))), default=0)
    g = f["group_anagrams"](["eat", "tea", "tan", "ate", "nat", "bat"])
    assert sorted(map(sorted, g)) == [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]

@covers("windows", "Longest substring without repeats", "Minimum window substring", "Three numbers that sum to zero", "Container with most water")
def t(f):
    for _ in range(400):
        s = "".join(R.choices("abc" if R.random() < .5 else "abcde", k=R.randint(0, 9)))
        t = "".join(R.choices("abc", k=R.randint(0, 3)))
        assert f["longest_unique"](s) == max((len(x) for x in subs(s) if len(set(x)) == len(x)), default=0)
        w = f["min_window"](s, t)
        good = [x for x in subs(s) if not Counter(t) - Counter(x)] if t else []
        assert len(w) == min(map(len, good), default=0) and (not w or w in good)
        a = ints(R.randint(0, 9), -4, 4)
        got = [tuple(x) for x in f["three_sum"](a)]
        assert len(got) == len(set(got)) and set(got) == {tuple(sorted(c)) for c in it.combinations(a, 3) if sum(c) == 0}
        h = ints(R.randint(2, 9), 0, 9)
        assert f["max_water"](h) == max((j - i) * min(h[i], h[j]) for i, j in it.combinations(range(len(h)), 2))

@covers("lists", "Reverse a linked list", "Find where a cycle starts", "LRU cache")
def t(f):
    N = f["Node"]
    for n in range(7):
        nodes = [N(i) for i in range(n)]
        for x, y in zip(nodes, nodes[1:]): x.next = y
        h, out = f["reverse_list"](nodes[0] if n else None), []
        while h: out.append(h.val); h = h.next
        assert out == list(range(n))[::-1]
        for c in [None, *range(n)]:
            nodes = [N(i) for i in range(n)]
            for x, y in zip(nodes, nodes[1:]): x.next = y
            if c is not None: nodes[-1].next = nodes[c]
            assert f["cycle_start"](nodes[0] if n else None) is (None if c is None else nodes[c])
    for cap in (1, 2, 4):
        c, model = f["LRUCache"](cap), {}
        for _ in range(2000):
            k = R.randint(0, 6)
            if R.random() < .5:
                assert c.get(k) == model.get(k)
                if k in model: model[k] = model.pop(k)
            else:
                v = R.random(); model.pop(k, None); model[k] = v; c.put(k, v)
                if len(model) > cap: del model[next(iter(model))]
    assert raises(ValueError, lambda: f["LRUCache"](0))

@covers("stacks", "Valid brackets", "Days until warmer", "Largest rectangle in a histogram", "Sliding window maximum")
def t(f):
    for _ in range(500):
        s = "".join(R.choices("()[]{}", k=R.randint(0, 6))); x = s
        for _ in range(4): x = x.replace("()", "").replace("[]", "").replace("{}", "")
        assert f["valid_brackets"](s) == (not x)
        a = ints(R.randint(1, 9), 0, 6); k = R.randint(1, len(a))
        assert f["days_until_warmer"](a) == [next((j - i for j in range(i, len(a)) if a[j] > a[i]), 0) for i in range(len(a))]
        assert f["largest_rectangle"](a) == max(len(x) * min(x) for x in subs(a))
        assert f["window_max"](a, k) == [max(a[i:i+k]) for i in range(len(a) - k + 1)]

@covers("bsearch", "First and last position", "Search in a rotated array", "Ship packages in D days")
def t(f):
    for _ in range(500):
        a = sorted(ints(R.randint(0, 9), 0, 5)); x = R.randint(-1, 6)
        at = [i for i, v in enumerate(a) if v == x]
        assert f["search_range"](a, x) == ([at[0], at[-1]] if at else [-1, -1])
        b = sorted(R.sample(range(12), R.randint(0, 9))); r = R.randint(0, 9); b = b[r:] + b[:r]
        assert f["search_rotated"](b, x) == (b.index(x) if x in b else -1)
        w = ints(R.randint(1, 7), 1, 9); d = R.randint(1, 8)
        def days(c):
            n, l = 1, 0
            for v in w:
                if l + v > c: n, l = n + 1, 0
                l += v
            return n
        assert f["ship_capacity"](w, d) == next(c for c in range(max(w), sum(w) + 1) if days(c) <= d)

@covers("sorting", "Merge sort and counting inversions", "K-th largest item", "Sort three colours")
def t(f):
    for _ in range(300):
        a = ints(R.randint(1, 10), 0, 6); k = R.randint(1, len(a)); keep = a[:]
        assert f["count_inversions"](a) == sum(x > y for x, y in it.combinations(a, 2)) and a == keep
        assert f["kth_largest"](a, k) == sorted(a)[-k]
        c = ints(R.randint(0, 9), 0, 2); assert f["sort_colors"](c[:]) == sorted(c)

@covers("backtracking", "All subsets with duplicates", "N queens", "Word search in a grid")
def t(f):
    for _ in range(100):
        a = ints(R.randint(0, 6), 0, 3); got = [tuple(x) for x in f["subsets_unique"](a)]
        assert len(got) == len(set(got)) and set(got) == {c for n in range(len(a) + 1) for c in it.combinations(sorted(a), n)}
    assert [f["count_queens"](n) for n in range(1, 9)] == [1, 0, 0, 2, 10, 4, 40, 92]
    b = [list("ABCE"), list("SFCS"), list("ADEE")]; keep = [r[:] for r in b]
    assert f["word_exists"](b, "ABCCED") and f["word_exists"](b, "SEE") and not f["word_exists"](b, "ABCB") and b == keep

def make_tree(T, n, vals=None):
    nodes = [T(R.randint(-5, 5) if vals is None else vals[i]) for i in range(n)]
    for i in range(1, n):
        while True:
            p, side = nodes[R.randrange(i)], R.choice(("left", "right"))
            if getattr(p, side) is None: setattr(p, side, nodes[i]); break
    return nodes
def inorder(n): return inorder(n.left) + [n.val] + inorder(n.right) if n else []
def shape(n): return (n.val, shape(n.left), shape(n.right)) if n else None

@covers("trees", "Validate a BST", "Lowest common ancestor", "Maximum path sum", "Save and load a tree")
def t(f):
    T = f["TreeNode"]
    for _ in range(400):
        nodes = make_tree(T, R.randint(1, 8)); root = nodes[0]
        o = inorder(root); assert f["is_bst"](root) == all(x < y for x, y in zip(o, o[1:]))
        parent = {c: n for n in nodes for c in (n.left, n.right) if c}
        def up(n):
            r = [n]
            while n in parent: n = parent[n]; r.append(n)
            return r
        p, q = R.choice(nodes), R.choice(nodes); uq = up(q)
        assert f["lowest_common_ancestor"](root, p, q) is next(n for n in up(p) if n in uq)
        best = -99
        for a in nodes:
            for b in nodes:
                ua, ub = up(a), up(b); c = next(n for n in ua if n in ub)
                best = max(best, sum(n.val for n in ua[:ua.index(c) + 1]) + sum(n.val for n in ub[:ub.index(c)]))
        assert f["max_path_sum"](root) == best
        assert shape(f["deserialize"](f["serialize"](root))) == shape(root)
    ok = T(4, T(2, T(1), T(3)), T(6)); assert f["is_bst"](ok) and f["deserialize"](f["serialize"](None)) is None

@covers("heaps", "Merge k sorted lists", "Median of a stream", "Top k frequent items")
def t(f):
    import statistics
    for _ in range(200):
        ls = [sorted(ints(R.randint(0, 5), 0, 9)) for _ in range(R.randint(0, 5))]
        assert f["merge_k"](ls) == sorted(sum(ls, []))
        m, seen = f["RunningMedian"](), []
        for x in ints(15, -9, 9):
            m.add(x); seen.append(x); assert m.median() == statistics.median(seen)
        a = ints(R.randint(1, 20), 0, 6); c = Counter(a); k = R.randint(1, len(c))
        got = f["top_k_frequent"](a, k)
        assert len(set(got)) == k and sorted((c[x] for x in got), reverse=True) == sorted(c.values(), reverse=True)[:k]

@covers("tries", "Build a trie", "Search with wildcards", "Maximum XOR of two numbers")
def t(f):
    import re
    for _ in range(200):
        words = {"".join(R.choices("ab", k=R.randint(1, 4))) for _ in range(5)}
        t = f["Trie"](); [t.insert(w) for w in words]
        q = "".join(R.choices("ab", k=R.randint(1, 4))); pat = "".join(R.choices("ab.", k=R.randint(1, 4)))
        assert t.search(q) == (q in words) and t.starts_with(q) == any(w.startswith(q) for w in words)
        assert f["matches"](t, pat) == any(re.fullmatch(pat, w) for w in words)
        a = ints(R.randint(1, 8), 0, 40); assert f["max_xor"](a) == max(x ^ y for x in a for y in a)

@covers("btrees", "Treap: a balanced tree you can write in an interview", "Height-balanced check")
def t(f):
    root = None
    for k in range(2000): root = f["treap_insert"](root, k)
    def walk(n): return walk(n.left) + [n.key] + walk(n.right) if n else []
    def h(n): return 1 + max(h(n.left), h(n.right)) if n else 0
    def heap(n): return not n or all(not c or (c.priority <= n.priority and heap(c)) for c in (n.left, n.right))
    assert walk(root) == list(range(2000)) and h(root) < 60 and heap(root)
    assert f["treap_contains"](root, 77) and not f["treap_contains"](root, 5000)
    assert walk(f["treap_insert"](root, 5)) == list(range(2000))
    T = NS["trees"]["TreeNode"]
    def bal(n): return not n or (abs(h(n.left) - h(n.right)) < 2 and bal(n.left) and bal(n.right))
    for _ in range(300):
        r = make_tree(T, R.randint(1, 8))[0]; assert f["is_balanced"](r) == bal(r)

@covers("ranges", "Range sum with updates", "Range minimum with updates", "Count smaller items to the right")
def t(f):
    for _ in range(100):
        n = R.randint(1, 13); a = ints(n, -9, 9); fw = f["Fenwick"](n); mt = f["MinTree"](a)
        for i, x in enumerate(a): fw.add(i, x)
        for _ in range(20):
            i, l = R.randrange(n), R.randrange(n); r = R.randint(l, n - 1); v = R.randint(-9, 9)
            fw.add(i, v - a[i]); mt.update(i, v); a[i] = v
            assert fw.total(l, r) == sum(a[l:r+1]) and mt.query(l, r + 1) == min(a[l:r+1])
        assert f["count_smaller_right"](a) == [sum(y < x for y in a[i+1:]) for i, x in enumerate(a)]

@covers("graphs", "Number of islands", "Rotting oranges", "Word ladder", "Clone a graph")
def t(f):
    for _ in range(300):
        r, c = R.randint(1, 4), R.randint(1, 4); g = [ints(c, 0, 1) for _ in range(r)]
        uf = NS["unionfind"]["UnionFind"](r * c); land = sum(map(sum, g))
        for y in range(r):
            for x in range(c):
                for Y, X in ((y + 1, x), (y, x + 1)):
                    if Y < r and X < c and g[y][x] and g[Y][X] and uf.union(y * c + x, Y * c + X): land -= 1
        assert f["count_islands"](g) == land
        g = [ints(c, 0, 2) for _ in range(r)]; s, m = [q[:] for q in g], 0
        while True:
            n = [[2 if v == 1 and any(0 <= Y < r and 0 <= X < c and s[Y][X] == 2 for Y, X in ((y+1,x),(y-1,x),(y,x+1),(y,x-1))) else v for x, v in enumerate(q)] for y, q in enumerate(s)]
            if n == s: break
            s, m = n, m + 1
        assert f["minutes_to_rot"](g) == (-1 if any(1 in q for q in s) else m)
    w = ["hot", "dot", "dog", "lot", "log", "cog"]
    assert f["ladder_length"]("hit", "cog", w) == 5 and f["ladder_length"]("hit", "cog", w[:-1]) == 0
    G = f["GraphNode"]; ns = [G(i) for i in range(4)]
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (0, 2)): ns[a].neighbors.append(ns[b]); ns[b].neighbors.append(ns[a])
    def dump(s):
        seen, st, out = {s}, [s], {}
        while st:
            n = st.pop(); out[n.val] = [x.val for x in n.neighbors]
            for x in n.neighbors:
                if x not in seen: seen.add(x); st.append(x)
        return out, seen
    a, b = dump(ns[0]), dump(f["clone_graph"](ns[0])); assert a[0] == b[0] and not a[1] & b[1]
    assert f["clone_graph"](None) is None

@covers("topo", "Course order", "Alien dictionary", "Shortest project time")
def t(f):
    for _ in range(300):
        n = R.randint(1, 5); ps = [(R.randrange(n), R.randrange(n)) for _ in range(R.randint(0, 6))]
        ps = [p for p in ps if p[0] != p[1]]
        ok = [o for o in it.permutations(range(n)) if all(o.index(b) < o.index(a) for a, b in ps)]
        got = f["course_order"](n, ps); assert tuple(got) in ok if ok else got == []
        words = ["".join(R.choices("abc", k=R.randint(1, 3))) for _ in range(R.randint(1, 4))]
        L = sorted(set("".join(words)))
        ok = {"".join(o) for o in it.permutations(L) if [[o.index(c) for c in w] for w in words] == sorted([o.index(c) for c in w] for w in words)}
        got = f["alien_order"](words); assert got in ok if ok else got == ""
        dur = {i: R.randint(1, 9) for i in range(n)}; need = {i: [j for j in range(i) if R.random() < .4] for i in range(n)}
        end = {}
        for i in range(n): end[i] = dur[i] + max((end[j] for j in need[i]), default=0)
        assert f["project_time"](dur, need) == max(end.values())

@covers("paths", "Cheapest route to all nodes", "Cheapest flight with at most k stops", "Bellman-Ford with cycle check")
def t(f):
    INF = float("inf")
    for _ in range(400):
        n = R.randint(1, 6); es = [(R.randrange(n), R.randrange(n), R.randint(0, 9)) for _ in range(R.randint(0, 12))]
        def fw(es):
            d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
            for u, v, c in es: d[u][v] = min(d[u][v], c)
            for k in range(n):
                for i in range(n):
                    for j in range(n): d[i][j] = min(d[i][j], d[i][k] + d[k][j])
            return d
        assert f["dijkstra"](n, es, 0) == fw(es)[0]
        ne = [(u, v, c - 3) for u, v, c in es]; d = fw(ne)
        neg = any(d[0][i] < INF and d[i][i] < 0 for i in range(n))
        got = f["bellman_ford"](n, ne, 0); assert (got is None) if neg else got == d[0]
        k, dst = R.randint(0, 3), R.randrange(n)
        layer, best = {0: 0}, 0 if dst == 0 else INF
        for _ in range(k + 1):
            nl = {}
            for u, v, c in es:
                if u in layer: nl[v] = min(nl.get(v, INF), layer[u] + c)
            layer = nl; best = min(best, layer.get(dst, INF))
        assert f["cheapest_flight"](n, es, 0, dst, k) == (best if best < INF else -1)

@covers("unionfind", "Union-find", "Lowest cost to connect all", "Merge accounts")
def t(f):
    for _ in range(300):
        n = R.randint(1, 5); es = [(R.randrange(n), R.randrange(n), R.randint(1, 9)) for _ in range(R.randint(0, 8))]
        best = -1
        for c in it.combinations(es, n - 1):
            u = f["UnionFind"](n); [u.union(a, b) for a, b, _ in c]
            if u.groups == 1: s = sum(x[2] for x in c); best = s if best < 0 else min(best, s)
        assert f["connect_cost"](n, es) == best
    got = f["merge_accounts"]([["A", "x", "y"], ["A", "z"], ["A", "y", "w"], ["B", "q"]])
    assert sorted(got) == [["A", "w", "x", "y"], ["A", "z"], ["B", "q"]]

@covers("greedy", "Merge intervals", "Fewest meeting rooms", "Most meetings in one room", "Jump game")
def t(f):
    for _ in range(400):
        ms = [(s, s + R.randint(1, 5)) for s in ints(R.randint(0, 7), 0, 10)]
        got = f["merge_intervals"](ms); cover = lambda xs: {x for s, e in xs for x in range(2 * s, 2 * e + 1)}
        assert cover(got) == cover(ms) and all(a[1] < b[0] for a, b in zip(got, got[1:]))
        assert f["min_rooms"](ms) == max((sum(s <= t < e for s, e in ms) for t in range(16)), default=0)
        fits = lambda c: all(a[1] <= b[0] for a, b in zip(sorted(c), sorted(c)[1:]))
        assert f["most_meetings"](ms) == max(n for n in range(len(ms) + 1) if any(fits(c) for c in it.combinations(ms, n)))
        a = ints(R.randint(1, 8), 0, 3); d = [0] + [99] * (len(a) - 1)
        for i in range(len(a)):
            for j in range(i + 1, min(len(a), i + a[i] + 1)): d[j] = min(d[j], d[i] + 1)
        assert f["fewest_jumps"](a) == (d[-1] if d[-1] < 99 else -1)

@covers("dp1", "Coin change", "House robber", "Longest increasing subsequence", "Word break")
def t(f):
    for _ in range(300):
        cs = R.sample(range(1, 8), R.randint(1, 3)); amt = R.randint(0, 14)
        ans = next((n for n in range(15) if any(sum(c) == amt for c in it.combinations_with_replacement(cs, n))), -1)
        assert f["coin_change"](cs, amt) == ans
        a = ints(R.randint(0, 8), 0, 9); idx = [c for n in range(len(a) + 1) for c in it.combinations(range(len(a)), n)]
        assert f["rob"](a) == max(sum(a[i] for i in c) for c in idx if all(y - x > 1 for x, y in zip(c, c[1:])))
        assert f["longest_increasing"](a) == max(len(c) for c in idx if all(a[x] < a[y] for x, y in zip(c, c[1:])))
        ws = ["".join(R.choices("ab", k=R.randint(1, 3))) for _ in range(3)]; s = "".join(R.choices("ab", k=R.randint(0, 7)))
        rec = lambda s: not s or any(s.startswith(w) and rec(s[len(w):]) for w in ws)
        assert f["word_break"](s, ws) == rec(s)

@covers("dp2", "Edit distance", "Longest common subsequence", "Split into two equal sums", "Burst balloons", "Shortest round trip")
def t(f):
    from functools import lru_cache
    for _ in range(200):
        a, b = ("".join(R.choices("abc", k=R.randint(0, 6))) for _ in range(2))
        @lru_cache(None)
        def ed(i, j): return max(i, j) if not i or not j else min(ed(i-1, j) + 1, ed(i, j-1) + 1, ed(i-1, j-1) + (a[i-1] != b[j-1]))
        assert f["edit_distance"](a, b) == ed(len(a), len(b))
        ss = lambda s: {"".join(c) for n in range(len(s) + 1) for c in it.combinations(s, n)}
        both = ss(a) & ss(b); got = f["lcs"](a, b); assert got in both and len(got) == max(map(len, both))
        x = ints(R.randint(1, 7), 1, 9); assert f["can_split"](x) == any(2 * sum(c) == sum(x) for n in range(len(x) + 1) for c in it.combinations(x, n))
        x = x[:5]
        def burst(t): return max(((t[i-1] if i else 1) * t[i] * (t[i+1] if i + 1 < len(t) else 1) + burst(t[:i] + t[i+1:]) for i in range(len(t))), default=0)
        assert f["max_coins"](x) == burst(x)
        n = R.randint(1, 5); d = [ints(n, 1, 9) for _ in range(n)]; 
        tour = min(sum(d[u][v] for u, v in zip((0,) + p, p + (0,))) for p in it.permutations(range(1, n))) if n > 1 else 0
        assert f["round_trip"](d) == tour

@covers("bits", "Single number", "Count bits for 0 to n", "Power with modulo", "Count primes")
def t(f):
    for _ in range(100):
        a = R.sample(range(50), 5); x = a + a[1:]; R.shuffle(x); assert f["single_number"](x) == a[0]
        b, e, m = R.randint(0, 99), R.randint(0, 99), R.randint(1, 99); assert f["power_mod"](b, e, m) == pow(b, e, m)
    assert f["count_bits"](70) == [bin(i).count("1") for i in range(71)]
    for n in range(60): assert f["count_primes"](n) == sum(all(p % d for d in range(2, p)) for p in range(2, n))

@covers("strings", "Find all matches", "Longest repeated part", "Longest palindrome part")
def t(f):
    for _ in range(500):
        s = "".join(R.choices("ab", k=R.randint(0, 10))); p = "".join(R.choices("ab", k=R.randint(1, 4)))
        assert f["find_all"](s, p) == [i for i in range(len(s)) if s.startswith(p, i)]
        got = f["longest_repeat"](s); rep = [x for x in subs(s) if sum(s.startswith(x, i) for i in range(len(s))) > 1]
        assert len(got) == max(map(len, rep), default=0) and (not got or got in rep)
        got = f["longest_palindrome"](s); assert got == got[::-1] and got in s and len(got) == max((len(x) for x in subs(s) if x == x[::-1]), default=0)
    assert f["build_fail"]("ababa") == [0, 0, 1, 2, 3]

@covers("prob", "Bloom filter", "Random sample of a stream", "Count-Min Sketch")
def t(f):
    b = f["BloomFilter"](5000); [b.add(f"in{i}") for i in range(5000)]
    assert all(b.might_contain(f"in{i}") for i in range(5000)) and b.k == 7 and 9 < b.m / 5000 < 10
    fp = sum(b.might_contain(f"out{i}") for i in range(20000)) / 20000; assert fp < .02, fp
    c = Counter(x for _ in range(20000) for x in f["reservoir_sample"](iter(range(10)), 3))
    assert all(abs(c[i] / 20000 - .3) < .02 for i in range(10)) and f["reservoir_sample"]([1], 3) == [1]
    m = f["CountMin"](); real = Counter(f"k{min(int(R.expovariate(.01)), 999)}" for _ in range(20000)); [m.add(k, v) for k, v in real.items()]
    assert all(v <= m.estimate(k) <= v + 40 for k, v in real.items())

@covers("scale", "Consistent hash ring", "Token bucket rate limiter", "Bounded blocking queue")
def t(f):
    h = f["HashRing"](); assert raises(LookupError, lambda: h.server_for("x")); [h.add(f"s{i}") for i in range(10)]
    keys = [f"k{i}" for i in range(5000)]; a = {k: h.server_for(k) for k in keys}; h.add("new"); b = {k: h.server_for(k) for k in keys}
    moved = [k for k in keys if a[k] != b[k]]; assert .04 < len(moved) / 5000 < .16 and all(b[k] == "new" for k in moved)
    h.remove("new"); assert a == {k: h.server_for(k) for k in keys}
    now = [0.0]; t = f["TokenBucket"](2, 3, lambda: now[0]); assert [t.allow() for _ in range(4)] == [True] * 3 + [False]
    now[0] = .5; assert t.allow() and not t.allow(); now[0] = 99; assert [t.allow() for _ in range(4)] == [True] * 3 + [False]
    q, got = f["BoundedQueue"](2), []; lock = threading.Lock()
    def take():
        for _ in range(250):
            x = q.get()
            with lock: got.append(x)
    ts = [threading.Thread(target=take, daemon=True) for _ in range(4)] + [threading.Thread(target=lambda s=s: [q.put(s * 250 + i) for i in range(250)], daemon=True) for s in range(4)]
    [x.start() for x in ts]; [x.join(10) for x in ts]; assert sorted(got) == list(range(1000))

every = {(i, p["name"]) for i, l in LESSONS.items() for p in l["problems"]}
assert every == set(TESTS), f"no test: {every - set(TESTS)}; unknown: {set(TESTS) - every}"
bad = 0
for fn, lid in {fn: k[0] for k, fn in TESTS.items()}.items():
    try:
        fn(NS[lid]); print("ok  ", lid)
    except Exception as e:
        import traceback; bad += 1; print("FAIL", lid); traceback.print_exc()
for l in LESSONS.values():
    for q in l["quiz"]: assert len(q["wrong"]) == 3, (l["id"], q["q"])
    assert len(l["qa"]) >= 5 and l["quiz"]
print(f"{len(every)} code samples, {sum(len(l['qa']) for l in LESSONS.values())} questions, {sum(len(l['quiz']) for l in LESSONS.values())} quiz items, {bad} failures")
sys.exit(bool(bad))
