=== graphs
use: Things with connections: people, roads, services, tables; States and moves, such as puzzles and workflows; Dependencies between tasks
avoid: Plain parent and child data: a tree is simpler; Questions about order or ranges: use sorted data
remember: Say aloud what a node and an edge mean; Sparse graph: lists. Dense and small graph: matrix; The state is often more than the place
hide: race
title: Graphs: modelling and storage
short: Graphs
kind: Data structure
summary: Things and the connections between them. Choosing what is a node, and how to store the edges, is half of the solution.
viz: graphrep
problems: Clone a graph
drop: 0,1,2,3
skip: How it works; Cost; Pros and cons; Traps
## Concept
A graph is a set of **nodes** and a set of **edges** that connect pairs of nodes. Edges may have a direction, a cost, or both.

The hard part is rarely the algorithm. It is *modelling*: deciding what a node is. In "shortest route with at most 2 stops", the node is not the city. It is the pair (city, stops used). A node must contain everything that affects what you can do next.

| V = nodes, E = edges | Adjacency list | Adjacency matrix | Edge list |
|---|---|---|---|
| Memory | O(V + E) | O(V^2) | O(E) |
| Is there an edge a-b? | O(degree) | O(1) | O(E) |
| All neighbours of a | O(degree) | O(V) | O(E) |
| Best for | Most real graphs | Small or dense graphs | Kruskal, Bellman-Ford |
## Under the hood
### Compressed sparse row (CSR)
A list of lists has one allocation per node and poor cache use. Fast graph code uses two flat arrays. `targets` holds all neighbours, grouped by source node. `start[v]` says where the group of v begins. The neighbours of v are `targets[start[v] : start[v + 1]]`.

For 100 million nodes and 1 billion directed edges with 4-byte ids: targets take 4 GB, and starts (8 bytes each, because positions pass 4 billion in larger graphs) 0.8 GB. A Python dict of lists would need tens of times more. The cost: adding an edge means rebuilding, so systems keep a small changeable layer on top.

### When a matrix is right
A matrix as **bits** needs V^2 / 8 bytes. For 10,000 nodes this is 12.5 MB. "Do a and b have a common neighbour?" becomes an AND of two rows, 64 nodes at a time. For dense graphs this is the fastest form.

### Implicit graphs
You often do not store the graph at all. A function returns the neighbours of a state. Puzzles, word ladders and grids work this way. The size of the state space, not the input, then sets the cost.

### Real graphs are skewed
In social networks and the web, most nodes have few edges and a few have millions. So "average degree 100" says little. Design for the largest node: it decides the slowest task and the hottest server.
## Correctness
**Handshake lemma:** the sum of all degrees in an undirected graph is 2E, because each edge has two ends. So a loop "for every node, for every neighbour" runs exactly 2E times (E for a directed graph). This is why traversals cost O(V + E) and not O(V x E): the inner loop is bounded in *total*, not per node.

**State graphs:** if every rule of the problem can be checked from (state, move) alone, then walks in the state graph are exactly the legal solutions. If you need to remember something else about the past, the state is incomplete, and visited marks will wrongly remove valid solutions.
## Code
A CSR graph built with counting sort, and a transposed copy.
```python
class CSR:
    def __init__(self, n, edges):            # directed edges (u, v)
        self.n = n
        self.start = [0] * (n + 1)
        for u, _ in edges:
            self.start[u + 1] += 1
        for v in range(n):
            self.start[v + 1] += self.start[v]
        place, self.target = self.start[:], [0] * len(edges)
        for u, v in edges:
            self.target[place[u]] = v
            place[u] += 1

    def neighbours(self, v):
        return self.target[self.start[v]:self.start[v + 1]]

    def edges(self):
        return [(u, v) for u in range(self.n) for v in self.neighbours(u)]

    def reverse(self):                       # who points to me?
        return CSR(self.n, [(v, u) for u, v in self.edges()])
```
## Why
Use a graph when the *relations* carry the information, and questions follow relations over several steps. If you only ask about direct neighbours, an ordinary table with an index is simpler and faster.

| Question | Tool |
|---|---|
| Can I get there? | BFS or DFS |
| Fewest steps | BFS |
| Cheapest route | Dijkstra, Bellman-Ford |
| In what order? | Topological sort |
| Which groups are connected? | Union-find or BFS |
| Who depends on each other in a circle? | Strongly connected components |
| How much can flow through? | Maximum flow |
| Cheapest way to connect all | Minimum spanning tree |
## Pros and cons
+ One model for roads, dependencies, networks, puzzles and permissions
+ A large set of proven algorithms becomes available
+ Adjacency lists use memory only for edges that exist
- Poor cache behaviour: each step jumps somewhere else
- Hard to split over machines, because edges cross every cut
- A few huge nodes break average-case estimates
- The wrong choice of node gives wrong answers with correct algorithms
## Worked example
**"You have three jugs of 8, 5 and 3 litres. The first is full. Get exactly 4 litres."** There seems to be no graph.

- **Node:** the amounts (a, b, c). Start: (8, 0, 0).
- **Edge:** pour from one jug to another until one is empty or the other is full. At most 6 edges per node.
- **Question:** fewest pours, so BFS.

Because a + b + c = 8, there are at most 6 x 4 = 24 states. BFS finds: (8,0,0) → (3,5,0) → (3,2,3) → (6,2,0) → (6,0,2) → (1,5,2) → (1,4,3). Six pours give 4 litres in the second jug.

The method: write the state, list the moves, *count the states*, then choose the algorithm.
## Critical thinking
? A grid has keys and doors: a door opens if you hold its key. BFS over cells gives wrong answers. Why?
Standing on a cell with a key is different from standing there without it. The future moves differ, so they are different nodes. The state is (cell, set of keys). With 6 keys the graph has 64 copies of the grid. Marking only the cell as visited blocks the valid route that returns with a key.
? Should a "friends" feature use a graph database?
Look at the queries. "List my friends" and "are we friends?" are one-step lookups: a relational table with an index on (user, friend) is right. A graph database helps for variable-depth patterns, such as fraud rings with 4 to 6 steps. Also ask how the graph splits over machines, since that is where such systems have most trouble. Choose by query depth, not by the shape of the data.
? You must partition a social graph over 100 machines. Is hashing the user id good?
It balances the storage, but about 99% of the edges then cross machines, so each step is network traffic. A partitioner that finds communities reduces the cross edges, but costs time, moves as the graph changes, and gives uneven load. Many systems accept hashing for simplicity, keep each user's edges together, and limit queries to two steps.
? The model has 10^9 states and BFS is impossible. What can you do before giving up?
Reduce the state: remove symmetric copies, drop parts that do not affect the future, and merge equal ones. Search from both ends. Use a heuristic (A*). Or change the view: perhaps only a count matters, and dynamic programming over a smaller summary works. Counting states *first* tells you early which way to go.
## FAQ
? What is a sparse graph?
One where E is much smaller than V^2, usually a small multiple of V. Nearly all real graphs are sparse.
? Is a tree a graph?
Yes: connected, without cycles, and with exactly V - 1 edges.
? How do I store edge costs?
Store pairs (neighbour, cost) in the list, or a second array beside the targets in CSR.

## Problem
Many questions do not mention a graph. "Can we install these packages?" "How many moves solve this puzzle?" "Which services stop when this database stops?" If you treat each one as a special problem, you must invent an algorithm each time.

As a graph, all three are known questions: order the nodes, find the shortest path, find what can be reached. The second problem is storage. A social network with 1 billion users has 10^18 possible pairs, but maybe 200 billion real links. Storing all pairs is impossible, so *how* you store the edges decides if the program can run.

=== bfs
borrow: race=graphs
title: Breadth-first search
short: BFS
kind: Algorithm
summary: Explore in rings: everything one step away, then two, then three.
viz: bfs
use: Fewest steps when all steps cost the same; Spreading from several starts at once; Levels of a tree or network
avoid: Steps have different costs: use Dijkstra; Very wide graphs with little memory
remember: Queue, and mark when you add; Several starts: put all in the queue first; Search from both ends when the target is known
problems: Rotting oranges; Word ladder
take: graphs:1
## Concept
BFS keeps a **frontier**: nodes that were found but not yet processed. It takes them in the order found, using a queue. So all nodes at distance d are processed before any node at distance d + 1.

It answers "what is the fewest number of steps?" and "what is within k steps?" in O(V + E).
## Under the hood
### Variants that interviews use
- **Multi-source:** put all starts in the queue with distance 0. This equals adding one imaginary node connected to all of them. One BFS then gives the distance to the *nearest* start for every node.
- **0-1 BFS:** edges cost 0 or 1. Use a deque. Cost 0 goes to the front, cost 1 to the back. The deque always holds at most two different distances, in order.
- **State BFS:** nodes are (position, extra information).
- **Bidirectional:** search from both ends and always expand the smaller frontier. The cost goes from about b^d to 2 x b^(d/2).

### Direction-optimising BFS
In social graphs, the middle levels contain most of the nodes. Then it is cheaper to reverse the work: every *unvisited* node looks for any parent in the frontier, and stops at the first one. This is called bottom-up BFS (Beamer). Switching between the two directions gives large speedups on such graphs.

### Memory layout
Level-based code can replace the queue with two arrays, "current" and "next". Visited marks as bits need V / 8 bytes: 12.5 MB for 100 million nodes, which nearly fits in cache.

### Parallel and distributed
All nodes of one level can run in parallel, with a barrier between levels. So the parallel time depends on the graph's *diameter*. A road network with thousands of levels is bad for parallel BFS. A social network with about ten is ideal.
## Correctness
**Claim 1:** the queue always holds distances d, d, ..., d+1, d+1: sorted, and at most one apart. Taking a node with distance d adds nodes with d + 1 at the end, so the form stays.

**Claim 2:** `dist[v]` is the true shortest distance. Suppose some node gets a value that is too large, and take the one with the smallest true distance k. Its predecessor u on a shortest path has true distance k - 1, and its value is correct. When u was taken, v was either already found from a node with distance at most k - 1, or it was found now with k. So dist[v] <= k: a contradiction.

This uses that every edge adds the *same* amount. With different costs, claim 1 fails first.
## Code
Bidirectional search, 0-1 BFS, and rebuilding the path.
```python
from collections import deque

def shortest_path(neighbours, start, goal):
    parent, queue = {start: None}, deque([start])
    while queue:
        node = queue.popleft()
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = parent[node]
            return path[::-1]
        for nxt in neighbours(node):
            if nxt not in parent:
                parent[nxt] = node           # mark now, not when it is taken
                queue.append(nxt)
    return None

def bidirectional_distance(neighbours, a, b):    # undirected graphs
    if a == b:
        return 0
    seen_a, seen_b, front_a, front_b, steps = {a}, {b}, {a}, {b}, 0
    while front_a and front_b:
        if len(front_a) > len(front_b):
            front_a, front_b, seen_a, seen_b = front_b, front_a, seen_b, seen_a
        steps += 1
        nxt = {n for x in front_a for n in neighbours(x)} - seen_a
        if nxt & seen_b:
            return steps
        seen_a |= nxt
        front_a = nxt
    return -1

def zero_one_bfs(graph, start):              # graph[u] = [(v, 0 or 1)]
    dist, dq = {start: 0}, deque([start])
    while dq:
        u = dq.popleft()
        for v, w in graph.get(u, ()):
            if dist[u] + w < dist.get(v, float("inf")):
                dist[v] = dist[u] + w
                (dq.append if w else dq.appendleft)(v)
    return dist
```
## Problem
"What is the fewest number of moves?" A deep search may find a route of 400 moves when one with 3 exists. Trying all routes is exponential. BFS visits each node once and still guarantees the fewest steps.
## Why
| | BFS | DFS | Dijkstra |
|---|---|---|---|
| Fewest edges | Yes | No | Yes, but slower |
| Different costs | No | No | Yes |
| Memory | Widest level | Longest path | Frontier in a heap |
| Finds cycles, order | Limited | Natural | No |
| Close targets in a deep graph | Fast | May get lost | Fast |
## Pros and cons
+ Guaranteed fewest steps
+ Linear time, simple code, no recursion
+ Finds near targets without exploring far ones
+ Each level can run in parallel
- The frontier can be huge: b^d nodes
- Only for equal step costs
- No natural "finish time", so it is weaker for structure questions
## Worked example
**Rooms and exits.** Grid: `S . #` / `. # E` / `. . .`. Fewest steps from S to E.

| Distance | Cells found |
|---|---|
| 0 | (0,0) |
| 1 | (0,1), (1,0) |
| 2 | (2,0) |
| 3 | (2,1) |
| 4 | (2,2) |
| 5 | (1,2) = E |

The answer is 5. (0,1) is a dead end: its other neighbours are walls. BFS spent one step there and lost nothing.

**If you mark cells when you take them** and not when you add them, open areas put the same cell in the queue several times. The answer stays right, but the queue can grow to the number of *edges* and not nodes. In some state graphs that is the difference between working and running out of memory.
## Critical thinking
? "Friends within 3 steps" is fast for most users but takes 30 seconds for some. Why, and what do you change?
One popular account within two steps pulls in millions of nodes. The cost depends on the sum of degrees in the frontier, not on the average. Options: skip expansion through accounts above a degree limit (they carry little meaning anyway), sample their edges, precompute for them, or set a budget and return partial results. State the product effect of each.
? You need the distance from every house to the nearest of 500 hospitals. How many BFS runs?
One. Put all 500 hospitals in the queue at distance 0. If you also need to know *which* hospital, carry its id. A beginner runs 500 searches, or worse, one per house. This is the multi-source trick, and it also works for Dijkstra.
? Is bidirectional search always better?
No. You need a known target, and edges you can follow backwards. If the backward side has a much larger branching factor, you gain little. The stop rule also needs care: with levels it is safe to stop at the first meeting in unit-cost graphs, but with costs the first meeting is *not* always the best path.
? BFS on a puzzle needs 200 GB. What are your options?
Store visited states as bits by ranking each state to a number. Keep only the last two levels, if the moves are reversible (a new state can only repeat in the current or the previous level). Keep the frontier on disk and remove duplicates by sorting. Or use iterative deepening: DFS with growing limits, which costs a constant factor more time and almost no memory.
## FAQ
? Can BFS be recursive?
It is possible but unnatural. The order comes from a queue, not from the call stack.
? How do I know the level while I process?
Store the distance with each node, or process the queue in rounds of `len(queue)`.
? Does BFS work on directed graphs?
Yes. It follows edges in their direction.
=== dfs
title: Depth-first search
short: DFS
kind: Algorithm
summary: Follow one path to its end, step back, and try the next. It reveals the structure of a graph.
viz: dfs
use: Cycles, ordering and connected parts; Bridges and weak points in a network; Trying all choices with undo
avoid: Fewest steps: use BFS; Very deep graphs with plain recursion
remember: White, grey, black; An edge to a grey node is a cycle; Intervals of enter and leave times nest like brackets
problems: Number of islands
take: graphs:0,2,3
## Concept
DFS goes from a node to an unvisited neighbour as long as it can. When there is none, it goes back. Each node has two moments: **enter** and **leave**.

These times are the real product. The interval [enter, leave] of a child lies fully inside that of its parent. Intervals of unrelated nodes do not overlap. From this you can read ancestors, cycles, orders and components.
## Under the hood
### Four kinds of edges
When DFS looks at an edge u → v in a directed graph:

| Kind | v's colour | Meaning |
|---|---|---|
| Tree | White | DFS goes this way |
| Back | Grey | v is an ancestor: a **cycle** |
| Forward | Black, entered after u | v is a descendant, reached earlier |
| Cross | Black, entered before u | v is in a finished part |

In an undirected graph only tree and back edges exist. This is a strong fact: a non-tree edge always connects a node with its *ancestor*.

### Low-link values: bridges and weak points
Let `low[v]` be the smallest enter time that v's subtree can reach using at most one back edge.

- The tree edge u-v is a **bridge** if `low[v] > enter[u]`: nothing below v can get around this edge.
- A node u (not the root) is an **articulation point** if some child v has `low[v] >= enter[u]`. The root is one if it has two or more DFS children.

One DFS finds all single points of failure in a network, in O(V + E). The simple method removes each edge and searches again: O(E x (V + E)).

### Recursion against your own stack
A stack that simply holds nodes does not give true DFS order or leave times. Keep *(node, iterator over its neighbours)* on the stack. This is exactly what a call frame holds.

### Iterative deepening
Run DFS with depth limits 1, 2, 3, .... It finds the shortest solution like BFS, with the memory of DFS. Repeating the upper levels costs little: with b = 10, only about 11% more nodes.
## Correctness
**White path theorem:** v becomes a descendant of u if and only if, when u is entered, there is a path from u to v made only of white nodes.

**Cycle check:** a directed graph has a cycle if and only if DFS finds an edge to a grey node.

- *An edge to grey means cycle:* the grey node is an ancestor on the current path, so path plus edge closes a loop.
- *A cycle means an edge to grey:* let v be the first node of the cycle to be entered, and u the one before it on the cycle. All others are white, so u becomes a descendant of v. When the edge u → v is looked at, v is still grey.
## Code
True iterative DFS with times, and bridges with low-link values.
```python
def dfs_times(graph, nodes):                 # graph[u] = list of neighbours
    enter, leave, back_edges, t = {}, {}, [], 0
    for root in nodes:
        if root in enter:
            continue
        enter[root], t = t, t + 1
        stack = [(root, iter(graph.get(root, ())))]
        while stack:
            u, it = stack[-1]
            for v in it:
                if v not in enter:
                    enter[v], t = t, t + 1
                    stack.append((v, iter(graph.get(v, ()))))
                    break
                if v not in leave:           # grey: v is on the current path
                    back_edges.append((u, v))
            else:                            # no neighbour left
                leave[u], t = t, t + 1
                stack.pop()
    return enter, leave, back_edges

def bridges(n, edges):                       # undirected
    graph = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        graph[u].append((v, i))
        graph[v].append((u, i))
    enter, low, found = [None] * n, [0] * n, []

    def visit(u, used, t):
        enter[u] = low[u] = t
        t += 1
        for v, i in graph[u]:
            if i == used:                    # by edge id: parallel edges are safe
                continue
            if enter[v] is None:
                t = visit(v, i, t)
                low[u] = min(low[u], low[v])
                if low[v] > enter[u]:
                    found.append(edges[i])
            else:
                low[u] = min(low[u], enter[v])
        return t

    t = 0
    for u in range(n):
        if enter[u] is None:
            t = visit(u, -1, t)
    return found
```
## Problem
"Which single cable, if cut, splits our network?" "Is there a circular import?" "In which order can I delete these resources?" These are questions about structure, not distance. BFS knows how far things are, but not how they contain each other.
## Why
| Question | Why DFS |
|---|---|
| Directed cycle | Grey nodes are the current path |
| Dependency order | Reverse of the leave order |
| Is a above b in this tree? | Compare intervals in O(1) |
| Bridges, weak points | Low-link values |
| All solutions of a puzzle | Undo when stepping back |
| Memory in wide graphs | Only one path plus open iterators |
## Pros and cons
+ Linear time, and one pass answers many structure questions
+ Little memory on wide, shallow graphs
+ Short recursive code
- The first path found is not the shortest
- Recursion can overflow on deep graphs, such as a grid with a million cells
- Hard to run in parallel, because the order itself is sequential
- An infinite branch traps it, unless you limit the depth
## Worked example
**Edges: A→B, B→C, C→A, B→D, A→D.** Start at A.

