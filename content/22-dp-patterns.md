# Dynamic programming: the patterns
id: dp2
summary: Five shapes that cover most DP interview questions.
viz: edit
---
## The problem it solves
After you learn the DP method, new problems can still feel different every time. In fact most of them share a small number of **state shapes**. If you recognise the shape, the transition is almost ready.

## How it works
| Shape | State | Typical question | Usual cost |
|---|---|---|---|
| Line | `dp[i]`: first i items | Robber, word break | O(n) to O(n^2) |
| Knapsack | `dp[i][w]`: first i items, limit w | Choose items within a budget | O(n x W) |
| Two sequences | `dp[i][j]`: first i of A, first j of B | Edit distance, common subsequence | O(n x m) |
| Interval | `dp[i][j]`: the part from i to j | Matrix chain, burst balloons | O(n^3) |
| Subset (bitmask) | `dp[mask][last]`: used items | Travelling salesman, assignment | O(2^n x n^2) |

Also common: **tree DP** (postorder, one or two values per node) and **state machine DP** (holding a stock, or not holding it).

**Two sequences.** Look at the last items of both. If they match, use both. If not, try each way to drop or change one.

**Interval.** Ask "what happens *last* in this part?" The last action splits the part into two independent pieces.

**Knapsack loop direction.** With a one-row table, go from high to low weight if each item can be used **once**. Go from low to high if items are **unlimited**. Low to high would read a value that already includes the same item.

## Pros and cons
+ A short list of shapes covers most questions
+ Rows can often be reduced to one, saving memory
+ The same table answers related questions, such as distance and the actual edits
- Two-dimensional tables grow quickly: two strings of 100,000 letters need 10^10 cells
- Bitmask DP stops being practical at about 20 to 25 items
- One-row versions are easy to get wrong

## Traps
- **Substring or subsequence?** A substring is continuous. A subsequence may skip items. The transitions are different.
- **Off by one.** Let `dp[i][j]` mean the first i and first j items. Then row 0 and column 0 are the empty string, and the item is `a[i-1]`.
- **Interval order.** Loop by *length* of the part, not by start.

## At principal level
- **Edit distance for real files.** `diff` tools do not fill the full table. Myers' algorithm costs O((n + m) x D), where D is the number of differences, which is fast when files are similar. Say which property of real data you are using.
- **Filter first, then DP.** Spell checkers and DNA search find candidates cheaply with an index, and run exact DP only on those.
- **Bitmask DP or a solver?** For 15 items, exact DP is fine. For 200, use an integer programming solver or local search, and report how far from the best the answer might be.
- **Database query planners** use subset DP to order joins. Above a limit (12 tables by default in PostgreSQL), they switch to a heuristic because of the 2^n growth.

