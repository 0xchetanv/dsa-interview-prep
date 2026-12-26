# Topological sort
id: topo
summary: Put tasks in an order that respects "this before that".
viz: topo
---
## The problem it solves
To build software, you must compile a library before the program that uses it. To take Course C, you must first pass A and B. With hundreds of tasks, finding a valid order by hand is hard, and some sets of rules have **no** valid order because they form a loop.

Topological sort finds a valid order, or proves that none exists. It works for a **DAG**: a directed graph with no cycles.

## How it works
**Kahn's algorithm:**

1. For each task, count what it still waits for. This is its *in-degree*.
2. Put every task that waits for nothing in a queue.
3. Take one, output it, and reduce the count of each task that depended on it. If a count becomes 0, add that task to the queue.
4. If you output fewer tasks than exist, the rest are in a cycle or depend on one.

**DFS version:** finish all tasks that come after a node, then add the node to a list. Reverse the list at the end. You must also check for cycles.

## Cost
Time O(V + E), space O(V). Kahn with a heap in place of the queue gives the smallest order alphabetically, at O((V + E) log V) at most.

## Pros and cons
+ Linear time
+ Finds cycles as part of the same work
+ Shows what can run in parallel: everything in the queue at the same moment
- Only works without cycles
- There are usually many valid orders, so do not test for one exact order
- Small changes to the graph may need a full recompute

## Traps
- **Edge direction.** "A needs B" means the edge goes B to A. Write one example before coding.
- **Duplicate edges.** If you count an edge twice, also reduce it twice. A plain list does this correctly. A set of neighbours with a separate counter may not.
- **Nodes without edges.** They must still be in the output.

## At principal level
- **Schedulers.** Build tools (Bazel, Make) and data pipelines (Airflow) run on DAGs. The *critical path*, the longest chain by time, is the least possible duration even with unlimited machines. Speeding up anything else does not help.
- **Real systems add failure.** Retry, time limits, partial re-runs. Tasks should be safe to run twice.
- **Cycles in service calls** cause start-up deadlocks and spreading failures. Check the dependency graph automatically in the build.

## Problems
### Course order | Medium | Kahn's algorithm
There are n courses. A pair `(course, needs)` means `needs` comes first. Return a valid order, or an empty list.
@hint Which course can you take first? What changes after you take it?
@approach Use in-degrees and a queue. Compare the output length with n to detect a cycle.
@cost Time O(V + E), space O(V + E).
```python
from collections import deque

def course_order(n, pairs):
    after = [[] for _ in range(n)]
    waiting = [0] * n
    for course, needs in pairs:
        after[needs].append(course)
        waiting[course] += 1
    queue = deque(c for c in range(n) if waiting[c] == 0)
    order = []
    while queue:
        c = queue.popleft()
        order.append(c)
        for nxt in after[c]:
            waiting[nxt] -= 1
            if waiting[nxt] == 0:
                queue.append(nxt)
    return order if len(order) == n else []
```
@followup To show the user *which* courses form the loop, run a DFS on the nodes that are left and print the path.
### Alien dictionary | Hard | Build the graph first
Words are sorted by an unknown alphabet. Return a possible order of the letters, or an empty string if impossible.
@hint What can you learn from two neighbouring words? Only from the first letter that differs.
@approach Compare neighbours and add one edge for the first difference. If a longer word comes before its own prefix, the input is wrong. Then use topological sort.
@cost Time O(total letters), space O(letters + edges).
```python
from collections import deque

def alien_order(words):
    after = {ch: set() for word in words for ch in word}
    waiting = {ch: 0 for ch in after}
    for a, b in zip(words, words[1:]):
        for x, y in zip(a, b):
            if x != y:
                if y not in after[x]:
                    after[x].add(y)
                    waiting[y] += 1
                break
        else:
            if len(a) > len(b):
                return ""                    # "abc" before "ab"
    queue = deque(ch for ch in waiting if waiting[ch] == 0)
    out = []
    while queue:
        ch = queue.popleft()
        out.append(ch)
        for nxt in after[ch]:
            waiting[nxt] -= 1
            if waiting[nxt] == 0:
                queue.append(nxt)
    return "".join(out) if len(out) == len(after) else ""
```
@followup How do you know if the order is unique? The queue must never hold more than one letter.
### Shortest project time | Medium | Critical path
Each task has a duration and a list of tasks it needs. With unlimited workers, what is the shortest total time? The tasks have no cycles.
@hint When can a task start? When the *last* of its needs is finished.
@approach Process in topological order. Each task's finish time is its duration plus the largest finish time of its needs.
@cost Time O(V + E), space O(V + E).
```python
from collections import deque

def project_time(duration, needs):
    after = {t: [] for t in duration}
    waiting = {t: len(needs.get(t, [])) for t in duration}
    for task, required in needs.items():
        for r in required:
            after[r].append(task)
    start = {t: 0 for t in duration}
    queue = deque(t for t in duration if waiting[t] == 0)
    total = 0
    while queue:
        t = queue.popleft()
        end = start[t] + duration[t]
        total = max(total, end)
        for nxt in after[t]:
            start[nxt] = max(start[nxt], end)
            waiting[nxt] -= 1
            if waiting[nxt] == 0:
                queue.append(nxt)
    return total
```
@followup With only k workers, the general problem is NP-hard. Real schedulers use a simple rule: start the ready task with the longest chain after it.

## Q&A
? Kahn or DFS: which do you prefer?
Kahn. It has no recursion, finds cycles by counting, and shows which tasks can run in parallel. DFS is shorter if I already need DFS for something else.
? Why does Kahn's algorithm detect cycles?
Every node in a cycle waits for another node in that cycle. None of them ever reaches zero, so none is output.
? Can a graph with a cycle be partly ordered?
Yes. Group each cycle into one node (a strongly connected component). The graph of groups has no cycles, so you can order the groups. Tarjan's algorithm finds them in O(V + E).
? How do you run tasks in parallel safely?
Give workers every task whose count is zero. When one finishes, reduce the counts of its followers atomically. Whoever brings a count to zero schedules that task.
? Why is longest path easy in a DAG but hard in a general graph?
In a DAG, you process nodes in order, so each node's best value is final before it is used. With cycles there is no such order, and the simple longest path problem is NP-hard.

## Quiz
? Kahn's algorithm outputs 7 of 10 nodes. What do you know?
* The graph has a cycle
- The graph is not connected
- There are 3 separate cycles
- The input had duplicate edges
= The 3 remaining nodes are in a cycle or come after one.
? What limits total build time when you have unlimited machines?
* The longest chain of dependent tasks
- The number of tasks
- The slowest single task
- The number of edges
= Tasks in a chain cannot overlap, so their times add up.