| Time | Event |
|---|---|
| 0 | enter A |
| 1 | enter B |
| 2 | enter C. Edge C→A: A is grey, so **back edge, cycle A→B→C→A** |
| 3 | leave C |
| 4 | enter D |
| 5 | leave D |
| 6 | leave B |
| 7 | A→D: D is black and was entered after A, so a forward edge. Leave A |

Intervals: A [0,7], B [1,6], C [2,3], D [4,5]. D is inside B and A, so both are ancestors. C and D do not overlap, so they are unrelated.
## Critical thinking
? DFS on a 5,000 x 5,000 grid crashes with a stack overflow, but works on 1,000 x 1,000. Is a bigger stack the fix?
It only moves the limit. A snake-shaped region can have 25 million cells on one path. For "count regions" the order does not matter, so use a simple stack of cells or BFS, or union-find row by row, which needs only two rows in memory. Choose the method that does not depend on depth.
? Why is the back edge check with one "visited" set right for undirected graphs, but wrong for directed ones?
In an undirected graph, every visited neighbour (apart from the edge you came by) is an ancestor or a descendant, so it closes a loop. In a directed graph, a visited node may be finished (black) and simply shared: A→B, A→C, B→D, C→D has no cycle, but D is seen twice. Only grey means cycle.
? A garbage collector must mark live objects while the program is changing pointers. How do the three colours help?
White is not seen, grey is seen but not scanned, black is done. An object is lost only if a black object gets a pointer to a white one *and* all grey paths to it are removed. So the collector adds a write barrier that prevents one of the two, for example by turning the target grey. This is the tri-colour invariant, used by Go's collector. The textbook algorithm became a concurrency proof.
? Your DFS finds that service X is an articulation point. What do you actually recommend?
Check if the graph is the right one: does it contain only hard dependencies, or also optional ones? Then compare options: remove the dependency, add a second path, or make X highly redundant itself. The algorithm finds the topology risk, but not the probability or impact. Order the findings by the size of what is cut off.
## FAQ
? Preorder, inorder, postorder: are they DFS?
Yes. They differ only in *when* the node is handled: on entering, between children, or on leaving.
? Is iterative DFS with a simple stack the same?
It visits everything once, but the order can differ, and you do not get leave times. For reachability it is fine.
? What is a DFS forest?
The set of DFS trees when you start again from every unvisited node.
=== topo
kind: Algorithm
viz: topo
## Under the hood
### Two algorithms, two strengths
**Kahn** counts incoming edges and repeatedly takes a node with zero. It gives layers for free, detects cycles by counting, and with a heap gives the smallest order alphabetically. **DFS** outputs nodes in reverse leave order. It suits dependencies that are found while you go, such as imports.

### Critical path
In a DAG, process nodes in order and compute `finish[v] = time[v] + max(finish[u])` over its dependencies. The largest finish time is the shortest possible project time with unlimited workers. Nodes with zero *slack* form the critical path: only they are worth speeding up.

With p workers, scheduling with dependencies is NP-hard. **List scheduling** (whenever a worker is free, give it any ready task) is at most 2 - 1/p times worse than the best (Graham). Two lower bounds help you to judge a schedule: total work / p, and the critical path.

### Incremental order
Build systems and spreadsheets add edges one by one. Recomputing everything costs O(V + E) each time. Incremental algorithms (Pearce-Kelly) keep an order and, when a new edge u → v breaks it, repair only the nodes between v and u in that order.

### Counting orders
Finding one order is linear. Counting *all* orders is #P-complete. For up to about 20 nodes, use a bitmask DP over finished sets.
## Correctness
**A DAG always has a node without incoming edges.** If not, walk backwards along incoming edges forever. With a finite number of nodes, one repeats, which is a cycle.

**Kahn:** remove such a node. The rest is still a DAG, so repeat. Each node is output only after all its predecessors, because its counter reaches zero only then. If nodes remain, each has an unfinished predecessor, so they contain a cycle or depend on one.

**DFS:** for each edge u → v, v leaves before u. If v is white when seen, it becomes a descendant. If black, it has already left. It cannot be grey, since that would be a cycle. So the reversed leave order puts u first.
## Code
Order with a clear report of the cycle, and layers for parallel work.
```python
def topo_or_cycle(graph):                    # graph[u] = nodes that come after u
    state, order, path = {}, [], []          # 1 = on the path, 2 = finished

    def visit(u):
        state[u] = 1
        path.append(u)
        for v in graph.get(u, ()):
            if state.get(v) == 1:
                return path[path.index(v):] + [v]
            if v not in state:
                cycle = visit(v)
                if cycle:
                    return cycle
        path.pop()
        state[u] = 2
        order.append(u)

    for u in list(graph):
        if u not in state:
            cycle = visit(u)
            if cycle:
                return None, cycle
    return order[::-1], None

def layers(graph):                           # tasks in one layer can run together
    waiting = {u: 0 for u in graph}
    for u in graph:
        for v in graph[u]:
            waiting[v] = waiting.get(v, 0) + 1
    layer, out = sorted(u for u in waiting if waiting[u] == 0), []
    while layer:
        out.append(layer)
        ready = []
        for u in layer:
            for v in graph.get(u, ()):
                waiting[v] -= 1
                if waiting[v] == 0:
                    ready.append(v)
        layer = sorted(ready)
    return out
```
## Why
| Need | Method |
|---|---|
| One valid order | Kahn or DFS |
| Parallel stages | Kahn by layers |
| Show the cycle to a user | DFS with the path |
| Longest or shortest path in a DAG | DP in topological order, O(V + E) |
| Graph may have cycles | Strongly connected components first |
| Edges added all the time | Incremental order |
## Worked example
**Tasks (days): A 3, B 2, C 4, D 1. C needs A and B. D needs B.**

| Task | Starts | Ends | Latest end without delay | Slack |
|---|---|---|---|---|
| A | 0 | 3 | 3 | 0 |
| B | 0 | 2 | 3 | 1 |
| C | 3 | 7 | 7 | 0 |
| D | 2 | 3 | 7 | 4 |

The project needs 7 days, and the critical path is A, C. Making D faster changes nothing. If B takes 2 days longer, the project is 1 day late: its slack is only 1. After every improvement compute the path again, because it can move.
## Critical thinking
? Your build has 10,000 targets and takes 40 minutes on 8 workers. Would 64 workers help?
Compute the two bounds. If the critical path is 35 minutes, no number of workers helps: you must cut the chain, for example by splitting a large library that everything waits for. If the total work is 320 minutes and the longest chain is 6, then 64 workers could give about 6 to 11 minutes. Measure the chain before you buy machines.
? A deploy system uses layers: all tasks in layer 1, then layer 2. Why is this slower than needed?
Each layer waits for its slowest task, although some tasks in the next layer do not depend on it. Start each task when its own counter reaches zero. Layers are good for explanation and for database migrations with clear stages, but event-driven scheduling is never slower with enough workers.
? Two teams add a dependency at the same time and together create a cycle. Each check passed. How do you prevent it?
Each check saw a graph without the other change. The check and the write must be atomic on the same version: serialise changes, or use a version number and check again on conflict. A merge queue in source control does exactly this. In general, an invariant over the *whole* graph cannot be protected by independent local checks.
? Dependencies contain a real cycle that nobody can remove this quarter. How can you still deploy safely?
Treat the cycle as one unit (its strongly connected component), and order the units, which always works. Inside the unit, deploy backward-compatible versions in two phases: first accept both old and new formats, then switch. Record the cycle and stop it from growing with a build rule.
## FAQ
? Is the order unique?
Only if each neighbouring pair in the order has an edge, that is, when there is a path through all nodes.
? Does it work for undirected graphs?
No. Without direction there is no "before".
? Can I just sort with a comparison function?
No. "u before v" is known only for some pairs, so it is a partial order. Comparison sorts need a full, transitive order.
=== scc
title: Strongly connected components
short: Components (SCC)
kind: Algorithm
summary: Find groups where everyone can reach everyone else, and turn any graph into a simple DAG.
viz: scc
use: Circular dependencies between modules; Solving 2-SAT; Preparing a graph with cycles for DAG algorithms
avoid: Undirected graphs: use union-find or BFS
remember: Every graph is a DAG of components; Tarjan uses one DFS, Kosaraju two; Tarjan gives components in reverse topological order
## Concept
In a directed graph, u and v are *strongly connected* if there is a path from u to v **and** from v to u. This splits the nodes into groups. Each node is in exactly one group.

If you draw each group as one node, the result (the **condensation**) has no cycles. If it had one, the groups on it could all reach each other and would be one group. So any directed graph is a DAG of components. This is why SCC is usually a *first step*: afterwards, all DAG tools work.
## Under the hood
### Kosaraju: two passes
1. DFS on the graph. Note the order in which nodes *leave*.
2. Reverse all edges. Take nodes from the latest leave to the earliest. Each DFS in the reversed graph collects exactly one component.

Why it works: the component with the latest leave time is a *source* in the condensation. In the reversed graph a source becomes a sink, so the search cannot escape from it.

### Tarjan: one pass
Keep nodes on a stack until their component is complete. `low[v]` is the smallest enter time reachable from v's subtree through nodes still on the stack. If `low[v] == enter[v]`, v is the first node of its component. Pop the stack down to v: that is the component.

Tarjan needs no reversed graph, so it has better memory use. Its components come out in **reverse topological order**, which is exactly the order in which you want to compute DP on the condensation.

### 2-SAT
Each rule "a or b" means "not a → b" and "not b → a". Build this graph with 2 nodes per variable. The rules are impossible if and only if some x and "not x" are in the same component. If possible, give each variable the value whose component comes *later* in topological order. This solves in linear time a problem whose 3-literal version is NP-complete.
## Correctness
**Tarjan's key claim:** v is the first entered node (the root) of its component exactly when `low[v] == enter[v]`.

- If v is not the root, the root r was entered earlier, is still on the stack, and v can reach it. So some edge leaves v's subtree to a node on the stack with a smaller time, and low[v] < enter[v].
- If v is the root, an edge from its subtree to an earlier node w on the stack would mean that w can reach v (all nodes on the stack can reach the current path) and v can reach w. Then w would be in the component and entered earlier: a contradiction.

Nodes that remain above v on the stack cannot belong to an earlier root, and other complete components have already been popped. So the popped set is exactly the component.
## Code
Tarjan without recursion, and a 2-SAT solver built on it.
```python
def components(n, graph):                    # graph[u] = list of targets
    enter, low, on_stack = [None] * n, [0] * n, [False] * n
    stack, result, t = [], [], 0
    for root in range(n):
        if enter[root] is not None:
            continue
        work = [(root, 0)]
        while work:
            u, i = work.pop()
            if i == 0:
                enter[u] = low[u] = t
                t += 1
                stack.append(u)
                on_stack[u] = True
            else:                            # we came back from child i - 1
                low[u] = min(low[u], low[graph[u][i - 1]])
            while i < len(graph[u]):
                v = graph[u][i]
                i += 1
                if enter[v] is None:
                    work.append((u, i))
                    work.append((v, 0))
                    break
                if on_stack[v]:
                    low[u] = min(low[u], enter[v])
            else:
                if low[u] == enter[u]:
                    group = []
                    while True:
                        v = stack.pop()
                        on_stack[v] = False
                        group.append(v)
                        if v == u:
                            break
                    result.append(group)
    return result                            # reverse topological order

def two_sat(n, clauses):                     # literal x, or ~x for "not x"
    node = lambda lit: 2 * lit if lit >= 0 else 2 * ~lit + 1
    graph = [[] for _ in range(2 * n)]
    for a, b in clauses:                     # a or b
        graph[node(a) ^ 1].append(node(b))
        graph[node(b) ^ 1].append(node(a))
    where = [0] * (2 * n)
    for i, group in enumerate(components(2 * n, graph)):
        for v in group:
            where[v] = i
    if any(where[2 * x] == where[2 * x + 1] for x in range(n)):
        return None
    return [where[2 * x] < where[2 * x + 1] for x in range(n)]
```
## Problem
Topological sort only says "there is a cycle". With 3,000 modules you need more: *which* modules are tied together, how many such knots exist, and in what order can the rest be built? Checking each pair for mutual reachability needs V searches: O(V x (V + E)). SCC answers it in O(V + E).
## Why
| Question | Tool |
|---|---|
| Is there any cycle? | DFS colours or Kahn |
| Which nodes are in cycles together? | SCC |
| Connected parts, no directions | Union-find or BFS |
| Fewest edges to make all reachable from all | SCC: max(sources, sinks) of the condensation, if it has more than one node |
| Yes/no choices with pair rules | 2-SAT |
| Reachability on a cyclic graph | SCC, then DP on the DAG |
## Pros and cons
+ Linear time, one pass
+ Makes every directed graph usable for DAG methods
+ Gives a precise list of circular groups
- Low-link code is easy to get wrong
- Recursive versions overflow on long chains
- One added edge can join many components, so updates are hard
- Sequential by nature: large distributed graphs need other methods (forward-backward search)
## Worked example
**Edges: 0→1, 1→2, 2→0, 2→3, 3→4, 4→3.** Tarjan from 0.

| Event | low values | Stack |
|---|---|---|
| Enter 0, 1, 2 (times 0, 1, 2) | 0, 1, 2 | 0 1 2 |
| 2→0 is on the stack | low[2] = 0 | 0 1 2 |
| Enter 3, 4 (times 3, 4) | 3, 4 | 0 1 2 3 4 |
| 4→3 is on the stack | low[4] = 3 | 0 1 2 3 4 |
| Back at 3: low = enter = 3 | pop **{3, 4}** | 0 1 2 |
| Back at 1: low[1] = 0. Back at 0: low = enter = 0 | pop **{0, 1, 2}** | empty |

{3, 4} comes out first, because it is at the end of the condensation: {0,1,2} → {3,4}.
## Critical thinking
? You find a component of 400 modules in a code base of 3,000. What do you do with this result?
The 400 modules must be built and tested together, so each small change costs a large rebuild. Look for the few edges whose removal splits the component best: often a "utils" or "types" module that imports upward. Finding the minimum set of edges to remove is NP-hard, so test each edge that connects two layers and measure the largest component after removing it. Then add a build check so that it cannot grow back.
? Why can you not find SCCs with union-find?
Union-find treats connections as going both ways. It would join u and v for a single one-way edge. Mutual reachability depends on paths in both directions, which union-find cannot represent.
? How would you find SCCs in a graph with 100 billion edges across machines?
DFS order is sequential, so Tarjan does not scale. Pick a node, run forward and backward BFS in parallel, and intersect: that is its component. The rest splits into three independent parts. Real graphs have one giant component, so the first round removes most nodes. First trim nodes without incoming or outgoing edges, because each is its own component.
? A permission system says: role A includes B, B includes C, C includes A. Is this an error?
Logically all three grant the same rights, so the cycle is harmless in theory, but it is almost surely a mistake, and a naive recursive check will never end. Collapse the SCC to evaluate safely, and warn the administrator. Security code should *compute* safely on bad data and also report it.
## FAQ
? Can a component have one node?
Yes. A node that is on no cycle is its own component.
? Tarjan or Kosaraju in an interview?
Kosaraju is easier to remember and prove. Tarjan is one pass. Name both, and write the one you can write without errors.
? What is the difference from connected components?
Connected components ignore direction. A chain A→B→C is one connected component, but three strong ones.
=== paths
title: Dijkstra's algorithm
short: Dijkstra
kind: Algorithm
viz: dijkstra
summary: The cheapest route from one place to all others, when no step has a negative cost.
problems: Cheapest route to all nodes
drop: 2
## Under the hood
### Cost depends on the heap
Dijkstra does V pops and up to E improvements.

| Priority queue | Total | Best for |
|---|---|---|
| Unsorted array | O(V^2) | Dense graphs, E near V^2 |
| Binary heap | O((V + E) log V) | Most sparse graphs |
| Fibonacci heap | O(E + V log V) | Theory. Rarely faster in practice |
| Buckets (Dial) | O(E + V x C) | Integer costs up to a small C |

With "lazy" deletion the heap may hold E entries. Since log E <= 2 log V, the bound is the same.

### Making it fast for maps
A route across a continent makes plain Dijkstra visit tens of millions of nodes. Improvements, from simple to advanced:

- **Stop** when the target is taken.
- **Bidirectional:** two searches that meet. Stop when the two smallest open keys add up to at least the best meeting found, *not* at the first meeting.
- **A\*:** add an estimate of the remaining distance.
- **Contraction hierarchies:** in advance, remove nodes in order of importance and add shortcut edges that keep distances. A query then only goes "up" from both ends and visits some hundreds of nodes.
- **Hub labels:** store for each node a small list of important nodes with distances. A query intersects two lists, in microseconds, with much more memory.

### Other meanings of "cost"
Dijkstra works for any cost where extending a path never makes it *better*. For the widest path (largest minimum capacity) use max-min. For the most reliable path multiply probabilities (each <= 1). The condition is what matters, not addition.
## Correctness
**Claim:** when node u is taken from the heap, dist[u] is final.

Suppose not, and let u be the first wrong one. There is a cheaper path P to u. P starts inside the finished set and must leave it. Let y be the first node on P outside the set, and x the one before it. x is finished and correct, and its edges were relaxed, so dist[y] is already the true cost of P up to y. The rest of P costs at least 0. So dist[y] <= cost(P) < dist[u]. But then the heap would have given y before u: a contradiction.

