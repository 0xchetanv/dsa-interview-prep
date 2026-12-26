# Stacks, queues and monotonic stacks
id: stacks
summary: Control the order of work. Last in first out, or first in first out.
viz: monostack
---
## The problem it solves
**Stack:** you are in the middle of something, a smaller task starts, and you must finish it before going back. Nested brackets, function calls and undo all work this way. The last thing opened is the first thing closed.

**Queue:** work arrives faster than you can handle it, and it should be handled fairly in order. Without a queue you lose work or block the sender.

**Monotonic stack:** for each item, find the next larger one. The simple way looks right from every item: O(n^2). A monotonic stack answers all of them in one pass.

## How it works
**Stack (LIFO):** push and pop at the same end. A dynamic array is ideal.

**Queue (FIFO):** add at the back, remove from the front. Use a ring buffer (a fixed array whose ends join) or a deque. Do not use `list.pop(0)` in Python, because it moves every other item: O(n).

**Monotonic stack:** the stack holds items *still waiting for an answer*. When a new larger item arrives, it is the answer for every smaller item on top, so pop them. What is left is in decreasing order. Each item is pushed once and popped at most once, so the total is O(n).

| Question | Keep the stack | Pop when |
|---|---|---|
| Next larger item | Decreasing | New item is larger than the top |
| Next smaller item | Increasing | New item is smaller than the top |

## Cost
| Operation | Stack | Queue or deque |
|---|---|---|
| Add | O(1) | O(1) |
| Remove | O(1), newest | O(1), oldest |
| Find in the middle | O(n) | O(n) |

## Pros and cons
+ Every operation is O(1)
+ The limited interface prevents mistakes and makes order clear
+ An explicit stack replaces recursion, so deep input cannot overflow the call stack
- No access to items in the middle
- A queue without a size limit hides overload until memory runs out
- Monotonic stacks are short but hard to discover under pressure

## Traps
- **Popping an empty stack.** For brackets, check empty before popping, *and* check it is empty at the end.
- **Storing values when you need positions.** Store the index. You can always get the value from it.
- **Strict or not strict.** Decide what equal values do, then test with equal values.

## At principal level
- **Every queue needs a limit.** If work arrives faster than it leaves, an unlimited queue only delays the failure and makes every request late. Choose what to do when it is full: block, reject, or drop the oldest.
- **Little's Law:** average items in the system = arrival rate x average time in the system. If 200 requests arrive per second and each takes 0.5 s, about 100 are in progress.
- **Ring buffers** are used in low-latency systems because they allocate nothing and reuse the same memory. With one producer and one consumer they can work without locks.
- **LIFO under overload.** Serving the newest request first can help, because the oldest callers have probably already given up.

## Problems
### Valid brackets | Easy | Stack
Check that `()[]{}` are closed in the right order.
@hint When you meet a closing bracket, which opening bracket must it match?
@approach Push opening brackets. A closing bracket must match the top. At the end the stack must be empty.
@cost Time O(n), space O(n).
```python
def valid_brackets(s):
    pairs = {')': '(', ']': '[', '}': '{'}
    stack = []
    for ch in s:
        if ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
        else:
            stack.append(ch)
    return not stack
```
@followup With only one type of bracket, a counter is enough: O(1) space. Why does a counter fail with three types? Try `([)]`.
### Days until warmer | Medium | Monotonic stack
For each day, return how many days until a warmer one, or 0.
@hint Keep the days that have not found a warmer day yet. What order are their temperatures in?
@approach Stack of positions with decreasing temperatures. A warmer day resolves everything colder on top.
@cost Time O(n), space O(n).
```python
def days_until_warmer(temps):
    wait = [0] * len(temps)
    stack = []                       # positions still waiting
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            j = stack.pop()
            wait[j] = i - j
        stack.append(i)
    return wait
```
@followup For a circular array, go around twice using `i % n`.
### Largest rectangle in a histogram | Hard | Monotonic stack
Given bar heights with width 1, find the largest rectangle inside them.
@hint For each bar as the shortest one, how far can the rectangle go left and right?
@approach Keep positions with increasing heights. When a lower bar arrives, the bar on top cannot go further right. Its left limit is the item below it in the stack. A final bar of height 0 empties the stack.
@cost Time O(n), space O(n).
```python
def largest_rectangle(heights):
    stack = [-1]                     # left wall
    best = 0
    for i, h in enumerate(heights + [0]):
        while stack[-1] != -1 and heights[stack[-1]] >= h:
            height = heights[stack.pop()]
            best = max(best, height * (i - stack[-1] - 1))
        stack.append(i)
    return best
```
@followup The largest rectangle of 1s in a grid is this problem run once per row.
### Sliding window maximum | Hard | Monotonic deque
Return the maximum of every window of size k.
@hint If a new item is larger than an older one, can the older one ever be the maximum again?
@approach Deque of positions with decreasing values. Drop smaller items from the back and expired positions from the front. The front is the maximum.
@cost Time O(n), space O(k). A heap would be O(n log n).
```python
from collections import deque

def window_max(nums, k):
    dq, out = deque(), []
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] == i - k:
            dq.popleft()
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out
```
@followup For a time window in a stream, remove by timestamp instead of position. What if events arrive late?

## Q&A
? How do you build a queue from two stacks, and what does it cost?
Push onto an "in" stack. To remove, pop from an "out" stack. If "out" is empty, move everything from "in" to "out", which reverses the order. Each item moves once, so it is O(1) amortized.
? How do you design a stack that also returns its minimum in O(1)?
Store with each item the minimum at that moment. When you pop, the previous minimum is already there.
? Why change recursion into an explicit stack?
The call stack is small and overflowing it kills the program. An explicit stack lives in the heap, can be much larger, and can be saved or paused.
? What should happen when a bounded queue is full?
It depends on the work. Block the producer if it can wait. Reject quickly if the caller can retry. Drop the oldest if only fresh data matters, such as live positions. The wrong answer is to have no limit.
? Why is the monotonic stack O(n)?
Each item is pushed exactly once and popped at most once. So there are at most 2n stack operations in total, no matter how the inner loop is spread.

## Quiz
? In "days until warmer", what does the stack hold at any moment?
* Days that have not found a warmer day yet
- All days in sorted order
- The warmest days so far
- Days already answered
= That is the invariant. Their temperatures never increase from bottom to top.
? In Python, which is right for a queue?
* collections.deque with append and popleft
- list with append and pop(0)
- list with insert(0) and pop(0)
- a set
= `pop(0)` on a list moves every remaining item. `deque` removes from the left in O(1).
