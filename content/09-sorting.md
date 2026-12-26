# Sorting and selection
id: sorting
summary: Put data in order once, and many later questions become easy.
viz: merge,partition
---
## The problem it solves
In messy data, finding duplicates, nearest values, overlaps or the median needs many comparisons. In sorted data, equal items sit together, nearest values are neighbours, and binary search works.

Sorting is often the **first step** of a solution. You pay O(n log n) once to make every later step cheap.

## How it works
**Merge sort.** Split in half, sort each half, merge two sorted halves. Always O(n log n) and stable, but needs O(n) extra space.

**Quicksort.** Pick a pivot. Put smaller items left and larger items right. Repeat on each side. Very fast in practice because it works in place. A bad pivot gives O(n^2), so choose it at random.

**Heapsort.** Build a heap, then take out the largest again and again. O(n log n) always and in place, but it jumps around memory, so it is usually slower.

**Counting and radix sort.** Do not compare. Use the value as an index. O(n + k), where k is the range of values.

**Quickselect.** To find only the k-th smallest, partition like quicksort but continue on *one* side. Expected O(n).

## Cost
| Sort | Average | Worst | Extra space | Stable |
|---|---|---|---|---|
| Insertion | O(n^2) | O(n^2) | O(1) | Yes |
| Merge | O(n log n) | O(n log n) | O(n) | Yes |
| Quick | O(n log n) | O(n^2) | O(log n) expected | No |
| Heap | O(n log n) | O(n log n) | O(1) | No |
| Counting | O(n + k) | O(n + k) | O(n + k) | Yes |

**Stable** means equal items keep their original order. It matters when you sort by one key and then by another.

## Pros and cons
+ Makes duplicates, ranges, closest pairs and merging simple
+ Library sorts are excellent and well tested
+ Sorted data compresses better and can be merged in a stream
- O(n log n) is wasted if you need only the top few items
- Loses the original order unless you keep the positions
- Keeping data sorted while it changes is expensive in an array

## Traps
- **Sorting for top k.** A heap of size k costs O(n log k). Quickselect costs O(n) expected.
- **Broken comparators.** `return a - b` can overflow. A comparator that is not consistent can crash or give a wrong order.
- **Assuming stability.** Check the language. Python's sort is stable. C++ `std::sort` is not.
- **Many equal values.** Two-way quicksort can become O(n^2). Three-way partition fixes it.

## At principal level
- **Real libraries mix methods.** Python uses a merge-based sort that uses runs already in order. Many C++ libraries use introsort: quicksort that changes to heapsort if it goes too deep. Java uses a quicksort family for primitives, and a stable merge-based sort for objects.
- **Data larger than memory.** Sort chunks that fit, write each to disk, then merge them all with a heap. This is *external merge sort*, and databases use it for large `ORDER BY` queries.
- **Distributed sort.** Sample the data to choose split points, send each range to one machine, sort locally. Bad split points cause one slow machine, so skew is the real problem.

## Problems
### Merge sort and counting inversions | Medium | Divide and conquer
Count the pairs `i < j` where `a[i] > a[j]`. This measures how far a list is from sorted.
@hint While merging, when you take an item from the right half, how many left items are larger than it?
@approach Sort with merge sort. When an item from the right goes first, every item still waiting on the left is larger, so add that number.
@cost Time O(n log n), space O(n).
```python
def count_inversions(a):
    def sort(a):
        if len(a) < 2:
            return a, 0
        mid = len(a) // 2
        left, x = sort(a[:mid])
        right, y = sort(a[mid:])
        merged, count = [], x + y
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:          # <= keeps it stable
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
                count += len(left) - i
        return merged + left[i:] + right[j:], count
    return sort(a)[1]
```
@followup A company may ask how similar two rankings are. Inversions answer that (this is the Kendall tau distance).
### K-th largest item | Medium | Quickselect
Find the k-th largest number without fully sorting.
@hint After one partition you know the pivot's final place. Do you need both sides?
@approach Choose a random pivot and make three groups: larger, equal, smaller. The k-th largest is in one group. Continue there only.
@cost Expected time O(n), because n + n/2 + n/4 + ... is about 2n. Worst case O(n^2), very unlikely with random pivots. This version uses O(n) space.
```python
import random

def kth_largest(nums, k):
    while True:
        pivot = random.choice(nums)
        larger = [x for x in nums if x > pivot]
        equal = sum(1 for x in nums if x == pivot)
        if k <= len(larger):
            nums = larger
        elif k <= len(larger) + equal:
            return pivot
        else:
            k -= len(larger) + equal
            nums = [x for x in nums if x < pivot]
```
@followup For a stream, quickselect does not work because it needs all the data. Use a min-heap of size k.
### Sort three colours | Medium | Three-way partition
An array holds only 0, 1 and 2. Sort it in one pass with O(1) space.
@hint Keep three areas: known 0s, known 1s, known 2s, and an unknown area that shrinks.
@approach `lo` is where the next 0 goes, `hi` is where the next 2 goes. After swapping with `hi`, do not move `i`, because the item that arrived is unknown.
@cost Time O(n), space O(1).
```python
def sort_colors(a):
    lo, i, hi = 0, 0, len(a) - 1
    while i <= hi:
        if a[i] == 0:
            a[lo], a[i] = a[i], a[lo]
            lo += 1
            i += 1
        elif a[i] == 2:
            a[hi], a[i] = a[i], a[hi]
            hi -= 1
        else:
            i += 1
    return a
```
@followup This is the partition step that makes quicksort safe with many equal values.

## Q&A
? Merge sort or quicksort: which do you choose?
Quicksort for arrays in memory, because it is in place and cache friendly. Merge sort when I need stability, a guaranteed worst case, linked lists, or data on disk.
? How do you sort 1 TB with 16 GB of memory?
External merge sort. Read chunks that fit, sort each, write about 100 sorted files. Then merge them with a heap that holds one item per file, using large read buffers so the disk reads in long sequences.
? How do you sort 1 billion integers between 0 and 1,000?
Count how many times each value appears, then write them out. It is O(n) time with only 1,001 counters, and works as a stream.
? Why is random pivot choice important?
A fixed choice, such as the first item, gives O(n^2) on already sorted input, which is common in real life. A random choice means no fixed input is always bad.
? When does stability matter?
When you sort by date and then by customer and expect each customer's rows to stay in date order. A stable sort keeps the earlier order for equal keys.

## Quiz
? You need the 10 largest of 1 billion streamed numbers. What is best?
* A min-heap of size 10
- Sort everything
- Quickselect
- A max-heap of all numbers
= It keeps 10 items and compares each new number with the smallest of them. Memory stays constant.
? Which statement about the O(n log n) lower bound is right?
* It applies only to sorts that compare items
- It applies to every sort
- It is the average case for quicksort only
- Radix sort proves it is wrong
= Radix and counting sort read the digits or values directly, so the comparison argument does not apply.
