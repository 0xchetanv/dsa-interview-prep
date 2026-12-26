=== bsearch
kind: Algorithm
viz: bsearch
## Under the hood
### Why comparisons cannot do better
Each comparison has two outcomes, so k comparisons can separate at most 2^k cases. With n + 1 possible answers you need at least log2(n + 1) comparisons. Binary search reaches this bound, so no comparison method beats it. Faster methods must use more than comparisons.

**Interpolation search** guesses the position from the value, as you do in a phone book. On evenly spread keys it needs about log log n steps: 5 for a billion. On skewed keys it can fall to O(n). *Learned indexes* extend this idea with a small model that predicts the position, plus a local search to correct it.

### Binary search and the processor
For large arrays the first steps jump far, and each is a cache miss. For 1 GB of data about 15 to 20 of the 27 or more steps miss the cache. Also, each comparison is a branch with a 50% chance, the worst case for branch prediction. Two improvements:

- **Branch-free loop:** compute the new start with a conditional move. No wrong predictions.
- **Eytzinger layout:** store the array in heap order (root, then level by level). The next candidates share cache lines and can be prefetched. A B-tree layout goes further.

### Real numbers
On floating point ranges, do not loop until `hi - lo < eps`. With large values the gap between neighbouring floats may be larger than eps, and the loop never ends. Run a fixed number of steps, such as 100.
## Correctness
Let `ok` be monotonic: false, ..., false, true, ..., true.

**Invariant:** every index < lo is false, and every index >= hi is true (n counts as true).

- *Start:* lo = 0 and hi = n. Both statements are empty, so true.
- *Step, ok(mid) true:* everything from mid on is true, so hi = mid keeps it.
- *Step, ok(mid) false:* everything up to mid is false, so lo = mid + 1 keeps it.
- *Progress:* lo <= mid < hi, so the range shrinks every time.
- *End:* lo == hi, so this index is the first true one.

The proof never uses "sorted array". It uses only monotonic `ok`. That is the general form.
## Code
Median of two sorted arrays: binary search on a cut, not on a value.
```python
def median_two_sorted(a, b):
    if len(a) > len(b):
        a, b = b, a
    m, n = len(a), len(b)
    half = (m + n + 1) // 2
    INF = float("inf")
    lo, hi = 0, m
    while True:
        i = (lo + hi) // 2                   # items taken from a
        j = half - i                         # items taken from b
        a_left = a[i - 1] if i else -INF
        a_right = a[i] if i < m else INF
        b_left = b[j - 1] if j else -INF
        b_right = b[j] if j < n else INF
        if a_left > b_right:
            hi = i - 1
        elif b_left > a_right:
            lo = i + 1
        elif (m + n) % 2:
            return max(a_left, b_left)
        else:
            return (max(a_left, b_left) + min(a_right, b_right)) / 2
```
## Why
| Data | Best search | Reason |
|---|---|---|
| Unsorted, searched once | Linear scan | Sorting costs more than one scan |
| Sorted, in memory | Binary search | O(log n), no extra space |
| Sorted, on disk | B-tree | Few reads |
| Exact lookups only | Hash table | O(1) |
| Fewer than about 50 items | Linear scan | No wrong branches, one or two cache lines |
| Unknown length | Exponential, then binary | Cost depends on the position found |
## Worked example
**First item >= 6 in `[1, 3, 5, 7, 9, 11]`.**

| lo | hi | mid | value | ok? |
|---|---|---|---|---|
| 0 | 6 | 3 | 7 | yes, hi = 3 |
| 0 | 3 | 1 | 3 | no, lo = 2 |
| 2 | 3 | 2 | 5 | no, lo = 3 |

lo = hi = 3, value 7. Although 6 is not in the array, the answer is meaningful: it is the place to insert 6. A version that returns "not found" throws this information away.
## Critical thinking
? "Find the smallest number of servers that meets the latency target." Is binary search valid?
Only if more servers never make latency worse. Often this is false: more servers can mean more fan-out, more connections to the database and lower cache hit rates per server. Then the check goes no, yes, no. Test at several sizes first. If it is not monotonic, scan the range or model it, because binary search will return a confident wrong answer.
? Each check is noisy: a load test is right 80% of the time. How do you search?
Repeat each check and take the majority. To have 99% confidence over 10 steps, each step needs about 99.9%, so roughly 20 or more repeats. Smarter: keep a probability for each position, always ask at the point that splits the probability in half, and update with Bayes' rule. The same problem appears when you bisect a flaky test.
? Two people implement the same search and one has an endless loop only for some inputs. What test finds it fastest?
Test every array of length 0 to 5 with every target, including values between and outside. Boundary bugs always show in tiny inputs. For length 2, `mid` equals `lo`, so `lo = mid` never moves. Exhaustive small tests beat a few large ones.
? Find a peak in an *unsorted* array in O(log n). How can that be possible without order?
You need any local peak, not the largest. If `a[mid] < a[mid + 1]`, the values rise to the right, so somewhere on the right there is a peak (at worst the end). The question "is there surely a peak on this side" is enough to throw away half. Sorted order is sufficient but not necessary.
## FAQ
? Which template should I learn?
The half-open one: `while lo < hi`, `hi = mid`, `lo = mid + 1`. It finds a border, and all other variants follow from it.
? What do bisect_left and bisect_right do?
Left gives the first position with value >= x. Right gives the first with value > x. Their difference is the number of times x appears.
? Can I binary search on a linked list?
Not usefully. Reaching the middle is O(n).
=== sorting
title: Merge sort
short: Merge sort
kind: Algorithm
viz: merge
problems: Merge sort and counting inversions
drop: 2,3
summary: Split, sort each half, and merge. Always O(n log n), stable, and the base of sorting on disk.
skip: How it works
## Concept
Merging two *sorted* lists is easy: compare the two front items and take the smaller. This costs one step per item. Merge sort builds everything on that fact.

1. Split the list in half until each part has one item. One item is always sorted.
2. Merge parts of size 1 into 2, then 4, then 8, and so on.

There are log2 n levels, and each level touches all n items once. So the cost is O(n log n) for **every** input: best, average and worst.
## Under the hood
### The exact recurrence
T(n) = 2T(n/2) + n has log2 n levels of cost n. The number of comparisons is about n log2 n - n in the worst case, and the theoretical minimum is about n log2 n - 1.44n. So merge sort is within a few percent of the best possible.

### What real libraries add
**Timsort** (Python, and Java for objects) looks for *runs* that are already in order, reversing falling ones. Short runs are extended to 32 to 64 items with binary insertion sort. Runs are merged with a stack that keeps sizes balanced, and merging uses *galloping* when one side keeps winning. On sorted data it is O(n). Its worst case is O(n log n). In 2015 a formal verification project found that its stack rule was wrong for rare inputs and could crash Java. CPython now uses the better merge order of *powersort*.

### Memory
A normal merge needs n/2 to n extra items. In-place stable merging exists but is slow and complex, so nobody uses it in an interview. For linked lists, merge sort needs only O(log n) stack, or O(1) from the bottom up, and is the natural choice.

### External merge sort
With memory M and block size B, make sorted runs of size M, then merge up to M/B runs at the same time with a heap. The number of passes is log_{M/B}(n/M), rounded up, plus 1. For 1 TB with 16 GB of memory and 1 MB buffers, you have about 64 runs and can merge thousands at once: two passes in total. *Replacement selection* makes runs of about 2M on random input.
## Correctness
**Merge invariant:** the output holds the smallest items taken so far, in order, and every remaining item is at least as large as the last output.

The smallest remaining item must be at the front of one of the two lists, since both are sorted. Taking the smaller front keeps the invariant.

**Stability:** when the fronts are equal, take from the *left*. Items from the left part came first in the input, so equal items keep their order. Writing `<` in place of `<=` breaks stability without breaking the sort, so tests with plain numbers never notice.
## Code
Bottom-up merge sort without recursion, and external sorting with runs.
```python
import heapq

def merge_sort(a, key=lambda x: x):
    a, n, width = list(a), len(a), 1
    while width < n:
        out = []
        for lo in range(0, n, 2 * width):
            i, mid = lo, min(lo + width, n)
            j, hi = mid, min(lo + 2 * width, n)
            while i < mid and j < hi:
                if key(a[i]) <= key(a[j]):       # <= keeps equal items in order
                    out.append(a[i])
                    i += 1
                else:
                    out.append(a[j])
                    j += 1
            out += a[i:mid] or a[j:hi]
        a, width = out, 2 * width
    return a

def external_sort(stream, memory):
    runs, chunk = [], []
    for x in stream:
        chunk.append(x)
        if len(chunk) == memory:
            runs.append(sorted(chunk))           # in real life: write to disk
            chunk = []
    if chunk:
        runs.append(sorted(chunk))
    yield from heapq.merge(*runs)                # holds one item per run
```
## Problem
Simple sorts such as insertion sort compare each new item with many old ones: O(n^2). For a million items that is up to 5 x 10^11 comparisons, about an hour. Merge sort needs 2 x 10^7, less than a second in compiled code.

It also solves a problem quicksort cannot: data that does not fit in memory, because merging reads and writes in long sequences.
## Why
| Need | Merge sort | Quicksort | Heapsort |
|---|---|---|---|
| Guaranteed O(n log n) | Yes | Only with a fallback | Yes |
| Stable | Yes | No | No |
| Extra memory | O(n) | O(log n) | O(1) |
| Data on disk | Best | Poor | Very poor |
| Linked list | Best | Possible | No |
| Fastest in memory for numbers | No | Usually | No |
## Pros and cons
+ The same O(n log n) for every input, so no surprise
+ Stable
+ Reads and writes in sequence: ideal for disks, tapes and networks
+ Easy to run in parallel, and partial results can be merged later
- Needs O(n) extra memory for arrays
- Moves every item log n times, even when little is out of place
- Often slower than quicksort for plain numbers in memory
## Worked example
**Count inversions while merging `[2, 6, 8]` and `[1, 5, 7]`.** An inversion is a larger item before a smaller one.

| Take | From | Left items still waiting | Inversions added |
|---|---|---|---|
| 1 | right | 2, 6, 8 | 3 |
| 2 | left | 6, 8 | |
| 5 | right | 6, 8 | 2 |
| 6 | left | 8 | |
| 7 | right | 8 | 1 |
| 8 | left | | |

Total 6 across the two halves. Each time a right item wins, it jumps over all waiting left items. Merge sort counts up to n(n-1)/2 pairs in O(n log n) time, because it counts them in groups.
## Critical thinking
? You must sort 10 TB across 100 machines. Describe the plan and its weakest point.
Sample about 1,000 keys per machine, sort the sample, and choose 99 split points. Each machine sends every record to the machine that owns its range, then each sorts its part locally. The output is globally ordered. The weak point is skew: one very common key cannot be split by range. Detect it in the sample, and spread that key over several machines using a second key. The shuffle, not the sorting, usually takes most of the time.
? Is it worth replacing the library sort with your own merge sort for 50 million records?
Almost never. First ask what is slow: usually the comparison function. Sorting by a precomputed key, sorting indexes and not large records, or using a radix sort for integer keys gives more. Measure, and remember that the library handles nearly sorted data in linear time, which yours does not.
? The input is almost sorted: each item is at most k places from its final position. Can you beat O(n log n)?
Yes: O(n log k). Keep a min-heap of k + 1 items, because the smallest remaining item must be among them. Insertion sort costs O(n k), good for tiny k. This is common for events that arrive slightly out of order.
? A sort-merge join and a hash join both combine two tables. When do you prefer sorting?
When inputs are already sorted (by an index), when the output must be sorted, when the join condition is a range, or when memory is short and skew is high. Hash join wins for one small table and equal keys, because it needs one pass and no ordering.
## FAQ
? Why not split into three parts?
You get fewer levels (log3 n) but more comparisons per item (up to 2). The product is slightly worse in memory. On disk, large fan-in is good, because each pass costs a full read and write.
? Is merge sort in place?
Not in its usual form. It needs a second buffer.
? Why does insertion sort appear inside fast sorts?
For about 10 to 60 items its simple loop beats the overhead of splitting and merging.
=== quicksort
title: Quicksort
short: Quicksort
kind: Algorithm
summary: Put a pivot in its final place, then repeat on each side. Usually the fastest sort in memory.
viz: partition
use: Sorting numbers in memory; When little extra memory is available
avoid: You need stability; Worst-case time must be guaranteed without a fallback; Data is on disk
remember: Choose the pivot at random or by median; Handle many equal values with three parts; Recurse on the smaller side first
problems: Sort three colours
take: sorting:3
## Concept
**Partition** is the whole algorithm. Choose a pivot value, and move smaller items to the left and larger ones to the right. Now the pivot is in its final place. No item on the left will ever be compared again with one on the right. Sort both sides the same way.

Merge sort does the work *after* the recursion (merging). Quicksort does it *before* (partitioning), and needs nothing afterwards. That is why it works in place.
## Under the hood
### Why the average is n log n
With a random pivot, two items with ranks i < j are compared only if one of them is the first pivot chosen among all ranks from i to j. The chance is 2 / (j - i + 1). Summing over all pairs gives about 2n ln n, or **1.39 n log2 n** comparisons. That is 39% more than the ideal, yet it wins on speed because each step is a simple compare against a value in a register, over sequential memory.