The step "the rest of P costs at least 0" is the only place that needs non-negative edges, and it shows exactly why negative ones break it.
## Code
Path reconstruction, early stop, and a state with a limit.
```python
import heapq

def route(graph, start, goal):               # graph[u] = [(v, cost)]
    dist, parent, heap = {start: 0}, {}, [(0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                         # an old, worse entry
        if u == goal:                        # final only when it is taken
            path = [u]
            while u != start:
                u = parent[u]
                path.append(u)
            return d, path[::-1]
        for v, w in graph.get(u, ()):
            if d + w < dist.get(v, float("inf")):
                dist[v], parent[v] = d + w, u
                heapq.heappush(heap, (d + w, v))
    return None

def route_with_fuel(graph, start, goal, tank, price):
    """Cheapest trip. A road uses fuel equal to its length. State = (city, fuel)."""
    dist, heap = {(start, 0): 0}, [(0, start, 0)]
    while heap:
        cost, city, fuel = heapq.heappop(heap)
        if city == goal:
            return cost
        if cost > dist[city, fuel]:
            continue
        moves = [(cost + price[city], city, fuel + 1)] if fuel < tank else []
        moves += [(cost, v, fuel - w) for v, w in graph.get(city, ()) if w <= fuel]
        for c, v, f in moves:
            if c < dist.get((v, f), float("inf")):
                dist[v, f] = c
                heapq.heappush(heap, (c, v, f))
    return None
```
## Why
| Edges | Use |
|---|---|
| All equal | BFS |
| 0 or 1 | 0-1 BFS |
| Not negative | Dijkstra |
| Not negative, one target, good estimate | A* |
| Negative possible | Bellman-Ford |
| No cycles | Topological order, any costs |
| All pairs, V <= 500 | Floyd-Warshall |
## Worked example
**Edges: S→A 4, S→B 1, B→A 2, A→T 1, B→T 6.** Start S.

| Taken | Cost | Improvements | Heap after |
|---|---|---|---|
| S | 0 | A = 4, B = 1 | B1, A4 |
| B | 1 | A = 3, T = 7 | A3, A4, T7 |
| A | 3 | T = 4 | A4, T4, T7 |
| A (old, 4) | - | Skipped, because 4 > 3 | T4, T7 |
| T | 4 | Done | T7 |

T was first *seen* with cost 7. If we had stopped then, the answer would be wrong. The path is S, B, A, T with cost 4.
## Critical thinking
? Tolls can be negative for some roads because the city pays you to use them. Your team adds a constant to all edges to remove the negatives. Review this.
It changes the problem: a path with 5 edges gets 5 times the constant, one with 2 edges gets 2 times. The cheapest path may change. Correct options: Bellman-Ford, or Johnson's method, which shifts each edge by h(u) - h(v). Then every path between two fixed points shifts by the *same* amount, so the order of paths is kept.
? The navigation app must include live traffic, but contraction hierarchies need minutes of preparation. What do you design?
Split the preparation in two: a part that depends only on the road network and not on costs, and a fast *customisation* step that recomputes shortcut costs in seconds when traffic changes. This is the idea of customizable route planning. For very recent local events, apply corrections near the route. And note that costs depend on the arrival time, so the later parts of the trip need predictions, not current values.
? Users complain that the "best" route saves 10 seconds but uses 8 small streets. Is the algorithm wrong?
The algorithm is right and the cost function is wrong. Add costs for turns, narrow roads and uncertainty. Turn costs need edges, not nodes, as states, because the cost depends on the pair of roads. In most real routing work, the model matters more than the search.
? With all-integer costs from 1 to 20 and 50 million edges, can you avoid the heap?
Yes. Dial's algorithm uses 21 buckets in a circle, because all open distances lie within 20 of the current one. Push and pop become O(1). This gives O(V + E + largest distance). It is a good example of using the *range* of the data, as counting sort does.
## FAQ
? Can Dijkstra handle cycles?
Yes. Going around a cycle never makes a path cheaper when costs are not negative.
? Is Dijkstra greedy or dynamic programming?
Both views are valid. It takes the smallest known cost (greedy) and builds on optimal parts (DP).
? Why do my heap entries fail to compare?
In Python, equal costs compare the next item in the tuple. Add a counter or use comparable node ids.

## Concept
Keep the best known cost to every node: 0 for the start, unknown for the others. Then repeat:

1. Take the unfinished node with the **smallest** known cost. A min-heap finds it.
2. Its cost is now **final**.
3. Look at each of its edges. If going through this node is cheaper than the best known cost of the neighbour, write down the lower cost and put the neighbour in the heap. This step is called *relaxing* the edge.

Why is the cost final in step 2? Any other route must leave the finished area through some other unfinished node. That node already costs at least as much, and more edges cannot make the route cheaper. This needs one condition: **no edge has a negative cost**.

## Pros and cons
+ One run finds the cheapest cost to *every* node, and it can stop early at a target
+ Fast: O((V + E) log V) with a normal heap, so millions of edges take seconds
+ Works while the graph is being discovered. You need only a function that gives the neighbours
- Wrong answers with negative edges, and no warning
- It spreads in all directions. For one far target, A* or a search from both ends opens fewer nodes
- Hard to split over many threads or machines, because the order of the heap is global

=== astar
title: A* search
short: A* search
kind: Algorithm
summary: Dijkstra with a sense of direction. An honest guess of the remaining distance avoids useless work.
viz: astar
use: One known target; Maps, games, robots and puzzles; You can estimate the remaining distance
avoid: You need the distance to all nodes; No useful estimate exists
remember: Never overestimate, and the answer is optimal; A better guess means fewer nodes; With a guess of zero it is Dijkstra
take: paths:2
## Concept
Dijkstra grows a circle around the start, also in the wrong direction. A* sorts the open nodes by **f = g + h**:

- **g(n):** the real cost from the start to n.
- **h(n):** an estimate of the cost from n to the goal.

If h is always 0, this is Dijkstra. If h were perfect, A* would walk straight along a best path.
## Under the hood
### Two properties of h
- **Admissible:** h(n) never exceeds the true remaining cost. Then the answer is optimal, if nodes may be opened again when a better g is found.
- **Consistent:** h(u) <= cost(u, v) + h(v) for each edge, and h(goal) = 0. This is the triangle inequality. It implies admissible, and each node is then final when it is first taken.

### A* is Dijkstra on changed edges
Define new costs w'(u, v) = w(u, v) - h(u) + h(v). Consistency says exactly that w' >= 0. Every path from s to t changes by the same amount, h(t) - h(s). So Dijkstra with w' finds the same best path. This gives a full proof of A* in three lines, and shows the link to Johnson's method.

### Where do good estimates come from?
Remove a rule from the problem. The exact cost in the easier problem is an admissible estimate for the real one.

| Problem | Relaxed rule | Estimate |
|---|---|---|
| Grid, 4 directions | Ignore walls | Manhattan distance |
| Grid, 8 directions | Ignore walls | Octile distance |
| Roads | Fly straight at top speed | Distance / highest speed |
| Sliding puzzle | Tiles pass through each other | Sum of Manhattan distances |
| Rubik's cube | Solve only the corners | Pattern database lookup |

The maximum of several admissible estimates is admissible and at least as good as each.

### Memory is the real limit
A* keeps all open and closed nodes. **IDA\*** repeats depth-first searches with a growing limit on f, and uses memory only for the path. It solved random Rubik's cubes optimally with pattern databases. **Weighted A\*** uses f = g + W x h with W > 1: much faster, and the cost is at most W times the best (for admissible h).
## Correctness
**Optimal with admissible h (nodes can be reopened).** Suppose A* is about to return a goal with cost C > C*, the best. On a best path, some node n is still open with its true g. Then f(n) = g(n) + h(n) <= C*, because h does not overestimate. So f(n) < C = f(goal), and A* would have taken n first: a contradiction.

**Work:** A* must open every node with f < C* (for consistent h). So any algorithm with the same estimate and guarantee must do about the same work. Only a better h reduces it.
## Code
```python
import heapq

def a_star(neighbours, start, goal, estimate):   # neighbours(n) gives (node, cost)
    g, parent = {start: 0}, {}
    heap, opened = [(estimate(start), 0, start)], 0
    while heap:
        f, cost, node = heapq.heappop(heap)
        if cost > g[node]:
            continue
        opened += 1
        if node == goal:
            path = [node]
            while node in parent:
                node = parent[node]
                path.append(node)
            return cost, path[::-1], opened
        for nxt, step in neighbours(node):
            new = cost + step
            if new < g.get(nxt, float("inf")):   # also reopens a node
                g[nxt], parent[nxt] = new, node
                heapq.heappush(heap, (new + estimate(nxt), new, nxt))
    return None

def grid_neighbours(grid):
    def near(cell):
        r, c = cell
        for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= a < len(grid) and 0 <= b < len(grid[0]) and grid[a][b] != "#":
                yield (a, b), 1
    return near
```
## Problem
A game must find a path for 200 characters in every frame of 16 ms. On an open map of 1,000 x 1,000 cells, Dijkstra to a target 300 cells away opens up to about 180,000 cells. Most lie behind the character. A* with the Manhattan estimate and good tie-breaking opens only a small part.
## Why
| | BFS | Dijkstra | Greedy best-first (h only) | A* |
|---|---|---|---|---|
| Optimal | Equal costs only | Yes | No | Yes, if h is admissible |
| Uses the target | No | Only to stop | Yes | Yes |
| Nodes opened | Many | Many | Few | Fewer than Dijkstra or equal |
| All targets at once | Yes | Yes | No | No |
## Pros and cons
+ Optimal, and opens the fewest nodes possible for its estimate
+ You can trade quality for speed with one number
+ Easy to change from Dijkstra: one extra term
- Needs an estimate that suits the problem
- Memory grows with all nodes seen
- An overestimate gives wrong results without a warning
- Ties on open grids can still open large areas
## Worked example
**Grid, S at (0,0), goal at (0,3), wall at (0,2). Rows 0 and 1.** h is the Manhattan distance.

| Taken | g | h | f | Adds |
|---|---|---|---|---|
| (0,0) | 0 | 3 | 3 | (0,1) f=3, (1,0) f=5 |
| (0,1) | 1 | 2 | 3 | (1,1) f=2+3=5 |
| (1,0) or (1,1), a tie at 5 | | | 5 | |
| (1,1) | 2 | 3 | 5 | (1,2) f=3+2=5 |
| (1,2) | 3 | 2 | 5 | (1,3) f=4+1=5 |
| (1,3) | 4 | 1 | 5 | (0,3) f=5+0=5 |
| (0,3) | 5 | 0 | 5 | done |

If ties prefer the larger g, (1,0) is never opened. Tie-breaking changes speed a lot, but never the result.
## Critical thinking
? A developer multiplies h by 1.2 "for speed", and says that nothing changed in the tests. Would you approve it?
It may be fine, if it is a decision and not an accident. The guarantee becomes "at most 20% worse than the best". For game characters nobody will notice. For delivery routes 20% matters. Ask for a named parameter, a measurement of the real loss (often much smaller), and a test that checks the bound.
? The estimate for roads is straight distance / 130 km/h. It is admissible, yet A* is hardly faster than Dijkstra. Why?
Most roads are slower, so h is far too low, and f rises along every path. A weak estimate is safe but gives little direction. Better: landmarks (ALT). Precompute exact distances to about 16 landmark nodes and use the triangle inequality: h(n) = max over landmarks of |d(goal, L) - d(n, L)| for undirected graphs.
? Your estimate is admissible but not consistent, and you never reopen closed nodes. What happens?
The result can be wrong. A node may be closed with a g that is too large, because an inconsistent h hid the better way, and the improvement is then ignored. Either reopen nodes, or make h consistent, or use *pathmax*. Most estimates from relaxed problems are consistent, but the maximum or a hand-made mix of estimates must be checked.
? The map changes while the robot is moving. Do you run A* again each time?
For small maps, yes, it is simple. For large maps, incremental methods (D* Lite) search from the goal to the robot and repair only the changed part. Also consider planning at two levels: a coarse route that is seldom replanned, and local avoidance many times per second.
## FAQ
? Manhattan or straight-line distance?
Manhattan for 4 directions. With diagonal moves it overestimates, so use octile distance.
? Can A* run on states that are not places?
Yes. Puzzles and planning problems are classic uses.
? Is a perfect estimate useful?
It would need the solution itself. Precomputed tables come close for parts of a puzzle.
=== bellman
title: Bellman-Ford
short: Bellman-Ford
kind: Algorithm
summary: Shortest paths that also work with negative costs, and that detect loops which make money forever.
viz: bellman
use: Negative edge costs; Limit on the number of edges; Finding arbitrage or other negative cycles
avoid: All costs are positive: Dijkstra is faster; Very large graphs
remember: V - 1 rounds over all edges; One more improvement means a negative cycle; Copy the array when the number of edges is limited
problems: Cheapest flight with at most k stops; Bellman-Ford with cycle check
## Concept
Dijkstra trusts that a taken node is final. A negative edge can break this trust. Bellman-Ford trusts nothing: it relaxes **every** edge, again and again.

After round k, dist[v] is at most the cost of the cheapest path with k edges or fewer. A path without repeated nodes has at most V - 1 edges. So V - 1 rounds are enough, if no negative cycle exists. If round V still improves something, there is one.
## Under the hood
### Stop early, or use a queue
If a round changes nothing, stop. On many real graphs this happens after a few rounds. **SPFA** keeps a queue of only those nodes whose distance changed. It is often fast, but its worst case is still O(V x E), and test authors know how to trigger it.

### Difference constraints
Rules such as `x - y <= c` ("task x starts at most c hours after y") become an edge y → x with cost c. Add a source with cost 0 to all nodes. Shortest distances are a valid solution. A negative cycle means that the rules contradict each other. This turns a scheduling question into a graph question.

### Johnson's algorithm
For all pairs on a sparse graph with negative edges: run Bellman-Ford once from an extra source to get h(v). Change each cost to w + h(u) - h(v), which is never negative. Then run Dijkstra from every node. Total O(V E log V), much better than V^3 when E is small.

### Distance-vector routing
Routers exchange their tables with neighbours. This is Bellman-Ford without a central clock. Good news travels fast, but when a link fails, two routers can each believe that the other still knows a way, and they count up slowly: *count to infinity*. RIP limits this with a maximum of 15 hops, and BGP sends the full path so that loops are visible.
## Correctness
**Induction on rounds.** Claim: after round k, dist[v] <= cost of every path from s to v with at most k edges. For k = 0 only s has cost 0. For k + 1: take such a path with last edge u → v. After round k, dist[u] is at most the cost of the first part. Round k + 1 relaxes u → v, so dist[v] is at most the full cost.

dist[v] is also always the cost of some real walk, or infinity. So after V - 1 rounds it is exact when no negative cycle can be reached.

**Negative cycle:** suppose no edge can be improved, so dist[v] <= dist[u] + w for all edges. Add these over a cycle. The dist values cancel, and 0 <= sum of w. So a negative cycle always leaves an edge that can be improved.
## Code
Return the cycle itself, and use it for currency arbitrage.
```python
from math import log

def negative_cycle(n, edges):                # edges (u, v, cost). None if clean
    dist, parent, last = [0] * n, [None] * n, None   # 0 = a source to all nodes
    for _ in range(n):
        last = None
        for u, v, w in edges:
            if dist[u] + w < dist[v] - 1e-12:
                dist[v], parent[v], last = dist[u] + w, u, v
        if last is None:
            return None
    for _ in range(n):                       # walk back until we are in the cycle
        last = parent[last]
    cycle, v = [last], parent[last]
    while v != last:
        cycle.append(v)
        v = parent[v]
    return cycle[::-1]

def arbitrage(rate):                         # rate[i][j]: 1 unit of i buys j
    n = len(rate)
    return negative_cycle(n, [(i, j, -log(rate[i][j]))
                              for i in range(n) for j in range(n) if i != j])

def schedule(n, rules):                      # rules (x, y, c): x - y <= c
    dist = [0] * n
    for _ in range(n):
        changed = False
        for x, y, c in rules:
            if dist[y] + c < dist[x]:
                dist[x], changed = dist[y] + c, True
        if not changed:
            return dist
    return None                              # the rules contradict each other
```
## Problem
Some steps give something back: a refund, energy from driving downhill, or profit from a trade. Dijkstra then returns wrong answers without any error. And with negative costs a new danger appears: a loop that gets cheaper on every round, so no shortest path exists at all. You need an algorithm that is correct with negatives and can say "there is no answer".
## Why
| Situation | Best |
|---|---|
| No negative edges | Dijkstra |
| DAG | One pass in topological order |
| Negative edges, one source | Bellman-Ford |
| At most k edges | Bellman-Ford with k rounds |
| All pairs, sparse, negatives | Johnson |
| All pairs, small or dense | Floyd-Warshall |
| Each node knows only its neighbours | Distance vector |
## Pros and cons
+ Correct with negative costs
+ Detects negative cycles and can return one
+ Very simple: one loop over a list of edges
+ Works in a distributed way
- O(V x E), too slow for large graphs
- In-place updates can use more edges than the round number, which is wrong for edge limits
- Slow to react to bad news in distributed use
- Floating point costs need a tolerance
## Worked example
**Edges in this order: A→B 4, A→C 5, C→B -3, B→D 2.** Start A.

| Round | B | C | D |
|---|---|---|---|
| 0 | - | - | - |
| 1 | 4, then 2 through C | 5 | 4 |
| 2 | 2 | 5 | 4 |

In round 1, C→B improves B to 2 before B→D is read, so D gets 4 at once. With the order reversed it would need three rounds. The result is the same.

