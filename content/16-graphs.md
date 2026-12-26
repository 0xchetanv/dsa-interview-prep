# Graphs, BFS and DFS
id: graphs
summary: Things and the connections between them, and two ways to explore them.
viz: bfs,dfs
---
## The problem it solves
Roads between cities, friends of friends, web links, services that call services. In a tree every item has one parent. In real life, connections can go anywhere and form loops.

Searching carelessly in a graph with loops never ends. BFS and DFS explore everything **exactly once**, by remembering what was already visited.

Many questions hide a graph. A grid is a graph: cells are nodes, and neighbours are edges. A puzzle is a graph: positions are nodes, and moves are edges. **Finding the graph is often the hard part.**

## How it works
**Two ways to store it** (V = nodes, E = edges):

| | Adjacency list | Adjacency matrix |
|---|---|---|
| Memory | O(V + E) | O(V^2) |
| Is there an edge a-b? | O(degree) | O(1) |
| List all neighbours | O(degree) | O(V) |
| Best for | Most real graphs, with few edges per node | Small or dense graphs |

**BFS** uses a queue. It visits everything 1 step away, then 2 steps, then 3. So the first time it reaches a node, it used the **fewest edges**.

**DFS** uses a stack or recursion. It goes as deep as possible, then returns. It is natural for cycles, ordering, connected parts, and any question about paths.

**Directed cycle check uses three colours.** White: not seen. Grey: on the current path. Black: finished. An edge to a *grey* node means a cycle. An edge to a black node is fine.

## Cost
Both are O(V + E) time with an adjacency list, and O(V) extra space. On an r x c grid that is O(r x c).

## Pros and cons
+ BFS gives the shortest path when every edge costs the same
+ DFS uses little memory on wide, shallow graphs, and shows structure such as cycles
+ Both are linear in the size of the graph
- BFS may hold a whole level in memory, which can be huge
- DFS does not find shortest paths, and deep graphs overflow the recursion stack
- Neither handles different edge costs: use Dijkstra

## Traps
- **Mark as visited when you add to the queue**, not when you remove. If you wait, one node can enter the queue many times.
- **Parts that are not connected.** Loop over all nodes and start a search from each unvisited one.
- **Undirected cycle check.** Ignore the edge you just came from.
- **Directed or not?** Ask. Forgetting to add the reverse edge is a common bug.

## At principal level
- **Graphs that do not fit on one machine.** Each BFS step becomes a network exchange. Popular nodes (a celebrity with 100 million followers) make one machine slow. Common answers: limit the depth, precompute for popular nodes, or sample.
- **Two-sided search.** With about b neighbours per node, BFS to depth d visits about b^d nodes. Searching from both ends visits about 2 x b^(d/2). For b = 100 and d = 6 that is 2 million instead of 1 trillion.
- **Garbage collectors use graph search.** Mark-and-sweep starts from roots and marks what it can reach. The three-colour idea lets it run while the program runs.