### Partition schemes
| Scheme | Idea | Weakness |
|---|---|---|
| Lomuto | One pointer scans, one marks the border | O(n^2) when all values are equal |
| Hoare | Two pointers from both ends swap wrong pairs | Tricky borders, but about 3 times fewer swaps |
| Three-way (Dutch flag) | Smaller, equal, larger | Slightly more work without duplicates |
| Dual pivot | Two pivots, three parts | Used by Java for primitives |
| Block partition | Collect offsets of wrong items, then swap in bulk | Removes branch mispredictions |

### Limits on the worst case
- **Random pivot:** O(n^2) is still possible, but its probability is negligible for large n.
- **Median of three:** good for sorted input. An attacker can still build a bad case.
- **Introsort:** if the depth passes 2 log2 n, switch to heapsort. Guaranteed O(n log n). Used in C++ libraries.
- **Pattern-defeating quicksort (pdqsort):** introsort that also detects sorted and repetitive input. Used in Rust's older unstable sort and in Go.

### Stack depth
If you recurse into both sides, a bad case needs O(n) stack. Recurse into the *smaller* side and loop on the larger one. The smaller side is at most half, so the depth is at most log2 n, even in the O(n^2) time case.
## Correctness
**Three-way partition invariant:** `a[:lt] < p`, `a[lt:i] == p`, `a[gt:] > p`, and `a[i:gt]` is unknown.

