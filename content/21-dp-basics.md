# Dynamic programming: the method
id: dp1
summary: Solve each smaller question once, save the answer, and build up.
viz: memo,coins
---
## The problem it solves
In how many ways can you climb 50 steps, taking 1 or 2 at a time? Simple recursion makes billions of calls, because it answers the same question ("ways from step 20") again and again. But there are only 50 *different* questions.

Dynamic programming (DP) solves each different question **once** and saves the answer. This turns exponential time into polynomial time.

DP works when two things are true:

1. **Overlapping subproblems:** the same smaller question appears many times.
2. **Optimal substructure:** the best answer can be built from the best answers to smaller questions.

## How it works
Use the same five steps every time:

1. **State.** What do I need to know to continue from here? Say it as a sentence: "`best[a]` is the fewest coins that make amount a."
2. **Choice.** What can I do at this state?
3. **Transition.** Write the answer using smaller states.
4. **Base case.** Which states have an obvious answer?
5. **Order.** Compute smaller states before the states that need them.

**Cost = number of states x work per state.** You can say the complexity before writing code.

| | Top-down (memo) | Bottom-up (table) |
|---|---|---|
| Style | Recursion plus a cache | Loops |
| Good | Easy to write from the idea, visits only needed states | No recursion limit, faster, can save memory |
| Bad | Stack depth, call overhead | You must find the correct order |

A safe path in an interview: write the plain recursion, add a cache, and only then turn it into loops if asked.

## Pros and cons
+ Makes exponential problems polynomial
+ Always checks every choice, so it needs no greedy proof
+ Complexity is easy to state from the number of states
- Finding the state is hard and needs practice
- Can use a lot of memory
- The table gives a value. To get the actual choices, you must do extra work

## Traps
- **A vague state.** If you cannot say it in one sentence, do not code yet.
- **Missing information in the state.** If the future depends on something you did not store, the answer is wrong.
- **"Impossible" values.** Use infinity for "cannot be done", not 0 or -1, in minimum problems.
- **Loop order in coin problems.** Coins in the outer loop counts *combinations*. Amounts in the outer loop counts *ordered* ways.

## At principal level
- **"Pseudo-polynomial" matters.** Coin change costs O(coins x amount). The amount is a *number*, not a size. If the amount is 10^12, this DP is useless even with 3 coins.
- **DP is caching with a proof.** The same questions apply: what is the key, how many keys are there, when can you throw them away?
- **DP on a DAG.** Every DP is a path problem on a graph of states with no cycles. If your states form a cycle, you need Dijkstra or another method.
- **Where it is used:** `diff` tools, spell checking, database join ordering, sequence alignment in biology, and text layout.

## Problems
### Coin change | Medium | Unlimited items
Fewest coins to make an amount, or -1. Each coin can be used many times.
@hint Suppose the last coin is c. What smaller question is left?
@approach `best[a]` is the fewest coins for amount a. Try every coin as the last one: `best[a - c] + 1`.
@cost Time O(coins x amount), space O(amount).
```python
def coin_change(coins, amount):
    INF = float("inf")
    best = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a:
                best[a] = min(best[a], best[a - c] + 1)
    return best[amount] if best[amount] < INF else -1
```
@followup To list the coins, store which coin gave the best result for each amount, then walk back. To count *ways*, put coins in the outer loop and add.
### House robber | Medium | Take or skip
Each house holds money. You cannot rob two neighbours. What is the most you can take?
@hint At each house there are two choices. What does each one leave you?
@approach Best up to this house = max(skip it, take it + best up to two houses before). Only two old values are needed.
@cost Time O(n), space O(1).
```python
def rob(money):
    before, best = 0, 0          # best up to i-2, best up to i-1
    for m in money:
        before, best = best, max(best, before + m)
    return best
```
@followup If the houses form a circle, the first and last cannot both be used. Solve twice, without the first and without the last, and take the larger. Handle a single house separately.
### Longest increasing subsequence | Medium | DP + binary search
Length of the longest strictly increasing subsequence. Items need not be neighbours.
@hint O(n^2): for each item, look at all smaller earlier ones. For O(n log n): among subsequences of the same length, which last value is best to have?
@approach `tails[k]` is the smallest possible last value of an increasing subsequence with length k + 1. This list is always sorted. Each new number replaces the first tail that is not smaller, or extends the list.
@cost Time O(n log n), space O(n).
```python
from bisect import bisect_left

def longest_increasing(nums):
    tails = []
    for x in nums:
        i = bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)
```
@followup `tails` is usually not a real subsequence of the input. To rebuild one, store the previous index for each item. For "not decreasing", use `bisect_right`.
### Word break | Medium | Prefix DP
Can a string be cut into dictionary words?
@hint If the first i letters can be cut, and letters i to j form a word, what do you know?
@approach `ok[j]` means the first j letters can be cut. Look back only as far as the longest word.
@cost Time O(n x W^2) for longest word W, because slicing and hashing cost up to W. Space O(n + dictionary).
```python
def word_break(s, words):
    words = set(words)
    longest = max(map(len, words), default=0)
    ok = [True] + [False] * len(s)
    for end in range(1, len(s) + 1):
        for start in range(max(0, end - longest), end):
            if ok[start] and s[start:end] in words:
                ok[end] = True
                break
    return ok[len(s)]
```
@followup To return *all* sentences, the output can be exponential. First check that at least one exists.

## Q&A
? How do you know a problem needs DP?
It asks for a count, a minimum, a maximum or "is it possible", choices now affect choices later, and different paths lead to the same situation. If it asks to list all answers, use backtracking.
? How do you find the state?
Write the plain recursion. Its parameters that change are the state. Then remove any parameter you can work out from the others.
? Memo or table: which do you prefer?
I start with the memo because it follows the idea directly. I move to a table for deep inputs, for speed, or to keep only the last row in memory.
? How do you reduce DP memory?
Look at what each state reads. If it only reads the previous row, keep two rows or one. The cost is that you can no longer walk back to find the actual choices, unless you store them separately.
? What is the difference between DP and divide and conquer?
Both split the problem. In divide and conquer the parts are independent, as in merge sort. In DP the parts repeat, so saving answers pays off.

## Quiz
? A DP has 1,000 x 1,000 states, and each looks at 100 earlier states. What is the cost?
* About 10^8 steps
- About 10^6 steps
- About 10^5 steps
- 2^1000 steps
= States times work per state: 10^6 x 100.
? You count the ways to make an amount with coins, and 1+2 and 2+1 must count as one way. Which loop is outside?
* Coins
- Amounts
- Either one
- Neither, use recursion
= Handling one coin type completely before the next fixes the order, so each combination counts once.