## Problems
### Number of islands | Medium | Connected parts
In a grid of 1 (land) and 0 (water), count the groups of connected land.
@hint When you find land you have not seen, how do you make sure to count its whole island only once?
@approach For each unseen land cell, count one island and use BFS to mark all of it.
@cost Time O(r x c), space O(r x c) for the visited marks.
```python
from collections import deque

def count_islands(grid):
    rows, cols = len(grid), len(grid[0])
    seen = [[False] * cols for _ in range(rows)]
    islands = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 0 or seen[r][c]:
                continue
            islands += 1
            seen[r][c] = True
            queue = deque([(r, c)])
            while queue:
                y, x = queue.popleft()
                for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                    if (0 <= ny < rows and 0 <= nx < cols
                            and grid[ny][nx] == 1 and not seen[ny][nx]):
                        seen[ny][nx] = True
                        queue.append((ny, nx))
    return islands
```
@followup If land is added over time, use union-find. If the grid is too large for memory, process it row by row with union-find on the border.
### Rotting oranges | Medium | BFS from many starts
2 is rotten, 1 is fresh, 0 is empty. Each minute, rot spreads to neighbours. How many minutes until none is fresh? Return -1 if impossible.
@hint All rotten oranges spread at the same time. Do you need one BFS for each?
@approach Put all rotten oranges in the queue at the start. Each BFS level is one minute. Count the fresh ones to detect the impossible case.
@cost Time O(r x c), space O(r x c).
```python
from collections import deque

def minutes_to_rot(grid):
    grid = [row[:] for row in grid]          # do not change the input
    rows, cols = len(grid), len(grid[0])
    queue = deque()
    fresh = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 2:
                queue.append((r, c))
            elif grid[r][c] == 1:
                fresh += 1
    minutes = 0
    while queue and fresh:
        minutes += 1
        for _ in range(len(queue)):          # one full level
            r, c = queue.popleft()
            for y, x in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                if 0 <= y < rows and 0 <= x < cols and grid[y][x] == 1:
                    grid[y][x] = 2
                    fresh -= 1
                    queue.append((y, x))
    return -1 if fresh else minutes
```
@followup "Distance from every cell to the nearest hospital" is the same: start from all hospitals at once.
### Word ladder | Hard | Hidden graph
Change one letter at a time to go from one word to another. Every step must be in the dictionary. Return the number of words in the shortest chain, or 0.
@hint What are the nodes? What are the edges? Which search gives the fewest steps?
@approach Words are nodes. Edges join words that differ by one letter. Try all 26 letters at each position and check a set.
@cost Time O(N x L^2 x 26) for N words of length L, because building each new word costs O(L). Space O(N x L).
```python
from collections import deque

def ladder_length(begin, end, words):
    unused = set(words)
    if end not in unused:
        return 0
    unused.discard(begin)
    queue = deque([(begin, 1)])
    while queue:
        word, steps = queue.popleft()
        if word == end:
            return steps
        for i in range(len(word)):
            for ch in "abcdefghijklmnopqrstuvwxyz":
                other = word[:i] + ch + word[i + 1:]
                if other in unused:
                    unused.remove(other)
                    queue.append((other, steps + 1))
    return 0
```
@followup Search from both ends and always expand the smaller side.
### Clone a graph | Medium | DFS + map
Make a full copy of a connected graph that may have loops.
@hint How do you avoid copying the same node twice, or going around a loop forever?
@approach Keep a map from old node to new node. Store the copy in the map *before* visiting its neighbours.
@cost Time O(V + E), space O(V).
```python
class GraphNode:
    def __init__(self, val):
        self.val = val
        self.neighbors = []

def clone_graph(start):
    if start is None:
        return None
    copies = {start: GraphNode(start.val)}
    stack = [start]
    while stack:
        node = stack.pop()
        for nb in node.neighbors:
            if nb not in copies:
                copies[nb] = GraphNode(nb.val)
                stack.append(nb)
            copies[node].neighbors.append(copies[nb])
    return copies[start]
```
@followup The same map trick is used when you serialise objects that point to each other.

## Q&A
? When do you use BFS and when DFS?
BFS for the fewest steps, or things near the start. DFS for cycles, ordering, connected parts, or exploring all paths. If either works, choose by shape: BFS memory grows with width, DFS memory with depth.
? Why does BFS find the shortest path in an unweighted graph?
The queue always holds nodes in order of distance. Every node at distance d is processed before any at d + 1. So the first arrival uses the fewest edges.
? How do you detect a cycle in a directed graph?
DFS with three states. An edge to a node on the current path is a cycle. Or run a topological sort with Kahn's algorithm: if some nodes are never output, there is a cycle.
? Why is "visited" alone not enough for a directed cycle check?
Two paths can lead to the same finished node without a loop, for example A to B to D and A to C to D. You must know if the node is still on the *current* path.
? How would you find "people you may know" at large scale?
Friends of friends, ranked by number of shared friends. Precompute offline for most users, limit work for users with huge friend lists, store the results, and refresh them. A live BFS across machines for each request is too slow.

## Quiz
? When should BFS mark a node as visited?
* When it is added to the queue
- When it is removed from the queue
- After its neighbours are processed
- It does not matter
= Marking late lets several neighbours add the same node, which wastes time and memory.
? A directed DFS finds an edge to a node that is completely finished. Is this a cycle?
* No
- Yes
- Only if the graph is connected
- Only if there are weights
= Only an edge to a node on the current path closes a loop.