**Dijkstra** would take B with cost 4 as final, before C with cost 5. With "no reopening", D would be 6: wrong.
## Critical thinking
? Your arbitrage finder reports a profitable currency loop. Why might you still lose money?
The prices are a snapshot, and they change before the third trade. Fees, limits on volume, and the difference between buy and sell prices reduce the gain. Put fees into the edge costs, require a minimum profit, and check the available volume along the loop. Rounding can also create false cycles, which is why the code uses a tolerance.
? With "at most k stops" your in-place version returns prices that are too low. Explain.
In one round, an update to B can be used immediately to improve D, so a path with two edges is built in one round. Without a limit this is a benefit. With a limit it breaks the claim "round k uses at most k edges". Read from a copy of the previous round.
? A scheduling tool says "no solution" for 500 rules. The user wants to know why. What do you show?
The negative cycle. It is a short chain of rules that contradict each other: "A before B, B before C, C at least 2 hours before A". This is a *proof* that a person can check. Algorithms that return a certificate are much more useful than ones that return only "no".
? A link fails and two routers send packets to each other in a loop. What are the fixes and their limits?
Split horizon: do not announce a route back to the neighbour you learned it from. It stops loops of two, but not of three. Limiting the distance ends the loop, but limits the network size. Sending the full path (BGP) removes loops, at the price of larger messages. Or use link-state routing, where everyone knows the map. Each fix buys correctness with more information.
## FAQ
? Can I add a constant to make all costs positive?
No. Paths with more edges get more added. Use Johnson's method.
? Does an undirected negative edge work?
No. You can go back and forth over it, which is a negative cycle.
? What is the longest path?
In a DAG, negate the costs. In a general graph, longest simple path is NP-hard.
=== floyd
title: Floyd-Warshall
short: Floyd-Warshall
kind: Algorithm
summary: The distance between every pair of nodes, with three short loops.
viz: floyd
use: All pairs, up to about 500 nodes; Dense graphs; Reachability between all pairs
avoid: Large sparse graphs; You need only one source
remember: The middle node k is the outer loop; Memory is V x V; A negative number on the diagonal means a negative cycle
## Concept
Let `d[i][j]` be the cheapest cost from i to j using only the first k nodes as *middle* stops. When node k is added, a best path either ignores k, or goes i → k → j. So:

`d[i][j] = min(d[i][j], d[i][k] + d[k][j])`

After all nodes were allowed, d holds the true distances. This is dynamic programming with "allowed middle nodes" as the stage.
## Under the hood
### The order of loops is the algorithm
k must be the outer loop. With k inside, d[i][j] is fixed before the parts d[i][k] and d[k][j] are complete. (Curiously, running the wrong order three times gives correct results, but that is not a reason to use it.)

### Why one matrix is enough
In stage k, row k and column k do not change: d[i][k] = min(d[i][k], d[i][k] + d[k][k]), and d[k][k] is 0 without negative cycles. So it is safe to overwrite in place.

### One pattern, many problems
Replace (min, +) by another pair of operations:

| Operations | Result |
|---|---|
| (min, +) | Shortest paths |
| (or, and) | Reachability (transitive closure) |
| (max, min) | Widest path: the best bottleneck |
| (min, max) | Minimax path: smallest largest edge |
| (+, x) with a star operation | Regular expression for an automaton (Kleene) |

### Making it fast
The inner loop is simple and suits SIMD. For reachability use bit rows: `if reach[i][k]: row[i] |= row[k]`, 64 pairs at a time: V^3 / 64. For large V, work in blocks that fit in cache. This changes no result and gives several times the speed.
## Correctness
**Invariant:** after stage k, d[i][j] is the smallest cost over all paths from i to j whose middle nodes are among nodes 0 to k.

Take a best such path without repeated nodes. If it avoids k, the value from the previous stage is right. If it uses k, it does so once. The parts i → k and k → j have middle nodes only below k, so by induction their costs are in the matrix. The minimum of the two cases is right.

**Negative cycle:** d[i][i] < 0 after the run if and only if i lies on a closed walk with negative cost.
## Code
Distances with path reconstruction, and reachability with bit rows.
```python
def all_pairs(n, edges):                     # directed (u, v, cost)
    INF = float("inf")
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    step = [[None] * n for _ in range(n)]    # first node after i on the way to j
    for u, v, w in edges:
        if w < d[u][v]:
            d[u][v], step[u][v] = w, v
    for k in range(n):                       # the middle node is the OUTER loop
        for i in range(n):
            if d[i][k] == INF:
                continue
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
                    step[i][j] = step[i][k]
    return d, step

def path(step, i, j):
    out = [i]
    while i != j:
        if step[i][j] is None:
            return None
        i = step[i][j]
        out.append(i)
    return out

def closure(n, edges):                       # row i has bit j if i reaches j
    row = [1 << i for i in range(n)]
    for u, v in edges:
        row[u] |= 1 << v
    for k in range(n):
        for i in range(n):
            if row[i] >> k & 1:
                row[i] |= row[k]
    return row
```
## Problem
A delivery company has 300 depots and wants a full price table between all pairs. Running a separate search per depot works, but with negative discounts Dijkstra is not allowed, and Bellman-Ford per depot on a dense graph costs V^4 = 8 billion steps. Floyd-Warshall needs 27 million.
## Why
| Method for all pairs | Time | Choose when |
|---|---|---|
| Floyd-Warshall | V^3 | V up to about 500 in an interview, a few thousand in fast code |
| Dijkstra from each node | V (V + E) log V | Sparse, no negatives |
| Johnson | V E log V | Sparse, negatives |
| BFS from each node | V (V + E) | All costs equal |
## Pros and cons
+ Five lines of code
+ Negative edges are fine, and negative cycles are found
+ Excellent for dense graphs: simple loops, good for SIMD
+ The same code gives reachability and bottleneck paths
- V^3 time: for 10,000 nodes that is 10^12 steps
- V^2 memory
- No early stop for a single pair
- Changing one edge to a *higher* cost needs a new run
## Worked example
**Nodes A, B, C. A→B 3, B→C 4, A→C 10, C→A 2.**

| | A→C | C→B | B→A |
|---|---|---|---|
| Direct only | 10 | - | - |
| Allow A | 10 | 2 + 3 = 5 | - |
| Allow B | 3 + 4 = 7 | 5 | - |
| Allow C | 7 | 5 | 4 + 2 = 6 |

After "allow B" the direct A→C price of 10 is replaced by 7. Each stage uses results of earlier ones: B→A needs B→C and C→A.
## Critical thinking
? A new road opens in the network. Must you run V^3 again?
No. For a new or cheaper edge u → v with cost w, update every pair once: d[i][j] = min(d[i][j], d[i][u] + w + d[v][j]). That is V^2. When an edge gets more expensive or closes, you do not know which pairs used it, so in general you must compute again. *Decrease is easy, increase is hard* is a common pattern in dynamic graph problems.
? Would you store a full distance table for 50,000 bus stops?
50,000^2 x 4 bytes = 10 GB, and V^3 = 1.25 x 10^14 steps. No. Compute routes on demand with prepared shortcuts, cache popular pairs, or compute the table only between about 1,000 main stations and search locally at both ends. Ask how many different pairs are really asked.
? Find the best place for one hospital: the town that minimises the largest distance to all other towns. How?
Compute all pairs, take the maximum of each row (the *eccentricity*), and choose the smallest. That is the centre of the graph. If the goal is the smallest *total* distance, use row sums. Talk about which goal is fair: the first protects the most remote town, the second the average person.
? Why does the result show a tiny negative number on the diagonal, although no negative cycle exists?
Rounding. With costs such as 0.1, going around a zero-cost cycle can sum to -2 x 10^-17. Use integers (cents) or treat values above a small negative tolerance as zero. Otherwise your code reports a cycle that does not exist.
## FAQ
? Does it work for undirected graphs?
Yes. Enter each edge in both directions. Negative edges are then not allowed.
? Which is faster for all pairs, this or repeated Dijkstra?
On sparse graphs repeated Dijkstra. On dense or small ones Floyd-Warshall, because of its simple loops.
? What about infinity plus a negative number?
In languages with integers, a large "infinity" can overflow or appear reachable. Check for infinity first.
=== unionfind
title: Union-find
short: Union-find
kind: Data structure
viz: dsu
problems: Union-find; Merge accounts
## Under the hood
### What O(alpha(n)) means
With union by size (or rank) *and* path compression, m operations on n items cost O(m x alpha(n)). alpha is the inverse Ackermann function. It is at most 4 for any n that can exist in our universe. Tarjan proved that you cannot reach a true constant per operation in this model. With only one of the two improvements, the bound is O(log n) per operation amortized.

### Path halving
Full compression needs two passes or recursion. **Halving** sets each second node's parent to its grandparent while you walk: one loop, no recursion, the same bound. It is the version to write.

### Variants
- **Weighted (or parity) union-find:** store for each node its difference to the parent. Then you can process facts such as "x is 5 heavier than y" and find contradictions. With differences modulo 2 it checks if a graph is bipartite while edges arrive.
- **Rollback:** use union by size *without* compression, and keep a stack of changes. Undo costs O(1). This allows "offline dynamic connectivity": edges that appear and disappear over time, with a segment tree over time.
- **Extra data per set:** size, minimum, maximum, or a list. Merge at the root.
- **Concurrent:** roots can be linked with compare-and-swap, always from the smaller id to the larger one, so no cycles can form.
## Correctness
**Union by size gives height <= log2 n.** A node's depth grows by one only when its tree is linked under another tree that is at least as large. So its tree at least doubles. This can happen at most log2 n times.

**Compression is safe:** it changes only parent links to *ancestors*, so each node keeps the same root. The answer to "same set?" never changes.

**Meaning:** a and b have the same root if and only if a chain of unions connects them. The structure therefore maintains exactly the transitive closure of the "joined" relation.
## Code
Union-find with differences, and one that can undo.
```python
class DiffUnion:                             # facts: value[b] - value[a] = d
    def __init__(self, n):
        self.parent, self.off = list(range(n)), [0] * n   # off = value - parent's value

    def find(self, x):                       # returns (root, value[x] - value[root])
        path = []
        while self.parent[x] != x:
            path.append(x)
            x = self.parent[x]
        total = 0
        for node in reversed(path):          # compress, nearest to the root first
            total += self.off[node]
            self.parent[node], self.off[node] = x, total
        return x, (total if path else 0)

    def add_fact(self, a, b, d):             # False if it contradicts earlier facts
        (ra, da), (rb, db) = self.find(a), self.find(b)
        if ra == rb:
            return db - da == d
        self.parent[rb], self.off[rb] = ra, da + d - db
        return True

    def difference(self, a, b):              # None if unknown
        (ra, da), (rb, db) = self.find(a), self.find(b)
        return db - da if ra == rb else None

class UndoUnion:
    def __init__(self, n):
        self.parent, self.size, self.log = list(range(n)), [1] * n, []

    def find(self, x):                       # no compression, still O(log n)
        while self.parent[x] != x:
            x = self.parent[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.log.append((a, b) if a != b else None)
        if a != b:
            self.parent[b] = a
            self.size[a] += self.size[b]

    def undo(self):
        last = self.log.pop()
        if last:
            a, b = last
            self.parent[b] = b
            self.size[a] -= self.size[b]
```
## Why
| Situation | Union-find | BFS or DFS |
|---|---|---|
| Edges arrive over time | O(alpha) each | O(V + E) for each question |
| Fixed graph, one question | Works | Simpler, also gives the path |
| Need the path itself | No | Yes |
| Edges are removed | No (offline with undo) | Search again |
| Directed graph | No | SCC |
## Worked example
**Facts: b is 3 more than a, c is 4 more than b, d is 1 more than c. Then: "d is 9 more than a?"**

1. union(a, b, 3): parent of b is a, offset 3.
2. union(b, c, 4): the root of b is a with offset 3. So c gets parent a with offset 3 + 4 = 7.
3. union(c, d, 1): d gets parent a with offset 8.
4. The new fact says 9, but the difference is 8 - 0 = 8. **Contradiction**, found in nearly constant time.

Ordinary union-find only knows "same group". The offsets add a coordinate system inside each group.
## Critical thinking
? Friend connections can also be removed. Users ask "are we connected?" all day. What do you propose?
Union-find cannot split. Options: rebuild once per hour and accept slightly old answers; use BFS from both sides on demand, which is quick in social graphs; or use a fully dynamic structure (Holm et al., O(log^2 n) amortized), which is complex. If all changes are known in advance, use undo with a segment tree over time. Usually product rules decide: is an hour old acceptable?
? You merge customer accounts by shared email or phone. After a year, one group has 2 million accounts. What happened?
A shared value, such as `test@test.com` or a call centre phone, connected strangers. Transitive merging spreads each error to the whole group. Ignore values with too many owners, require two matching signals, limit the group size, and store *why* each link was made, so that a bad link can be removed and the group rebuilt. The algorithm is right. The equality rule was wrong.
? Is union-find useful in a distributed system?
Its memory jumps are bad over a network. For large batch data, use label propagation: each node takes the smallest label among its neighbours, repeated until stable, with pointer jumping to reduce the rounds to about log n. A practical hybrid: each machine runs union-find on its own edges, and then only the reduced forests are merged. Each forest has at most V - 1 edges.
? Percolation: at what share of open cells does a grid connect top to bottom? How do you simulate it well?
Open random cells one at a time and union with open neighbours. Add a virtual top and bottom node, so the check is one `find`. For a square grid with 4 neighbours the threshold is about 0.593. Without the virtual nodes each check costs n^2. The trick of one artificial node that represents a whole border is useful in many problems.
## FAQ
? Union by rank or by size?
Both give the same bound. Size is easier to understand and often useful as an answer.
? Can I use a dictionary for names?
Yes: `parent.setdefault(x, x)`. Or map names to numbers first, which is faster.
? How do I count the groups?
Start with n and subtract one for each union that really joins two groups.
=== mst
title: Minimum spanning trees (Kruskal and Prim)
short: Spanning trees
kind: Algorithm
summary: The cheapest set of links that connects everything.
viz: mst
use: Cheapest network that connects all points; Clustering: remove the most expensive links; A 2-approximation for tours
avoid: Shortest route between two points; Directed graphs; Networks that must survive a broken link
remember: V - 1 edges, no cycle; Kruskal: sort edges, join groups; Prim: grow one group with a heap
problems: Lowest cost to connect all
take: unionfind:1,2
## Concept
A **spanning tree** connects all V nodes with exactly V - 1 edges and no cycle. The *minimum* one has the smallest total cost.

- **Kruskal:** look at edges from cheap to expensive. Keep an edge if it joins two different groups.
- **Prim:** start anywhere. Always add the cheapest edge that leaves the current tree.
- **Borůvka:** every group picks its cheapest outgoing edge at the same time. Groups at least halve in each round.
## Under the hood
### Cost
| | Time | Structure | Best for |
|---|---|---|---|
| Kruskal | O(E log E) | Sort and union-find | Sparse graphs, edges as a list |
| Prim with heap | O(E log V) | Heap | Sparse graphs with adjacency lists |
| Prim with array | O(V^2) | Plain array | Dense graphs, points in a plane |
| Borůvka | O(E log V) | Labels | Parallel and distributed work |

### Geometry
For n points in the plane, a full graph has n^2 edges. But the minimum spanning tree uses only edges of the *Delaunay triangulation*, which has at most 3n - 6 edges. So O(n log n) is possible. For Manhattan distance, 8 directions per point give enough candidate edges.

### What an MST also tells you
- The path between two nodes in the MST is a **minimax path**: it minimises the largest edge on the way.
- Removing the k - 1 most expensive edges gives k clusters with the largest possible gap between them (*single linkage* clustering).
- The maximum spanning tree gives the widest paths, for example the highest bandwidth between any two sites.

### Second best tree
For each edge not in the tree, add it and remove the largest edge on the tree path between its ends. The smallest increase gives the second best. This tells you how *stable* the design is.
## Correctness
**Cut property:** split the nodes into two sides in any way. A cheapest edge e across the cut belongs to some minimum spanning tree.

*Proof (exchange):* take an MST T without e. Adding e creates a cycle, and this cycle crosses the cut again with another edge f. Since e costs no more than f, T - f + e is a spanning tree that costs no more.

**Kruskal:** when it takes an edge between groups A and B, use the cut "A against the rest". All cheaper edges were already handled, and none of them crosses this cut, so the edge is a cheapest one. **Prim:** the cut is "tree against the rest". Both are the same theorem with different cuts.

**Cycle property:** the strictly most expensive edge on any cycle is in no MST. This is why Kruskal may safely reject edges.
## Code
Kruskal, the second best tree, and clustering.
```python
def kruskal(n, edges, skip=None):            # edges (cost, u, v)
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    chosen = []
    for edge in sorted(edges):
        if edge == skip:
            continue
        _, u, v = edge
        a, b = find(u), find(v)
        if a != b:
            parent[a] = b
            chosen.append(edge)
    return chosen if len(chosen) == n - 1 else None

def price_of_losing(n, edges):               # how much worse without each tree edge?
    best = kruskal(n, edges)
    base = sum(e[0] for e in best)
    extra = {}
    for edge in best:
        other = kruskal(n, edges, skip=edge)
        extra[edge] = sum(e[0] for e in other) - base if other else float("inf")
    return extra                             # assumes that all edges are different

def clusters(points, k):                     # single linkage
    n = len(points)
    edges = [(abs(a[0] - b[0]) + abs(a[1] - b[1]), i, j)
             for i, a in enumerate(points) for j, b in enumerate(points) if i < j]
    keep = sorted(kruskal(n, edges))[:n - k]
    group = list(range(n))
    for _, u, v in keep:
        old, new = group[u], group[v]
        group = [new if g == old else g for g in group]
    return group
```
## Problem
There are n^(n-2) different spanning trees on n labelled points (Cayley). For 20 cities that is 20^18, about 2.6 x 10^23. You cannot compare them. The cut property lets you decide *each edge once and for ever*.
## Why
| Goal | Use |
|---|---|
| Connect everything, lowest total | MST |
| Shortest route from one centre | Dijkstra tree. Not the same! |
| Connect only some of the nodes | Steiner tree (NP-hard). An MST of the distances is at most twice the best |
| Visit all and return | Travelling salesman. The MST gives a lower bound |
| Still connected if one link fails | 2-edge-connected network |
| Directed links | Minimum arborescence (Chu-Liu/Edmonds) |
## Pros and cons
+ A greedy method with a simple and complete proof
+ Near linear time
+ Useful as a part of clustering, approximation and network design
- Any single broken link splits the network
- Distances between nodes can be long
- Does not work for directed graphs
- Not stable: small cost changes can change several links
## Worked example
**Edges: AB 1, BC 2, AC 3, CD 4, BD 5.** Kruskal:

| Edge | Cost | Different groups? | Groups after |
|---|---|---|---|
| AB | 1 | Yes, take | {A,B} {C} {D} |
| BC | 2 | Yes, take | {A,B,C} {D} |
| AC | 3 | No, skip | |
| CD | 4 | Yes, take | {A,B,C,D} |

Total 7. **What if CD is lost?** BD (5) replaces it: total 8, so 1 more. **What if AB is lost?** AC (3) replaces it: total 9, so 2 more. This "price of losing" shows which links deserve protection.