## Problems
### Edit distance | Medium | Two sequences
Fewest single-letter inserts, deletes or replacements to change `a` into `b`.
@hint Look at the last letter of each. What are the options if they differ?
@approach If the last letters match, no cost. If not, 1 + the best of delete, insert and replace. Keep only one previous row.
@cost Time O(n x m), space O(m).
```python
def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            if x == y:
                row.append(prev[j - 1])
            else:
                row.append(1 + min(prev[j],          # delete x
                                   row[j - 1],       # insert y
                                   prev[j - 1]))     # replace
        prev = row
    return prev[-1]
```
@followup If you only care whether the distance is at most k, fill only a band of width 2k + 1 around the diagonal: O(k x n).
### Longest common subsequence | Medium | Two sequences
Return the longest common subsequence itself, not only its length.
@hint After filling the table, start from the last corner. Which cell did this value come from?
@approach Fill the length table. Walk back: when letters match, take the letter and go diagonal. Otherwise move toward the larger neighbour.
@cost Time O(n x m), space O(n x m), needed to walk back.
```python
def lcs(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    out, i, j = [], n, m
    while i and j:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i, j = i - 1, j - 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))
```
@followup Hirschberg's algorithm returns the real subsequence with only O(min(n, m)) space, by mixing DP with divide and conquer.
### Split into two equal sums | Medium | 0/1 knapsack
Can positive numbers be divided into two groups with the same sum?
@hint If the total is odd, stop. If not, what single sum do you need to reach?
@approach Find if some items add to half the total. `reach[s]` means sum s is possible. Go from high to low, so each number is used once.
@cost Time O(n x total), space O(total).
```python
def can_split(nums):
    total = sum(nums)
    if total % 2:
        return False
    half = total // 2
    reach = [True] + [False] * half
    for x in nums:
        for s in range(half, x - 1, -1):
            reach[s] = reach[s] or reach[s - x]
    return reach[half]
```
@followup A big integer works as a fast bit set: `bits |= bits << x`. It handles many sums in one machine step.
### Burst balloons | Hard | Interval DP
Bursting balloon i gives `left x value x right` coins, using its current neighbours. Missing neighbours count as 1. Find the most coins.
@hint Choosing which balloon bursts *first* makes the two sides depend on each other. What if you choose the *last* one?
@approach For the open range between l and r, choose the balloon k that bursts last. At that moment its neighbours are l and r. The two sides are then independent.
@cost Time O(n^3), space O(n^2).
```python
def max_coins(nums):
    a = [1] + nums + [1]
    n = len(a)
    dp = [[0] * n for _ in range(n)]
    for width in range(2, n):
        for l in range(n - width):
            r = l + width
            dp[l][r] = max(dp[l][k] + a[l] * a[k] * a[r] + dp[k][r]
                           for k in range(l + 1, r))
    return dp[0][n - 1]
```
@followup "Which one is last?" is the standard idea for interval DP. Matrix chain multiplication is the same: which multiplication happens last?
### Shortest round trip | Hard | Bitmask DP
Visit every city once and return to the start at the lowest cost (travelling salesman). `dist[i][j]` is the cost from i to j.
@hint Does the order of visited cities matter for the future, or only which ones you visited and where you are now?
@approach `dp[mask][last]` is the lowest cost to have visited the cities in `mask` and be at `last`.
@cost Time O(2^n x n^2), space O(2^n x n). For n = 15 this is about 7 million steps, not 14! = 87 billion.
```python
def round_trip(dist):
    n = len(dist)
    if n == 1:
        return 0
    INF = float("inf")
    dp = [[INF] * n for _ in range(1 << n)]
    dp[1][0] = 0
    for mask in range(1, 1 << n):
        for last in range(n):
            cost = dp[mask][last]
            if cost == INF:
                continue
            for nxt in range(n):
                if not mask & (1 << nxt):
                    new = mask | (1 << nxt)
                    dp[new][nxt] = min(dp[new][nxt], cost + dist[last][nxt])
    full = (1 << n) - 1
    return min(dp[full][i] + dist[i][0] for i in range(1, n))
```
@followup For hundreds of delivery stops, use a heuristic such as nearest neighbour plus 2-opt improvements, and say that it is not guaranteed to be the best.

## Q&A
? Why go from high to low in 0/1 knapsack?
With one row, the smaller sums must still hold values from *before* this item. Going low to high would use the item more than once, which is the unlimited version.
? Knapsack is NP-hard, but its DP is O(n x W). How can both be true?
W is a number, and its input size is only log W bits. So O(n x W) is exponential in the size of the input. This is called pseudo-polynomial.
? How do you solve "best time to buy and sell stock" questions in general?
As a state machine. States are "holding" and "not holding", plus transactions used if limited. Each day, take the best of staying or switching. A cooldown is one more state, and a fee is a cost on one switch.
? How do you get the actual edits from edit distance?
Keep the full table and walk back from the last cell, choosing the neighbour that explains the value. Each step is one edit. For huge inputs, use Hirschberg's method to save memory.
? What if a two-dimensional DP is too slow?
Use a property of the data. If the strings are similar, fill only a band. If the item weights are large but values are small, make value the state. If an approximate answer is fine, round the values.

## Quiz
? In interval DP, what is usually the right question?
* What is the last action in this part?
- What is the first action in this part?
- What is the longest part?
- Where does the part start?
= Fixing the last action makes the two sides independent.
? A one-row knapsack goes from low to high. What does it solve?
* Each item can be used many times
- Each item can be used once
- Nothing useful
- Only sorted items
= The smaller sum may already include this item, so it can be used again.
