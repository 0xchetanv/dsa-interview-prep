# Recursion and backtracking
id: backtracking
summary: Try a choice, explore what follows, undo it, try the next.
viz: subsets
---
## The problem it solves
"List every way to..." questions have no fixed number of loops. To pick 3 items you could write 3 nested loops. But what if the number of items is only known when the program runs?

Recursion gives you *as many nested loops as you need*. Backtracking adds one more idea: **stop early** when a partial choice already breaks a rule, so you never explore the useless choices below it.

## How it works
**Recursion needs three things:** a base case that stops, a smaller problem, and a way to combine results. Trust that the call works for the smaller problem. Do not try to follow every level in your head.

**Backtracking is always the same shape:**

```
def explore(state):
    if state is complete: save a copy; return
    for choice in choices(state):
        if not allowed(choice): continue     # prune
        make(choice)
        explore(state)
        undo(choice)                         # leave no trace
```

Think of a tree. Each level is one decision. Each path from top to bottom is one candidate answer. Pruning cuts off a branch.

| Question | Decision at each level | Leaves |
|---|---|---|
| Subsets | Take this item or not | 2^n |
| Permutations | Which unused item goes next | n! |
| Combinations of k | Which later item goes next | C(n, k) |

## Pros and cons
+ Solves problems where you must see every answer
+ Uses little memory: only the current path, O(depth)
+ Good pruning makes hard cases practical
- Still exponential in the worst case
- Deep recursion can overflow the stack (Python stops near 1,000 calls by default)
- Repeats work when different paths reach the same state, and then dynamic programming is better

## Traps
- **Saving the path without copying it.** Save `path[:]`. Otherwise every saved answer is the same list, empty at the end.
- **Forgetting to undo** one of several changes. Put make and undo close together.
- **Duplicate answers** when the input has equal items. Sort, then skip an item equal to the previous one *at the same level*.

## At principal level
- **Ask if all answers are needed.** "Count them" or "find the best one" often means dynamic programming, which can be far faster.
- **Output size is a lower bound.** If there are 2^n subsets, no algorithm can list them faster. Offer a generator so the caller can stop early.
- **Real solvers use the same idea.** SAT solvers, package managers and schedulers use search with strong pruning: choose the most limited variable first, and carry the effects of each choice forward.
- **Set limits in production.** Backtracking regex engines can take exponential time on hostile input. Use a time limit or an engine based on automata, such as RE2.

## Problems
### All subsets with duplicates | Medium | Take or skip
Return every different subset of a list that may contain equal items.
@hint After sorting, equal items are neighbours. At one level, what happens if you start with the second of two equal items?
@approach Save the path at every node. At each level, try each later item, but skip one that equals the item just tried at this level.
@cost Time O(n x 2^n), space O(n) for the path, not counting output.
```python
def subsets_unique(nums):
    nums = sorted(nums)
    out, path = [], []

    def explore(start):
        out.append(path[:])
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue
            path.append(nums[i])
            explore(i + 1)
            path.pop()

    explore(0)
    return out
```
@followup Permutations: loop over all items with a `used` list instead of moving `start` forward.
### N queens | Hard | Constraint search
Count the ways to place n queens on an n x n board so none attack each other.
@hint Each row has exactly one queen. How do you check a column and both diagonals in O(1)?
@approach Go row by row. All cells on one diagonal share `row - col`. All on the other share `row + col`. Keep three sets.
@cost At most about O(n!), but pruning makes it much smaller. Space O(n).
```python
def count_queens(n):
    cols, down, up = set(), set(), set()

    def place(row):
        if row == n:
            return 1
        total = 0
        for col in range(n):
            if col in cols or row - col in down or row + col in up:
                continue
            cols.add(col); down.add(row - col); up.add(row + col)
            total += place(row + 1)
            cols.remove(col); down.remove(row - col); up.remove(row + col)
        return total

    return place(0)
```
@followup Speed it up with integers as bit sets, and use mirror symmetry to do half the work.
### Word search in a grid | Medium | DFS with undo
Can you spell a word by moving up, down, left or right without using a cell twice?
@hint Mark a cell when you enter it. What must you do when you leave?
@approach Start from each cell that matches the first letter. Mark the cell, try the neighbours, then restore the letter.
@cost Time O(cells x 3^L), because you never go straight back. Space O(L).
```python
def word_exists(board, word):
    rows, cols = len(board), len(board[0])

    def walk(r, c, i):
        if i == len(word):
            return True
        if not (0 <= r < rows and 0 <= c < cols) or board[r][c] != word[i]:
            return False
        saved, board[r][c] = board[r][c], None
        found = (walk(r + 1, c, i + 1) or walk(r - 1, c, i + 1) or
                 walk(r, c + 1, i + 1) or walk(r, c - 1, i + 1))
        board[r][c] = saved
        return found

    return any(walk(r, c, 0) for r in range(rows) for c in range(cols))
```
@followup For many words, put them in a trie and walk the grid once, following the trie.

## Q&A
? What is the difference between backtracking and brute force?
Brute force builds every full candidate and then checks it. Backtracking checks partial candidates and drops a whole branch as soon as it cannot work.
? When should you move from backtracking to dynamic programming?
When different paths reach the same state and you need only a count or a best value. Save the answer for each state instead of exploring again.
? How do you find the time cost of a recursive search?
Number of nodes in the decision tree times the work per node. For subsets that is 2^n nodes and O(n) to copy each path.
? How do you avoid stack overflow?
Use an explicit stack, or reduce the depth by recursing on the smaller side and looping on the larger one. Raising the recursion limit only moves the problem.
? Why sort before removing duplicates?
Equal items become neighbours. Then one comparison with the previous item at the same level is enough to skip a repeated branch.

## Quiz
? Your subsets function returns a list of empty lists. What is the likely bug?
* You saved the path itself and not a copy
- The base case is missing
- The loop starts at 0
- The input was not sorted
= Every saved entry points to the same list, and that list is empty when the search ends.
? "Count the ways to climb n steps, 1 or 2 at a time." What is the best tool?
* Dynamic programming
- Backtracking over every path
- Sorting
- A heap
= You need only a number, and many paths reach the same step. Saving each step's answer gives O(n).