Each step looks at `a[i]` and puts it in the right area. The unknown area gets smaller by one each time, so it ends. After it, all equal items are in their final place. By induction, both sides become sorted, so the whole array is sorted. Because at least one item (the pivot) is excluded, the recursion always gets smaller.
## Code
In place, random pivot, three-way partition, small cutoff and O(log n) stack.
```python
import random

def quicksort(a, lo=0, hi=None):             # sorts a[lo:hi]
    hi = len(a) if hi is None else hi
    while hi - lo > 16:
        p = a[random.randrange(lo, hi)]
        lt, i, gt = lo, lo, hi
        while i < gt:
            if a[i] < p:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > p:
                gt -= 1
                a[i], a[gt] = a[gt], a[i]
            else:
                i += 1
        if lt - lo < hi - gt:                # recurse into the smaller side
            quicksort(a, lo, lt)
            lo = gt
        else:
            quicksort(a, gt, hi)
            hi = lt
    for i in range(lo + 1, hi):              # insertion sort for small parts
        x, j = a[i], i
        while j > lo and a[j - 1] > x:
            a[j] = a[j - 1]
            j -= 1
        a[j] = x
```
## Problem
You need to sort in memory, fast, without a second buffer of the same size. Merge sort needs O(n) extra memory and copies everything on each level. Heapsort needs none, but jumps around memory. Quicksort works in place *and* reads memory in sequence.
## Why
Choose quicksort (in practice: your library's unstable sort) for primitive values, where equal items cannot be told apart, so stability has no meaning. Choose merge sort or Timsort for objects sorted by one field, where order among equals is visible.

| Input | Behaviour with a random three-way partition |
|---|---|
| Random | About 1.39 n log2 n comparisons |
| Already sorted | The same. Not better, unless the code detects it |
| All equal | O(n), one pass |
| d distinct values | O(n log d) |
## Pros and cons
+ Very fast in memory: simple inner loop, good cache use
+ In place, with O(log n) stack
+ Adapts to many equal values with three-way partition
+ Independent sides are easy to run in parallel
- O(n^2) worst case unless you add a fallback
- Not stable
- Simple versions fail on common inputs: sorted or repeated values
- Poor for linked lists and for data on disk
## Worked example
**Three-way partition of `[4, 9, 4, 1, 7, 4, 2]` with p = 4.**

| Array | lt | i | gt | Action |
|---|---|---|---|---|
| 4 9 4 1 7 4 2 | 0 | 0 | 7 | 4 is equal, i moves |
| 4 9 4 1 7 4 2 | 0 | 1 | 7 | 9 is larger, swap with the last |
| 4 2 4 1 7 4 9 | 0 | 1 | 6 | 2 is smaller, swap to the front |
| 2 4 4 1 7 4 9 | 1 | 2 | 6 | 4 is equal |
| 2 4 4 1 7 4 9 | 1 | 3 | 6 | 1 is smaller, swap to the front |
| 2 1 4 4 7 4 9 | 2 | 4 | 6 | 7 is larger, swap with position 5 |
| 2 1 4 4 4 7 9 | 2 | 4 | 5 | 4 is equal, i = 5, done |

All three 4s are finished. Only `[2, 1]` and `[7, 9]` remain.
## Critical thinking
? An attacker sends input that makes your sort quadratic, although it uses median of three. How is this possible, and what do you do?
Median of three is deterministic, so the attacker can compute an input that always gives a bad pivot (McIlroy showed a method that works against nearly any deterministic quicksort). Use introsort for a guaranteed bound, or a random pivot with a seed that the attacker cannot know. Then no fixed input is always bad.
? Why does a sort with 39% more comparisons run faster than merge sort?
Comparisons are not the main cost. Quicksort writes less, needs no second buffer, and touches memory in sequence. If comparisons are expensive, such as long strings or a callback, merge sort wins because it makes fewer. Always ask what the dominating operation is.
? Reviewing code, you see `pivot = a[lo]`. The benchmark on random data is excellent. What do you predict in production?
Real data is often already sorted: dates, ids, or a list sorted yesterday with a few changes. Then every partition removes only one item: O(n^2) time and O(n) stack, so probably a crash. The benchmark used the one distribution that hides the problem. Test sorted, reversed, all equal, and organ-pipe input.
? How would you sort in parallel on 32 cores, and what limits the speed?
Partition, then sort both sides in parallel. But the first partition is sequential and costs n, so the speedup is limited to about log2(n) / 2 for that simple design (Amdahl). Use a sample sort: choose 31 split points at once and distribute in parallel. After that, memory bandwidth is the limit, not the cores.
## FAQ
? What is a good pivot?
The median would be perfect but is costly to find. A random item, or the median of a few samples, is good enough.
? Is quicksort stable?
No. Long-distance swaps change the order of equal items.
? Why use three parts and not two?
With two parts and many equal values, one side may get nearly everything. Three parts finish all equal values at once.
=== quickselect
title: Quickselect
short: Quickselect
kind: Algorithm
summary: Find the k-th smallest item in O(n) expected time without sorting.
viz: quickselect
use: Median or percentile of data in memory; Top k when order inside the top does not matter
avoid: Data is a stream; You need many different percentiles: sort once
remember: Partition, then continue on one side only; n + n/2 + n/4 + ... < 2n; It reorders the array
problems: K-th largest item
## Concept
Quicksort partitions and then sorts *both* sides. If you want only the item of rank k, one side is irrelevant. Follow the side that contains rank k.

After the partition, the array is split around position k: everything before is not larger, everything after is not smaller. So you also get the top k items for free, in no particular order.
## Under the hood
### Why it is linear
If each step kept exactly half, the cost would be n + n/2 + n/4 + ... < 2n. With random pivots the split is uneven. A pivot in the middle half of the ranks happens with probability 1/2 and leaves at most 3n/4. So the expected cost is at most 2 x (n + 3n/4 + (3/4)^2 n + ...) = 8n. An exact analysis gives about **3.39n** comparisons for the median and 2n for the extremes.

### Guaranteed O(n): median of medians
1. Split into groups of 5 and take each group's median.
2. Find the median of those medians by recursion. Use it as the pivot.

At least half of the n/5 groups have a median <= pivot, and each gives 3 items <= pivot: about 3n/10. So the larger side has at most 7n/10. T(n) <= T(n/5) + T(7n/10) + cn. Because 1/5 + 7/10 = 9/10 < 1, the sum is at most 10cn: linear. With groups of 3 the fractions are 1/3 + 2/3 = 1, and this proof fails.

The constant is large, so it serves as a *fallback* (introselect) and not as the main method.

### Floyd-Rivest
Sample a small part, and pick two pivots that almost surely surround rank k. It needs about n + min(k, n - k) comparisons plus lower terms: 1.5n for a median. This is close to the best known.
## Correctness
**Invariant:** the item of rank k is always inside `a[lo:hi]`, everything before lo is not larger than it, and everything from hi on is not smaller.

After partition, the areas are `[lo, lt)`, `[lt, gt)` and `[gt, hi)`. If k falls in the middle, the pivot is the answer. If not, we move to the side that contains k, and the invariant stays true. Each step excludes at least the pivot, so it ends.
## Code
In place with a random pivot, and the guaranteed linear version.
```python
import random

def quickselect(a, k):                       # k from 0. Changes the order in a
    lo, hi = 0, len(a)
    while True:
        p = a[random.randrange(lo, hi)]
        lt, i, gt = lo, lo, hi
        while i < gt:
            if a[i] < p:
                a[lt], a[i] = a[i], a[lt]
                lt, i = lt + 1, i + 1
            elif a[i] > p:
                gt -= 1
                a[i], a[gt] = a[gt], a[i]
            else:
                i += 1
        if k < lt:
            hi = lt
        elif k >= gt:
            lo = gt
        else:
            return p

def select_guaranteed(a, k):
    if len(a) <= 10:
        return sorted(a)[k]
    groups = [sorted(a[i:i + 5]) for i in range(0, len(a), 5)]
    medians = [g[len(g) // 2] for g in groups]
    p = select_guaranteed(medians, len(medians) // 2)
    small = [x for x in a if x < p]
    equal = sum(1 for x in a if x == p)
    if k < len(small):
        return select_guaranteed(small, k)
    if k < len(small) + equal:
        return p
    return select_guaranteed([x for x in a if x > p], k - len(small) - equal)
```
## Problem
"What is the p99 latency of these 100 million samples?" Sorting costs about 2.7 billion comparisons and gives you 100 million positions, of which you use one. The work to order everything else is wasted.
## Why
| Situation | Best tool | Cost |
|---|---|---|
| One rank, data in memory | Quickselect | O(n) expected |
| Top k, small k | Heap of size k | O(n log k), one pass, does not change the data |
| Stream or data too large | Heap or quantile sketch | O(k) or fixed memory |
| Many ranks | Sort once | O(n log n), then O(1) each |
| Rank changes with updates | Tree with sizes | O(log n) |
## Pros and cons
+ O(n) expected, and O(n) guaranteed with a fallback
+ In place
+ Also separates the top k from the rest
- Needs all the data in memory and changes its order
- O(n^2) worst case with a naive pivot
- No use for streams
- The result inside each part is not ordered
## Worked example
**Rank 2 (third smallest) of `[7, 2, 9, 4, 1, 8]`.**

1. Pivot 4: smaller `[2, 1]`, equal `[4]`, larger `[7, 9, 8]`. Positions 0 and 1 are smaller, and position 2 is the pivot.
2. k = 2 falls in the equal area. Answer: **4**, after one partition.

For rank 4 we would continue with `[7, 9, 8]` at positions 3 to 5. Pivot 8: smaller `[7]`, equal `[8]` at position 4. Answer: 8. Total work was 6 + 3 items, against sorting all six.
## Critical thinking
? You compute p99 on each of 100 servers and average the results. What is wrong?
A percentile is a rank, and ranks do not average. If one slow server handles 5% of the traffic, it may hold all of the global slowest 1%, but it changes the average by only 1/100 of its value. Send mergeable summaries (histograms with fixed buckets, or t-digests) and take the percentile after merging.
? Your function returns the right median, but another part of the program now shows wrong charts. Why?
Quickselect reordered the shared array. Copy it first, or document the change clearly. This is a design lesson: an algorithm's side effects are part of its interface. C++ names it `nth_element` and documents the reordering.
? Find the weighted median: values with weights, where half of the *weight* is on each side.
Partition the same way, but compare the total weight on the left with half of the total. Go to the side that contains the halfway point and carry the skipped weight. Still O(n) expected. It is used to minimise the weighted sum of distances, for example the best place for a warehouse on a line.
? Why groups of 5, and not 7 or 3?
Any odd size of 5 or more works. With 7, the recursion is T(n/7) + T(5n/7), and the sum is 6/7 < 1. Larger groups cost more to sort. With 3 the simple proof gives n/3 + 2n/3 = n, which leads to O(n log n). Five is the smallest odd size that works with this simple version.
## FAQ
? Does it give the top k in sorted order?
No. Sort those k items afterwards: O(n + k log k) in total.
? Which index is the median?
For odd n, position (n - 1) / 2. For even n there are two middle items, so agree on the definition first.
? What does NumPy's partition do?
It is introselect: quickselect with a safe fallback.
=== countsort
title: Counting sort and radix sort
short: Counting, radix
kind: Algorithm
summary: Sort without comparing: use the value itself as an address.
viz: radix
use: Integer keys with a small range; Fixed-length keys: ids, dates, IP addresses; Very large arrays of integers
avoid: Keys have a huge range and there are few items; Long strings of very different length; Only a comparison is available
remember: Counting sort: O(n + k); Radix sort: one stable pass per digit; Stability is required, not optional
take: sorting:2
## Concept
**Counting sort:** count how often each value appears. Running totals of the counts tell where each value starts in the output. Place each item there.

**Radix sort (LSD):** sort by the last digit, then the next, up to the first, with a *stable* counting sort each time. After the last pass, the list is sorted by the whole number.

These methods beat the O(n log n) bound because that bound is only for sorts that learn about items by comparing them.
## Under the hood
### Cost with real parameters
For w-bit keys and digits of r bits there are w/r passes, each O(n + 2^r). For 32-bit integers with r = 8 that is 4 passes with 256 counters. With r = 11 it is 3 passes with 2,048 counters.

Is O(w n / r) better than O(n log n)? To have n *different* keys you need w >= log2 n, so in theory it is not a free win. In practice the passes are very cheap, and radix sort is often 2 to 4 times faster than comparison sorts for millions of integers.

### Why the number of buckets is limited
Each bucket is a separate write position. With more buckets than the TLB or L1 cache can track (often more than about 256 to 1,024), each write becomes slow. Good versions write into small buffers per bucket and flush a full cache line at once.

### LSD or MSD
| | LSD (last digit first) | MSD (first digit first) |
|---|---|---|
| Works on | Fixed-length keys | Variable length, strings |
| Must read all digits | Yes | No, only until items differ |
| Stable | Yes | Depends on the version |
| Structure | Simple loops | Recursion into buckets |

### Negative numbers and floats
For signed integers, flip the sign bit, so negative values come first. For IEEE floats, flip the sign bit of positive ones and *all* bits of negative ones. Then the bit patterns sort as unsigned integers in the right order.
## Correctness
**Claim:** after pass d, items are sorted by their last d digits.

Induction. Pass d is stable and sorts by digit d. Two items with different digits d are now in the right order. Two items with the *same* digit d keep the order from before, which by assumption is right for the last d - 1 digits. So the claim holds for d.

If the inner sort is not stable, the second case fails and the result is wrong. That is why counting sort places items from the back, or uses start positions while going forward.
## Code
```python
def counting_sort(items, key, k):            # keys from 0 to k - 1, stable
    start = [0] * (k + 1)
    for x in items:
        start[key(x) + 1] += 1
    for v in range(k):
        start[v + 1] += start[v]             # start[v] = items with a smaller key
    out = [None] * len(items)
    for x in items:
        out[start[key(x)]] = x
        start[key(x)] += 1
    return out

def radix_sort(nums, bits=8):                # integers, negatives allowed
    if not nums:
        return []
    low = min(nums)
    nums = [x - low for x in nums]           # shift so the smallest is 0
    shift, top = 0, max(nums)
    while top >> shift:
        nums = counting_sort(nums, lambda x: x >> shift & (1 << bits) - 1, 1 << bits)
        shift += bits
    return [x + low for x in nums]
```
## Problem
You have 500 million ages between 0 and 120. A comparison sort does about 29 comparisons per item, although only 121 different values exist. Counting needs one pass and 121 counters.
## Why
| Input | Best choice | Reason |
|---|---|---|
| n large, range k <= n | Counting sort | O(n + k), one pass |
| 32 or 64-bit integers, n above about 100,000 | Radix sort | A few cheap passes |
| Few items, wide range | Comparison sort | Counters or passes are wasted |
| Strings with long common starts | MSD radix or multikey quicksort | Does not re-read the common start |
| Any order given by a function | Comparison sort | There is no digit to use |
## Pros and cons
+ Linear in n for fixed-size keys
+ Stable, and the time does not depend on the order of the input
+ No branches to mispredict
+ Suits GPUs and many cores: count in parallel, prefix sum, then place
- Needs O(n + k) extra memory
- Only for keys that can be split into digits
- Random writes to buckets hurt when there are too many of them
- Not adaptive: sorted input costs the same
## Worked example
**LSD radix sort of `[170, 45, 75, 90, 802, 24, 2, 66]`, base 10.**

| Pass | Digit | Result |
|---|---|---|
| 1 | Ones | 170, 90, 802, 2, 24, 45, 75, 66 |
| 2 | Tens | 802, 2, 24, 45, 66, 170, 75, 90 |
| 3 | Hundreds | 2, 24, 45, 66, 75, 90, 170, 802 |

Look at 170 and 75 in pass 2. Both have tens digit 7. 170 stays first, because it was first after pass 1 (0 is less than 5). Stability carries the earlier result forward.
## Critical thinking
? Radix sort is O(n). Why is it not the default everywhere?
Libraries must sort anything with a comparison: objects, tuples, locale-aware strings. Radix needs a key made of digits, extra memory, and enough items to pay for the counters. Some libraries choose by type and size: for example, NumPy's stable sort uses radix sort for 16-bit and smaller integers and Timsort or merge sort for other types.
? Sort 1 billion 64-bit ids, but you know that they were all created today. How do you exploit it?
If the high bits hold a timestamp, they are nearly constant. Find the common prefix (XOR of minimum and maximum) and skip those passes. If 40 bits really vary, you need 5 passes of 8 bits and not 8. Always look at the entropy of the keys, not at their type.
? Can you sort 32-bit integers with a bitmap?
If they are unique, yes: 2^32 bits is 512 MB. Set one bit per value and read them in order. It is O(n + 2^32 / 64) and also removes duplicates. For 10 million values it is wasteful, and a compressed bitmap or radix sort is better. This is the famous problem from *Programming Pearls*.
? A teammate writes counting sort with keys taken from a request field. What is the security problem?
The memory depends on the key's *value*. A request with key 10^12 tries to allocate terabytes. Validate the range before you allocate. In general, never let an untrusted value decide the size of memory or a loop.
## FAQ
? Is bucket sort the same?
Related. Bucket sort puts items in ranges and then sorts each bucket with another method. It is O(n) on average only when values are evenly spread.
? Why start with the last digit?
Because each later pass has priority over the earlier ones, and the first digit must have the last word.
? Can it sort dates and names?
Dates yes, as integers. Names with MSD radix, but language rules for accents and case need a prepared sort key.
=== backtracking
kind: Algorithm
viz: subsets
## Under the hood
### The cost of a search tree
Total cost = nodes visited x work per node. With branching factor b and depth d there are about b^d leaves. Pruning helps most near the *top*: removing one branch at depth 1 removes 1/b of everything. So check cheap and strong rules as early as possible.

### Choose the order well
- **Most limited variable first (MRV):** in sudoku, fill the cell with the fewest options. If a cell has zero options, you fail at once. This one idea often turns minutes into milliseconds.
- **Least limiting value first:** try the value that removes the fewest options from others. Useful if you need only one solution.
- **Constraint propagation:** after each choice, remove impossible options from neighbours, and repeat while cells with one option appear.

### Beyond simple backtracking
**Branch and bound** is for optimisation: keep the best answer so far, compute an optimistic bound for the partial choice, and cut if the bound is not better. **Conflict-driven clause learning (CDCL)** in SAT solvers studies *why* a branch failed, learns a new rule, and jumps back several levels. It solves many real problems with millions of variables, although SAT is NP-complete.

### Removing symmetry
If solutions come in mirrored or renamed copies, search only one of each. In N queens, try only half of the first row and double the result (handle the middle column separately for odd n). For equal items, force them to be used in order.
## Correctness
**Complete:** at each node we try every choice that is not ruled out. A rule may cut a branch only if *no* full solution lies below it. So every solution is reached.

**No repeats:** two different paths differ at some first choice, so they give different results, provided equal choices at the same level are skipped.

**State:** after `undo`, the state is exactly what it was before `make`. Check each shared structure (path, sets, counters, board). Most bugs are one forgotten undo.
## Code
A sudoku solver with bit masks and "most limited cell first".
```python
def solve_sudoku(board):                     # 9 x 9 list of lists, 0 = empty
    rows, cols, boxes = [0] * 9, [0] * 9, [0] * 9
    empty = []
    for r in range(9):
        for c in range(9):
            if board[r][c]:
                bit = 1 << board[r][c]
                b = r // 3 * 3 + c // 3
                if (rows[r] | cols[c] | boxes[b]) & bit:
                    return False             # the given numbers already conflict
                rows[r] |= bit; cols[c] |= bit; boxes[b] |= bit
            else:
                empty.append((r, c))

    def options(cell):
        r, c = cell
        return 0b1111111110 & ~(rows[r] | cols[c] | boxes[r // 3 * 3 + c // 3])

    def fill():
        if not empty:
            return True
        i = min(range(len(empty)), key=lambda i: options(empty[i]).bit_count())
        empty[i], empty[-1] = empty[-1], empty[i]
        r, c = cell = empty.pop()
        b, free = r // 3 * 3 + c // 3, options(cell)
        while free:
            bit = free & -free
            free ^= bit
            rows[r] |= bit; cols[c] |= bit; boxes[b] |= bit
            board[r][c] = bit.bit_length() - 1
            if fill():
                return True
            rows[r] ^= bit; cols[c] ^= bit; boxes[b] ^= bit
        board[r][c] = 0
        empty.append(cell)
        return False
    return fill()
```
## Why
| Question | Method |
|---|---|
| List all solutions | Backtracking |
| Count, minimum or maximum, states repeat | Dynamic programming |
| Best solution, good bounds exist | Branch and bound |
| Fewest moves in a puzzle | BFS or A* |
| Large industrial constraints | SAT, constraint or integer solver |
| Any good solution, huge space | Local search, simulated annealing |
## Worked example
**4 queens, row by row. Columns are 0 to 3.**

1. Row 0: column 0. Row 1: columns 0 and 1 are attacked, try 2. Row 2: all four are attacked. Go back.
2. Row 1: try 3. Row 2: column 1 is free. Row 3: all are attacked. Go back to row 0.
3. Row 0: column 1. Row 1: only 3 is free. Row 2: only 0. Row 3: column 2 is free. **Solution: 1, 3, 0, 2.**

Without pruning there are 4^4 = 256 placements. The solution was found after placing 8 queens in total: 0, 2, 3, 1, 1, 3, 0, 2.
## Critical thinking
? Your solver is fast on most inputs, but one takes hours. How do you react?
Backtracking has *heavy-tailed* run times: a bad early choice can trap it in a huge useless subtree. Add randomness to ties, and restart after a limited number of steps, with a growing limit. This often turns hours into seconds. Also set a time limit and return the best partial result, because no rule guarantees a good case.
? Generate all permutations of 12 items for the user to browse. What do you say?
12! is 479 million, and nobody browses that. Offer a generator that gives pages, or direct access: the k-th permutation can be computed in O(n^2) with the factorial number system, without producing the earlier ones. Question the requirement before you optimise the code.
? When does adding a memo help a backtracking solution, and when does it do nothing?
It helps when the future depends only on a small state that is reached by many paths, such as (index, remaining sum). It does nothing when the state includes the whole path, as in N queens listing. Estimate: number of different states against number of nodes. If they are similar, a memo only costs memory.
? The search is too slow in one thread. How do you use 16 cores?
Split at the top levels: each prefix of choices is an independent task. Subtree sizes differ by orders of magnitude, so a fixed split leaves cores idle. Create many more tasks than cores and use work stealing. For branch and bound, share the best value found so far, because a good bound from one worker cuts the work of the others.
## FAQ
? Is backtracking the same as DFS?
It is DFS on a tree of choices that is built while you walk, with undo and pruning.
? How do I estimate if it is fast enough?
Multiply the options per level, after pruning if you can. Up to about 10^7 to 10^8 nodes is realistic in compiled code, and about 10^6 in Python.
? Should I pass a new list or change one and undo?
Changing one is faster and uses less memory. Passing a new one is safer. Start with the clear one.
=== trees
title: Binary search trees and tree walks
short: Search trees
kind: Data structure
viz: bst, inorder
## Under the hood
### How tall is a random tree?
Insert n keys in random order. The average depth of a node is about 2 ln n = **1.39 log2 n**, and the height of the whole tree is about 4.31 ln n = 2.99 log2 n. So a random tree is fine: for a million keys the average depth is about 25. This is the same number as in quicksort, and not by chance: the root plays the role of the pivot.

But deletes are a problem. If you always replace a deleted node by its successor, the right sides shrink, and after about n^2 mixed random inserts and deletes the average depth grows toward sqrt(n). And real data is rarely random. That is why libraries use balanced trees.

### Augmenting a tree
You can store extra data in each node if it can be computed from the node and its two children. Then it stays correct on every path that changes, at no extra Big-O cost.

| Extra field | New ability in O(log n) |
|---|---|
| Subtree size | k-th smallest, rank of a key |
| Subtree sum | Sum of a key range |
| Largest end in the subtree | Find an overlapping interval (interval tree) |
| Subtree hash | Compare two trees fast (Merkle tree) |

### Walking without a stack
**Morris traversal** uses O(1) memory. Before going left, it links the rightmost node of the left subtree back to the current node, and removes the link on return. Every edge is walked at most a constant number of times, so it stays O(n). It changes the tree during the walk, so it is unsafe with concurrent readers.
## Correctness
**Search:** the BST rule says that all keys in the left subtree are smaller. So if x < node, x cannot be on the right. Each step excludes a full subtree, and the invariant is "if x is in the tree, it is in the current subtree".

**Delete with two children:** the successor s is the smallest key in the right subtree. Everything on the left is < s, and everything else on the right is > s. So s can take the place of the deleted key without breaking the rule. s has no left child, so removing it from its old place is the easy case.
## Code
Delete, ordered iteration with a stack, and rank queries with sizes.
```python
class BST:
    class Node:
        def __init__(self, key):
            self.key, self.left, self.right, self.size = key, None, None, 1

    def __init__(self):
        self.root = None

    @staticmethod
    def _fix(n):
        n.size = 1 + (n.left.size if n.left else 0) + (n.right.size if n.right else 0)
        return n

    def insert(self, key):
        def go(n):
            if n is None:
                return self.Node(key)
            if key < n.key:
                n.left = go(n.left)
            elif key > n.key:
                n.right = go(n.right)
            return self._fix(n)
        self.root = go(self.root)

    def delete(self, key):
        def go(n, key):
            if n is None:
                return None
            if key < n.key:
                n.left = go(n.left, key)
            elif key > n.key:
                n.right = go(n.right, key)
            elif n.left is None or n.right is None:
                return n.left or n.right         # zero or one child
            else:
                s = n.right
                while s.left:
                    s = s.left
                n.key = s.key                    # copy the successor
                n.right = go(n.right, s.key)     # then delete it below
            return self._fix(n)
        self.root = go(self.root, key)

    def __iter__(self):                          # in order, O(height) memory
        stack, n = [], self.root
        while stack or n:
            while n:
                stack.append(n)
                n = n.left
            n = stack.pop()
            yield n.key
            n = n.right

    def kth(self, k):                            # k from 0
        n = self.root
        while n:
            left = n.left.size if n.left else 0
            if k == left:
                return n.key
            n, k = (n.left, k) if k < left else (n.right, k - left - 1)
        raise IndexError(k)
```
## Why
| Need | Sorted array | Hash table | Balanced BST |
|---|---|---|---|
| Exact lookup | O(log n) | O(1) | O(log n) |
| Insert, delete | O(n) | O(1) | O(log n) |
| Next larger key | O(log n) | O(n) | O(log n) |
| Range of m keys | O(log n + m) | O(n) | O(log n + m) |
| k-th smallest | O(1) | O(n) | O(log n) with sizes |
| Memory and cache | Best | Medium | Worst |
## Worked example
**Delete 8 from this tree: root 8, left 3 (children 1 and 6), right 10 (right child 14).**

1. 8 has two children. The successor is the smallest key on the right: go to 10, which has no left child. So s = 10.
2. Copy 10 into the root.
3. Delete 10 from the right subtree. It has one child, 14, which takes its place.

Result: root 10, left 3 (1, 6), right 14. Inorder: 1, 3, 6, 10, 14. Always finish by writing the inorder walk, because it shows any mistake at once.
## Critical thinking
? A colleague says "never use a plain BST in production". Is this too strong?
Nearly right for general maps, because sorted input makes it O(n), and libraries offer balanced trees. But plain trees are right when *you* control the shape: a tree built once from sorted data by always taking the middle is perfectly balanced, and an expression tree or a file system tree is not a search tree at all. The rule is about untrusted insertion order.
? How do you store a BST so that it can be saved to disk and searched without loading it all?
Write nodes with offsets in place of pointers, and place the top levels together, since every search reads them. Then notice that each step is still a possible disk read. Grouping many keys in one page reduces the reads. You have just invented the B-tree, and this path of reasoning is what interviewers like to hear.
? Two trees have the same inorder walk. Are they the same tree?
No. Any shape with the same keys has the same inorder walk. That is exactly what makes rotations possible: they change the shape and keep the order. To identify a tree you need preorder or postorder in addition, or markers for empty children.
? You need "all meetings that overlap with 14:00 to 15:00" out of 10 million. Can a BST do it?
A BST on start times finds meetings that start before 15:00, but many of them ended long ago. Store in each node the largest end time in its subtree. If the largest end on the left is before 14:00, skip that side. This interval tree answers in O(log n + results). A simple alternative, if meetings are never longer than a day, is to search only starts from the day before.
## FAQ
? What is the difference between a binary tree and a binary search tree?
A binary tree only limits the number of children to two. A search tree also has the order rule.
? How do I handle equal keys?
Keep a count in the node, or store a list of values. Allowing equal keys on both sides breaks simple searches.
? Is recursion on trees safe?
For balanced trees yes, because depth is about log n. For unknown shapes the depth may be n, so use a stack.
=== balanced
title: AVL and red-black trees
short: AVL, red-black
kind: Data structure
summary: Search trees that repair their shape after each change, so the worst case is always O(log n).
viz: avl
use: Sorted data in memory that changes often; Guaranteed O(log n) for every operation
avoid: Exact lookups only: use a hash table; Data on disk: use a B-tree; Data never changes: use a sorted array
remember: Rotation keeps the inorder walk; AVL: heights differ by at most 1; Red-black: no two reds in a row, equal black count on every path
problems: Treap: a balanced tree you can write in an interview; Height-balanced check
take: btrees:4
## Concept
A plain search tree can become a line. Balanced trees add a *rule* that limits the shape, and *repairs* the rule after each insert or delete.

The repair tool is the **rotation**. It lifts a child above its parent and moves one middle subtree across. The inorder sequence stays the same, so the tree is still a valid search tree. A rotation changes three links: O(1).

**AVL rule:** for every node, the heights of its two sides differ by at most 1.

**Red-black rules:** nodes are red or black. The root is black. A red node has no red child. Every path from a node down to an empty place has the same number of black nodes.
## Under the hood
### Height limits
**AVL.** Let N(h) be the *fewest* nodes in a tree of height h. The smallest tree has one side of height h-1 and the other of h-2, so N(h) = 1 + N(h-1) + N(h-2). This grows like the Fibonacci numbers, so h <= **1.44 log2 n**.

**Red-black.** If every path has b black nodes, the tree has at least 2^b - 1 nodes. Red nodes can at most double a path. So h <= **2 log2(n + 1)**.

For a million keys: AVL at most about 28 levels, red-black at most 40. In practice both are near 20 on random data.

### Work per change
| | AVL | Red-black |
|---|---|---|
| Rotations per insert | At most 2 | At most 2 |
| Rotations per delete | Up to O(log n) | At most 3 |
| Extra data per node | 2 bits (or the height) | 1 bit |
| Lookups | Slightly faster | Slightly slower |

A red-black tree still *recolours* up to O(log n) nodes, but recolouring is cheap and averages O(1).

### The link to B-trees
A red-black tree is a **2-3-4 tree** drawn as a binary tree. Join each black node with its red children: you get nodes with 1 to 3 keys. "Equal number of black nodes" means that all leaves of the 2-3-4 tree are at the same depth. "No two reds in a row" means that a node never has more than 3 keys. Recolouring is a node split. If you understand this, you can derive the cases and need not memorise them.

### Other members of the family
Splay trees move each accessed key to the root: amortized O(log n), fast for repeated keys, but reads change the tree. Weight-balanced trees use sizes and suit functional languages. Treaps use random priorities and are the easiest to write.
## Correctness
**Right rotation at y with left child x:** before, the inorder is A x B y C. After, x is on top with left A and right y, and y has B and C. The inorder is again A x B y C. All keys keep their order.

**AVL insert:** an insert changes heights only on the path to the root. At the lowest unbalanced node, there are four shapes: left-left, right-right, left-right, right-left. The first two need one rotation. The other two first rotate the child, which turns them into the first two. After the repair, this subtree has the *same height as before the insert*, so nothing above needs work.
## Code
A complete AVL set with insert and delete.
```python
class AVL:
    class Node:
        __slots__ = ("key", "left", "right", "h")
        def __init__(self, key):
            self.key, self.left, self.right, self.h = key, None, None, 1

    def __init__(self):
        self.root = None

    @staticmethod
    def _h(n):
        return n.h if n else 0

    def _update(self, n):
        n.h = 1 + max(self._h(n.left), self._h(n.right))

    def _rotate_right(self, y):
        x = y.left
        y.left, x.right = x.right, y
        self._update(y)
        self._update(x)
        return x

    def _rotate_left(self, x):
        y = x.right
        x.right, y.left = y.left, x
        self._update(x)
        self._update(y)
        return y

    def _balance(self, n):
        self._update(n)
        lean = self._h(n.left) - self._h(n.right)
        if lean > 1:
            if self._h(n.left.left) < self._h(n.left.right):     # left-right
                n.left = self._rotate_left(n.left)
            return self._rotate_right(n)
        if lean < -1:
            if self._h(n.right.right) < self._h(n.right.left):   # right-left
                n.right = self._rotate_right(n.right)
            return self._rotate_left(n)
        return n

    def insert(self, key):
        def go(n):
            if n is None:
                return self.Node(key)
            if key < n.key:
                n.left = go(n.left)
            elif key > n.key:
                n.right = go(n.right)
            return self._balance(n)
        self.root = go(self.root)

    def delete(self, key):
        def go(n, key):
            if n is None:
                return None
            if key < n.key:
                n.left = go(n.left, key)
            elif key > n.key:
                n.right = go(n.right, key)
            elif n.left is None or n.right is None:
                return n.left or n.right
            else:
                s = n.right
                while s.left:
                    s = s.left
                n.key = s.key
                n.right = go(n.right, s.key)
            return self._balance(n)
        self.root = go(self.root, key)
```
## Problem
Ids and timestamps arrive in increasing order. A plain search tree then puts every key to the right of the last one: a list with extra pointers. One million inserts need 5 x 10^11 steps. A balanced tree needs about 2 x 10^7.
## Why
| Structure | Worst case | Ordered | Best for |
|---|---|---|---|
| Red-black tree | O(log n) | Yes | General sorted maps (Java `TreeMap`, usually C++ `std::map`) |
| AVL tree | O(log n) | Yes | Many more reads than writes |
| Skip list | Expected O(log n) | Yes | Concurrent maps |
| B-tree in memory | O(log n) | Yes | Better cache use (Rust `BTreeMap`) |
| Hash table | O(n), expected O(1) | No | Exact lookups |
## Pros and cons
+ Guaranteed O(log n) for search, insert and delete
+ Ordered: ranges, nearest key, minimum and maximum
+ Can store extra data such as subtree sizes
- Complex code, and delete is the hardest part
- One allocation and two or more pointers per key
- Each step is a possible cache miss, so B-trees often win even in memory
- Rebalancing touches nodes near the root, which makes locking hard
## Worked example
**Insert 10, 20, 30, 25 into an AVL tree.**

1. 10, then 20 on its right. Fine.
2. 30 goes to the right of 20. At node 10 the heights are 0 and 2: unbalanced, right-right. Rotate left at 10. Root 20, children 10 and 30.
3. 25 goes to the left of 30. Heights at 20 are 1 and 2. Fine.

**Now insert 27.** It goes to the right of 25. At node 30 the heights are 2 and 0: unbalanced. The path is left, then right. First rotate left at 25: 27 is above 25. Then rotate right at 30: 27 is on top with children 25 and 30. The tree is 20 with children 10 and 27.

One rotation at 30 alone would give 25 on top with 30 below it and 27 under 30: still unbalanced. That is why the zigzag case needs two.
## Critical thinking
? Is a red-black tree the right choice for a new in-memory index with 100 million integers?
Probably not. With 100 million nodes there are about 27 levels, and the lower ones are cache misses: over 1 microsecond per lookup, and 3 to 5 GB of nodes. A B-tree with 16 to 64 keys per node needs 5 to 7 misses and far less memory. If the data rarely changes, a sorted array with a small delta structure is better still.
? You need a sorted map with many concurrent writers. Why do people avoid balanced trees here?
A rotation changes several nodes near the root, so a writer must lock a region that everyone passes through. Skip lists change only links near the inserted key, and each level can be linked with one compare-and-swap. This is why Java offers `ConcurrentSkipListMap` and no concurrent tree map. B-link trees are another answer, used in databases.
? In an interview you are asked for a self-balancing tree. Which one do you write?
A treap: insert is about 15 lines with two rotations. Say openly that the bound is expected, not guaranteed, and that the randomness is internal, so no input order is bad. If a guarantee is demanded, write AVL insert and describe delete. Writing a full red-black delete by memory shows little.
? How do you check that your balanced tree is correct?
Write a checker for the invariants: keys in order, heights right, balance within the limit, sizes right. Run it after *every* operation in a long random test, and compare results with a simple model such as a sorted list. A test that only checks lookups will miss a broken balance, because the tree still answers correctly, only slowly.
## FAQ
? Do I need to know all red-black cases?
Know the rules, the height proof, and the 2-3-4 view. The exact delete cases are rarely asked.
? Why does AVL need up to log n rotations for delete?
A repair after a delete can reduce the height of a subtree, which may unbalance its parent, and so on up.
? Which one does Python have?
None in the standard library. `sortedcontainers` is a popular package and uses blocks of sorted lists.
=== skiplist
title: Skip lists
short: Skip lists
kind: Data structure
summary: A sorted linked list with express lanes. The speed of a balanced tree without rotations.
viz: skip
use: Sorted data with many threads; Range scans; A simple alternative to balanced trees
avoid: You need a guaranteed worst case; Memory is very tight
remember: Level by coin flips: half go up; Search from the top: move right, then down; Expected O(log n), whatever the input order
## Concept
A sorted linked list is easy to change but slow to search, because you cannot jump. Add a second list on top with about half of the items, a third with a quarter, and so on. A search starts at the top, moves right while the next key is too small, and then goes down one level.

Keeping *exactly* half on each level would need constant repair. A skip list uses chance: each new item flips a coin and goes one level up for every head. No rebalancing is ever needed.
## Under the hood
### Expected cost
Follow the search path **backwards**, from the found item up to the top. At each node, with probability p the node also exists one level higher, and the path came from above. Otherwise it came from the left. So climbing one level takes 1/p steps on average. There are about log_{1/p} n levels, so the expected cost is at most (log_{1/p} n) / p, plus a constant.

| p | Pointers per item, 1/(1-p) | Expected steps for n = 1 million |
|---|---|---|
| 1/2 | 2.00 | about 40 |
| 1/4 | 1.33 | about 40 |

The two have the same expected bound, but p = 1/4 uses a third less memory. Redis uses 1/4.

### How unlikely is a bad case?
An item reaches level k with probability p^k. With n items, the chance that any reaches level c log2 n is at most n x n^-c = 1/n^(c-1) for p = 1/2. So for a million items, the chance of going above level 60 is one in 10^12. "Expected" here is very reliable, and it does not depend on the input, because the randomness is inside.

### Rank queries
Store in each link how many items it jumps over (its *span*). Adding the spans during a search gives the rank of a key. Redis sorted sets use this for `ZRANK`.

### Concurrency
To insert, prepare the new node with all its next links. Then publish level 0 with one compare-and-swap: from this moment the key exists. Higher levels are only shortcuts and can be linked afterwards, one by one. Deletion first *marks* the node, then unlinks it. Readers never lock.
## Correctness
**Order invariant:** level 0 holds all keys in sorted order, and each higher level is a sorted part of the level below.

A search never passes the target: it moves right only when the next key is smaller than the target. When it goes down, it is still at the last key that is smaller than the target on the level above. At level 0, the next node is the first key >= target. So it is either the target or proof that the target is absent. Random heights affect only the speed, never the result.
## Code
```python
import random

class SkipList:
    LEVELS = 32

    class Node:
        __slots__ = ("key", "next")
        def __init__(self, key, height):
            self.key, self.next = key, [None] * height

    def __init__(self, p=0.25):
        self.p, self.head = p, self.Node(None, self.LEVELS)

    def _before(self, key):                  # last smaller node on each level
        path, node = [None] * self.LEVELS, self.head
        for level in range(self.LEVELS - 1, -1, -1):
            while node.next[level] and node.next[level].key < key:
                node = node.next[level]
            path[level] = node
        return path

    def __contains__(self, key):
        node = self._before(key)[0].next[0]
        return node is not None and node.key == key

    def add(self, key):
        path = self._before(key)
        after = path[0].next[0]
        if after and after.key == key:
            return False
        height = 1
        while height < self.LEVELS and random.random() < self.p:
            height += 1
        node = self.Node(key, height)
        for level in range(height):
            node.next[level] = path[level].next[level]
            path[level].next[level] = node
        return True

    def remove(self, key):
        path = self._before(key)
        node = path[0].next[0]
        if node is None or node.key != key:
            return False
        for level in range(len(node.next)):
            path[level].next[level] = node.next[level]
        return True

    def range(self, low, high):              # low <= key < high
        node = self._before(low)[0].next[0]
        while node and node.key < high:
            yield node.key
            node = node.next[0]
```
## Problem
Balanced trees give O(log n), but their repairs are hard to write and even harder to make safe for many threads, because a rotation changes nodes near the root. You want sorted order, fast search and *local* changes.
## Why
| | Skip list | Red-black tree | B-tree |
|---|---|---|---|
| Guarantee | Expected | Worst case | Worst case |
| Code size | Small | Large | Large |
| Lock-free version | Practical | Very hard | Hard |
| Range scan | Follow level 0 | Walk up and down | Best, keys are in blocks |
| Cache use | Poor | Poor | Good |
| Used in | Redis sorted sets, the in-memory table of LevelDB and RocksDB, Java's concurrent map | Standard library maps | Databases |
## Pros and cons
+ Simple insert and delete, with no rebalancing
+ No bad input order, since the randomness is internal
+ Changes are local, so it suits concurrent use
+ Range scans are a simple list walk
- Only an expected bound
- Many pointer jumps and cache misses
- Extra links per item
- Needs a good source of random numbers. Predictable levels can be attacked
## Worked example
**Search 17 in this list.**

- Level 2: head → 9 → end
- Level 1: head → 9 → 17 → end
- Level 0: head → 3 → 6 → 9 → 12 → 17 → 19

1. Level 2: next is 9, smaller than 17, so move to 9. Next is the end, so go down.
2. Level 1: next is 17, not smaller, so go down.
3. Level 0: next is 12, smaller, move. Next is 17, not smaller. Stop.
4. The next node on level 0 is 17. Found.

The search moved right twice. The plain list would need five moves. In step 2 we already *saw* 17, and some versions return at once. This version goes down to level 0, which gives the list of predecessors needed for insert and delete.
## Critical thinking
? Why does Redis use a skip list for sorted sets, and not a balanced tree?
Its author gave these reasons: similar memory with p = 1/4, range scans are as fast as in a linked list, and the code is simpler to write and change, for example to add rank. Redis runs commands in one thread, so lock-free behaviour was not the reason. A hash table next to it gives O(1) score lookups, so each structure does what it is best at.
? Someone creates the levels from a hash of the key, to make tests repeatable. What is the risk?
The levels are now decided by the input. An attacker can choose keys that all get level 1, and the skip list becomes a plain linked list with O(n) search. Use a private random seed. For repeatable tests, inject the random generator.
? Would you use a skip list on disk?
Rarely in its simple form. Each jump may be a separate read, and nodes are small. B-trees pack hundreds of keys in a page. The skip *idea* does appear on disk: search engines store skip data inside long sorted id lists, to jump over blocks when they intersect them.
? You delete half of the items at random. Does the structure stay good?
Yes. Each remaining item's level is still an independent random value, so the result looks exactly like a new list with those items. This is a strong advantage: the history does not matter. Compare it with the plain BST, whose shape gets worse with deletes. The maximum level may be a bit too high, which costs almost nothing.
## FAQ
? How many levels do I need?
About log_{1/p} n. A fixed maximum of 32 is enough for any size that fits in memory, with p = 1/4.
? Is it a probabilistic structure like a Bloom filter?
No. The answers are always exact. Only the running time is random.
? Can it have duplicate keys?
Yes, if you order by (key, unique id).
=== heaps
title: Heaps and priority queues
kind: Data structure
## Under the hood
### Why building is O(n)
A node at height h can move down at most h levels, and there are at most n / 2^(h+1) such nodes. The total is the sum of n x h / 2^(h+1) over all h. Since 1/2 + 2/4 + 3/8 + 4/16 + ... = 2, the total is at most **n** swaps. Pushing items one by one can cost n log n, because then most items are near the bottom and move *up*, along the long way.

### Pop does a wasteful comparison
Sift down compares both children, then the smaller child with the item: 2 log2 n comparisons. But the item came from the bottom and usually belongs there again. The *bottom-up* version walks down to a leaf along the smaller children (log2 n comparisons) and then moves up a little. CPython's `heapq` does this. It pays off when comparisons are expensive.

### Memory layout
With 8-byte items a binary heap jumps to a new cache line on most levels. A **4-ary heap** is half as tall, and its four children fit in one cache line. Push gets faster, and pop makes more comparisons but fewer misses. Many Dijkstra versions use it.

### Other heaps
| Heap | Push | Pop | Decrease key | Merge |
|---|---|---|---|---|
| Binary | O(log n), O(1) average | O(log n) | O(log n) with an index | O(n) |
| Pairing | O(1) | O(log n) amortized | o(log n) amortized | O(1) |
| Fibonacci | O(1) | O(log n) amortized | O(1) amortized | O(1) |

Fibonacci heaps give the best theory for Dijkstra but have large constants. In practice, binary, 4-ary or pairing heaps win.
## Correctness
**Heap invariant:** each parent <= its children. By following parents, the root <= every node.

*Push:* the new item may be smaller than its parent only. Swapping moves this single possible violation one level up. The other child of the new parent stays correct, because it was >= the old parent, which was > the item. *Pop:* the moved item may be larger than its children. Swapping with the **smaller** child makes that child a valid parent of the other. Swapping with the larger one would create a new violation.
## Code
A heap from scratch with "change priority", and heapsort.
```python
class IndexedHeap:                           # smallest priority first
    def __init__(self, pairs=()):
        self.heap = [[p, item] for item, p in dict(pairs).items()]
        self.pos = {item: i for i, (_, item) in enumerate(self.heap)}
        for i in range(len(self.heap) // 2 - 1, -1, -1):
            self._down(i)                    # O(n) build

    def _swap(self, i, j):
        h = self.heap
        h[i], h[j] = h[j], h[i]
        self.pos[h[i][1]], self.pos[h[j][1]] = i, j

    def _up(self, i):
        while i and self.heap[i][0] < self.heap[(i - 1) // 2][0]:
            self._swap(i, (i - 1) // 2)
            i = (i - 1) // 2

    def _down(self, i):
        while True:
            best = i
            for c in (2 * i + 1, 2 * i + 2):
                if c < len(self.heap) and self.heap[c][0] < self.heap[best][0]:
                    best = c
            if best == i:
                return
            self._swap(i, best)
            i = best

    def set(self, item, priority):           # add, or change either way
        if item not in self.pos:
            self.pos[item] = len(self.heap)
            self.heap.append([priority, item])
        i = self.pos[item]
        self.heap[i][0] = priority
        self._up(i)
        self._down(self.pos[item])

    def pop(self):
        priority, item = self.heap[0]
        self._swap(0, len(self.heap) - 1)
        self.heap.pop()
        del self.pos[item]
        if self.heap:
            self._down(0)
        return item, priority

def heapsort(a):
    def down(i, n):                          # max-heap in a[:n]
        while (c := 2 * i + 1) < n:
            if c + 1 < n and a[c + 1] > a[c]:
                c += 1
            if a[i] >= a[c]:
                return
            a[i], a[c] = a[c], a[i]
            i = c
    for i in range(len(a) // 2 - 1, -1, -1):
        down(i, len(a))
    for end in range(len(a) - 1, 0, -1):
        a[0], a[end] = a[end], a[0]          # largest goes to its final place
        down(0, end)
```
## Why
| Need | Choose |
|---|---|
| Smallest item, while data changes | Heap |
| Smallest and largest | Two heaps with marks, min-max heap, or a tree |
| Search or delete any key | Balanced tree, or heap plus index |
| Few priority levels (0 to 7) | One queue per level: O(1) |
| Millions of timers, mostly cancelled | Timing wheel |
| Top k of a finished array | Quickselect |
## Worked example
**Build a min-heap from `[9, 4, 7, 1, 3]` in O(n).** Start at the last parent, index 1.

1. Index 1 holds 4, children 1 and 3. Swap with 1: `[9, 1, 7, 4, 3]`.
2. Index 0 holds 9, children 1 and 7. Swap with 1: `[1, 9, 7, 4, 3]`.
3. 9 is at index 1, children 4 and 3. Swap with 3: `[1, 3, 7, 4, 9]`.

Three swaps in total. In step 3, if you swapped with 4 (the larger child), 4 would become the parent of 3, and the heap would be broken.
## Critical thinking
? A job scheduler uses a heap of (run_at, job). After a year it slows down and memory grows, although few jobs are active. What happened?
Cancelled jobs are only marked, and stay until their time comes. Jobs planned for far in the future and then cancelled pile up. Rebuild the heap when dead entries pass half of it: O(n), amortized O(1) per cancel. Or keep an index and delete directly in O(log n).
? Merge 1,000 sorted files of 1 GB each. Is the heap the bottleneck?
Each item needs about log2(1000) = 10 comparisons, which is fast. Reading is the bottleneck: with small buffers the disk seeks between 1,000 files. Give each file a large read buffer, for example 1 MB, so 1 GB of memory. A *loser tree* halves the comparisons compared with a simple heap pop, and is what database sorts use.
? Is it correct to say that a heap gives sorted output "for free"?
No. Sorting by popping costs O(n log n), and no structure based on comparisons can avoid that: if push were O(1) and pop o(log n), you could sort faster than the lower bound. This argument is a quick way to reject impossible claims about priority queues.
? 64 threads share one priority queue and performance falls with more threads. What can you relax?
Every pop wants the same top item, so contention is built into the exact semantics. If "nearly the smallest" is fine, use many heaps: push to a random one, and pop from the better of two random ones (a MultiQueue). The rank error is small on average, and throughput scales. Ask if strict order is really needed.
## FAQ
? Heap memory and heap data structure: are they related?
No, only the name is the same.
? Why is a heap stored in an array?
The tree is always complete, so positions can be computed. There are no pointers and no gaps.
? Is an array sorted in increasing order a min-heap?
Yes. Every parent comes before its children. The opposite is not true.
? How do I get a max-heap in Python?
Push negated numbers, or wrap items in a class with a reversed `__lt__`.
=== tries
title: Tries (prefix trees)
kind: Data structure
## Under the hood
### The size of a node decides everything
| Child storage | Lookup | Memory per node | Use |
|---|---|---|---|
| Array of 26 or 256 | O(1) | 208 or 2,048 bytes | Dense top levels |
| Hash map | O(1) | About 100 bytes or more | Large alphabets |
| Sorted array | O(log k) | Small | Read-only data |
| Bitmap + packed array | O(1) with popcount | 8 bytes + children | Fast and small |

The bitmap trick: store one bit per possible child, and only the existing children in a packed array. The index of a child is the number of 1 bits before it. This is the core of **hash array mapped tries** (persistent maps in Clojure and Scala).

The **adaptive radix tree** (ART) changes node type as it grows (4, 16, 48, 256 children) and joins single-child chains. It competes with hash tables on speed and keeps the order. DuckDB uses it for indexes.

### Compressed tries
In a radix tree (Patricia trie), every inner node has at least two children. So n keys need fewer than 2n nodes, no matter how long the keys are. Edges store pieces of text as (start, length) into the original key.

### Tries for bits
IP routing tables are tries over address bits. A lookup must find the *longest* matching prefix among about a million routes in some tens of nanoseconds. Hardware uses special memory (TCAM). Software uses multi-bit steps, reading 8 or more bits at a time.
## Correctness
**Invariant:** the path from the root to a node spells exactly the prefix that the node represents. So a node exists if and only if some stored word starts with this prefix (given that delete removes unused nodes).

From this, everything follows. Search is "node exists and is marked". Prefix check is "node exists". Listing words in sorted order is a DFS that visits children in alphabet order, and outputs a node before its children, because a prefix sorts before longer words.
## Code
Deletion that cleans up, and longest prefix match.
```python
class CleanTrie:
    def __init__(self):
        self.root = {}
        self.END = object()                  # a key that no letter can equal

    def insert(self, word, value=True):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node[self.END] = value

    def delete(self, word):
        path, node = [], self.root
        for ch in word:
            if ch not in node:
                return False
            path.append((node, ch))
            node = node[ch]
        if self.END not in node:
            return False
        del node[self.END]
        for parent, ch in reversed(path):    # remove branches that became empty
            if parent[ch]:
                break
            del parent[ch]
        return True

    def longest_prefix(self, text):          # (matched prefix, value) or None
        node, best = self.root, None
        for i in range(len(text) + 1):
            if self.END in node:
                best = (text[:i], node[self.END])
            if i == len(text) or text[i] not in node:
                return best
            node = node[text[i]]

    def words(self, prefix=""):              # in sorted order
        node = self.root
        for ch in prefix:
            if ch not in node:
                return
            node = node[ch]
        stack = [(prefix, node)]
        while stack:
            word, node = stack.pop()
            if self.END in node:
                yield word
            stack.extend((word + ch, node[ch]) for ch in
                         sorted((c for c in node if c is not self.END), reverse=True))
```
## Why
| Question | Hash set | Sorted array | Trie |
|---|---|---|---|
| Is this word stored? | O(L) | O(L log n) | O(L) |
| All words with a prefix | O(n) | O(L log n + results) | O(L + results) |
| Longest stored prefix of a text | L lookups, each O(L) | Possible, complex | O(L) |
| Words within one typing error | Try all changes | Hard | Walk with a budget |
| Memory | Medium | Best | Worst, unless compressed |
| Updates | O(L) | O(n) | O(L) |
## Worked example
**Routes: `/`, `/api`, `/api/users`, `/app`. Find the handler for `/api/orders`.**

| Letters read | A route ends here? | Best so far |
|---|---|---|
| `/` | yes | `/` |
| `/a`, `/ap` | no | `/` |
| `/api` | yes | `/api` |
| `/api/` | no | `/api` |
| `/api/o` | no node | stop |

Answer: `/api`. A real router matches by *path part* and not by letter, or `/api` would also match `/apikeys`. Choosing the right unit (letter, path part, bit, word) is a key design decision for a trie.
## Critical thinking
? 10 million English words need 2 GB in your trie, but the text file is 100 MB. Where does the memory go?
Each letter becomes an object with a map, pointers and headers: 50 to 200 bytes for one byte of data. Most nodes near the leaves have one child. Compress chains, pack nodes into arrays with integer links, or, for fixed data, build a minimal automaton that also shares endings. That can be *smaller* than the text file. A sorted array with front coding is another strong option.
? Design suggestions while typing, with an answer in 50 ms for the whole world.
Separate the two problems: finding candidates and ranking them. Offline, compute the best 10 results per prefix from logs and store them by prefix: lookup is O(1). Keep the short prefixes in memory at the edge, since they receive most of the traffic. Personal results come from a small per-user list, merged on the client. Handle new trends with a small fast layer updated every few minutes. Filter harmful suggestions *before* they are stored.
? Allow one typing error. How does the trie help, compared with checking every word?
Walk the trie with a row of the edit distance table. All words with the same prefix share the same rows, so the work is done once for them. If the smallest value in a row is above the limit, cut the whole branch. This visits a small part of the dictionary. A Levenshtein automaton does the same with a precomputed machine, and Lucene uses it.
? When is a hash table faster than a trie, even for prefix questions?
When the prefix length is fixed. If you only ask for the first 3 letters, store a map from 3 letters to the list of words. One lookup, no walk. General structures cost more than ones made for the exact question.
## FAQ
? How do you pronounce it?
Often "try", to separate it from "tree". It comes from re**trie**val.
? Is a trie a tree?
Yes, but the key is not stored in the node. The path is the key.
? What is a suffix trie?
A trie of all suffixes of one text. It answers "does this pattern occur?" in O(pattern). It can need O(n^2) nodes, so use a suffix tree, automaton or array.
=== btrees
title: B-trees and B+ trees
short: B-trees
kind: Data structure
viz: btree
drop: 1,3,4
problems:
skip: How it works; At principal level; Traps; Pros and cons; Cost
summary: The structure under most databases: a wide, short tree where one node is one disk page.
## Concept
A disk or SSD reads a whole *page* at a time, often 4 to 16 KB. Reading one key costs as much as reading 500. So make each node one page and fill it with keys.

A B-tree node with k keys has k + 1 children. The keys split the space between the children. Every node except the root is at least half full, and **all leaves are at the same depth**.

A **B+ tree** keeps the rows only in the leaves, and links each leaf to the next. Inner nodes hold only keys, so they have more children. Databases almost always mean this version when they say "B-tree".
## Under the hood
### Height with real numbers
Take an 8 KB page and an entry of 8-byte key plus 8-byte pointer: about 500 children. Three levels of inner nodes address 500^3 = 125 million leaves. With 100 rows per leaf that is 12.5 *billion* rows with four page reads. The root and the second level (501 pages, 4 MB) always stay in memory, and usually the third too (2 GB). So a point lookup needs one or two real reads.

### Splits and merges
An insert goes to a leaf. If the page is full, split it: half stays, half moves to a new page, and a separator key goes up. If the root splits, the tree gets one level higher. It grows at the **top**, which is why all leaves stay at the same depth.

With random inserts, pages are on average about 69% full (ln 2). With increasing keys a plain half split leaves every page 50% full, so databases detect this case and split at the right edge, leaving pages almost full. Many systems do not merge half-empty pages after deletes at once, because they will probably fill again.

### Surviving a crash
A split changes at least three pages. If the machine stops in the middle, the tree is broken. The **write-ahead log** solves it: write a description of the change to a sequential log first, and change the pages later. After a crash, replay the log. A page can also be half written (a *torn page*), so systems keep a full copy in the log or in a separate buffer.

### Many readers and writers
Simple locking takes the child's latch before releasing the parent's (*crabbing*). The **B-link tree** adds a link from every node to its right neighbour. If a reader arrives just after a split, and the key is not here, it follows the link. Readers then need no lock on the path. PostgreSQL uses this design.

### Clustered or not
In MySQL InnoDB, the table *is* a B+ tree ordered by the primary key, and other indexes store the primary key as their pointer. So a secondary lookup walks two trees, and a long primary key makes every index larger. PostgreSQL keeps rows in a heap file, and all indexes point to a physical place. Updates may then have to touch every index.
## Correctness
**Invariants** for a tree with at most m children per node: (1) keys in each node are sorted; (2) all keys in child i are between key i-1 and key i; (3) every node except the root has at least m/2 children (rounded up); (4) all leaves are at the same depth.

**Height:** by (3) and (4), with t = m/2, there are at least 2 x t^(h-1) leaves at depth h. So h <= 1 + log_t(leaves / 2). Rule (3) gives the *guarantee*. Without it, nodes could be nearly empty and the tree tall.

**Split:** a full node with m keys becomes two nodes with about m/2 keys each, and both are at least half full. The middle key goes to the parent, where it separates exactly these two.
## Code
A B-tree set with insert, search and range scan.
```python
from bisect import bisect_left

class BTree:
    class Node:
        def __init__(self, keys=(), kids=()):
            self.keys, self.kids = list(keys), list(kids)

    def __init__(self, max_keys=4):
        self.max, self.root = max_keys, self.Node()

    def __contains__(self, key):
        node = self.root
        while True:
            i = bisect_left(node.keys, key)
            if i < len(node.keys) and node.keys[i] == key:
                return True
            if not node.kids:
                return False
            node = node.kids[i]                  # one page read per level

    def add(self, key):
        split = self._add(self.root, key)
        if split:                                # the root was split: grow up
            middle, right = split
            self.root = self.Node([middle], [self.root, right])

    def _add(self, node, key):
        i = bisect_left(node.keys, key)
        if i < len(node.keys) and node.keys[i] == key:
            return None
        if node.kids:
            split = self._add(node.kids[i], key)
            if split:
                node.keys.insert(i, split[0])
                node.kids.insert(i + 1, split[1])
        else:
            node.keys.insert(i, key)
        if len(node.keys) <= self.max:
            return None
        m = len(node.keys) // 2                  # split around the middle key
        middle = node.keys[m]
        right = self.Node(node.keys[m + 1:], node.kids[m + 1:])
        node.keys, node.kids = node.keys[:m], node.kids[:m + 1]
        return middle, right

    def scan(self, low, high):                   # low <= key < high
        def walk(node):
            i = bisect_left(node.keys, low)
            while True:
                if node.kids:
                    yield from walk(node.kids[i])
                if i == len(node.keys) or node.keys[i] >= high:
                    return
                yield node.keys[i]
                i += 1
        return walk(self.root)
```
## Problem
A balanced binary tree with 1 billion keys has 30 levels. On an SSD each step is about 100 microseconds, so one lookup takes 3 ms, and on a spinning disk 0.2 seconds. A B+ tree needs 4 levels, with 2 or 3 of them already in memory. The search does nearly the same number of *comparisons*, but far fewer *reads*.
## Why
| | B+ tree | Hash index | LSM tree |
|---|---|---|---|
| Point read | 1 to 2 reads | 1 read | Several files, reduced by filters |
| Range read | Excellent | Impossible | Good |
| Write | Rewrites a page for a small change | Similar | Sequential, cheap at first |
| Space | About 69% full pages | Medium | Compact, plus old versions |
| Steady latency | Good | Good | Compaction causes noise |

Choose a B+ tree as the default for mixed work. Move to LSM when the write rate is the real problem, and you have measured it.
## Pros and cons
+ Very few page reads, even for billions of rows
+ Point reads, ranges, sorting and prefix searches with one structure
+ Predictable: every leaf is at the same depth
+ Decades of proven engineering for crashes and concurrency
- Changing 100 bytes may write a whole 8 or 16 KB page (write amplification)
- Random keys touch random pages, so the cache is less useful
- Pages are partly empty
- Every extra index slows every write
## Worked example
**At most 3 keys per node. Insert 10, 20, 30, 40, 50.**

1. 10, 20, 30 fit in the root: `[10 20 30]`.
2. 40 makes four keys. Split: the third key, 30, goes up. Root `[30]`, leaves `[10 20]` and `[40]`.
3. 50 goes right of 30: `[40 50]`.
4. Add 60 and 70: the leaf `[40 50 60 70]` splits, and 60 goes up. Root `[30 60]`, leaves `[10 20]`, `[40 50]`, `[70]`.

Each split adds one key to the parent. The parent splits only after several child splits, so the average cost of splits per insert is small and constant.
## Critical thinking
? Inserts become ten times slower as the table grows past the memory size, and the primary key is a random UUID. Explain.
Each random key lands in a random leaf. Once the index is larger than memory, nearly every insert must first *read* a page, change it, and later write it. With time-ordered keys, all inserts go to the last few pages, which are always in memory. Switch to UUIDv7 or a sequence. Side effect: ordered keys make one hot page, and in a range-partitioned database one hot server.
? A query filters by `country` and sorts by `created_at`. Which index do you create, and why does the order matter?
`(country, created_at)`. The tree is sorted by country first, and inside one country by date. So the matching rows are one continuous range, already in the right order, and `LIMIT 20` reads 20 entries. With `(created_at, country)` the database scans dates and filters by country, which is slow for rare countries. General rule: equality columns first, then the range or sort column.
? Why does the database ignore your index and scan the whole table?
Perhaps correctly. If the filter matches 30% of the rows, using the index means one random read per row, while a scan reads in sequence. The crossover is often at a few percent. Other reasons: old statistics, a function on the column, or a type mismatch. A *covering index*, which contains all needed columns, avoids the row reads and changes the balance.
? Is it a good idea to use a B-tree in memory?
Often yes. The page is then a few cache lines (for example 16 to 64 keys), and the "slow device" is main memory. Rust's standard ordered map is a B-tree for this reason. The principle is general: match the node size to the block size of the slowest level that you touch.
## FAQ
? What does the B stand for?
The inventors never said. "Balanced", "broad" and "Boeing" are guesses.
? What is the difference between a B-tree and a B+ tree?
In a B-tree, values can be in any node. In a B+ tree, values are only in leaves, and leaves are linked.
? Does an SSD make B-trees less useful?
SSDs are far faster at random reads, but still read whole pages, and small random writes wear them. The structure is still a good fit.
? How big can the fan-out be?
It depends on key size. Prefix compression and storing only the needed part of separator keys increase it.
=== lsm
title: LSM trees
short: LSM trees
kind: Data structure
summary: Write everything in memory first, save it in sorted files, and merge the files later.
viz: lsm
use: Very high write rates; Large data on SSD; Time series, logs, event stores
avoid: Mostly point reads with strict latency; Little spare disk speed for merging
remember: Memory table, then immutable sorted files; Reads look from newest to oldest; A delete is a write
take: btrees:1,3
## Concept
An LSM (log-structured merge) tree never changes data on disk in place. It has four parts:

1. **Write-ahead log:** each write is added here first, so a crash loses nothing.
2. **Memtable:** a sorted structure in memory (often a skip list) with the newest data.
3. **SSTables:** when the memtable is full, it is written as an immutable sorted file.
4. **Compaction:** background work merges files, keeps the newest version of each key, and drops the rest.

A read checks the memtable, then the files from newest to oldest, and stops at the first version it finds.
## Under the hood
### Two compaction styles
**Size-tiered:** when there are T files of similar size, merge them into one larger file. Each item is rewritten about log_T(N) times. Few writes, but many files overlap, so reads check more files, and a merge needs up to double the space for a while.

**Leveled:** each level is about 10 times larger than the one above, and files inside a level (after the first) do not overlap. A read checks at most one file per level. But moving a file down rewrites about 10 overlapping files, so each item is rewritten up to about 10 times *per level*.

| | Size-tiered | Leveled |
|---|---|---|
| Write amplification | Low, about the number of levels | High, about 10 x the number of levels |
| Read amplification | High, many overlapping files | Low, one file per level |
| Space amplification | Up to 2x or more | About 1.1x |
| Good for | Heavy writes | Reads, updates, limited space |

### The RUM trade-off
**R**ead cost, **U**pdate cost and **M**emory (space) cost cannot all be minimal. Every storage design picks a point in this triangle. Naming it is the quickest way to structure a storage discussion.

### Making reads fast
- A **Bloom filter** per file: at 10 bits per key, about 1% of files are read in vain.
- A **sparse index:** one key per 4 KB block, held in memory, then one read.
- **Block cache** for hot data.
- *Monkey's* insight: the largest level has most of the keys, but every level costs one possible false read. So give smaller levels *more* bits per key, and the total number of false reads falls at the same memory.

Range scans cannot use normal Bloom filters. They must merge all files that overlap the range.

### Deletes
A delete writes a **tombstone**. It hides older versions, and can only be dropped when no older version can exist in any deeper file. In a distributed database it must also live long enough for all replicas to see it, or deleted data can come back.
## Correctness
**Read rule:** the first version found, going from newest to oldest, is the current one. Every write goes to the newest place, and files keep their age order. Compaction merges only neighbours in age (or a level into the next) and keeps the newest version of each key. So for each key, the order of the versions that remain is never changed.

**Crash safety:** a write is confirmed after the log is on disk. A memtable's log is deleted only after its file is complete and listed in the manifest. So at every moment each confirmed write is in a log or in a listed file.
## Code
A small LSM tree: memtable, sorted runs, tombstones and compaction.
```python
import heapq
from bisect import bisect_left

class TinyLSM:
    GONE = object()                              # tombstone

    def __init__(self, memory=4, max_runs=3):
        self.memory, self.max_runs = memory, max_runs
        self.table, self.runs = {}, []           # runs: oldest first

    def put(self, key, value):
        self.table[key] = value                  # a real one writes a log first
        if len(self.table) >= self.memory:
            self.flush()

    def delete(self, key):
        self.put(key, self.GONE)

    def get(self, key, default=None):
        if key in self.table:
            value = self.table[key]
            return default if value is self.GONE else value
        for keys, values in reversed(self.runs):     # newest file first
            i = bisect_left(keys, key)               # real: Bloom filter first
            if i < len(keys) and keys[i] == key:
                return default if values[i] is self.GONE else values[i]
        return default

    def flush(self):
        if self.table:
            keys = sorted(self.table)
            self.runs.append((keys, [self.table[k] for k in keys]))
            self.table = {}
        if len(self.runs) > self.max_runs:
            self.compact()

    def compact(self):                           # merge every run into one
        entries = heapq.merge(*[
            [(k, -age, i) for i, k in enumerate(keys)]
            for age, (keys, _) in enumerate(self.runs)])
        out_keys, out_values, last = [], [], object()
        for key, neg_age, i in entries:
            if key == last:
                continue                         # an older version
            last = key
            value = self.runs[-neg_age][1][i]
            if value is not self.GONE:           # safe: nothing older remains
                out_keys.append(key)
                out_values.append(value)
        self.runs = [(out_keys, out_values)] if out_keys else []
```
## Problem
A sensor platform writes 500,000 small records per second with random keys. In a B-tree each record changes a random 8 KB page. Writing 100 bytes then costs 8 KB: 4 GB per second of disk writes for 50 MB of data. An LSM tree appends to a log and writes sorted files in bulk. Even with 10 to 30 times rewriting, it does far less work, and all of it in sequence.
## Why
| Your workload | Choose | Reason |
|---|---|---|
| 90% reads, small updates | B-tree | One or two reads, steady latency |
| Heavy inserts, random keys | LSM | Sequential writes |
| Append in time order, delete by age | LSM with time windows | Drop whole old files |
| Many range scans over new data | B-tree, or LSM with few files | Fewer places to merge |
| Tight disk space | Leveled LSM | Full pages, good compression |
## Pros and cons
+ Very high write rate, using sequential disk work
+ Files are full and compress well
+ Immutable files make snapshots, backups and replication simple
+ No random page changes, which is kind to SSDs
- Reads may check several files
- Compaction uses disk, processor and cache at bad moments
- Data is rewritten many times over its life
- Many tuning options, and the right values depend on the workload
- Deletes free space only later
## Worked example
**Memory for 2 keys. Operations: put a=1, put b=1, put a=2, put c=1, delete b, put d=1.**

| After | Memtable | Files, newest first |
|---|---|---|
| a=1, b=1 | empty | {a=1, b=1} |
| a=2, c=1 | empty | {a=2, c=1}, {a=1, b=1} |
| del b, d=1 | empty | {b=gone, d=1}, {a=2, c=1}, {a=1, b=1} |

- `get a`: not in file 1, found in file 2: 2. The old value 1 is never seen.
- `get b`: file 1 has a tombstone. Answer: not found, although b=1 still exists on disk.
- **Compaction** of all three: {a=2, c=1, d=1}. The tombstone is dropped, because no older file remains.

If you merged only the two *newest* files and dropped the tombstone, b=1 in the oldest file would come back to life.
## Critical thinking
? Writes suddenly stop for 20 seconds under steady load. The disk is at 100%. What happened, and what do you change?
Compaction fell behind. The number of files passed a limit, and the engine stalled writes to protect reads. The true limit is: user write rate x write amplification <= disk speed. With 50 MB/s of data and amplification 20 you need 1 GB/s. Options: a lower write rate at the source, size-tiered compaction, more disk speed, larger memtables, or fewer levels. A burst can hide this for hours, so alert on compaction backlog, not on latency.
? A queue table in an LSM database becomes slow, although it is nearly empty. Why?
Consumers read from the front and delete. The front is now thousands of tombstones, and each scan must read through all of them to find a live row. This is a known anti-pattern in Cassandra. Remember the last position and start the scan there, use time-window files that are dropped whole, or use a real log or queue system.
? How do you compute write amplification from outside, and why should finance care?
Divide the bytes written to the device by the bytes written by users. SSDs are rated for a total amount of writes. With amplification 30, a drive rated for 10 years of raw writes lasts 4 months. A change of compaction style or value separation (keep large values in a separate log, as in WiscKey) can change hardware cost more than any code optimisation.
? Would you build your own LSM engine?
Rarely. The idea fits on a page, but the hard part is crash recovery, checksums, scheduling, snapshots and years of testing. Use RocksDB or a database built on it. Build one only if storage is your product, and then plan for years. In an interview, showing that you know the difference between the idea and the engine is a strong principal-level signal.
## FAQ
? Is an LSM tree really a tree?
Not in shape. It is a set of sorted runs in levels.
? What is an SSTable?
A "sorted string table": an immutable file of sorted key-value pairs, with an index and usually a Bloom filter.
? Can an LSM tree do transactions?
Yes. Versions with sequence numbers make snapshots natural. Many modern SQL databases run on LSM engines.
=== ranges
remember: Update and query are both O(log n); A range is built from at most about 2 log n blocks; Works for every operation where grouping does not matter
title: Segment trees
short: Segment trees
kind: Data structure
viz: segtree
problems: Range minimum with updates
drop: 0,1
skip: Traps
## Under the hood
### Why any range needs few nodes
On each level, at most two nodes are *partly* inside the range: one at the left border and one at the right. All nodes between them are fully inside, and their parents have taken them already. So at most 2 nodes per level are used and at most 4 are visited. The total is O(log n).

### What the operation must satisfy
You need a **monoid**: an associative operation with a neutral element. Examples: sum with 0, minimum with infinity, matrix product with the identity. It does *not* have to be reversible (as in Fenwick trees) or commutative. For operations where order matters, combine left results and right results separately.

You can store more than one number. For "largest subarray sum in a range", store (total, best prefix, best suffix, best inside). For two children L and R: inside = max(L.inside, R.inside, L.suffix + R.prefix). This makes Kadane's algorithm work on any range, with updates.

### Lazy propagation
To add v to a whole range, do not touch all the leaves. When a node is fully inside, change its answer and store a **mark**: "my children still need +v". When a later operation goes below this node, push the mark down first. This needs two rules: how a mark changes a node's answer (for a sum: add v x length), and how two marks combine (add them. For "set to v", the newer one wins). If both "add" and "set" exist, you must define their order.

### Memory and variants
The iterative version uses 2n cells. A recursive one uses up to 4n. For positions up to 10^9 with few updates, create nodes only when needed (*dynamic* tree): O(q log range) nodes. If you copy the changed path and keep the old root, you get a **persistent** tree: every old version stays readable, with O(log n) new nodes per update. It answers "k-th smallest in positions L to R" in O(log n).
## Correctness
**Invariant without marks:** each inner node = combine(left child, right child). An update changes one leaf and recomputes exactly its ancestors, so the invariant holds again.

**Invariant with marks:** the true answer of a node = its stored answer, changed by all marks on its *ancestors*. We push marks down on the way to a node, so when we reach it no ancestor has a mark, and the stored answer is the true one.
## Code
Range add and range sum, minimum with lazy marks.
```python
class LazyTree:
    def __init__(self, data):
        self.n = len(data)
        self.sum, self.min = [0] * (4 * self.n), [0] * (4 * self.n)
        self.mark = [0] * (4 * self.n)
        self._build(1, 0, self.n, data)

    def _build(self, i, lo, hi, data):
        if hi - lo == 1:
            self.sum[i] = self.min[i] = data[lo]
            return
        mid = (lo + hi) // 2
        self._build(2 * i, lo, mid, data)
        self._build(2 * i + 1, mid, hi, data)
        self._pull(i)

    def _pull(self, i):
        self.sum[i] = self.sum[2 * i] + self.sum[2 * i + 1]
        self.min[i] = min(self.min[2 * i], self.min[2 * i + 1])

    def _apply(self, i, length, v):
        self.sum[i] += v * length
        self.min[i] += v
        self.mark[i] += v

    def _push(self, i, lo, mid, hi):
        if self.mark[i]:
            self._apply(2 * i, mid - lo, self.mark[i])
            self._apply(2 * i + 1, hi - mid, self.mark[i])
            self.mark[i] = 0

    def add(self, left, right, v, i=1, lo=0, hi=None):       # [left, right)
        hi = self.n if hi is None else hi
        if right <= lo or hi <= left:
            return
        if left <= lo and hi <= right:
            return self._apply(i, hi - lo, v)
        mid = (lo + hi) // 2
        self._push(i, lo, mid, hi)
        self.add(left, right, v, 2 * i, lo, mid)
        self.add(left, right, v, 2 * i + 1, mid, hi)
        self._pull(i)

    def query(self, left, right, i=1, lo=0, hi=None):        # (sum, minimum)
        hi = self.n if hi is None else hi
        if right <= lo or hi <= left:
            return 0, float("inf")
        if left <= lo and hi <= right:
            return self.sum[i], self.min[i]
        mid = (lo + hi) // 2
        self._push(i, lo, mid, hi)
        a = self.query(left, right, 2 * i, lo, mid)
        b = self.query(left, right, 2 * i + 1, mid, hi)
        return a[0] + b[0], min(a[1], b[1])
```
## Why
| Need | Choose |
|---|---|
| Sums, single updates | Fenwick tree |
| Minimum, maximum, gcd with updates | Segment tree |
| Update a whole range | Segment tree with marks |
| Fixed data, minimum | Sparse table, O(1) queries |
| Insert or delete positions | Balanced tree with subtree data |
| Simple code, n about 10^5 | Square-root blocks, O(sqrt n) |
## Worked example
**Data `[5, 3, 7, 1]`. Add 2 to positions 0 to 1, then ask for the minimum of positions 1 to 2.**

1. Build: root min 1, left (0-1) min 3, right (2-3) min 1.
2. Add 2 to positions 0-1. The left node is fully inside: min becomes 5, mark +2. The leaves still say 5 and 3. Root min stays 1.
3. Query 1-2. The root is partly inside, go down. The left node is partly inside, so push the mark: leaves become 7 and 5. Position 1 gives 5.
4. The right node is partly inside. Position 2 gives 7.
5. Answer: min(5, 7) = **5**. Without the push in step 3, we would read the old value 3.
## Critical thinking
? Design seat booking for a train with 100 stops: "is there a free seat from stop 20 to stop 60?" for 10,000 requests per second.
Model free seats per segment between stops. A request needs the *minimum* over the range, and a booking subtracts 1 over the range: exactly minimum with range add. But with 100 stops, a simple loop over at most 100 numbers in one cache-friendly array is under 100 ns, and easier to make atomic. The tree is the right answer for 10^6 positions. Notice the size before you choose. The real problem here is concurrent booking.
? Can a segment tree answer "how many different values in a range" by storing sets in the nodes?
It works, but merging sets costs O(range length), so queries are not O(log n), and memory is O(n log n). The answer must have a *small* summary that can be combined. If approximate is fine, store a HyperLogLog in each node: fixed size and mergeable. This question tests whether you check the size of the merged value.
? The array can grow in the middle: "insert a value at position 5,000". What now?
Positions shift, so a tree built on fixed positions breaks. Use a balanced tree ordered by position (an implicit treap), where each node stores its subtree size and the combined value. Insert, delete, reverse a range, and range queries are then all O(log n). Text editors use related ideas (ropes and piece trees).
? Queries are 1,000 times more frequent than updates. Can you shift the cost?
Use wider nodes. With branching b, updates cost b x log_b n and queries read fewer levels. In the limit, a two-level design with sqrt(n) blocks and prefix tables gives O(1) queries for sums and O(sqrt n) updates. The binary tree is only the balanced point. Move along the curve according to the measured ratio.
## FAQ
? Is a segment tree the same as an interval tree?
No. A segment tree stores answers about ranges of an array. An interval tree stores intervals and finds overlaps.
? Why 4n cells?
For a size that is not a power of two, the recursive numbering can reach almost 4n. The iterative version needs 2n.
? Do interviews ask for it?
Seldom in full. Knowing when it is needed, and writing the simple iterative version, is usually enough.

## Concept
Put the numbers in the leaves of a binary tree. Every node above stores the combined answer (sum, minimum, and so on) of its two children. The root covers everything, its children cover one half each, and so on.

- **Query a range.** Start at the root. A node completely outside the range adds nothing. A node completely inside gives its stored answer at once. A node that is partly inside asks both children. On each level at most two nodes are split, so the work is O(log n).
- **Update one number.** Change the leaf, then recalculate only its ancestors: O(log n).
- **Update a whole range.** Write a *lazy mark* on the few nodes that cover the range: "add 5 to everything below". Push the mark down only when someone needs to go below.

The only condition is that grouping does not matter: (a + b) + c = a + (b + c). Order can matter, so matrix products work too.

=== fenwick
title: Fenwick trees
short: Fenwick trees
kind: Data structure
summary: Prefix sums that can be updated: ten lines of code and one array.
viz: fenwick
use: Sums or counts with single updates; Counting inversions and ranks; When a segment tree is more than you need
avoid: Minimum or maximum over any range; The data never changes: use prefix sums
remember: i & -i is the lowest 1 bit and the block length; Query: remove the bit. Update: add the bit; Positions start at 1
problems: Range sum with updates; Count smaller items to the right
take: ranges:0,1
## Concept
Cell i of a Fenwick tree (binary indexed tree) stores the sum of a block that **ends at i** and has length `i & -i`, the lowest 1 bit of i.

| i | Binary | Block length | Covers |
|---|---|---|---|
| 1 | 0001 | 1 | 1 |
| 2 | 0010 | 2 | 1 to 2 |
| 4 | 0100 | 4 | 1 to 4 |
| 6 | 0110 | 2 | 5 to 6 |
| 7 | 0111 | 1 | 7 |
| 8 | 1000 | 8 | 1 to 8 |

To sum the first 7 items (0111), add the blocks at 7, then 6, then 4. Each step removes the lowest 1 bit. There are at most log2 n bits, so at most log2 n steps.
## Under the hood
### Why updates add the lowest bit
Position i is inside the blocks of exactly those j that you reach by repeating `j += j & -j`. Adding the lowest bit makes a carry: it clears a group of low bits, and the new lowest bit is higher, so the block is longer and contains the old one. After at most log2 n + 1 steps you pass n.

### It is a segment tree with half of the nodes removed
In a sum segment tree, a right child equals parent minus left child, so it need not be stored. Remove all right children, and exactly n nodes remain: these are the Fenwick cells. That is why it needs *subtraction* for ranges, and why it cannot do minimum on any range.

### Build in O(n)
Do not call `add` n times. Copy the values, then for each i add cell i to its parent `i + (i & -i)`. Each cell is passed on once.

### Range updates
Keep a Fenwick tree over the *difference array*. Adding v to L..R is two point updates, and reading one item is a prefix sum. For range update *and* range sum, use two trees: prefix(i) = i x sum(D) - sum(D[j] x (j - 1)).

### Find by prefix sum
To find the first position where the prefix sum reaches a target, go down the bits from the highest: if the block fits in what remains, take it. This is O(log n), not O(log^2 n) as with a binary search over prefix sums. It gives "k-th smallest item" from a tree of counts.
## Correctness
**Query:** let i have lowest bit b. Cell i covers (i - b, i]. The rest is the prefix of i - b. So prefix(i) = cell[i] + prefix(i - b). The blocks do not overlap and cover 1 to i exactly.

**Update:** suppose block j covers position i, with i <= j and i > j - lowbit(j). If j = i, it is the first one reached. Otherwise i and j agree in all bits above lowbit(j), i has 0 at that bit, and has some lower bits set. Adding low bits to i carries upward until it reaches exactly j. So every covering block is visited, and since each j reached also covers i, no other.
## Code
O(n) build, search by prefix sum, and range update with range sum.
```python
class FenwickPlus:
    def __init__(self, data):
        self.t = [0] + list(data)
        for i in range(1, len(self.t)):          # O(n) build
            parent = i + (i & -i)
            if parent < len(self.t):
                self.t[parent] += self.t[i]

    def add(self, i, v):                         # i from 0
        i += 1
        while i < len(self.t):
            self.t[i] += v
            i += i & -i

    def prefix(self, count):
        s = 0
        while count:
            s += self.t[count]
            count &= count - 1                   # remove the lowest 1 bit
        return s

    def find(self, target):                      # items must not be negative
        """Smallest count of items whose sum is >= target, for target > 0."""
        pos, step = 0, 1 << len(self.t).bit_length()
        while step:
            nxt = pos + step
            if nxt < len(self.t) and self.t[nxt] < target:
                pos = nxt
                target -= self.t[nxt]
            step >>= 1
        return pos + 1

class RangeFenwick:                              # range add, range sum
    def __init__(self, n):
        self.d, self.dj = FenwickPlus([0] * (n + 1)), FenwickPlus([0] * (n + 1))

    def add(self, left, right, v):               # both ends included
        for i, x in ((left, v), (right + 1, -v)):
            self.d.add(i, x)
            self.dj.add(i, x * i)

    def _prefix(self, count):
        return count * self.d.prefix(count) - self.dj.prefix(count)

    def total(self, left, right):
        return self._prefix(right + 1) - self._prefix(left)
```
## Problem
Prefix sums answer range questions in O(1), but one changed value forces you to rebuild O(n) totals. A plain array is the opposite. For a live leaderboard with thousands of changes *and* questions per second, both sides must be fast.
## Why
| | Prefix sums | Fenwick | Segment tree |
|---|---|---|---|
| Query | O(1) | O(log n) | O(log n) |
| Update | O(n) | O(log n) | O(log n) |
| Memory | n | n | 2n to 4n |
| Code | 3 lines | 10 lines | 30 lines and more |
| Operations | Reversible | Reversible | Any associative |
| Constant factor | Tiny | Small | 2 to 4 times Fenwick |
## Pros and cons
+ Very short code, and only one array
+ Fast in practice: simple loops without recursion
+ Extends to two dimensions with one more loop
+ Can find the k-th item by walking down the bits
- Only for reversible operations, when you need general ranges
- Positions start at 1, a source of bugs
- Hard to explain from the code alone, so add a comment
- Large values need compression to ranks first
## Worked example
**Array (positions 1 to 8): `3 2 5 1 4 6 2 7`.** Cells: `3 5 5 11 4 10 2 30`.

- **Prefix 7:** 7 = 111. cell[7] = 2, then 6: 10, then 4: 11, then 0. Sum = **23**. Check: 3+2+5+1+4+6+2 = 23.
- **Add 10 at position 3:** 3 = 011. Change cell 3 (5 → 15). 3 + 1 = 4: cell 4 (11 → 21). 4 + 4 = 8: cell 8 (30 → 40). 8 + 8 = 16: stop.
- **Prefix 7 again:** 2 + 10 + 21 = **33**. Correct, 10 more. Only cell 4 of the three was affected.
## Critical thinking
? Count, for each second, how many of the last hour's requests were slower than the current one. 10,000 requests per second. What do you build?
Latencies in microseconds can be put into, say, 4,096 log-spaced buckets. Keep a Fenwick tree of counts over buckets. When a request arrives, add 1 and query the counts above. When it leaves the window, subtract 1. Each operation is 12 steps. You need the last hour's bucket ids to expire them: 36 million x 2 bytes = 72 MB. If exact expiry is not needed, keep 60 trees, one per minute. Subtraction is what makes expiry simple.
? Can a Fenwick tree support minimum at all?
Prefix minimum with values that only *decrease*: yes, since a new smaller value can be pushed into its blocks. For values that can increase, or for general ranges, the stored minimum of a block cannot be corrected without looking inside. There are extended versions with O(log^2 n) or two trees, but then a segment tree is clearer.
? You use 32-bit counters and totals are sometimes negative. Only high cells are affected. Why?
Cell 2^k holds the sum of 2^k items, so high cells overflow long before any single item does. Size the counter for the total, not for the items. If only differences matter and the true range sum fits, unsigned wraparound arithmetic is still correct, because subtraction modulo 2^32 cancels the overflow.
? Updates come from 32 threads. Is it safe to make each cell atomic?
Updates alone commute, so atomic adds give the right final state. But a query running during an update can see some cells changed and others not, so it returns a value that was never true. If that is acceptable for metrics, say so. If not, give each thread its own tree and add the results, or use snapshots.
## FAQ
? Why does `i & -i` give the lowest 1 bit?
In two's complement, -i flips all bits and adds 1. Everything above the lowest 1 bit is flipped, so AND removes it. Only that bit stays.
? Can I start at position 0?
Not with this formula, because 0 has no lowest bit and the update loop would never end. Shift the index in the public methods.
? How do I set a value and not add?
Keep the original array and add the difference.
