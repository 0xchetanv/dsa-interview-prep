# Heaps and priority queues
id: heaps
summary: Always know the most important item, without sorting everything.
viz: heap
---
## The problem it solves
A hospital must always treat the most urgent patient next, while new patients keep arriving. If you keep a sorted array, each arrival costs O(n). If you keep an unsorted list, each "who is next?" costs O(n).

A heap does both in O(log n). It keeps data only *partly* sorted, which is just enough to know the first item.

## How it works
A **min-heap** is a binary tree where every parent is less than or equal to its children. So the smallest item is at the top. The two children have no order between them.

The tree is always full from left to right, so it fits in an array without pointers. With positions from 0:

- Children of `i` are at `2i + 1` and `2i + 2`.
- Parent of `i` is at `(i - 1) // 2`.

**Push:** put the item at the end. While it is smaller than its parent, swap up.

**Pop:** take the top. Move the last item to the top. While it is larger than a child, swap it with the *smaller* child.

## Cost
| Operation | Cost |
|---|---|
| Look at the top | O(1) |
| Push, pop | O(log n) |
| Build from n items | O(n) |
| Find any other item | O(n) |

## Pros and cons
+ Fast access to the smallest (or largest) item while data changes
+ Stored in a plain array with no pointers
+ A heap of size k handles an endless stream in constant memory
- Only the top is easy to reach
- Finding, changing or deleting another item needs an extra index map
- Not stable: equal priorities can come out in any order

## Traps
- **Wrong heap for top k.** For the k *largest*, use a *min*-heap of size k. The top is the weakest of the winners, the one to replace.
- **Python has a min-heap by default.** The classic way to get a max-heap is to push negative numbers.
- **Ties.** `(priority, task)` compares tasks when priorities are equal, and may crash. Add a counter: `(priority, count, task)`.

## At principal level
- **Lazy delete.** Instead of removing an old entry, mark it as dead and skip it when it reaches the top. Simple, but clean up if dead entries become the majority.
- **Timers.** A heap costs O(log n) per timer. With millions of timers that are mostly cancelled, a *timing wheel* gives O(1) insert and cancel, at the cost of precision. Kafka and the Linux kernel use timing wheels.
- **Starvation.** With strict priority, low-priority work may never run. Raise priority with age, or give each class a share.
- **d-ary heaps.** Four children per node make the tree shorter and use cache lines better. Pushes get cheaper, and pops do more comparisons per level.

## Problems
### Merge k sorted lists | Hard | Heap of heads
Merge k sorted lists into one sorted list.
@hint At any time, only k items can be the next smallest. Which ones?
@approach Keep the current first item of each list in a min-heap. Take the smallest, then push the next item from the same list.
@cost Time O(N log k) for N items in total. Space O(k) besides the output.
```python
import heapq

def merge_k(lists):
    heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]
    heapq.heapify(heap)
    out = []
    while heap:
        value, i, j = heapq.heappop(heap)
        out.append(value)
        if j + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
    return out
```
@followup This is the merge step of external sorting and of LSM-tree compaction in databases such as RocksDB.
### Median of a stream | Hard | Two heaps
Numbers arrive one at a time. Return the median at any moment.
@hint You only need the middle. What if you keep the smaller half and the larger half separately?
@approach A max-heap holds the smaller half, a min-heap the larger half. Pass each new number through the small half into the large half, then balance the sizes.
@cost Add O(log n), median O(1), space O(n).
```python
import heapq

class RunningMedian:
    def __init__(self):
        self.small = []              # max-heap, stored as negatives
        self.large = []              # min-heap

    def add(self, x):
        heapq.heappush(self.large, -heapq.heappushpop(self.small, -x))
        if len(self.large) > len(self.small):
            heapq.heappush(self.small, -heapq.heappop(self.large))

    def median(self):
        if not self.small:
            raise ValueError("no numbers yet")
        if len(self.small) > len(self.large):
            return -self.small[0]
        return (-self.small[0] + self.large[0]) / 2
```
@followup For billions of values, exact medians need too much memory. Use a quantile sketch such as t-digest, and state the error you accept.
### Top k frequent items | Medium | Count + heap
Return the k items that appear most often.
@hint Counting is O(n). After that, do you need all counts sorted?
@approach Count with a hash map. Keep a min-heap of size k over the counts.
@cost Time O(n + u log k) for u different items. Space O(u).
```python
import heapq
from collections import Counter

def top_k_frequent(items, k):
    heap = []
    for item, count in Counter(items).items():
        heapq.heappush(heap, (count, item))
        if len(heap) > k:
            heapq.heappop(heap)
    return [item for count, item in sorted(heap, reverse=True)]
```
@followup Counts are at most n, so bucket sort gives O(n). For a huge stream, use Count-Min Sketch plus a heap for approximate "heavy hitters".

## Q&A
? Why is building a heap from an array O(n)?
Sift down from the last parent to the root. Most nodes are near the bottom and move very little. The sum of (nodes at height h) x h is less than 2n.
? For the 100 largest of a billion numbers, why a min-heap?
The heap holds the best 100 so far. The top is the smallest of them. A new number must beat only that one. If it does, replace it.
? Heap or balanced tree?
Heap if you only need the smallest or largest: it is smaller and faster. Tree if you also need search, delete by key, or ordered reading.
? How do you support "decrease priority"?
Keep a map from item to its position in the heap and update it on every swap, then sift up. Or push a new entry and ignore the old one when it comes out.
? Why does Dijkstra use a heap?
It repeatedly needs the closest unfinished node while distances keep changing. A heap gives that in O(log n) and avoids scanning all nodes each time.

## Quiz
? In a min-heap with different values, where can the LARGEST item be?
* In any leaf
- Always the last array position
- At the root
- Always the right child of the root
= Every parent is smaller than its children, so the largest item has no children. It may be any leaf.
? You keep the k largest items with a min-heap of size k. What is the cost over n items?
* O(n log k)
- O(n log n)
- O(k log n)
- O(n k)
= Each item does at most one push and one pop in a heap of size about k.
