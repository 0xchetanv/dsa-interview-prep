# Segment trees and Fenwick trees
id: ranges
viz: segtree
summary: Answer range questions quickly while the data keeps changing.
---
## The problem it solves
You run a game with a million players and need "total score of players 2,000 to 90,000", while scores change all the time.

- Plain array: update O(1), but each range sum O(n).
- Prefix sums: range sum O(1), but each update O(n).

One side is always slow. A Fenwick tree or segment tree makes **both** O(log n).

## How it works
**Segment tree.** The root stores the answer for the whole array. Each child stores the answer for half of its parent. Any range can be built from at most about 2 log n stored pieces. An update changes only the nodes above one leaf.

It works for any operation where grouping does not matter (*associative*): sum, minimum, maximum, gcd, matrix product.

**Fenwick tree** (binary indexed tree). A clever array where position i holds the sum of the last `i & -i` items ending at i. `i & -i` is the lowest set bit. To read a prefix, keep removing the lowest bit. To update, keep adding it. It is tiny to write and quick to run.

A Fenwick tree gives *prefix* answers. A range answer needs subtraction, so the operation must be reversible. Sum works. Minimum does not work this way.

## Cost
| Structure | Build | Point update | Range query | Range update |
|---|---|---|---|---|
| Array | O(1) | O(1) | O(n) | O(n) |
| Prefix sums | O(n) | O(n) | O(1) | O(n) |
| Sparse table (min, max) | O(n log n) | Rebuild | O(1) | Rebuild |
| Fenwick tree | O(n) | O(log n) | O(log n) | O(log n) with two trees, for sums |
| Segment tree | O(n) | O(log n) | O(log n) | O(log n) with lazy marks |

## Pros and cons
+ Both updates and range queries in O(log n)
+ A segment tree supports many operations, not only sum
+ A Fenwick tree needs only n + 1 numbers and about ten lines of code
- More code and more bugs than prefix sums
- Too much if data never changes
- Lazy range updates are hard to get right under pressure

## Traps
- **Fenwick positions start at 1.** At position 0 the lowest bit is 0, so the update loop never ends.
- **Order matters for some operations.** If combining left and right is not the same as right and left, keep the two sides separate in the query.
- **Huge value ranges.** If values go up to 10^9 but there are only 10^5 of them, replace each value by its rank first (*coordinate compression*).

## At principal level
- **The same idea at large scale is a rollup.** Time-series databases store totals per minute, hour and day, and answer a long range from a few large blocks. That is a segment tree with a bigger branching factor.
- **Sums merge, percentiles do not.** You cannot average p99 values from smaller blocks. Store mergeable summaries, such as histograms or quantile sketches.
- **Know when not to use it.** If updates come in a nightly batch, rebuild prefix sums and keep O(1) reads.

## Problems
### Range sum with updates | Medium | Fenwick tree
Support `add(i, delta)` and `total(left, right)` on an array.
@hint Write i in binary. Which blocks add up to the first i items?
@approach Convert to positions starting at 1. For a range, subtract two prefixes.
@cost O(log n) each. Space O(n).
```python
class Fenwick:
    def __init__(self, n):
        self.tree = [0] * (n + 1)

    def add(self, i, delta):             # i starts at 0
        i += 1
        while i < len(self.tree):
            self.tree[i] += delta
            i += i & -i

    def prefix(self, count):             # sum of the first `count` items
        total = 0
        while count > 0:
            total += self.tree[count]
            count -= count & -count
        return total

    def total(self, left, right):        # both ends included
        return self.prefix(right + 1) - self.prefix(left)
```
@followup To *set* a value and not add, keep the original array and add the difference.
### Range minimum with updates | Medium | Segment tree
Support `update(i, value)` and `query(left, right)` for the minimum. The range is half-open: `right` is not included.
@hint Put the leaves in the second half of an array. Then the parent of i is i // 2.
@approach Build from the bottom. For a query, move both ends up. When an end is not aligned with its parent, take that node and step inward.
@cost O(log n) each, O(n) build. Space 2n.
```python
class MinTree:
    def __init__(self, data):
        self.n = len(data)
        self.tree = [float("inf")] * self.n + list(data)
        for i in range(self.n - 1, 0, -1):
            self.tree[i] = min(self.tree[2 * i], self.tree[2 * i + 1])

    def update(self, i, value):
        i += self.n
        self.tree[i] = value
        while i > 1:
            i //= 2
            self.tree[i] = min(self.tree[2 * i], self.tree[2 * i + 1])

    def query(self, left, right):
        best = float("inf")
        left += self.n
        right += self.n
        while left < right:
            if left & 1:
                best = min(best, self.tree[left])
                left += 1
            if right & 1:
                right -= 1
                best = min(best, self.tree[right])
            left //= 2
            right //= 2
        return best
```
@followup For updates over a whole range, add lazy marks: store "this whole block changed" and push it down only when needed.
### Count smaller items to the right | Hard | Fenwick over ranks
For each number, count how many smaller numbers come after it.
@hint Walk from the right. You need "how many numbers seen so far are smaller than x?"
@approach Replace values by ranks. Keep a Fenwick tree of counts by rank. A prefix sum gives the number of smaller items.
@cost Time O(n log n), space O(n).
```python
def count_smaller_right(nums):
    rank = {v: i for i, v in enumerate(sorted(set(nums)))}
    seen = Fenwick(len(rank))
    out = []
    for x in reversed(nums):
        out.append(seen.prefix(rank[x]))     # ranks below x
        seen.add(rank[x], 1)
    return out[::-1]
```
@followup Merge sort also solves it. Compare: Fenwick works with a live stream if you know the possible values, merge sort needs all data first.

## Q&A
? Fenwick or segment tree?
Fenwick for sums and counts with point updates: less code, less memory. Segment tree for minimum, maximum, custom merges, or range updates.
? Why does a Fenwick tree not directly support range minimum?
A range answer comes from subtracting two prefixes. You cannot subtract a minimum, because knowing the smallest item in a prefix does not tell you the smallest in the rest.
? What is lazy propagation?
When an update covers a whole block, change that block's answer and leave a note for its children. Push the note down only when you later need to go inside. This keeps range updates at O(log n).
? The data never changes and you need range minimum. What is best?
A sparse table. Store the minimum of every block whose length is a power of two. Two overlapping blocks cover any range, and overlap does not matter for a minimum. O(n log n) build, O(1) query.
? How would you serve "sum over any time range" for metrics?
Store pre-added blocks at several sizes. Answer with large blocks in the middle and small ones at the edges. Because old data does not change, those blocks can be cached forever.

## Quiz
? What does `i & -i` give for i = 12 (binary 1100)?
* 4
- 8
- 12
- 1
= It keeps only the lowest set bit. In 1100 that is 100, which is 4.
? Data is loaded once and read a billion times for range sums. What do you choose?
* Prefix sums
- Segment tree
- Fenwick tree
- Sorted list
= With no updates, prefix sums give O(1) queries with the simplest code.
