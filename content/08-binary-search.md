# Binary search
id: bsearch
summary: Cut the possible answers in half with every question.
viz: bsearch
---
## The problem it solves
Finding one name among a billion sorted names by reading each takes up to a billion steps. Binary search takes about 30.

The bigger lesson is that **you do not need a sorted array**. You need a yes/no question whose answers go no, no, no, yes, yes, yes. Then you can find the first yes. This is called *binary search on the answer*, and it solves problems like "what is the smallest server size that finishes in time?"

## How it works
Look at the middle. One half can be ruled out. Repeat on the other half.

Learn **one** template and use it for everything. This one finds the first position where a condition becomes true:

```
lo, hi = 0, n              # the answer is in [lo, hi]; n means "none"
while lo < hi:
    mid = (lo + hi) // 2
    if ok(mid):  hi = mid        # mid may be the answer, keep it
    else:        lo = mid + 1    # mid is not the answer, drop it
return lo
```

**The invariant:** everything before `lo` is "no". Everything from `hi` on is "yes". When they meet, that is the border.

**Why it stops:** `mid` is always less than `hi`, so both branches make the range smaller.

- First item >= x (lower bound): `ok(i)` is `a[i] >= x`.
- First item > x (upper bound): `ok(i)` is `a[i] > x`.
- Count of x: upper bound minus lower bound.

## Cost
Time O(log n), space O(1) for the loop version. Finding the place is O(log n), but inserting into a sorted array is still O(n), because items must move.

## Pros and cons
+ Extremely fast: 1 billion items need about 30 steps
+ No extra memory
+ Works on any yes/no question that changes only once
- Data must be sorted, or the question must be monotonic
- Easy to get off-by-one errors or endless loops
- On very large arrays each jump is a cache miss, which is why databases use wide B-trees instead

## Traps
- **Overflow.** `(lo + hi) / 2` can overflow in fixed-size integers. Use `lo + (hi - lo) / 2`. This bug lived in Java's standard library for years.
- **Endless loops.** If you write `lo = mid`, you must round mid *up*.
- **Mixing templates.** `while lo <= hi` goes with `hi = mid - 1`. Do not combine it with `hi = mid`.
- **Duplicates.** A search that stops at any match does not give you the first one.

## At principal level
- **Binary search on the answer is capacity planning.** "Find the smallest number of machines that keeps the queue under one minute" works if more machines never make it worse. Check that this is really true.
- **`git bisect` is binary search** over history. It assumes the bug, once added, stays. A flaky test breaks the monotonic rule.
- **Cost of the check matters.** Total cost is O(log range x cost of ok). If `ok` runs a one-hour load test, 10 steps is a long day, so narrow the range first.

## Problems
### First and last position | Medium | Lower bound
In a sorted array with duplicates, return the first and last position of x, or `[-1, -1]`.
@hint Do not find any match and then walk. What if all items are equal?
@approach First position is the lower bound of x. Last position is the lower bound of "greater than x", minus one.
@cost Time O(log n), space O(1).
```python
def first_true(lo, hi, ok):
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo

def search_range(nums, x):
    n = len(nums)
    start = first_true(0, n, lambda i: nums[i] >= x)
    if start == n or nums[start] != x:
        return [-1, -1]
    return [start, first_true(start, n, lambda i: nums[i] > x) - 1]
```
@followup In production Python, use `bisect_left` and `bisect_right`. Say so, then show you can write them.
### Search in a rotated array | Medium | One half is sorted
A sorted array of different values was rotated, like `[4,5,6,1,2,3]`. Find x in O(log n), or return -1.
@hint Cut it anywhere. At least one half is in normal order.
@approach Compare `nums[lo]` with `nums[mid]` to see which half is sorted. If x is inside the sorted half's range, go there. If not, go to the other half.
@cost Time O(log n), space O(1).
```python
def search_rotated(nums, x):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == x:
            return mid
        if nums[lo] <= nums[mid]:            # left half is sorted
            if nums[lo] <= x < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                                # right half is sorted
            if nums[mid] < x <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
```
@followup With duplicates, the worst case becomes O(n). For `[1,1,1,0,1]` the ends and middle are equal, so you cannot tell which half is sorted.
### Ship packages in D days | Medium | Search on the answer
Packages must ship in the given order. Find the smallest ship capacity that finishes within D days.
@hint For a given capacity, can you check quickly if D days is enough? If capacity 10 works, does 11?
@approach The answer is between the heaviest package and the total weight. The check loads greedily and counts days. A larger ship never needs more days, so the check is monotonic.
@cost Time O(n log(total weight)), space O(1).
```python
def ship_capacity(weights, days):
    def enough(capacity):
        used, load = 1, 0
        for w in weights:
            if load + w > capacity:
                used += 1
                load = 0
            load += w
        return used <= days

    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if enough(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```
@followup The same shape solves "split array to minimise the largest sum" and "slowest eating speed". Learn the shape, not the story.

## Q&A
? How do you spot "binary search on the answer"?
Look for "smallest value such that..." or "largest value such that...", where checking one value is easy and the check changes from no to yes only once.
? Why might binary search be slower than a linear scan?
For very small arrays, a scan has no unpredictable branches and stays in cache. Library code often scans when only a few dozen items remain.
? How do you search a sorted array of unknown length?
Check positions 1, 2, 4, 8, ... until you pass x or the end. Then binary search inside the last step. It costs O(log p), where p is the position of x.
? How do you find the median of two sorted arrays in O(log min(m, n))?
Binary search the cut position in the shorter array. The cut in the other array follows, because the left side must hold half of all items. The cut is right when each left maximum is not greater than the opposite right minimum.
? What is the loop invariant in your template?
All positions before `lo` fail the condition and all positions from `hi` on pass it. The range shrinks each step, so when `lo == hi` it is the first passing position.

## Quiz
? You write `while lo < hi` with `lo = mid` in one branch and `mid = (lo + hi) // 2`. What can happen?
* An endless loop when hi = lo + 1
- An index error
- It skips the answer
- Nothing, it is correct
= mid rounds down to lo, so `lo = mid` changes nothing. Round up when you use `lo = mid`.
? Which question can NOT be solved by binary search on the answer?
* A check that goes no, yes, no, yes
- Smallest capacity that is enough
- Largest distance that still fits
- First version with a bug that stays
= The answers must change only once. Otherwise throwing away half may throw away the result.