The tree path A to D is A-B-C-D with cost 7. The direct shortest path A-B-D costs only 6. An MST does not give shortest paths.
## Critical thinking
? A manager wants to build the MST as the company's data network. What do you say?
It is the cheapest connected network, and also the most fragile: each of the V - 1 links is a single point of failure. Traffic between neighbours may take long detours. Use the MST as the *lower bound on cost*, then add links where the price of an outage is highest. Present the costs as a curve: the tree, the tree plus 3 links, a ring.
? All edges get 10 more expensive. Does the MST change? And the shortest paths?
The MST stays the same: every spanning tree has V - 1 edges, so all rise by the same amount, and the order of edges does not change. Shortest paths can change, because paths have different numbers of edges. This short question shows if someone understands both.
? You have 1 billion edges on 100 machines. How do you find the MST?
Each machine computes the minimum spanning forest of its own edges and throws away the rest. This is safe by the cycle property. Each forest has at most V - 1 edges. Merge the forests in pairs and repeat. If V is small enough for one machine, this is very effective. For very large V use Borůvka rounds.
? Clustering with an MST gave one giant cluster and many single points. Why?
Single linkage suffers from *chaining*: a thin line of points joins two real groups. And outliers have long edges, so cutting the longest edges isolates outliers and does not split groups. Remove noise first, or use density (HDBSCAN builds an MST on adjusted distances). Know the failure mode of the method, not only its cost.
## FAQ
? Can costs be negative?
Yes. The proof never uses signs.
? What if the graph is not connected?
You get a minimum spanning *forest*: one tree per part.
? Is Prim the same as Dijkstra?
The code is nearly the same. Prim orders by the cost of *one edge* to the tree, and Dijkstra by the *total* cost from the start.
=== maxflow
title: Maximum flow and minimum cut
short: Max flow
kind: Algorithm
summary: How much can pass through a network, and which links are the bottleneck. Also solves matching problems.
viz: flow
use: Capacity of a network; Assigning people to jobs; Finding the cheapest way to cut two things apart
avoid: Path costs matter more than capacity: use min-cost flow; A simple greedy already works
remember: Backward edges allow undo; Maximum flow = minimum cut; Matching is flow with capacity 1
## Concept
Each edge has a **capacity**. A *flow* sends amounts from the source s to the sink t, such that no edge carries more than its capacity, and what enters a node also leaves it.

The simple greedy idea (find a path, fill it, repeat) can get stuck with a poor result. The solution is the **residual graph**: when you send f units over u → v, you also create a backward edge v → u with capacity f. Using it later means "send some of that flow another way".
## Under the hood
### Which path to choose
| Algorithm | Rule | Time |
|---|---|---|
| Ford-Fulkerson | Any path | O(E x F), F = value of the flow |
| Edmonds-Karp | Fewest edges (BFS) | O(V x E^2) |
| Dinic | All shortest paths of one length together | O(V^2 x E). For matching O(E sqrt V) |
| Push-relabel | Move excess locally, no paths | O(V^2 sqrt E) for the highest-label version |

Ford-Fulkerson can be terrible: with two large capacities and one middle edge of 1, bad choices push 1 unit at a time. With irrational capacities it may not even stop.

In 2022, researchers showed an algorithm in almost linear time, m^(1+o(1)). It is important theory. Dinic and push-relabel are what people run.

### Problems that are flow in disguise
- **Bipartite matching:** source → people → jobs → sink, all capacities 1.
- **Vertex capacity:** split a node into "in" and "out" with an edge between them.
- **Edge-disjoint paths:** capacity 1 for each edge. The result is the number of independent routes (Menger).
- **Project selection:** each project has a profit or a cost and needs others. A minimum cut gives the best set.
- **Image segmentation:** cut the pixels into front and back with the smallest cost.

### Integrality
If all capacities are integers, some maximum flow uses only integers. This is why flow can solve yes/no assignment problems, although it looks like a problem about continuous amounts.
## Correctness
**Weak side:** take any cut: a set S with s inside and t outside. All flow must cross from S to the rest, so flow <= capacity of the cut. This is true for *every* flow and *every* cut.

**Strong side (max-flow min-cut):** when no residual path from s to t exists, let S be all nodes that s can still reach. Each edge leaving S is full, or its end would be reachable. Each edge entering S carries nothing, or its backward edge would be usable. So the flow equals the capacity of this cut. Because no flow can exceed any cut, the flow is maximal and the cut is minimal.

The proof is also a method: after the run, one search from s gives the bottleneck edges.
## Code
Dinic's algorithm, with the minimum cut and bipartite matching.
```python
from collections import deque

class Flow:
    def __init__(self, n):
        self.graph = [[] for _ in range(n)]
        self.to, self.cap = [], []           # edge i and i ^ 1 are a pair

    def edge(self, u, v, capacity):
        for a, b, c in ((u, v, capacity), (v, u, 0)):
            self.graph[a].append(len(self.to))
            self.to.append(b)
            self.cap.append(c)

    def _levels(self, s):
        level, queue = [-1] * len(self.graph), deque([s])
        level[s] = 0
        while queue:
            u = queue.popleft()
            for i in self.graph[u]:
                if self.cap[i] and level[self.to[i]] < 0:
                    level[self.to[i]] = level[u] + 1
                    queue.append(self.to[i])
        return level

    def run(self, s, t):
        total = 0
        while (level := self._levels(s))[t] >= 0:
            nxt = [0] * len(self.graph)      # do not try dead edges again

            def push(u, limit):
                if u == t:
                    return limit
                while nxt[u] < len(self.graph[u]):
                    i = self.graph[u][nxt[u]]
                    v = self.to[i]
                    if self.cap[i] and level[v] == level[u] + 1:
                        sent = push(v, min(limit, self.cap[i]))
                        if sent:
                            self.cap[i] -= sent
                            self.cap[i ^ 1] += sent      # allow undo
                            return sent
                    nxt[u] += 1
                return 0

            while sent := push(s, float("inf")):
                total += sent
        return total

    def cut_side(self, s):                   # after run: nodes on the source side
        return {v for v, l in enumerate(self._levels(s)) if l >= 0}

def match(people, jobs, wants):              # wants: (person, job) pairs
    s, t = people + jobs, people + jobs + 1
    f = Flow(people + jobs + 2)
    for p in range(people):
        f.edge(s, p, 1)
    for j in range(jobs):
        f.edge(people + j, t, 1)
    first = len(f.to)
    for p, j in wants:
        f.edge(p, people + j, 1)
    f.run(s, t)
    return [w for k, w in enumerate(wants) if f.cap[first + 2 * k] == 0]
```
## Problem
500 workers have skills for some of 500 tasks. Assign as many as possible. A greedy choice ("give each worker the first task they can do") blocks others and may reach only half of the best. Trying all assignments is factorial. Flow finds the best, and when the result is less than 500, the minimum cut *explains* why.
## Why
| Problem | Tool |
|---|---|
| Largest amount through a network | Max flow |
| Cheapest separation of two points | Min cut |
| Most pairs, two groups | Bipartite matching (Hopcroft-Karp) |
| Cheapest assignment | Hungarian method or min-cost flow |
| Pairs inside one group | Blossom algorithm |
| Extra linear rules, fractions | Linear programming |
## Pros and cons
+ Exact answers for many assignment and cutting problems
+ Gives a proof of optimality: the cut
+ Integer inputs give integer answers
- Finding the right model is the hard part
- Slow for very large networks
- No costs, times or several kinds of goods in the basic form
- With several goods and integer amounts, the problem becomes NP-hard
## Worked example
**Workers A and B, jobs 1 and 2. A can do 1 and 2. B can do only 1.**

1. The first path gives A job 1. Now B has no free job. Simple greedy stops with 1.
2. The residual graph has the backward edge 1 → A. Path: s → B → 1 → A → 2 → t. Meaning: B takes job 1, A gives it up and takes job 2.
3. Flow 2. No path is left. The best result.

**With a third worker C who can do only job 1:** the flow stays 2. The cut shows workers {B, C} whose only job is {1}: two people compete for one job. This is **Hall's condition**, and it is the explanation you give to the manager.
## Critical thinking
? The product owner wants "a fair assignment": nobody gets more than 3 shifts, and seniors are preferred. Is it still a flow problem?
"At most 3" is a capacity of 3 from the source to each person, so yes. Preferences are costs, so use min-cost flow. But a rule such as "no late shift followed by an early shift" links two edges. It can sometimes be modelled with extra nodes, but in general it needs integer programming. Knowing where the model ends is as important as knowing the model.
? The minimum cut says that 3 links are the bottleneck. Will doubling them double the flow?
Not necessarily. Another cut may be only slightly larger and becomes the new limit. Compute again after each change. The useful planning result is a curve: money spent against capacity gained, and it has steps.
? Your data centre network has a max flow of 10 Tb/s but reaches only 6 in practice. Why?
Maximum flow assumes ideal splitting of traffic across paths, and one kind of good. Real networks use hashing (ECMP) that puts large flows on the same link, and there are thousands of pairs with their own demands. The theory gives the upper bound. The gap to it tells you how much better routing could bring, so it is a valuable number.
? How would you match drivers and riders in a city in real time?
Not with perfect global matching at each moment. Collect requests for a few seconds, build a sparse graph with only near drivers, and solve a min-cost matching per area. Waiting longer gives better matches but slower answers. Also, a greedy "nearest driver" can leave the next rider with a long wait, which is the reason for batching.
## FAQ
? Why are backward edges allowed, although water cannot flow back?
Nothing flows back. A backward edge only reduces an earlier decision.
? Several sources or sinks?
Add one super source and one super sink with unlimited edges.
? Is it asked in interviews?
Rarely as code. Recognising "this is bipartite matching" is a strong signal.
=== greedy
title: Greedy algorithms and intervals
kind: Algorithm
viz: intervals
## Under the hood
### When does greedy work? Two theories
**Matroids.** Some families of "allowed sets" have this property: if A and B are allowed and B is larger, some item of B can be added to A. For such families, taking items from best to worst and keeping each allowed one is *always* optimal, for any weights. Spanning forests are the classic example, and Kruskal's method is this greedy algorithm.

**Submodular goals.** If each added item brings less as the set grows (diminishing returns), greedy selection of k items reaches at least 1 - 1/e, about **63%** of the best value (for goals that never decrease). Examples: placing sensors, choosing test cases for coverage, selecting summaries. Under standard assumptions, no efficient method can guarantee more for the general problem.

### Proof methods
1. **Exchange:** change a best solution step by step into the greedy one without loss.
2. **Stays ahead:** show that after each step greedy is at least as far as any other solution.
3. **Structure bound:** show a limit that no solution can beat, and that greedy reaches it. Example: at some moment d meetings overlap, so d rooms are necessary, and greedy never uses more than d.

### Scheduling rules to know
| Goal, one machine | Rule |
|---|---|
| Smallest total waiting time | Shortest job first |
| Smallest *weighted* waiting | Highest weight / time first (Smith) |
| Smallest maximum lateness | Earliest deadline first |
| Fewest late jobs | Earliest deadline, and drop the longest when late (Moore-Hodgson) |
| Most value with deadlines, unit jobs | Highest value first, in the latest free slot |
## Correctness
**Earliest end first gives the most meetings.** Stays ahead: let greedy choose g1, g2, ... and any best solution o1, o2, ..., both in time order. Claim: g_k ends no later than o_k. True for k = 1. If it is true for k, then o_(k+1) starts after o_k ends, so also after g_k ends, and was available to greedy, which chose one that ends no later. So if the best solution had one more meeting, greedy could have taken it too.

**Shortest job first.** Take two neighbours with times a > b, where a runs first. Swapping them changes only their own waiting: before, b waited for a. After, a waits for b. The total falls by a - b > 0. So any order with such a pair can be improved.
## Code
Fewest late jobs, weighted order, and greedy covering.
```python
import heapq

def most_on_time(jobs):                      # (time needed, deadline)
    done, used = [], 0
    for need, deadline in sorted(jobs, key=lambda j: j[1]):
        heapq.heappush(done, -need)
        used += need
        if used > deadline:                  # too late: drop the longest one
            used += heapq.heappop(done)
    return len(done)

def weighted_wait(jobs):                     # (time, weight), best order first
    order = sorted(jobs, key=lambda j: j[0] / j[1])
    clock = total = 0
    for need, weight in order:
        clock += need
        total += weight * clock
    return total

def cover(universe, sets):                   # greedy: at most about ln n times the best
    left, chosen = set(universe), []
    while left:
        name = max(sets, key=lambda s: len(left & sets[s]))
        if not left & sets[name]:
            return None
        chosen.append(name)
        left -= sets[name]
    return chosen
```
## Why
| Signal | Choose |
|---|---|
| A choice never needs to be changed, and you can prove it | Greedy |
| The best choice depends on the future | Dynamic programming |
| Small input, no structure | Backtracking |
| NP-hard, but "good" is enough | Greedy with a known bound |
| Decisions arrive one by one, without knowledge of the future | Online greedy, judged by competitive ratio |
## Worked example
**Jobs (time, deadline): (3, 4), (2, 5), (4, 7), (1, 8). How many can finish on time?**

| Job | Used time | On time? | Action |
|---|---|---|---|
| (3, 4) | 3 | yes | keep |
| (2, 5) | 5 | yes | keep |
| (4, 7) | 9 | no | drop the longest, 4: used = 5 |
| (1, 8) | 6 | yes | keep |

Three jobs on time. **Why drop the longest?** We must drop one of the jobs seen so far. All of them are possible if we remove any one that saves enough time, and removing the longest leaves the most room for later jobs, while the count is the same.
## Critical thinking
? How do you test a greedy rule in five minutes when you cannot prove it?
Write a brute force for small inputs and compare on thousands of random cases with 1 to 6 items and small numbers. Small numbers create ties, where most rules fail. If a counterexample exists, you usually find it in seconds, and its small size explains the error. If none appears, you know what to prove.
? A cloud scheduler places each container on the first server with enough space. Utilisation is 60%. How do you improve it, and what do you risk?
Sort by size (first-fit decreasing), score by balance between CPU and memory, and repack from time to time. Risks: packing tightly concentrates failures and noisy neighbours, and moving containers has a cost. Often 80% with fast decisions is better than 95% with slow, unstable ones. Ask what the free capacity is *for*: failover, peaks, deploys.
? "Pick the ad with the highest expected revenue now" is greedy. When is it wrong?
When budgets exist. A high bidder with a small budget may be the only one interested in later users. For matching with budgets, no online method can guarantee more than 1 - 1/e, and the best ones scale each bid by the budget that remains. Greedy guarantees only 1/2. Also, always showing the best-known ad never learns about new ones: the exploration problem.
? You proved your greedy rule. Then the business adds "each meeting now has a value". What do you check first?
Whether the exchange step still holds. The proof replaced one meeting by another and used "the count stays the same". With values this is false. The new problem needs DP: sort by end, `best[i] = max(best[i-1], value + best[last compatible])`. Keep the proof with the code, because it tells you which assumption a change breaks.
## FAQ
? Is Dijkstra greedy?
Yes. It takes the nearest open node and never changes that decision.
? Is greedy always fast?
Usually the sort dominates: O(n log n).
? How do I recognise a greedy problem?
Words such as "maximum number", "minimum number", intervals, deadlines. But these are only hints. The proof decides.
=== huffman
title: Huffman coding
short: Huffman coding
kind: Algorithm
summary: Give short codes to common symbols and long codes to rare ones, in the best possible way.
viz: huffman
use: Compressing data with uneven symbol counts; Merging files or ropes with the least total work
avoid: All symbols are equally common; One symbol is extremely common: use arithmetic coding or ANS
remember: Join the two smallest, again and again; No code is the start of another; Within 1 bit per symbol of the ideal
## Concept
Text with 8 bits per letter wastes space, because `e` is far more common than `z`. Use codes of different length. To read them without separators, no code may be the *start* of another: a **prefix code**. Prefix codes are exactly the leaves of a binary tree: left is 0, right is 1.

Huffman's method builds the best tree from the bottom: take the two least common items, join them under a new node with their sum, and put it back. Repeat until one tree remains.
## Under the hood
### The theoretical limit
Shannon's **entropy** H = sum of p x log2(1/p) is the smallest possible average number of bits per symbol for independent symbols. Huffman's average length L satisfies H <= L < H + 1.

The "+1" hurts when one symbol dominates. With p = 0.99 the entropy is 0.08 bits, but no Huffman code can be shorter than 1 bit: 12 times too much. Solutions: code blocks of symbols, use run lengths first, or use **arithmetic coding / ANS**, which can spend a fraction of a bit. Zstandard uses both Huffman (for literals) and a form of ANS.

### Canonical codes
Only the *length* of each code matters. Sort symbols by (length, symbol) and give codes in counting order. Then the file stores only the lengths, and a decoder needs a small table and no tree. DEFLATE (used by gzip and PNG) does this, with a limit of 15 bits per code.

### Limited length
Package-merge finds the best code with a maximum length L in O(n L). Limits allow decoding with fixed-size table lookups.

### The same algorithm elsewhere
"Join ropes with the lowest cost", where a join costs the sum of both lengths, is the same problem. So is the best order for merging sorted files of different size.

If the counts are already sorted, two queues replace the heap, and the build is O(n): new nodes are created in increasing order.
## Correctness
**Step 1:** in some best tree, the two rarest symbols x and y are siblings at the greatest depth. Take the deepest pair of siblings a, b in a best tree. Swap x with a, and y with b. Since x and y are at most as common as a and b, moving them down and the others up never increases the cost.

