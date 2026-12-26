# Shortest paths
id: paths
summary: The cheapest way from A to B when each step has a different cost.
viz: dijkstra
---
## The problem it solves
BFS finds the path with the fewest roads. But one long highway may cost more than three short streets. When edges have different costs, the fewest steps is not the cheapest.

Trying every path is hopeless, because the number of paths can be exponential. Shortest path algorithms use one fact: **a shortest path is made of shortest paths**. So you can keep the best known cost to each node and improve it step by step.

## How it works
**Relaxing an edge** is the basic step: "I can reach u with cost 5, and u to v costs 2. If v's best is more than 7, make it 7."

**Dijkstra.** Always take the unfinished node with the smallest known cost, and relax its edges. When a node is taken, its cost is final. Why? Any other route would go through a node that already costs at least as much, and edges cannot reduce the cost. This is why **negative edges break it**.

**Bellman-Ford.** Relax *every* edge, V - 1 times. Slower, but negative edges are fine. If something still improves in one more round, there is a negative cycle.

**0-1 BFS.** If costs are only 0 or 1, use a deque. Put cost-0 moves at the front and cost-1 moves at the back.

**Floyd-Warshall.** All pairs. For each middle node k, ask if going through k is better.

**A\*.** Dijkstra plus a guess of the distance left. If the guess never overestimates, the result is still the best.

## Cost
| Algorithm | Use when | Time |
|---|---|---|
| BFS | All edges cost the same | O(V + E) |
| 0-1 BFS | Costs are 0 or 1 | O(V + E) |
| DAG order | No cycles, negatives allowed | O(V + E) |
| Dijkstra with a heap | No negative edges | O((V + E) log V) |
| Bellman-Ford | Negative edges, or limited number of edges | O(V x E) |
| Floyd-Warshall | All pairs, V up to about 500 | O(V^3) |

## Pros and cons
+ Dijkstra finds the cost to every node in one run, or can stop early at the target
+ Bellman-Ford handles negative edges and finds negative cycles
+ Floyd-Warshall is four lines of code
- Dijkstra gives wrong answers with negative edges, without any warning
- Bellman-Ford is slow on large graphs
- Floyd-Warshall needs O(V^2) memory

## Traps
- **Stopping when the target is first *seen*.** It is final only when it is *taken* from the heap.
- **Not skipping old heap entries.** Check `if d > dist[u]: continue`.
- **State is more than the node.** With "at most k stops" or "one free ticket", the state is (node, stops used).
- **Adding a constant to remove negative edges.** This is wrong, because paths with more edges get more added.

## At principal level
- **Maps do not run plain Dijkstra.** Continental road graphs have tens of millions of nodes. Methods such as contraction hierarchies do heavy work in advance, then answer in about a millisecond. The trade-off: live traffic changes edge costs and makes the prepared data old.
- **Network routing.** Link-state protocols such as OSPF run Dijkstra on each router. Distance-vector protocols use the Bellman-Ford idea, which spreads bad news slowly ("count to infinity").
- **Reliability as a path problem.** To maximise a product of probabilities, use `-log(p)` as the cost and find the shortest path.

## Problems
### Cheapest route to all nodes | Medium | Dijkstra
Given edges `(from, to, cost)` with no negative costs, return the cheapest cost from a start to every node.
@hint Which node's cost can you be sure of right now?
@approach Heap of (cost, node). Skip entries that are out of date.
@cost Time O((V + E) log V), space O(V + E).
```python
import heapq

def dijkstra(n, edges, start):
    graph = [[] for _ in range(n)]
    for u, v, cost in edges:
        graph[u].append((v, cost))
    dist = [float("inf")] * n
    dist[start] = 0
    heap = [(0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                         # an old entry
        for v, cost in graph[u]:
            if d + cost < dist[v]:
                dist[v] = d + cost
                heapq.heappush(heap, (dist[v], v))
    return dist
```
@followup To return the path, store the previous node each time you improve a cost, then walk back from the target.
### Cheapest flight with at most k stops | Medium | Limited Bellman-Ford
Find the cheapest price from a to b using at most k stops in between. Return -1 if impossible.
@hint k stops means at most k + 1 flights. What does Bellman-Ford know after each round?
@approach After round i, costs are correct for paths with at most i edges. Run k + 1 rounds. Use a *copy* of the last round, so one round cannot use two new flights.
@cost Time O(k x E), space O(V).
```python
def cheapest_flight(n, flights, src, dst, k):
    INF = float("inf")
    cost = [INF] * n
    cost[src] = 0
    for _ in range(k + 1):
        nxt = cost[:]
        for u, v, price in flights:
            if cost[u] + price < nxt[v]:
                nxt[v] = cost[u] + price
        cost = nxt
    return cost[dst] if cost[dst] < INF else -1
```
@followup Why does plain Dijkstra fail here? A cheaper route to a city may use too many stops, so you must also keep the more expensive route with fewer stops.
### Bellman-Ford with cycle check | Medium | Negative edges
Return the distances from the start, or `None` if a negative cycle can be reached.
@hint A shortest path without cycles has at most V - 1 edges. What does an improvement in round V mean?
@approach Relax all edges V - 1 times, stopping early if nothing changes. One more improvement proves a negative cycle.
@cost Time O(V x E), space O(V).
```python
def bellman_ford(n, edges, start):
    dist = [float("inf")] * n
    dist[start] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, cost in edges:
            if dist[u] + cost < dist[v]:
                dist[v] = dist[u] + cost
                changed = True
        if not changed:
            break
    for u, v, cost in edges:
        if dist[u] + cost < dist[v]:
            return None
    return dist
```
@followup Currency exchange: with cost `-log(rate)`, a negative cycle is a profitable loop of trades.

## Q&A
? Why does Dijkstra fail with negative edges?
It decides a node is final when it takes it. A later negative edge could make a cheaper route to that node, but Dijkstra has already used the old cost.
? How do you choose a shortest path algorithm?
Ask about costs. All equal: BFS. Only 0 and 1: 0-1 BFS. No negatives: Dijkstra. Negatives: Bellman-Ford, or topological order if there are no cycles. All pairs on a small graph: Floyd-Warshall.
? What makes A* correct?
The guess must never be more than the true remaining cost. If it is also consistent (it never drops by more than the cost of the edge), each node is processed once. A guess of 0 makes A* the same as Dijkstra.
? Your graph is very dense. Is the heap still a good idea?
Maybe not. With E near V^2, a heap costs O(V^2 log V). A simple array scan for the smallest costs O(V^2) in total and is better.
? How do you find the k-th shortest path or a backup route?
For a backup, remove or penalise the edges already used and search again. For the exact k best simple paths, use Yen's algorithm, which runs Dijkstra many times.

## Quiz
? In Dijkstra, when is a node's distance final?
* When it is taken from the heap for the first time
- When it is first added to the heap
- After V - 1 rounds
- When all its neighbours are seen
= With no negative edges, nothing still in the heap can lead to a cheaper route.
? A graph has negative edges but no cycles at all. What is the fastest correct choice?
* Relax edges in topological order
- Dijkstra
- Bellman-Ford
- Floyd-Warshall
= In topological order, each node's distance is final before you use it. That is O(V + E).
