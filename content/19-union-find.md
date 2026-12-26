# Union-find and spanning trees
id: unionfind
summary: Keep track of groups that only ever join together.
viz: dsu
---
## The problem it solves
Connections arrive one at a time, and you must keep answering: "Are these two connected now?" Running BFS after every new connection costs O(V + E) each time.

Union-find (also called disjoint set union, DSU) answers in **almost constant time**. It does not remember *how* things are connected, only *which group* each one is in. Giving up that detail is what makes it so fast.

## How it works
Each group is a small tree. Every item points to a parent, and the item at the top is the group's name.

- **find(x):** follow parents to the top.
- **union(a, b):** find both tops, and point one at the other.

Two improvements keep the trees very flat:

- **Path compression:** while finding, point each item closer to the top.
- **Union by size:** attach the smaller tree under the larger one.

With both, the amortized cost is O(alpha(n)). Alpha is the inverse Ackermann function, which is at most 4 for any size you can store.

**Minimum spanning tree (MST).** Connect all nodes at the lowest total cost, without loops. *Kruskal:* sort edges by cost, and add an edge if its two ends are in different groups. *Prim:* grow one group from a start, always adding the cheapest edge that leaves it, using a heap.

**Why the greedy choice is safe (cut property):** split the nodes into two sides. The cheapest edge crossing the split belongs to some MST.

## Cost
| | Time |
|---|---|
| find, union | O(alpha(n)) amortized |
| Kruskal | O(E log E), mostly sorting |
| Prim with a heap | O(E log V) |
| Prim with an array, dense graph | O(V^2) |

## Pros and cons
+ Nearly O(1) per operation, with very short code
+ Works online, as edges arrive
+ Two arrays of memory
- Cannot remove a connection or split a group
- Cannot give the path between two items
- Ignores edge direction

## Traps
- **Comparing parents instead of tops.** Always compare `find(a) == find(b)`.
- **Using it for directed graphs.** Being reachable from a to b does not mean b to a.
- **Forgetting to count groups.** Start at n, and subtract one on each union that really joins two groups.

## At principal level
- **Joining customer records** ("same phone or same email means same person") is union-find. The danger is one bad link, such as a shared office phone, which joins thousands of people. You cannot split later, so keep the original links and be able to rebuild.
- **Deletes.** If all operations are known in advance, process them in *reverse* so deletes become unions.
- **At large scale,** connected parts are computed by passing the smallest label between neighbours in rounds.

## Problems
### Union-find | Medium | Core structure
Build a structure with `find`, `union` and a count of groups.
@hint When you attach one tree to another, which should go on top?
@approach Path halving in `find`, union by size, and return whether anything changed.
@cost Almost O(1) amortized. Space O(n).
```python
class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.groups = n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # path halving
            x = self.parent[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]
        self.groups -= 1
        return True
```
@followup The return value is useful: `False` means this edge would create a loop.
### Lowest cost to connect all | Medium | Kruskal
Given possible cables `(a, b, cost)`, return the lowest total cost to connect n offices, or -1.
@hint If you take the cheapest cable first, when must you skip one?
@approach Sort by cost. Add a cable only if it joins two groups. Stop after n - 1 cables.
@cost Time O(E log E), space O(V).
```python
def connect_cost(n, cables):
    uf = UnionFind(n)
    total = 0
    for a, b, cost in sorted(cables, key=lambda c: c[2]):
        if uf.union(a, b):
            total += cost
    return total if uf.groups == 1 else -1
```
@followup An MST gives the lowest *total* cost. It does not give shortest paths between offices, and one cut cable splits it. Real networks add extra links.
### Merge accounts | Medium | Union by shared key
Each account has a name and emails. Accounts that share an email belong to one person. Merge them.
@hint Do you need to compare every pair of accounts?
@approach Remember the first account for each email. When an email appears again, union the two accounts. Then collect emails by group.
@cost Time O(N log N) for N emails in total, because of sorting. Space O(N).
```python
from collections import defaultdict

def merge_accounts(accounts):
    uf = UnionFind(len(accounts))
    owner = {}
    for i, (name, *emails) in enumerate(accounts):
        for email in emails:
            uf.union(i, owner.setdefault(email, i))
    groups = defaultdict(list)
    for email, i in owner.items():
        groups[uf.find(i)].append(email)
    return [[accounts[i][0]] + sorted(emails) for i, emails in groups.items()]
```
@followup In production, a wrong merge can show one person's data to another. Talk about confidence levels, human review and undo.

## Q&A
? Union-find or BFS for connected parts?
If the graph is fixed and you ask once, BFS is simple and O(V + E). If edges keep arriving between questions, use union-find.
? Kruskal or Prim?
Kruskal when edges are given as a list, are already sorted, or the graph has few edges. Prim with an array for dense graphs, because it never sorts all the edges.
? Is an MST unique?
Yes if all edge costs are different. With equal costs there may be several trees, but the total cost is always the same.
? How do you support removing edges?
Basic union-find cannot. If the operations are known in advance, run them backwards. If not, use union by size *without* compression and undo the last steps, or use a more complex dynamic structure.
? Why do we need both improvements?
Either one alone gives O(log n) amortized. Together they give O(alpha(n)), which is almost constant. In practice, either one is already fast enough for most jobs.

## Quiz
? What can union-find NOT do efficiently?
* Split a group into two
- Count the groups
- Test if two items are connected
- Join two groups
= It forgets which link caused which join, so it cannot undo an arbitrary one.
? Kruskal looks at an edge whose ends are already in the same group. What happens?
* It is skipped, because it would make a loop
- It replaces a more expensive edge
- The algorithm stops
- It is added if it is cheap enough
= The ends are already connected by edges that cost the same or less.
