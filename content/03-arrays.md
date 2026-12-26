# Arrays, strings and prefix sums
id: arrays
summary: Items side by side in memory. The fastest thing a computer can read.
viz: prefix,kadane
---
## The problem it solves
Imagine 1,000 separate variables: `score1`, `score2`, and so on. You cannot loop over them or ask for "the k-th one".

An array puts equal-size items side by side. The address of item i is `start + i * item_size`. That is one multiplication and one addition, so any item is reachable in O(1).

**Prefix sums solve a second problem.** Suppose you get a million questions like "what is the total from day L to day R?" Adding each range again costs O(n) per question. If you store running totals once, each answer is one subtraction.

## How it works
Reading in order is very fast because the CPU loads a whole cache line (often 64 bytes) at once. When you read `a[0]`, the next few items usually arrive for free.

Inserting in the middle is slow, because everything after it must move one place.

**Prefix sum:** let `P[0] = 0` and `P[i] = a[0] + ... + a[i-1]`. Then `sum(a[L..R]) = P[R+1] - P[L]`. The extra zero at the front removes the special case for L = 0.

**Difference array** is the reverse. To add v to every item in L..R, do `D[L] += v` and `D[R+1] -= v`. After all updates, one running sum gives the final array. Many range updates then cost O(1) each.

**Kadane's idea** (maximum subarray): at each item ask one question. "Is it better to extend the best run that ended just before me, or start again here?"

## Cost
| Operation | Array | Linked list |
|---|---|---|
| Read item i | O(1) | O(i) |
| Add at end | O(1) amortized | O(1) with a tail pointer |
| Insert or delete in middle | O(n) | O(1) if you already hold the node |
| Search, unsorted | O(n) | O(n) |
| Search, sorted | O(log n) | O(n) |

## Pros and cons
+ O(1) access to any index
+ Very cache friendly, with almost no memory overhead per item
+ Simple to share, copy, send and store
- Insert and delete in the middle cost O(n)
- Needs one continuous block of memory
- Growing means copying, which causes a latency spike

## Traps
- **Off by one.** Choose half-open ranges `[start, end)` and keep them everywhere. The length is `end - start` and an empty range is `start == end`.
- **Strings are often immutable** (Python, Java, Go). Building with `+=` in a loop can cost O(n^2). Collect the parts in a list and join once.
- **Changing an array while looping over it.** Use a write index instead.
- **Integer overflow** in sums, in languages with fixed-size integers.
- **"Character" is unclear.** With Unicode, one visible character may be several code points. Ask what the interviewer means.

## At principal level
- **Array of structs or struct of arrays?** If a job reads one field from millions of records, store that field as its own array. Column databases are built on this idea.
- **Prefix sums are precomputed views.** They make reads cheap and updates expensive: one change costs O(n). If data changes often, move to a Fenwick tree. If it only grows by time, store totals per bucket.
- **Arrays of pointers are not flat.** A Java `ArrayList<Integer>` or Python list stores references, so each item can cost another memory trip.

## Problems
### Maximum subarray | Medium | Kadane
Given integers, some negative, find the largest sum of a non-empty continuous part.
@hint If the best sum ending at the previous item is negative, does it help you?
@approach Keep `best_here`, the best sum that ends exactly at this item. It is either this item alone or this item plus the previous `best_here`. The answer is the largest `best_here` seen.
@cost Time O(n), space O(1).
```python
def max_subarray(nums):
    best_here = best = nums[0]
    for x in nums[1:]:
        best_here = max(x, best_here + x)
        best = max(best, best_here)
    return best
```
@followup For the *indices*, remember where the current run started. For a *distributed* version, each block returns (total, best prefix, best suffix, best inside). These four values merge, so it works with map-reduce.
### Subarray sum equals k | Medium | Prefix sum + hash map
Count the continuous parts whose sum is exactly k. Numbers may be negative.
@hint A part's sum is one prefix minus an earlier prefix. For the current prefix P, which earlier prefix do you need?
@approach You need earlier prefixes equal to `P - k`. Count how many times each prefix value has appeared. Start with prefix 0 seen once, for parts that begin at index 0.
@cost Time O(n) expected, space O(n).
```python
from collections import defaultdict

def subarrays_with_sum(nums, k):
    seen = defaultdict(int)
    seen[0] = 1
    prefix = count = 0
    for x in nums:
        prefix += x
        count += seen[prefix - k]
        seen[prefix] += 1
    return count
```
@followup Why not a sliding window? With negative numbers, making the window longer can make the sum smaller, so you never know which side to move.
### Product of all others | Medium | Prefix and suffix
Return an array where each position holds the product of all *other* items. Do not use division.
@hint "All others" means everything on the left times everything on the right.
@approach First pass stores the product of everything to the left. Second pass goes from the right and multiplies in the product of everything to the right.
@cost Time O(n). Extra space O(1), not counting the output.
```python
def product_except_self(nums):
    out = [1] * len(nums)
    left = 1
    for i, x in enumerate(nums):
        out[i] = left
        left *= x
    right = 1
    for i in range(len(nums) - 1, -1, -1):
        out[i] *= right
        right *= nums[i]
    return out
```
@followup Why avoid division? A zero in the input breaks it, and floating point loses accuracy.

## Q&A
? Why does array indexing usually start at 0?
The index is an offset from the start address. The first item is 0 items away. It also makes half-open ranges and modulo arithmetic simple.
? When would you choose a linked list instead of an array?
Rarely for speed. Choose it when you hold a direct pointer to a node and must remove or move it in O(1), as in an LRU cache, or when items must not move in memory. For most other jobs an array wins because of cache use.
? You have 10 million range-sum queries on data that never changes. What do you do?
Build prefix sums once in O(n). Each query is then one subtraction. If the data changes between queries, use a Fenwick tree with O(log n) for both.
? How do you rotate an array by k in place?
Take k modulo n. Reverse the whole array, then reverse the first k items, then reverse the rest. This is O(n) time and O(1) space.
? How would you find the maximum subarray when the data is spread over 100 machines?
Each machine returns total, best prefix, best suffix and best inside. Combine neighbours in order: the best is the larger of the two inside values, or left suffix plus right prefix. The merge is associative, so it can be done in a tree.

## Quiz
? Why does the prefix sum method for "subarray sum equals k" start with seen[0] = 1?
* To count parts that start at index 0
- To avoid a missing key error
- To handle negative numbers
- To handle an empty array
= If the prefix itself equals k, the part begins at index 0. The needed earlier prefix is 0, which exists before reading anything.
? You must apply 1 million "add v to range L..R" updates, then read the array once. What is best?
* A difference array
- A prefix sum rebuilt after each update
- A loop over each range
- A hash map of ranges
= Each update touches two cells. One running sum at the end builds the final array.