**Step 2:** replace x and y by one symbol z with count x + y. For trees where x and y are siblings, cost(T) = cost(T') + x + y. The extra part is constant, so a best tree for the smaller problem gives a best tree for the original. Induction finishes the proof.

**Kraft inequality:** a prefix code with lengths l1, l2, ... exists if and only if the sum of 2^(-l) is at most 1. It is the "budget" view: a code of length l uses 2^(-l) of the space.
## Code
Canonical Huffman: only the lengths are stored.
```python
import heapq
from collections import Counter

def code_lengths(text):
    counts = sorted(Counter(text).items())
    heap = [(count, i, [symbol]) for i, (symbol, count) in enumerate(counts)]
    length = {symbols[0]: 0 for _, _, symbols in heap}
    if len(heap) == 1:
        return {heap[0][2][0]: 1}            # one symbol still needs one bit
    heapq.heapify(heap)
    ticket = len(heap)
    while len(heap) > 1:
        a, _, left = heapq.heappop(heap)
        b, _, right = heapq.heappop(heap)
        for symbol in left + right:          # everything below goes one level down
            length[symbol] += 1
        heapq.heappush(heap, (a + b, ticket, left + right))
        ticket += 1
    return length

def canonical(length):
    codes, code, previous = {}, 0, 0
    for symbol, size in sorted(length.items(), key=lambda x: (x[1], x[0])):
        code <<= size - previous
        codes[symbol], previous = format(code, f"0{size}b"), size
        code += 1
    return codes

def encode(text):
    codes = canonical(code_lengths(text))
    return codes, "".join(codes[ch] for ch in text)

def decode(codes, bits):
    symbol, out, word = {c: s for s, c in codes.items()}, [], ""
    for bit in bits:
        word += bit
        if word in symbol:                   # safe: no code starts another
            out.append(symbol[word])
            word = ""
    return "".join(out)
```
## Problem
You send 1 GB of log text per minute. Fixed 8-bit codes ignore that a few symbols make up most of the text. You want the shortest coding that can still be read back without doubt. The number of possible trees grows exponentially, and yet a simple greedy rule finds the best one.
## Why
| Data | Good choice |
|---|---|
| Uneven symbols, fast decoding | Huffman |
| Very uneven symbols | Arithmetic coding or ANS |
| Repeated words and phrases | LZ77 first, then Huffman (gzip) |
| Fast compression for databases | LZ4, or Zstandard |
| Sorted integers | Delta and bit packing |
## Pros and cons
+ Optimal among all codes that give each symbol a whole number of bits
+ Fast decoding with tables, and simple to implement
+ A complete, short proof
- At least one bit per symbol
- Needs the counts first: two passes, or an adaptive version
- Ignores context: `q` followed by `u` is not used
- One wrong bit can damage everything after it
## Worked example
**Counts: a 5, b 2, c 1, d 1.** Nine letters.

1. Join c (1) and d (1): cd = 2.
2. Join b (2) and cd (2): bcd = 4.
3. Join bcd (4) and a (5): 9. Done.

Lengths: a 1, b 2, c 3, d 3. Canonical codes: a = 0, b = 10, c = 110, d = 111.

Total bits: 5 x 1 + 2 x 2 + 1 x 3 + 1 x 3 = **15**. The joins cost 2 + 4 + 9 = 15: the same number, because each join adds one bit to everything below it. With fixed 2-bit codes we need 18. The entropy is 1.66 bits per letter, so at least 14.9 bits: Huffman is nearly perfect here.
## Critical thinking
? A colleague compresses each 40-byte message separately with Huffman and the data gets larger. Why?
Each message must also carry its code table, which can be longer than the savings. Use one shared table for all messages, built from samples (a *dictionary*, as in Zstandard), or compress messages in batches. Shared tables need versions, because old data must stay readable. Always count the metadata.
? Can you compress already compressed or encrypted data?
No. Good compression makes the output look random, with nearly equal symbol counts. Encrypted data looks random by design. So compress first and then encrypt. But note the CRIME attack: if an attacker controls part of the text, the compressed *size* leaks secrets.
? You must merge 1,000 sorted files of very different sizes, two at a time. What order do you choose, and when is this the wrong question?
Always merge the two smallest: this is Huffman, and it minimises the data that is rewritten. But it is the wrong question if you can merge all 1,000 at once with a heap: then each item is moved only once. The limit is memory for buffers. The k-way version of Huffman combines both ideas.
? Is it always better to use the method with the best compression?
No. Compare the full cost: processor time for writing and for each read, storage, and network. Hot data that is read 1,000 times wants fast decoding (LZ4). Cold archives want the smallest size. Many systems recompress data as it gets older, for example in the deep levels of an LSM tree.
## FAQ
? Is the Huffman tree unique?
No. Ties can give different trees and even different lengths, but the total number of bits is the same.
? What if there is only one symbol?
Give it a 1-bit code, or store only the count.
? Why is it called greedy?
Each join is a final local decision that is never changed.
=== dp1
title: Dynamic programming: the method
short: DP method
kind: Algorithm
viz: memo, coins
problems: Coin change; House robber; Word break
take: dp2:2
## Under the hood
### A DP is a graph problem
States are nodes and choices are edges. If the recursion always moves to "smaller" states, this graph is a DAG. Then:

- Optimisation = longest or shortest path in the DAG.
- Counting = number of paths.
- "Bottom up" = processing in topological order. "Top down" = DFS with a memo.

So the cost is always **states + transitions**. If your state graph has cycles, DP does not apply directly, and you need Dijkstra or Bellman-Ford over the states.

### Finding the smallest state
Ask: "If I stop here and someone else continues, what must I tell them?" Everything else can be removed. Tricks:

- If two values determine a third (row, column, steps in a grid), store only two.
- **Swap value and dimension:** when the capacity is huge but values are small, change "best value for weight w" into "smallest weight for value v".
- Store a yes/no table as bits of one big integer.

### Standard speedups
| Form of the recurrence | Method | From → to |
|---|---|---|
| min over a sliding range | Monotonic deque | n k → n |
| min of (slope x + constant) | Convex hull trick, Li Chao tree | n^2 → n log n |
| best split point moves only right | Divide and conquer, Knuth | n^2 k → n k log n; n^3 → n^2 |
| Linear recurrence, huge n | Matrix power | n → log n |
| "Exactly k items", concave gain | Lagrangian (Aliens trick) | removes the factor k |

### Reconstructing the answer
Store the choice per state, or repeat the decision from the finished table. If you saved memory by keeping only one row, the choices are gone. Hirschberg's method gets them back with linear memory at twice the time.
## Correctness
Two things need proof.

**1. The recurrence is right (optimal substructure).** Take a best solution and look at its last choice. The rest must be a best solution of the smaller state. If it were not, replace it with a better one and the total improves: a contradiction. This *cut and paste* argument needs that the parts are independent. For the longest simple path it fails, because the two parts may not share nodes.

**2. The order is right.** Every state is computed after all states it uses. Show one number that always falls: index, remaining amount, or interval length.

Finally check the base cases with the smallest inputs, because everything is built on them.
## Code
Weighted interval choice with reconstruction, a general state machine for stock questions, and matrix power.
```python
from bisect import bisect_right

def best_meetings(items):                    # (start, end, value), returns chosen
    items = sorted(items, key=lambda x: x[1])
    ends = [e for _, e, _ in items]
    best, before = [0] * (len(items) + 1), []
    for i, (start, _, value) in enumerate(items):
        j = bisect_right(ends, start, 0, i)      # meetings that end by our start
        before.append(j)
        best[i + 1] = max(best[i], best[j] + value)
    chosen, i = [], len(items)
    while i:                                 # repeat the decisions backwards
        if best[i] == best[i - 1]:
            i -= 1
        else:
            chosen.append(items[i - 1])
            i = before[i - 1]
    return best[-1], chosen[::-1]

def best_trades(prices, k, fee=0):           # at most k buys, one share at a time
    free, holding = [0] * (k + 1), [float("-inf")] * (k + 1)
    for p in prices:
        for t in range(k, 0, -1):
            free[t] = max(free[t], holding[t] + p - fee)
            holding[t] = max(holding[t], free[t - 1] - p)
    return max(free)

def fibonacci(n):                            # O(log n) steps with doubling
    def pair(n):                             # (F(n), F(n + 1))
        if n == 0:
            return 0, 1
        a, b = pair(n // 2)
        c, d = a * (2 * b - a), a * a + b * b
        return (d, c + d) if n % 2 else (c, d)
    return pair(n)[0]
```
## Why
| | Greedy | DP | Backtracking | Divide and conquer |
|---|---|---|---|---|
| Choices considered | One | All, per state | All, per path | None: fixed split |
| Parts overlap | - | Yes | Ignored | No |
| Cost | Lowest | States x choices | Exponential | Usually n log n |
| Main risk | Wrong rule | Wrong or too many states | Too slow | Overlap makes it slow |
## Worked example
**From question to code: "A staircase has n steps. You may climb 1 or 2 at a time, but never 2 twice in a row. How many ways?"**

1. **First try:** state = step. Ways(i) = Ways(i-1) + Ways(i-2). Wrong, since it ignores the new rule.
2. **What must I tell the next person?** The step *and* if the last move was a 2.
3. **State:** `one[i]` = ways to reach i with last move 1 (or at the start), `two[i]` = last move 2.
4. **Recurrence:** one[i] = one[i-1] + two[i-1]. two[i] = one[i-2].
5. **Base:** one[0] = 1, two[0] = 0.

| i | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| one | 1 | 1 | 1 | 2 | 3 | 4 |
| two | 0 | 0 | 1 | 1 | 1 | 2 |
| total | 1 | 1 | 2 | 3 | 4 | 6 |

Check i = 4: 1111, 112, 121, 211. (22 is not allowed.) Four ways. Correct. Each new rule usually adds one small piece to the state.
## Critical thinking
? Your DP has the state (index, remaining budget, last item, items used): 100 x 10,000 x 100 x 100 = 10^10. What do you try, in order?
First, remove what is not needed: is "items used" implied or irrelevant? Is only the *type* of the last item important? Second, swap value and dimension: if values are small, index by value. Third, only reachable states: a memo in a hash map may touch 1% of them. Fourth, round the budget to steps of 10 and accept a small error with a bound. Fifth, ask whether the constraint can move to a Lagrange penalty.
? Memo or table for a production service that answers many queries?
If all queries share one table (same item list), compute it once from the bottom up and serve lookups. If queries differ and touch few states, use a memo per request, but limit its size and depth. Never use an unlimited global memo with user-controlled keys: it is a memory leak with a nice name.
? Someone says "this problem has optimal substructure, so DP works". What question do you ask?
"Are the subproblems independent, and how many different ones are there?" The longest simple path has a tempting recurrence, but parts must not share nodes, so the state needs the set of used nodes: exponential. Optimal substructure is about the *chosen state*, not about the problem in general.
? How do you convince yourself that a DP is right without a full proof?
Three steps. A brute force that follows the definition, compared on all small inputs. A check that the reconstructed solution is valid and has the claimed value, since this catches wrong recurrences that happen to give nice numbers. And a list of every transition with the sentence "this covers the case that...". If you cannot name a case, it is missing.
## FAQ
? Why is it called "dynamic programming"?
Richard Bellman chose the name in the 1950s, partly because it sounded impressive. "Programming" meant planning.
? Is memoization the same as DP?
It is the top-down form. Same states and same cost, but a different order.
? Must I always draw a table?
In an interview, yes. A 4 x 4 table by hand finds most mistakes before you code.
=== knapsack
title: Knapsack and subset sums
short: Knapsack
kind: Algorithm
summary: Choose items with limited capacity. A small change in one loop decides if items can be used once or many times.
viz: knap
use: Budgets, capacity and resource choices; Can these numbers reach a target?; Splitting into two fair parts
avoid: You may take fractions: greedy is optimal; Capacity is huge and values are large
remember: Used once: go from high to low; Used many times: go from low to high; Subset sum fits in the bits of one integer
problems: Split into two equal sums
take: dp2:0,1
## Concept
Let `best[w]` be the highest value with capacity w. For each item (weight, value):

`best[w] = max(best[w], best[w - weight] + value)`

The direction of the loop over w changes the meaning. From **high to low**, `best[w - weight]` still belongs to the earlier items, so each item is used at most once (0/1 knapsack). From **low to high**, it may already contain this item, so items can be used many times (unbounded).
## Under the hood
### The family
| Variant | Change |
|---|---|
| Can we reach the target? | Yes/no values with "or" |
| Count the ways | Sums, start with ways[0] = 1 |
| Fewest items | min and +1 |
| Each item up to c times | Split c into 1, 2, 4, ..., rest: log c items |
| Two limits (weight and volume) | Two dimensions |
| One from each group | Loop over the group inside the capacity loop |

### Order of loops when counting
*Items outside, amounts inside* counts **combinations**: 1+2 and 2+1 are the same. *Amounts outside, items inside* counts **ordered sequences**: they are different. Many wrong answers to "coin change 2" come from this.

### Bits make subset sum fast
Let bit s of an integer mean "sum s is reachable". Adding item x is one operation: `bits |= bits << x`. This handles 64 sums at a time: O(n x W / 64). In Python it is one line and very fast.

### NP-hard, yet solved
O(n x W) is polynomial in the *value* W, but W needs only log W bits of input. Doubling the length of the number squares the work. This is **pseudo-polynomial**. Ways around it:

- **Meet in the middle:** split into two halves of n/2 items, list 2^(n/2) sums each, and sort. It solves n = 40 for any size of numbers.
- **FPTAS:** round the values to multiples of eps x max / n. Then O(n^3 / eps) time gives a result within a factor 1 - eps of the best.
- **Branch and bound:** the fractional solution is an upper bound for cutting branches.
## Correctness
**0/1 version.** After handling items 1 to i, best[w] is the highest value using a subset of them with weight at most w. For item i + 1, a best subset either leaves it (the old best[w]) or takes it. If it takes it, the rest is a best subset of the first i items with capacity w - weight. When w falls, best[w - weight] has not been changed in this round, so it still speaks about the first i items. This is exactly why the direction matters.

**Fractional version:** taking items by value / weight is optimal. Swap a small amount of a worse item for a better one, and the value rises. In the 0/1 version you cannot swap small amounts, so the proof fails.
## Code
Chosen items, limited copies, and meet in the middle.
```python
from bisect import bisect_right

def knapsack(items, capacity):               # (weight, value): best value and indexes
    best = [0] * (capacity + 1)
    took = []
    for weight, value in items:
        row = [False] * (capacity + 1)
        for w in range(capacity, weight - 1, -1):    # high to low: used once
            if best[w - weight] + value > best[w]:
                best[w] = best[w - weight] + value
                row[w] = True
        took.append(row)
    chosen, w = [], capacity
    for i in range(len(items) - 1, -1, -1):
        if took[i][w]:
            chosen.append(i)
            w -= items[i][0]
    return best[capacity], chosen[::-1]

def split_copies(items):                     # (weight, value, count) to 0/1 items
    out = []
    for weight, value, count in items:
        k = 1
        while count:
            k = min(k, count)
            out.append((weight * k, value * k))
            count -= k
            k *= 2
    return out

def closest_sum(nums, target):               # largest subset sum <= target, any size
    def sums(part):
        out = {0}
        for x in part:
            out |= {s + x for s in out if s + x <= target}
        return sorted(out)
    half = len(nums) // 2
    left, right = sums(nums[:half]), sums(nums[half:])
    return max(a + right[bisect_right(right, target - a) - 1] for a in left)
```
## Problem
You have a budget of 1 million and 60 possible projects. Trying all subsets needs 2^60 checks. Choosing by "best value per euro" sounds right but can be far from the best, because it may leave money that nothing fits. Knapsack DP finds the exact best with 60 x (budget in thousands) = 60,000 steps.
## Why
| Input | Method |
|---|---|
| W up to about 10^6 to 10^7 in total work | DP over weight |
| Values small, W huge | DP over value |
| n up to 40, any numbers | Meet in the middle |
| Items can be split | Greedy by value / weight |
| 1% error is fine | Rounding (FPTAS) |
| Many other rules | Integer programming solver |
## Pros and cons
+ Exact, simple, and O(W) memory
+ One pattern solves many questions about sums and budgets
+ Bit operations give a large speedup for yes/no
- Grows with the size of the numbers
- Needs integer weights, or rounding
- Saving memory loses the chosen items, unless you store them
- The loop direction is a silent bug
## Worked example
**Capacity 5. Items (weight, value): A (2, 3), B (3, 4), C (4, 5).**

| After | w=0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| start | 0 | 0 | 0 | 0 | 0 | 0 |
| A | 0 | 0 | 3 | 3 | 3 | 3 |
| B | 0 | 0 | 3 | 4 | 4 | **7** |
| C | 0 | 0 | 3 | 4 | 5 | 7 |

The best is A + B = 7. Best value per weight: A 1.5, B 1.33, C 1.25.

**The bug:** for A, going from low to high gives best[2] = 3 and then best[4] = best[2] + 3 = 6. That uses A twice.

**Where greedy fails:** capacity 4 with items (3, 5) and two of (2, 3). Greedy by ratio takes (3, 5) first and has value 5. The best is 3 + 3 = 6.
## Critical thinking
? Finance asks for "the best project portfolio" with your knapsack. Which assumptions would you question?
Values are estimates, so a result that is 0.5% better is noise. Projects are not independent: some need others, some share costs. The budget may be flexible. Show several near-best portfolios, and how the choice changes when values change by 20%. Projects that appear in all of them are safe decisions. Exact optimisation of uncertain numbers gives false confidence.
? A service must pick which 50 GB of 2 TB to cache. Each item has a size and hits per hour. Is this a knapsack?
In theory yes. But items are tiny compared with the capacity, so greedy by hits per byte loses at most the value of one item: nearly perfect. And popularity changes, so an online policy matters more than an exact answer. The relation of item size to capacity tells you when the hard problem becomes easy.
? You need "subset with sum closest to zero" for 40 numbers up to 10^15, positive and negative. What do you do?
The numbers are too large for DP and 2^40 is too many. Meet in the middle: two lists with 2^20 sums each, sort, and move two pointers from opposite ends to find a pair near zero. About 40 million steps. Exclude the empty set, which has sum zero. This is a detail that interviewers check.
? Why can you not simply use float weights in the table?
The table index must be an integer. Rounding 0.1 + 0.2 may break the capacity rule or miss exact fits. Scale to integers (grams, cents). If scaling makes W huge, round *weights up* to be safe, so that the capacity is never exceeded, and accept a slightly lower value.
## FAQ
? What is the difference between coin change and knapsack?
Coin change is an unbounded knapsack where you minimise the count and must reach the amount exactly.
? "At most W" or "exactly W"?
At most: start all cells with 0. Exactly: only best[0] = 0, and minus infinity elsewhere.
? Can the weights be zero?
Yes. In the unbounded version, a zero weight with positive value has no limit, so handle it separately.
=== lis
title: Longest increasing subsequence
short: LIS
kind: Algorithm
summary: The longest rising sequence hidden in a list. A small idea takes it from O(n^2) to O(n log n).
viz: lis
use: Longest chain in one order; Nested boxes or envelopes; Fewest moves to sort a list; Comparing versions of a list
avoid: The part must be continuous: a simple scan is enough
remember: tails[k] = smallest end of a rising sequence of length k + 1; tails is sorted, so use binary search; tails is not the sequence itself
problems: Longest increasing subsequence
## Concept
A subsequence keeps the order but may skip items. The direct DP: `best[i] = 1 + max(best[j])` for j < i with a[j] < a[i]. That is O(n^2).

A better idea: among all rising sequences of length k, only the one with the **smallest last value** matters, because everything that can extend another one can also extend it. Keep these values in `tails`. A new number x replaces the first tail that is >= x, or extends the list. `tails` is always sorted, so the place is found with binary search.
## Under the hood
### Patience sorting
Put each card on the leftmost pile whose top is >= the card, or start a new pile. The tops of the piles are exactly `tails`. The number of piles is the LIS length. If each card remembers the top card of the pile to its left at that moment, following these links gives the sequence.

### Dilworth and duality
The *longest strictly increasing* subsequence has the same length as the *smallest number of non-increasing* sequences that cover the list. Each pile is one such sequence. This min-max relation is the same kind as max-flow min-cut.

### LCS and LIS are related
If the items of A are all different, replace each item in B by its position in A (and drop unknown ones). A common subsequence is then an increasing one. So LCS becomes LIS: O(n log n). Diff tools use this: *patience diff* matches unique lines this way, and user interface libraries (Vue 3, for example) use LIS to move the fewest elements.

### Typical size
For a random order of n items, the LIS is about 2 x sqrt(n) long. So 10,000 random numbers contain a rising sequence of about 200.

### More general versions
With weights, or conditions on several values, use a Fenwick or segment tree over the values: "best chain ending with a value below x" is a prefix maximum. For counting the number of longest sequences, store (length, count) pairs.
## Correctness
**Invariant:** after each step, tails[k] is the smallest last value of any rising subsequence with length k + 1 among the items so far. And tails is strictly increasing: a sequence of length k + 2 with last value v contains one of length k + 1 that ends before with a value < v.

For a new x, let p be the first position with tails[p] >= x. All tails before p are < x, so x can extend a sequence of length p to p + 1, and it improves tails[p]. Could it improve a later one, q > p? That needs a sequence of length q ending below x, so tails[q-1] < x. But tails[q-1] >= tails[p] >= x. So exactly one cell changes.
## Code
The sequence itself, and nested envelopes.
```python
from bisect import bisect_left

def longest_rising(a):
    tails, at, parent = [], [], [None] * len(a)  # at = positions of the tails
    for i, x in enumerate(a):
        p = bisect_left(tails, x)                # bisect_right allows equal values
        parent[i] = at[p - 1] if p else None
        if p == len(tails):
            tails.append(x)
            at.append(i)
        else:
            tails[p], at[p] = x, i
    out, i = [], at[-1] if at else None
    while i is not None:
        out.append(a[i])
        i = parent[i]
    return out[::-1]

def most_nested(boxes):                      # strictly larger in both sizes
    # equal widths: larger height first, so that they cannot follow each other
    boxes = sorted(boxes, key=lambda b: (b[0], -b[1]))
    return len(longest_rising([h for _, h in boxes]))

def fewest_moves(old, new):                  # same unique items, moved to a new order
    place = {item: i for i, item in enumerate(new)}
    return len(old) - len(longest_rising([place[item] for item in old]))
```
## Problem
A list with 10^5 numbers has 2^100000 subsequences. The O(n^2) method needs 5 x 10^9 steps, which is too slow. Most of this work compares x with endings that are worse than others of the same length. `tails` keeps one champion per length and forgets the rest.
## Why
| Method | Time | When |
|---|---|---|
| All subsequences | O(2^n) | Only for tests |
| Simple DP | O(n^2) | n up to a few thousand, or complex conditions |
| Tails with binary search | O(n log n) | The standard case |
| Fenwick tree over values | O(n log n) | Weights, counts, extra limits |
## Pros and cons
+ O(n log n) with about ten lines
+ Works on a stream for the length
+ Solves many problems that look different: envelopes, diffs, moving items
- `tails` looks like the answer, but is not a valid subsequence
- Getting the sequence needs parent links
- Strict or non-strict changes one function name, and is easily missed
- Not directly usable for two or more free dimensions
## Worked example
**`[3, 1, 4, 1, 5, 2, 6]`**

| x | Place | tails |
|---|---|---|
| 3 | 0, new | 3 |
| 1 | 0, replaces 3 | 1 |
| 4 | 1, new | 1 4 |
| 1 | 0, equal, no change | 1 4 |
| 5 | 2, new | 1 4 5 |
| 2 | 1, replaces 4 | 1 2 5 |
| 6 | 3, new | 1 2 5 6 |

Length 4. But `1 2 5 6` is **not** a subsequence, because 2 comes after 5. The true one, from the parent links, is 1 4 5 6. When 2 replaced 4, it only meant: "a sequence of length 2 can now end with 2".
## Critical thinking
? A web page reorders a list of 1,000 rows after sorting. How do you update the screen with the fewest moves?
Rows in a longest increasing subsequence of the old positions can stay. Only the others move: n - LIS moves, which is the minimum. For small lists or complete reorders, simply redraw, because the calculation has its own cost. Rows need stable keys. Without them the library cannot know which row is which.
? Envelopes must fit in both width and height. Why sort equal widths by *decreasing* height?
After sorting by width, we look for rising heights. Two envelopes of equal width must not be nested. With decreasing heights inside one width, no two of them can be in one rising sequence. It is an encoding of a rule into the sort order. With increasing heights, the answer is too large, and only inputs with equal widths show it.
? Now boxes have three sizes. Can you use the same trick?
No. Sorting removes one dimension and LIS handles one more. For the third you need a 2D structure or divide and conquer over one dimension: O(n log^2 n). Or O(n^2) DP for a few thousand boxes. In general, each extra dimension costs a log factor, and for many dimensions you return to O(n^2).
? How would you find the longest rising trend in noisy sensor data?
LIS is probably the wrong model. It ignores *time gaps*: a sequence can skip 90% of the points, and random noise of n points already gives 2 sqrt(n). Smooth the data, or fit a trend with allowed errors. Compare the result with what random data would give. A correct algorithm for the wrong question is a common failure.
## FAQ
? How do I find the longest *non-decreasing* sequence?
Use `bisect_right`, so that equal values extend.
? And the longest decreasing one?
Negate the numbers, or reverse the list.
? Is it the same as the longest increasing sub*array*?
No. A subarray is continuous and needs only one scan.
=== dp2
use: How different are two texts or lists?; What do two sequences have in common?; Lining up DNA, file versions or transcripts
avoid: Two very long and different texts: a full table does not fit; You need only equal or not equal: compare hashes; Continuous matches only: use a suffix structure
remember: dp[i][j] is about the first i and first j letters; Equal letters: copy the diagonal; Else 1 + the best of replace, delete and insert
title: Edit distance and common subsequences
short: Edit distance
kind: Algorithm
viz: edit
summary: Compare two sequences: how many changes turn one into the other, and what do they share?
problems: Edit distance; Longest common subsequence
drop: 0,1,2
## Under the hood
### The table is a grid of paths
Cell (i, j) stands for "first i letters of A against first j of B". Moving right inserts, moving down deletes, moving diagonally keeps or replaces. Edit distance is a **shortest path** from the top left to the bottom right. This view explains all the speedups:

- **Ukkonen's band:** if the answer is at most k, the path stays within k cells of the diagonal. Cost O(k x n). Start with a small k and double it.
- **Myers' diff:** if only a few edits are needed, follow the diagonals greedily: O(n x d) for d differences. `git diff` is based on it.
- **Bit-parallel (Myers 1999, Hyyrö):** neighbouring cells differ by at most 1, so a whole column fits in bits. 64 cells per step.

### Hirschberg: the path in linear memory
The two-row method loses the path. Compute the scores of the first half of A against all prefixes of B, and of the second half (reversed) against all suffixes. The best sum tells where the path crosses the middle row. Recurse on both parts. The work is n m + n m / 2 + n m / 4 + ... = 2 n m, with O(min(n, m)) memory.

### Is there something faster than O(n^2)?
Under a common assumption (SETH), no algorithm can compute edit distance in O(n^(2-e)) time for any fixed e > 0. So for the general worst case, stop looking. Use the structure: few differences, a limit, or an approximation.

### Variants
| Name | Change |
|---|---|
| LCS | No replacing. Deletions + insertions = n + m - 2 x LCS |
| Damerau | Swapping two neighbours counts as one edit |
| Needleman-Wunsch | Scores for global alignment of proteins or DNA |
| Smith-Waterman | Best *local* match: cells never go below 0 |
| Affine gaps (Gotoh) | Opening a gap costs more than extending it: three tables |
| Dynamic time warping | Matches signals with different speeds |
## Correctness
**Look at the last letters.** In a best sequence of edits (each letter touched at most once), one of these holds: the last letter of A is deleted, the last letter of B is inserted, or the two last letters are aligned, with cost 0 if equal and 1 if not. Each case leaves a smaller problem, and the rest must be optimal for it.

**If the letters are equal, aligning them is always safe.** Any solution that does not align them can be changed to one that does, at no extra cost. So you may take the diagonal without looking at the other two.

**It is a metric:** the distance is 0 only for equal strings, is symmetric, and follows the triangle inequality. So index structures for metric spaces (BK-trees) can use it.
## Code
A limit with a band, and the full alignment in linear memory.
```python
def within(a, b, k):                         # edit distance if <= k, else None
    if abs(len(a) - len(b)) > k:
        return None
    INF = k + 1
    prev = [j if j <= k else INF for j in range(len(b) + 1)]
    for i, x in enumerate(a, 1):
        lo, hi = max(1, i - k), min(len(b), i + k)
        cur = [INF] * (len(b) + 1)
        if i <= k:
            cur[0] = i
        for j in range(lo, hi + 1):          # only the band around the diagonal
            cur[j] = min(prev[j - 1] + (x != b[j - 1]), prev[j] + 1, cur[j - 1] + 1, INF)
        if min(cur) > k:
            return None                      # can never come back below k
        prev = cur
    return prev[-1] if prev[-1] <= k else None

def lcs_linear(a, b):                        # Hirschberg: O(n m) time, O(m) memory
    if not a or not b:
        return ""
    if len(a) == 1:
        return a if a in b else ""
    def row(a, b):
        prev = [0] * (len(b) + 1)
        for x in a:
            cur = [0]
            for j, y in enumerate(b, 1):
                cur.append(prev[j - 1] + 1 if x == y else max(prev[j], cur[-1]))
            prev = cur
        return prev
    mid = len(a) // 2
    top, bottom = row(a[:mid], b), row(a[mid:][::-1], b[::-1])
    cut = max(range(len(b) + 1), key=lambda j: top[j] + bottom[len(b) - j])
    return lcs_linear(a[:mid], b[:cut]) + lcs_linear(a[mid:], b[cut:])
```
## Why
| Task | Method |
|---|---|
| Spell check: distance <= 2 | Band, trie walk, or Levenshtein automaton |
| Compare file versions | Myers' diff on lines |
| Two long DNA strings | Seeds and extension, then alignment |
| "Do these texts say the same?" | Not edit distance: use shingles or embeddings |
| Same length, only replacements | Hamming distance, O(n) |
## Worked example
**Edit distance of `kit` and `sits`.**

| | - | s | i | t | s |
|---|---|---|---|---|---|
| **-** | 0 | 1 | 2 | 3 | 4 |
| **k** | 1 | 1 | 2 | 3 | 4 |
| **i** | 2 | 2 | 1 | 2 | 3 |
| **t** | 3 | 3 | 2 | 1 | **2** |

The answer is 2. Walk back from the corner: 2 comes from the left (insert s). Then 1 at (t, t) is a match, (i, i) is a match, and (k, s) is a replacement.

With a band of k = 2, only cells with |i - j| <= 2 are computed. For two strings with 10,000 letters and k = 2 that is 50,000 cells and not 100 million.
## Critical thinking
? Find the 10 closest product names to a user's typo among 5 million names, in 20 ms. How?
Never compute 5 million distances. Generate candidates first: an index of letter triples, or deletions of up to 2 letters (SymSpell), or a trie with an automaton. Then compute the exact distance with a band for a few hundred candidates. Then order by distance *and popularity*: "iphne" should give "iphone", not a rare name with the same distance.
? A diff tool shows a correct but confusing diff. Is there a bug?
The shortest edit script is often not unique, and the shortest one may match unrelated lines such as `}` or empty lines. Patience and histogram diff first match lines that are unique or rare, which follows the structure better, though the diff may be longer. The mathematically best result and the most useful one are different goals.
? Two 50 KB documents are compared for each upload and the server is overloaded. What do you change?
50,000^2 = 2.5 x 10^9 cells per pair. Remove the common start and end first: often 95% of the text. Compare lines or paragraphs by hash, then letters only inside changed parts. Set a limit and return "too different". And since inputs come from users, a hard time limit is needed, because the worst case is quadratic.
? When would you *not* treat all edits as equal?
Nearly always in real products. Keys that are neighbours on the keyboard are confused more often, as are letters that sound alike. OCR confuses `rn` with `m`. Learn the costs from real corrections. The algorithm stays the same and only the cost function changes, but then the band and bit tricks need care, because they assume unit costs.
## FAQ
? What is the difference between substring and subsequence?
A substring is continuous. A subsequence can skip letters.
? Can I use only one row?
Yes, with one extra variable for the diagonal value. But you lose the path.
? Is LCS the same as edit distance?
It equals edit distance without replacement: n + m - 2 x LCS.

## Concept
Let `dp[i][j]` be the fewest edits that turn the first i letters of A into the first j letters of B. An edit is: insert, delete or replace one letter.

Look at the two **last** letters.

- **They are equal.** They cost nothing. The answer is `dp[i-1][j-1]`.
- **They differ.** One of three things happened last, so take 1 plus the smallest of:
  replace: `dp[i-1][j-1]`, delete from A: `dp[i-1][j]`, insert into A: `dp[i][j-1]`.

The first row and column are simple: from or to the empty text costs one edit per letter. Fill the table row by row, and the last cell is the answer.

**Longest common subsequence (LCS)** uses the same table. Equal letters: 1 + the diagonal. Different letters: the larger of the cell above and the cell on the left.

## Problem
A user types "recieve". Which word was meant? A reviewer opens a new version of a file. What changed? Comparing position by position fails at once: after one inserted letter, everything behind it looks different.

You need the best way to *line up* both texts, with gaps. The number of ways to do this grows exponentially with the length. But there are only n x m pairs of beginnings, and each needs one small decision.

## Pros and cons
+ Exact: it finds the smallest number of edits, and also which ones
+ Flexible: each kind of edit can have its own cost
+ Two rows of memory are enough if you need only the number
- O(n x m) time: two texts of 100,000 letters need 10 billion cells
- The list of edits needs the full table, or Hirschberg's method with about twice the work
- It does not understand moved blocks: moving a paragraph counts as deleting and inserting it

=== intervaldp
title: Interval dynamic programming
short: Interval DP
kind: Algorithm
summary: Solve every short range first, then build longer ranges from them.
viz: matrix
use: Joining, splitting or removing neighbours; Best order for a chain of operations; Bracket and grammar problems
avoid: Only the ends change: two pointers may be enough; n is above about 500 without a speedup
remember: Loop over length, then start, then split; Ask which step is last, not first; O(n^2) states x O(n) splits
problems: Burst balloons
## Concept
The state is a range (i, j). Its answer depends only on ranges inside it. So the order is by **length**: all ranges of length 1, then 2, and so on.

The key question is how to cut. If you choose the *first* operation, the parts often still affect each other. If you choose the **last** one, everything else is finished by then, and the two sides are independent.
## Under the hood
### The standard form
`cost(i, j) = min over k in [i, j) of cost(i, k) + cost(k + 1, j) + join(i, k, j)`

There are n^2 / 2 states and up to n splits: about n^3 / 6 steps. For n = 500 that is 21 million.

### Knuth's speedup
If the join cost w(i, j) does not depend on k and satisfies the *quadrangle inequality* (and grows with the range), the best split moves only one way: `split(i, j-1) <= split(i, j) <= split(i+1, j)`. Searching only between them makes the total O(n^2). It was found for optimal binary search trees. It works for merging neighbouring stones, where w is a range sum.

### Matrix chain in practice
A (10 x 1000), B (1000 x 5), C (5 x 500). (AB)C costs 10 x 1000 x 5 + 10 x 5 x 500 = 75,000. A(BC) costs 1000 x 5 x 500 + 10 x 1000 x 500 = 7,500,000: 100 times more. Database join ordering is the bigger brother of this problem: query planners use DP over *sets* of tables. For pure chains there is an O(n log n) method (Hu-Shing).

### Parsing
CYK parsing asks for each range of a text: "which grammar rules can produce it?" It is interval DP with sets as values: O(n^3 x size of the grammar).
## Correctness
**Independence:** fix the last operation at k. All earlier operations happen fully inside (i, k) or fully inside (k+1, j), and neither side sees the other. So the total is the sum, and each part must be optimal by itself.

**Balloons:** for "first balloon to burst", the neighbours of the rest change, so the parts are connected. For the *last* balloon k in the open range (i, j), its neighbours at that moment are exactly i and j. The left part (i, k) and the right part (k, j) have fixed borders. This change of view is the whole solution.

**Order:** every part is shorter than (i, j), so a loop over the length is a valid order.
## Code
Matrix chain with brackets, and stone merging with Knuth's speedup.
```python
def matrix_chain(sizes):                     # matrix i is sizes[i] x sizes[i + 1]
    n = len(sizes) - 1
    cost = [[0] * n for _ in range(n)]
    split = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):           # short ranges first
        for i in range(n - length + 1):
            j = i + length - 1
            cost[i][j], split[i][j] = min(
                (cost[i][k] + cost[k + 1][j] + sizes[i] * sizes[k + 1] * sizes[j + 1], k)
                for k in range(i, j))
    def show(i, j):
        if i == j:
            return chr(65 + i)
        k = split[i][j]
        return "(" + show(i, k) + show(k + 1, j) + ")"
    return cost[0][n - 1], show(0, n - 1)

def merge_stones(piles):                     # join neighbours, cost = sum. O(n^2)
    n = len(piles)
    total = [0]
    for p in piles:
        total.append(total[-1] + p)
    cost = [[0] * n for _ in range(n)]
    split = [[i] * n for i in range(n)]
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            lo, hi = split[i][j - 1], min(split[i + 1][j], j - 1)
            best, k = min((cost[i][k] + cost[k + 1][j], k) for k in range(lo, hi + 1))
            cost[i][j], split[i][j] = best + total[j + 1] - total[i], k
    return cost[0][n - 1]
```
## Problem
There are exponentially many ways to put brackets on a chain: the Catalan numbers. For 20 matrices there are 1.77 billion orders. But there are only 210 different ranges. Every order is built from these ranges, so solve each range once.
## Why
| Structure of the problem | State |
|---|---|
| Decisions from left to right | Index |
| Join or remove neighbours inside | Range (i, j) |
| Only the two ends are taken | Range (i, j), but O(1) choices: O(n^2) |
| Any two items can be joined, not only neighbours | Huffman (greedy) |
| Any subset can come first | Bitmask |
## Pros and cons
+ Turns exponential orders into O(n^3)
+ One loop pattern for a whole family of problems
+ Reconstruction is easy: store the split
- O(n^3) time limits n to some hundreds
- O(n^2) memory
- Finding the right "last step" needs practice
- Loop order mistakes give plausible wrong numbers
## Worked example
**Matrices A 10x30, B 30x5, C 5x60.** sizes = [10, 30, 5, 60].

| Range | Calculation | Cost |
|---|---|---|
| A, B, C | one matrix | 0 |
| AB | 10 x 30 x 5 | 1,500 |
| BC | 30 x 5 x 60 | 9,000 |
| ABC, last cut after A | 0 + 9,000 + 10 x 30 x 60 = 27,000 | |
| ABC, last cut after B | 1,500 + 0 + 10 x 5 x 60 = **4,500** | best |

The best order is (AB)C: 6 times cheaper. The thin middle size, 5, should be used early, because it makes the intermediate result small.
## Critical thinking
? Burst Balloons: a candidate defines dp(i, j) as "best score for bursting balloons i to j first". Why does this fail?
After the inner ones are gone, the neighbours of later balloons are different, so the score of the rest depends on what was burst. The parts are not independent. Turning it around (which is burst *last*) fixes the neighbours. When a DP does not separate, try to reverse time before adding more state.
? A query joins 12 tables. Does the database try all orders?
It uses DP over subsets, about 3^12 = 531,441 splits, often only with linear plans or connected joins. Above a limit (12 in PostgreSQL by default) it switches to a genetic search, because planning would take longer than the query. And the costs are based on row estimates, which are often wrong by factors of 10 or more. Better statistics usually help more than a better search.
? Two players take numbers from either end of a row. How do you compute the best result for the first?
State (i, j) = best *difference* between the player to move and the other. `d(i, j) = max(a[i] - d(i+1, j), a[j] - d(i, j-1))`. Using the difference removes the "whose turn" from the state. O(n^2), because there are only two choices. The trick of scoring from the view of the player to move is called negamax.
? n is 5,000 and the cost is O(n^3). What is your plan?
Check for Knuth's condition: does the best split move one way? Test it by brute force on small random inputs before proving it. That gives 25 million steps. Otherwise ask if only the ends matter, if a greedy proof exists, or if an approximation (split at the best local place) is acceptable, and compare its error on small cases with the exact DP.
## FAQ
? How do I know it is interval DP?
Words such as "merge neighbours", "remove from the middle", "add brackets", "palindrome", and a small n (100 to 500).
? Memo or loops?
Both work. The memo avoids mistakes in the order of ranges.
? Is the longest palindromic subsequence interval DP?
Yes, with O(1) choices: compare the two ends.
=== bitdp
title: Bitmask dynamic programming
short: Bitmask DP
kind: Algorithm
summary: Use the bits of one number to remember which items are already used.
viz: tsp
use: Visiting or assigning up to about 20 items; Order matters for cost, but the history does not
avoid: More than about 20 to 24 items; Items are independent of each other
remember: n! orders become 2^n sets; Smaller masks come before larger ones; Subsets of subsets cost 3^n
problems: Shortest round trip
## Concept
Bit i of an integer is 1 if item i was used. So a set of up to 20 items is one number below 2^20, about a million. It can be an array index.

**Travelling salesman (Held-Karp):** `best[mask][last]` is the cheapest way to visit exactly the cities in `mask` and end at `last`. The next step adds one city. The order of earlier cities is forgotten, because it cannot affect the future.
## Under the hood
### From n! to 2^n
| n | n! | n^2 x 2^n |
|---|---|---|
| 10 | 3.6 million | 102,400 |
| 15 | 1.3 x 10^12 | 7.4 million |
| 20 | 2.4 x 10^18 | 419 million |

Held-Karp needs O(2^n x n^2) time and O(2^n x n) memory. For n = 20 with 4 bytes per value that is 84 MB. Fixing the start city halves both.

### Three common shapes
1. **Set and last item:** paths and orders. 2^n x n states.
2. **Set only:** the next position is implied by the number of bits. Assign person number `popcount(mask)`. 2^n states, n choices.
3. **Set of sets:** "split items into groups". For each mask go through all its *submasks*. The total is 3^n, because each item is in the submask, in the rest, or outside.

### Submask loop
`sub = (sub - 1) & mask` goes through all submasks from large to small. Subtracting 1 clears the lowest bit and sets the bits below. The AND removes those outside the mask.

### Sum over subsets
To get for every mask the sum over all its submasks, do not use 3^n. Handle one bit at a time: `for each bit: for each mask with this bit: f[mask] += f[mask ^ bit]`. This is a prefix sum in n dimensions: O(n x 2^n).

### Broken profile
For tiling a grid with a small width w, the mask describes which cells of the border line are filled. Moving cell by cell costs O(rows x w x 2^w).
## Correctness
**The state is complete:** the cost of continuing from (mask, last) depends only on where you are and which cities remain. So among all routes with the same (mask, last), only the cheapest can be part of a best tour. If a best tour used a worse one, exchange it.

**Order:** adding a city sets a bit, so the new mask is a larger number. A simple loop from 0 to 2^n - 1 is therefore a valid order.
## Code
Assignment, grouping by submasks, and sums over subsets.
```python
def assign(cost):                            # person i does one job, lowest total
    n = len(cost)
    best = [float("inf")] * (1 << n)
    best[0] = 0
    for mask in range(1 << n):
        person = mask.bit_count()            # the next person is implied
        if person == n:
            break
        for job in range(n):
            if not mask >> job & 1:
                new = mask | 1 << job
                best[new] = min(best[new], best[mask] + cost[person][job])
    return best[-1]

def fewest_trips(weights, limit):            # split items into groups. O(3^n)
    n = len(weights)
    if max(weights, default=0) > limit:
        return None
    total = [0] * (1 << n)
    for mask in range(1, 1 << n):
        low = mask & -mask
        total[mask] = total[mask ^ low] + weights[low.bit_length() - 1]
    trips = [0] + [n] * ((1 << n) - 1)
    for mask in range(1, 1 << n):
        low, sub = mask & -mask, mask
        while sub:
            if sub & low and total[sub] <= limit:    # the lowest item goes now
                trips[mask] = min(trips[mask], trips[mask ^ sub] + 1)
            sub = (sub - 1) & mask
    return trips[-1]

def subset_sums(f):                          # g[mask] = sum of f over all submasks
    g, bit = list(f), 1
    while bit < len(g):
        for mask in range(len(g)):
            if mask & bit:
                g[mask] += g[mask ^ bit]
        bit <<= 1
    return g
```
## Problem
A machine must drill 15 holes, and moving between them costs time. There are 15! = 1.3 trillion orders. But after drilling holes {1, 4, 7} and standing at 7, it does not matter if you came by 1-4-7 or 4-1-7, only which was cheaper. Remembering sets and not orders reduces the work by a factor of about 200,000.
## Why
| Situation | Method |
|---|---|
| Assign n people to n jobs, any n | Hungarian algorithm, O(n^3) |
| Order matters, n <= 20 | Bitmask DP |
| Order matters, n in the thousands | Heuristics: 2-opt, Or-opt, Lin-Kernighan |
| Exact tour for large n | Branch and cut (Concorde) |
| Groups, n <= 16 or so | Submask DP, 3^n |
| Sum limits with small numbers | Knapsack |
## Pros and cons
+ Exact for small sets, with simple code
+ Sets are array indexes: very fast
+ Works with almost any cost rule
- Exponential: each new item doubles time and memory
- Memory usually ends it before time does
- Unreadable without comments
- Easy to use where a polynomial algorithm exists
## Worked example
**Three people and jobs. Cost rows: P0 [4, 2, 8], P1 [4, 3, 7], P2 [3, 1, 6].**

| mask (jobs done) | Next person | Best cost |
|---|---|---|
| 000 | P0 | 0 |
| 001 | P1 | 4 |
| 010 | P1 | 2 |
| 100 | P1 | 8 |
| 011 | P2 | min(4 + 3, 2 + 4) = 6 |
| 101 | P2 | min(4 + 7, 8 + 4) = 11 |
| 110 | P2 | min(2 + 7, 8 + 3) = 9 |
| 111 | done | min(6 + 6, 11 + 1, 9 + 3) = **12** |

All three final options cost 12 here. Mask 011 was reached in two ways (P0 job 0 and P1 job 1, or the reverse), and only the better one, 6, was kept. That is the saving.
## Critical thinking
? A courier has 120 stops per day. Someone proposes Held-Karp. What do you propose?
2^120 is impossible. Start with nearest neighbour, then improve with 2-opt and Or-opt moves. This usually comes within about 5% of the best in milliseconds. Real routes also have time windows, traffic and vehicle limits, so use a routing solver. Exact methods are still useful: solve small clusters of 12 stops exactly, and use them to measure the quality of the heuristic.
? You use bitmask DP to assign 20 people to 20 jobs. It passes the tests. What do you say in review?
It works, but the Hungarian algorithm solves it in O(n^3) = 8,000 steps instead of 20 million, and also works for n = 500. Bitmask DP is right only if there are extra rules, such as "these two people must not both work at night", which break the polynomial method. Always check for a polynomial algorithm first.
? The table for n = 24 does not fit in memory. What can you do?
Process masks by number of bits, since layer k needs only layer k - 1. The largest layer, C(24, 12) = 2.7 million masks, is 6 times smaller than 2^24. Use an index for combinations. To get the path back, store choices on disk or solve again around the middle. Or use branch and bound with an MST lower bound, which often visits a small part.
? Is there a way to notice in the problem statement that bitmask DP is expected?
Yes: n <= 20 while other limits are large. Problem setters choose limits to match the intended cost. In real work the opposite is true: nobody promises that n stays small. So write the limit into the code and fail clearly when it is exceeded.
## FAQ
? How do I loop over the items in a mask?
Take the lowest bit with `mask & -mask`, use it, and clear it.
? Can I use more than two states per item?
Yes, with base 3 or two bits per item. The table grows to 3^n or 4^n.
? Is Held-Karp the best exact method known?
Its O(2^n n^2) bound has not been improved to a smaller base for general distances in decades. Practical solvers use other methods without that guarantee.
=== treedp
title: Dynamic programming on trees
short: Tree DP
kind: Algorithm
summary: Compute an answer for each subtree from the answers of its children, and even for every possible root.
viz: treedp
use: Best selection in a hierarchy; Longest path, sizes and sums in trees; An answer for each node as the root
avoid: Graphs with cycles: reduce them first; The tree is so deep that recursion fails
remember: Return a small summary to the parent; Return what can be extended, record what is complete; Rerooting gives all roots in O(n)
## Concept
Cutting one edge splits a tree in two independent parts. So the answer for a subtree depends on the rest only through its root. Let every node return a **small summary**, computed from the summaries of its children in postorder.

*Example, independent set:* choose nodes with the largest total value, but never a parent and its child together. Each node returns two numbers: best **with** me, and best **without** me.

- with(v) = value(v) + sum of without(child)
- without(v) = sum of max(with(child), without(child))
## Under the hood
### Return one thing, record another
For the longest path, a node can *offer* to its parent only one downward arm. But the best path may bend here and use two arms. So **return** the longest single arm, and **record** the best sum of two arms. Mixing these up is the most common bug in tree problems.

### Rerooting
"For each node, what is the sum of distances to all others?" One DFS per node is O(n^2). Rerooting needs two passes:

1. **Up:** compute sizes and the answer for one root.
2. **Down:** when the root moves from p to its child c, size(c) nodes get one step nearer, and n - size(c) nodes one step further. So `ans(c) = ans(p) - size(c) + (n - size(c))`.

In general, for a combine operation without an inverse (such as max), use prefix and suffix combinations over the children, or keep the best two values.

### Knapsack on a tree
"Choose k nodes" needs an array per node, and children are joined like a knapsack. It looks like O(n k^2). But if each loop is limited by the *real subtree sizes*, the total is only O(n^2): each pair of nodes is counted once, at their lowest common ancestor. With a limit of k it is O(n k).

### Beyond trees
Many NP-hard problems (independent set, colouring, dominating set) are linear on trees. Graphs that are "nearly trees" have small *treewidth* w, and the same DP works in time like 2^w x n. Compilers use this fact: control flow graphs of structured programs have small treewidth.
## Correctness
**Independent set, by induction on height.** Leaves are clear. For node v: if v is chosen, no child may be chosen, and the children's subtrees do not affect each other, so the best is the sum of without(c). If v is not chosen, each child's subtree is free, so take the better option of each. These two cases cover everything.

**Knapsack bound:** joining a child with b nodes to a part with a nodes costs a x b. That is the number of pairs (x, y) with x in one part and y in the other. Each pair of nodes is separated in this way exactly once, so the total is at most n(n-1)/2.
## Code
Independent set and diameter in one pass, and rerooting. No recursion.
```python
def order_from(tree, root=0):                # parents come before children
    parent, order = {root: None}, [root]
    for u in order:
        for v in tree[u]:
            if v not in parent:
                parent[v] = u
                order.append(v)
    return order, parent

def best_party(tree, value):                 # no parent together with a child
    order, parent = order_from(tree)
    yes, no = list(value), [0] * len(tree)
    for v in reversed(order):                # children first
        if parent[v] is not None:
            yes[parent[v]] += no[v]
            no[parent[v]] += max(yes[v], no[v])
    return max(yes[0], no[0])

def diameter(tree):                          # edges on the longest path
    order, parent = order_from(tree)
    arm, best = [0] * len(tree), 0
    for v in reversed(order):
        p = parent[v]
        if p is not None:
            best = max(best, arm[p] + arm[v] + 1)    # record: two arms meet at p
            arm[p] = max(arm[p], arm[v] + 1)         # return: one arm goes up
    return best

def distance_sums(tree):                     # for every node, O(n) in total
    order, parent = order_from(tree)
    n = len(tree)
    size, total = [1] * n, [0] * n
    for v in reversed(order):
        if parent[v] is not None:
            size[parent[v]] += size[v]
            total[parent[v]] += total[v] + size[v]
    for v in order[1:]:                      # move the root from parent to v
        total[v] = total[parent[v]] - size[v] + (n - size[v])
    return total
```
## Problem
A company has 10,000 people in a tree. Invite guests with the highest total fun, but never someone together with their direct boss. There are 2^10000 guest lists. In a general graph this is NP-hard. In a tree it takes one pass, because every subtree reports only two numbers.
## Why
| Question | Method |
|---|---|
| One answer from the bottom up | Tree DP |
| An answer for each root | Rerooting |
| Many path queries, values change | Heavy-light decomposition with a segment tree |
| Count paths with a property (length <= k) | Centroid decomposition, O(n log^2 n) |
| Subtree sums with updates | Euler tour and a Fenwick tree |
| Lowest common ancestor queries | Binary lifting or Euler tour with a sparse table |
## Pros and cons
+ Linear time for problems that are NP-hard on graphs
+ Clear structure: summary, combine, finish
+ Independent subtrees can run in parallel
- Works only for trees and graphs that are nearly trees
- Finding the smallest sufficient summary is not always easy
- Deep trees need an iterative version
- One changed value can affect all nodes above it
## Worked example
**Tree: 0 with children 1 and 2. Node 1 has children 3 and 4. Values: 0:10, 1:8, 2:3, 3:5, 4:6.**

| Node | with | without |
|---|---|---|
| 3 | 5 | 0 |
| 4 | 6 | 0 |
| 1 | 8 + 0 + 0 = 8 | 5 + 6 = 11 |
| 2 | 3 | 0 |
| 0 | 10 + 11 + 0 = **21** | max(8, 11) + max(3, 0) = 14 |

The best is 21: nodes 0, 3 and 4.

**Distance sums:** from node 0: 1 + 1 + 2 + 2 = 6. Move to node 1 (size 3 of 5): 6 - 3 + 2 = 5. Check: 1 (to 0) + 2 (to 2) + 1 + 1 = 5. Correct.
## Critical thinking
? The company tree now has "dotted line" managers, so some people have two bosses. What breaks?
The graph has cycles when directions are ignored, so subtrees are not independent, and the DP is wrong. If only a few extra edges exist, try both states for one end of each extra edge: 2^k runs of the tree DP. That works for k up to about 15. In general it is independent set, so NP-hard: use a solver or an approximation. Knowing how far you are from a tree tells you the cost.
? Place service replicas in a network tree so that every node is within distance 1 of a replica, with the fewest replicas. What is the summary?
Three states per node: "has a replica", "covered by a child", "needs cover from the parent". Greedy from the leaves also works: if any child needs cover, place one here. In the interview, name the states first, and then notice that a simple greedy rule follows from them. For real networks also include failures: two replicas in range need a larger summary.
? Your recursive solution passes with random trees and crashes on one test. Which tree is it?
A path: depth n. Random trees have a depth of about sqrt(n) (for uniformly random labelled trees), so tests do not find it. Compute an order with BFS and go through it backwards, as in the code above. It is also faster, because it avoids function calls.
? Values change often, and you need the independent set result after each change. How fast can it be?
A change affects all ancestors: O(depth), up to O(n). With heavy-light decomposition, write the DP step along a heavy path as a small matrix in the (max, +) algebra, and keep the products in segment trees. An update then costs O(log^2 n). This is called *dynamic DP*. It is a good example of how the segment tree works for any associative operation.
## FAQ
? What is the diameter of a tree?
The longest path between any two nodes. You can also find it with two BFS runs: farthest from any node, then farthest from that one (for weights that are not negative).
? Does the choice of root matter?
Not for the result, if the problem is symmetric. It only changes the order of the work.
? How do I store the parent in an undirected tree?
Pass it down in the DFS, or record it in the BFS order.
