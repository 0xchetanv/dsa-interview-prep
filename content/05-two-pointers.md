# Two pointers and sliding window
id: windows
summary: Replace a loop inside a loop with two indexes that only move forward.
viz: pairsum,window
---
## The problem it solves
Many questions ask about pairs or continuous parts. "Find two numbers that add to 50." "Find the longest part of the text with no repeated letter." Checking every pair or every part costs O(n^2) or worse.

Two pointers use **structure** to skip most of the work. If you can prove that a whole group of choices cannot win, you move a pointer and never look at that group.

## How it works
**Opposite ends (sorted input).** Put one pointer at each end. If the sum is too small, only moving the left pointer can help. If too big, only moving the right pointer can help. Each step removes one item for good.

**Sliding window (continuous parts).** Move the right side forward to include a new item. While the window breaks the rule, move the left side forward. Each pointer moves at most n times, so the total is O(n), even though the code has a loop inside a loop.

**Slow and fast (same direction).** The slow pointer marks where to write, or moves at half speed. Used for removing items in place and finding cycles.

### When does a sliding window work?
The rule must be **monotonic**. If a window is valid, every smaller window inside it must also be valid (for "longest" questions). Or, if a window is enough, every larger one must also be enough (for "shortest" questions).

"No repeated letters" passes. "Sum equals k with negative numbers" fails, because adding an item can move the sum either way.

### A template
```
left = 0
for right in range(n):
    add item[right]
    while window is not valid:
        remove item[left]; left += 1
    update the answer        # the window is valid here
```
For "shortest valid window", update the answer **inside** the while loop, while the window is still valid.

## Pros and cons
+ O(n) time and often O(1) extra space
+ Reads data in order, so it is cache friendly and suits streams
+ Short code once the rule is clear
- Only works when the rule is monotonic, or the data is sorted
- Easy to update the answer in the wrong place
- Sorting first loses the original positions and costs O(n log n)

## Traps
- **Using a window when values can be negative.** Use prefix sums with a hash map instead.
- **Forgetting duplicates** in 3Sum style questions. Skip equal neighbours.
- **Doing O(window) work per step**, such as calling `max(window)`. Keep counts or a deque.

## At principal level
- **Windows appear in production** as rate limits, moving averages, and stream joins. The hard parts there are late events, event time against arrival time, and memory per key.
- **Exact or approximate?** An exact sliding window rate limiter stores every timestamp. A counter that blends two fixed windows uses constant memory and is slightly wrong. Say which error is acceptable.
- **Explain the proof.** "I move left because any pair using this left value is too small" is much stronger than "this is the two-pointer pattern".

## Problems
### Longest substring without repeats | Medium | Sliding window
Find the length of the longest part of a string where no character repeats.
@hint When you meet a letter that is already in the window, where can the left side jump to?
@approach Store the last position of each letter. If the letter was last seen inside the window, move left to just after it. Never move left backwards.
@cost Time O(n), space O(size of alphabet).
```python
def longest_unique(s):
    last_seen = {}
    left = best = 0
    for right, ch in enumerate(s):
        if last_seen.get(ch, -1) >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right
        best = max(best, right - left + 1)
    return best
```
@followup "At most k different letters" is the same window with a count map. "Exactly k" is `at_most(k) - at_most(k - 1)` when you count parts.
### Minimum window substring | Hard | Sliding window
Find the shortest part of `s` that contains every letter of `t`, including repeats. Return an empty string if there is none.
@hint Grow until the window is enough. Then shrink while it is still enough.
@approach Count what you need. Keep `missing`, the number of letters still needed. When it reaches 0, drop extra letters from the left, record the window, then drop one needed letter and continue.
@cost Time O(|s| + |t|), space O(alphabet).
```python
from collections import Counter

def min_window(s, t):
    if not t:
        return ""
    need = Counter(t)
    missing = len(t)
    left = 0
    best = (float("inf"), 0, 0)
    for right, ch in enumerate(s):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1                # negative means "more than needed"
        while missing == 0:
            best = min(best, (right - left + 1, left, right + 1))
            need[s[left]] += 1
            if need[s[left]] > 0:
                missing += 1
            left += 1
    return s[best[1]:best[2]]
```
@followup If `s` is a stream, you must keep the current window in memory. How large can it become?
### Three numbers that sum to zero | Medium | Sort + two pointers
Return all unique triples that add to zero.
@hint Fix one number. What is left is Two Sum on a sorted array.
@approach Sort. For each first number, use two pointers on the rest. Skip equal values so you do not repeat a triple.
@cost Time O(n^2), space O(1) apart from sorting and output.
```python
def three_sum(nums):
    nums = sorted(nums)
    n, out = len(nums), []
    for i in range(n - 2):
        if nums[i] > 0:
            break
        if i > 0 and nums[i] == nums[i - 1]:
            continue
        lo, hi = i + 1, n - 1
        while lo < hi:
            total = nums[i] + nums[lo] + nums[hi]
            if total < 0:
                lo += 1
            elif total > 0:
                hi -= 1
            else:
                out.append([nums[i], nums[lo], nums[hi]])
                lo += 1
                while lo < hi and nums[lo] == nums[lo - 1]:
                    lo += 1
                hi -= 1
    return out
```
@followup No algorithm that is much faster than O(n^2) is known for this problem. Knowing that tells you when to stop optimising.
### Container with most water | Medium | Opposite ends
Given wall heights, choose two walls that hold the most water between them. Area is width times the shorter wall.
@hint Start with the widest pair. Which wall can never do better?
@approach Move the shorter wall inward. Every other pair using that shorter wall is narrower and no taller, so it cannot win. It is safe to discard.
@cost Time O(n), space O(1).
```python
def max_water(height):
    lo, hi = 0, len(height) - 1
    best = 0
    while lo < hi:
        best = max(best, (hi - lo) * min(height[lo], height[hi]))
        if height[lo] < height[hi]:
            lo += 1
        else:
            hi -= 1
    return best
```
@followup The interviewer will ask why this is correct. Practise saying the discard argument in two sentences.

## Q&A
? Why is a sliding window O(n) when there is a while loop inside a for loop?
The left pointer only moves forward and moves at most n times in the whole run. So the total work is at most 2n steps.
? How do you know a sliding window will not work?
Test the rule. If adding an item can turn an invalid window into a valid one *and* removing an item can too, you cannot decide which side to move. Sums with negative numbers are the common example.
? How do you count parts with exactly k different values?
Count parts with at most k, and subtract parts with at most k - 1. "At most" is monotonic, so each count is one sliding window.
? Two pointers or hash map for Two Sum?
If the data is already sorted, two pointers use O(1) space. If not, the hash map is O(n) time and O(n) space, and keeps the original positions. Sorting only for this costs O(n log n).
? How would you keep the maximum of a sliding window?
Use a deque of positions with decreasing values. Remove smaller items from the back when a new one arrives. Remove the front when it leaves the window. Each item enters and leaves once, so it is O(n) in total.

## Quiz
? You want the longest part with sum at most k. When is a plain sliding window safe?
* When all numbers are zero or positive
- When the numbers are sorted
- Always
- When k is positive
= With non-negative numbers, growing the window never lowers the sum, so the rule is monotonic.
? In Container With Most Water, why do you move the shorter wall?
* No other pair with that wall can hold more
- It keeps the pointers balanced
- The taller wall is always in the answer
- It avoids duplicates
= Any other partner is closer, and the water height is still limited by the short wall.
