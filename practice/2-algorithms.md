=== prefix
### Running total | Easy | Add to the last total
Return a list in which each place holds the sum of all numbers up to and including this place.
@hint You already know the total up to the place before.
@approach Keep one total. Add each number and store the total.
@cost Time O(n), space O(n) for the answer.
```python
def running_total(nums):
    out, total = [], 0
    for x in nums:
        total += x
        out.append(total)
    return out
```
@followup With an additional 0 at the start, the sum from i to j is one subtraction, without a special case.
@checks
running_total([1, 2, 3, 4]) == [1, 3, 6, 10]
running_total([]) == []
running_total([5, -5]) == [5, 0]
### Balance point | Easy | Left sum and total
Return the first position where the sum of the numbers on its left equals the sum on its right, or -1.
@hint If you know the total and the left sum, you know the right sum.
@approach Walk with a left sum. The right side is total - left - current number.
@cost Time O(n), space O(1).
```python
def balance_point(nums):
    total, left = sum(nums), 0
    for i, x in enumerate(nums):
        if left == total - left - x:
            return i
        left += x
    return -1
```
@followup Can there be more than one? Yes, with zeros or negative numbers.
@checks
balance_point([1, 7, 3, 6, 5, 6]) == 3
balance_point([1, 2, 3]) == -1
balance_point([4]) == 0

=== twoptr
### Reverse a list in place | Easy | Two pointers
Reverse the list without a second list, and return it.
@hint The first and the last item change places. And then?
@approach One pointer at each end. Swap, and move both inwards until they meet.
@cost Time O(n), space O(1).
```python
def reverse(items):
    left, right = 0, len(items) - 1
    while left < right:
        items[left], items[right] = items[right], items[left]
        left += 1
        right -= 1
    return items
```
@followup Rotate a list by k places in place: reverse all, then reverse the first k and the rest.
@checks
reverse([1, 2, 3, 4]) == [4, 3, 2, 1]
reverse([1]) == [1]
reverse([]) == []
### Two numbers in a sorted list | Easy | Two pointers
The list is sorted. Return the positions of two numbers with the sum `target`, or `None`.
@hint Start with the smallest and the largest. If the sum is too small, which one can never be part of an answer?
@approach Too small: move the left pointer. Too large: move the right pointer. Each move removes one number for good.
@cost Time O(n), space O(1).
```python
def pair_sum(nums, target):
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]
        if total == target:
            return [left, right]
        if total < target:
            left += 1
        else:
            right -= 1
    return None
```
@followup If the list is not sorted, a hash map needs O(n) time and O(n) space.
@checks
pair_sum([1, 3, 4, 8], 11) == [1, 3]
pair_sum([1, 2], 9) == None
pair_sum([-3, 0, 3], 0) == [0, 2]

=== windows
### Best k days in a row | Easy | Fixed window
Return the largest sum of k neighbouring numbers. The list has at least k numbers.
@hint Two neighbouring windows share k - 1 numbers. Do not add them again.
@approach Add up the first window. For each step, add the new number and subtract the one that leaves.
@cost Time O(n), space O(1).
```python
def best_days(nums, k):
    window = sum(nums[:k])
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]
        best = max(best, window)
    return best
```
@followup Why not start with `best = 0`? All sums can be negative.
@checks
best_days([2, 1, 5, 1, 3], 3) == 9
best_days([-4, -2, -7], 1) == -2
best_days([1, 2], 2) == 3

=== fastslow
### Middle of a linked list | Easy | Two speeds
Return the value in the middle of a linked list. With an even number of nodes, return the second of the two middle ones.
@hint When a runner with double speed reaches the end, where are you?
@approach Move one pointer by one step and the other by two. When the fast one is at the end, the slow one is in the middle.
@cost Time O(n), space O(1).
```python
class ListNode:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def middle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    return slow.val
```
@followup To get the *first* middle, stop earlier: `while fast.next and fast.next.next`.
@checks
> def make(vals):
>     head = None
>     for v in reversed(vals): head = ListNode(v, head)
>     return head
middle(make([1, 2, 3])) == 2
middle(make([1, 2, 3, 4])) == 3
middle(make([7])) == 7

=== monostack
### Next larger number | Easy | Waiting stack
For each number, return the next larger number to its right, or -1.
@hint Keep the numbers that still wait for an answer. Which of them does a new number answer?
@approach The stack holds positions that wait. A new number answers all waiting numbers that are smaller. They are on top.
@cost Time O(n): each position is pushed and popped at most once. Space O(n).
```python
def next_larger(nums):
    out, waiting = [-1] * len(nums), []
    for i, x in enumerate(nums):
        while waiting and nums[waiting[-1]] < x:
            out[waiting.pop()] = x
        waiting.append(i)
    return out
```
@followup If the list is a circle, walk through it twice.
@checks
next_larger([2, 1, 5, 3]) == [5, 5, -1, -1]
next_larger([3, 2, 1]) == [-1, -1, -1]
next_larger([]) == []

=== bsearch
### Find a number | Easy | Halve the range
The list is sorted. Return the position of x, or -1.
@hint Look at the middle. Which half can you throw away?
@approach Keep a range that must contain x, if it exists. Compare with the middle and keep one half, without the middle itself.
@cost Time O(log n), space O(1).
```python
def find(nums, x):
    low, high = 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == x:
            return mid
        if nums[mid] < x:
            low = mid + 1
        else:
            high = mid - 1
    return -1
```
@followup In Java or C++, `low + high` can overflow. Write `low + (high - low) / 2`.
@checks
find([1, 3, 5, 7, 9], 7) == 3
find([1, 3, 5], 4) == -1
find([], 1) == -1
find([2], 2) == 0
### Where does it belong? | Easy | First position that fits
The list is sorted. Return the first position where x could be inserted so that the list stays sorted.
@hint You look for the first number that is not smaller than x.
@approach The answer is a place between 0 and n. If the middle is smaller than x, the answer is after it. If not, it is there or before.
@cost Time O(log n), space O(1).
```python
def insert_position(nums, x):
    low, high = 0, len(nums)
    while low < high:
        mid = (low + high) // 2
        if nums[mid] < x:
            low = mid + 1
        else:
            high = mid
    return low
```
@followup This is `bisect_left` in Python and `lower_bound` in C++.
@checks
insert_position([1, 3, 5, 6], 5) == 2
insert_position([1, 3, 5, 6], 7) == 4
insert_position([1, 3, 5, 6], 0) == 0
### Whole square root | Easy | Search the answer
Return the largest whole number r with r x r not larger than n. Do not use a square root function.
@hint You can test any r quickly. Are the tests "yes, yes, yes, no, no"?
@approach If r is small enough, all smaller ones are too. So search the last "yes" by halving.
@cost Time O(log n), space O(1).
```python
def whole_root(n):
    low, high = 0, n
    while low < high:
        mid = (low + high + 1) // 2      # round up, or the loop never ends
        if mid * mid <= n:
            low = mid
        else:
            high = mid - 1
    return low
```
@followup Why "+ 1"? With low = 3 and high = 4, the middle without it is 3, and `low = mid` changes nothing.
@checks
whole_root(16) == 4
whole_root(17) == 4
whole_root(0) == 0
whole_root(1) == 1

=== sorting
### Insertion sort | Easy | Insert into the sorted part
Sort a list like cards in your hand: take the next card and put it in its place. Return the list.
@hint The left part is always sorted. Move larger items one place to the right.
@approach Take item i. Shift all larger items before it by one place. Put the item in the gap.
@cost Time O(n^2), but O(n) if the list is almost sorted. Space O(1).
```python
def insertion_sort(a):
    for i in range(1, len(a)):
        x, j = a[i], i
        while j > 0 and a[j - 1] > x:
            a[j] = a[j - 1]
            j -= 1
        a[j] = x
    return a
```
@followup Real sorting programs use it for small pieces, because it has almost no overhead.
@checks
insertion_sort([3, 1, 2]) == [1, 2, 3]
insertion_sort([]) == []
insertion_sort([2, 2, 1]) == [1, 2, 2]
### Merge two sorted arrays | Easy | Two pointers
Return one sorted list from two sorted lists.
@hint The smallest remaining number is always at the front of one of the two.
@approach Compare the two fronts and take the smaller. When one list is used up, add the rest of the other.
@cost Time O(n + m), space O(n + m).
```python
def merge(a, b):
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    return out + a[i:] + b[j:]
```
@followup If `a` has enough free places at its end, merge from the back, and you need no second list.
@checks
merge([1, 4], [2, 3, 9]) == [1, 2, 3, 4, 9]
merge([], [1]) == [1]
merge([], []) == []

=== countsort
### Sort the grades | Easy | Count
All grades are whole numbers from 0 to `top`. Return them sorted, without comparing two grades.
@hint How many times does each grade appear?
@approach Count each grade. Then write each grade as often as it was counted.
@cost Time O(n + top), space O(top).
```python
def sort_grades(grades, top):
    count = [0] * (top + 1)
    for g in grades:
        count[g] += 1
    out = []
    for g in range(top + 1):
        out += [g] * count[g]
    return out
```
@followup To sort whole records by grade, use running totals of the counts to find the place of each record.
@checks
sort_grades([3, 1, 3, 0], 5) == [0, 1, 3, 3]
sort_grades([], 5) == []

=== backtracking
### All subsets | Easy | Take it or leave it
Return all subsets of a list of different numbers. For each number, first leave it out, then take it.
@hint Each number has two choices. How many subsets are there for 3 numbers?
@approach At position i, try both choices and continue with i + 1. At the end, store a copy.
@cost Time O(n x 2^n), space O(n) without the answer.
```python
def subsets(nums):
    out, chosen = [], []

    def choose(i):
        if i == len(nums):
            out.append(chosen[:])
            return
        choose(i + 1)            # leave it out
        chosen.append(nums[i])
        choose(i + 1)            # take it
        chosen.pop()

    choose(0)
    return out
```
@followup Why `chosen[:]`? Without the copy, all answers are the same list, and it is empty at the end.
@checks
subsets([1, 2]) == [[], [2], [1], [1, 2]]
subsets([]) == [[]]
len(subsets([1, 2, 3, 4])) == 16

=== greedy
### Share the biscuits | Easy | Smallest first
Child i is happy with a biscuit of size at least `need[i]`. Each child gets at most one. Return the largest number of happy children.
@hint Which child is the easiest to make happy? Which biscuit should it get?
@approach Sort both lists. Give the smallest biscuit that is large enough to the child with the smallest need.
@cost Time O(n log n + m log m), space O(1) besides sorting.
```python
def happy_children(need, biscuits):
    need, happy = sorted(need), 0
    for size in sorted(biscuits):
        if happy < len(need) and size >= need[happy]:
            happy += 1
    return happy
```
@followup Prove it: if the best solution uses a larger biscuit for this child, you can swap it for the smaller one and nobody becomes unhappy.
@checks
happy_children([1, 2, 3], [1, 1]) == 1
happy_children([1, 2], [1, 2, 3]) == 2
happy_children([5], []) == 0

=== huffman
### Tie the ropes | Easy | Two smallest first
Tying two ropes costs the sum of their lengths. Return the lowest total cost to make one rope from all.
@hint A rope that is tied early is counted again in every later step. Which ropes should be early?
@approach Always tie the two shortest ropes. A heap gives them quickly. It is Huffman's algorithm without the codes.
@cost Time O(n log n), space O(n).
```python
import heapq

def tie_ropes(ropes):
    heap = list(ropes)
    heapq.heapify(heap)
    cost = 0
    while len(heap) > 1:
        joined = heapq.heappop(heap) + heapq.heappop(heap)
        cost += joined
        heapq.heappush(heap, joined)
    return cost
```
@followup If only *neighbouring* ropes may be tied, greedy is wrong and you need interval DP.
@checks
tie_ropes([4, 3, 2, 6]) == 29
tie_ropes([5]) == 0
tie_ropes([1, 1]) == 2

=== bfs
### Search from both sides | Medium | Two frontiers
Roads connect places in both directions. Return the smallest number of roads from `start` to `goal`, or -1. Search from both ends at the same time.
@hint With 200 neighbours per place, 6 steps from one side is huge. How many places are 3 steps from each side?
@approach Keep one set of places for each side. Always extend the smaller set by one step. When the two sets touch, add the steps.
@cost In the worst case O(places + roads). In large networks, far fewer places are visited than with one side.
```python
def both_sides(near, start, goal):
    if start == goal:
        return 0
    front, back = {start}, {goal}
    seen = {start, goal}
    steps = 0
    while front and back:
        if len(front) > len(back):
            front, back = back, front
        steps += 1
        reached = set()
        for place in front:
            for other in near.get(place, []):
                if other in back:
                    return steps
                if other not in seen:
                    seen.add(other)
                    reached.add(other)
        front = reached
    return -1
```
@followup In a graph with one-way roads, the search from the goal must follow the roads backwards.
@checks
> near = {"a": ["b", "c"], "b": ["a", "d"], "c": ["a"], "d": ["b", "e"], "e": ["d"], "z": []}
both_sides(near, "a", "e") == 3
both_sides(near, "a", "a") == 0
both_sides(near, "a", "z") == -1
both_sides(near, "a", "c") == 1

=== scc
### Can everybody reach everybody? | Medium | Two searches
Streets are one-way. Return `True` if you can drive from every place to every other place.
@hint Do you have to search from every place? Think about place 0 only.
@approach If place 0 reaches all, and all reach place 0, then any trip can go through 0. For the second part, turn all streets around and search from 0 again.
@cost Time O(places + streets), space the same.
```python
def all_connected(n, streets):
    def reaches_all(pairs):
        near = [[] for _ in range(n)]
        for a, b in pairs:
            near[a].append(b)
        seen, todo = {0}, [0]
        while todo:
            for other in near[todo.pop()]:
                if other not in seen:
                    seen.add(other)
                    todo.append(other)
        return len(seen) == n

    return reaches_all(streets) and reaches_all([(b, a) for a, b in streets])
```
@followup If the answer is no, how many groups are there? That is the full problem of strongly connected components.
@checks
all_connected(3, [(0, 1), (1, 2), (2, 0)]) == True
all_connected(3, [(0, 1), (1, 2)]) == False
all_connected(1, []) == True

=== astar
### A safe guess for the distance | Easy | Heuristic
A robot moves on a grid. Return the smallest possible number of steps between two cells if there are no walls. With `diagonal=True` it may also move diagonally.
@hint Count the steps needed for the rows and for the columns. Can one step do both?
@approach Without diagonal steps, add the two differences. With them, one step changes both, so the larger difference decides.
@cost Time O(1), space O(1).
```python
def guess(a, b, diagonal=False):
    dr, dc = abs(a[0] - b[0]), abs(a[1] - b[1])
    return max(dr, dc) if diagonal else dr + dc
```
@followup A* is only correct if the guess is never too large. Which of the two is too large when diagonal steps are allowed? The sum.
@checks
guess((0, 0), (3, 4)) == 7
guess((0, 0), (3, 4), True) == 4
guess((2, 2), (2, 2)) == 0

=== floyd
### The quietest town | Medium | All pairs
Towns are connected by roads with lengths. Return the town with the fewest other towns within `limit`. If several are equal, return the one with the largest number.
@hint You need the distance between every pair of towns.
@approach Allow one more town in the middle of the way at each round (Floyd-Warshall). Then count the near towns for each town.
@cost Time O(n^3), space O(n^2).
```python
def quietest_town(n, roads, limit):
    far = float("inf")
    d = [[0 if i == j else far for j in range(n)] for i in range(n)]
    for a, b, w in roads:
        d[a][b] = d[b][a] = min(w, d[a][b])
    for k in range(n):
        for i in range(n):
            for j in range(n):
                d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    near = [sum(x <= limit for x in row) - 1 for row in d]
    return max(range(n), key=lambda i: (-near[i], i))
```
@followup With 10,000 towns and few roads, run Dijkstra from each town.
@checks
quietest_town(4, [(0, 1, 3), (1, 2, 1), (1, 3, 4), (2, 3, 1)], 4) == 3
quietest_town(2, [], 5) == 1

=== maxflow
### People and jobs | Medium | Matching
`can_do[p]` lists the jobs that person p can do. Each person gets at most one job, and each job at most one person. Return the largest number of jobs that can be done.
@hint If a job is taken, can the person who has it take a different one?
@approach For each person, try each possible job. If it is free, take it. If not, ask its owner to move, with the same method. This is max flow with capacity 1.
@cost Time O(people x pairs), space O(people + jobs).
```python
def most_jobs(can_do):
    owner = {}

    def place(person, asked):
        for job in can_do[person]:
            if job in asked:
                continue
            asked.add(job)
            if job not in owner or place(owner[job], asked):
                owner[job] = person
                return True
        return False

    return sum(place(p, set()) for p in range(len(can_do)))
```
@followup For large inputs use Hopcroft-Karp: O(pairs x sqrt(people + jobs)).
@checks
most_jobs([["a", "b"], ["a"]]) == 2
most_jobs([["a"], ["a"], ["a"]]) == 1
most_jobs([["a", "b"], ["a", "c"], ["a"]]) == 3
most_jobs([]) == 0

=== dp1
### Climb the stairs | Easy | Last step
You climb 1 or 2 steps at a time. In how many ways can you climb n steps?
@hint What was your last move? There are only two answers.
@approach The last move came from step n - 1 or from step n - 2. So ways(n) = ways(n - 1) + ways(n - 2).
@cost Time O(n), space O(1), because only the last two values are needed.
```python
def climb(n):
    before, now = 0, 1
    for _ in range(n):
        before, now = now, before + now
    return now
```
@followup What if you may also climb 3 steps? Add the last three values.
@checks
climb(1) == 1
climb(3) == 3
climb(5) == 8
climb(0) == 1

=== knapsack
### Can you pay exactly? | Easy | Reachable sums
You have some coins, and each can be used once. Return `True` if some of them add up to exactly `amount`.
@hint Start with the sum 0. Which new sums can you reach with one more coin?
@approach Keep the set of reachable sums. Each coin adds itself to every old sum.
@cost Time O(coins x amount), space O(amount).
```python
def can_pay(coins, amount):
    sums = {0}
    for c in coins:
        sums |= {s + c for s in sums if s + c <= amount}
    return amount in sums
```
@followup Why is the new set built completely before it is joined? Otherwise a coin could be used twice.
@checks
can_pay([5, 2, 3], 8) == True
can_pay([5, 2], 4) == False
can_pay([], 0) == True

=== dp2
### Ways through a grid | Easy | From above or from the left
You start at the top left of a grid and move only right or down. In how many ways can you reach the bottom right?
@hint From which cells can you enter a cell?
@approach Each cell has the ways of the cell above plus the ways of the cell on its left. One row is enough.
@cost Time O(rows x columns), space O(columns).
```python
def grid_ways(rows, cols):
    ways = [1] * cols
    for _ in range(rows - 1):
        for c in range(1, cols):
            ways[c] += ways[c - 1]
    return ways[-1]
```
@followup With blocked cells, set their value to 0.
@checks
grid_ways(2, 3) == 3
grid_ways(3, 3) == 6
grid_ways(1, 5) == 1

=== treedp
### The longest way in a tree | Easy | Return one thing, record another
Return the number of edges on the longest way between any two nodes of a binary tree.
@hint At its highest node, the way goes down on the left and down on the right.
@approach Each node returns its height to its parent. On the way, record left height + right height as a candidate.
@cost Time O(n), space O(height).
```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def longest_way(root):
    best = 0

    def height(node):
        nonlocal best
        if node is None:
            return 0
        left, right = height(node.left), height(node.right)
        best = max(best, left + right)
        return 1 + max(left, right)

    height(root)
    return best
```
@followup Why can the node not simply return the best way? The parent can only extend a way that ends at the node.
@checks
longest_way(TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3))) == 3
longest_way(TreeNode(1)) == 0
longest_way(None) == 0

=== strings
### Is it a rotation? | Easy | Search in the doubled text
Return `True` if b is a with some letters moved from the front to the end, such as "waterbottle" and "erbottlewat".
@hint Write a twice, one after the other. What do you see inside?
@approach a + a contains every rotation of a. So check the length, and search b in a + a.
@cost Time O(n) with KMP, space O(n).
```python
def is_rotation(a, b):
    return len(a) == len(b) and b in a + a
```
@followup The operator `in` is fast in practice. For a guarantee of O(n), write KMP.
@checks
is_rotation("waterbottle", "erbottlewat") == True
is_rotation("abc", "acb") == False
is_rotation("ab", "a") == False
is_rotation("", "") == True

=== ahocorasick
### Which words appear? | Easy | Many patterns
Return the words of a list that appear somewhere in a text, in the order of the list. Write the simple version.
@hint Python can search one word for you. How often must you do it?
@approach Search each word separately. It is correct and short.
@cost Time O(words x text). Aho-Corasick needs O(text + all letters + matches) for all words together.
```python
def words_found(text, words):
    return [w for w in words if w in text]
```
@followup At what size does this become too slow? Estimate: 10,000 words and a text of 1 MB are about 10 billion letter comparisons in the worst case.
@checks
words_found("ushers", ["he", "she", "his", "hers"]) == ["he", "she", "hers"]
words_found("", ["a"]) == []
words_found("abc", []) == []

=== palindrome
### Almost the same backwards | Easy | Skip one
Return `True` if a word is a palindrome, or becomes one when you remove at most one letter.
@hint Walk inwards from both ends. At the first difference, you have only two choices.
@approach At the first difference, skip the left letter or the right letter. The rest must then be a palindrome.
@cost Time O(n), space O(n) for the slices.
```python
def almost_palindrome(s):
    left, right = 0, len(s) - 1
    while left < right:
        if s[left] != s[right]:
            a, b = s[left + 1:right + 1], s[left:right]
            return a == a[::-1] or b == b[::-1]
        left += 1
        right -= 1
    return True
```
@followup For "at most k letters", use DP: n minus the longest palindromic subsequence must be at most k.
@checks
almost_palindrome("abca") == True
almost_palindrome("abc") == False
almost_palindrome("deeee") == True
almost_palindrome("") == True

=== bits
### Is it a power of two? | Easy | Remove the lowest 1
Return `True` for 1, 2, 4, 8, 16 and so on.
@hint Write 8 and 7 in binary, one under the other.
@approach A power of two has exactly one 1. `n & (n - 1)` removes the lowest 1, so 0 must be left.
@cost Time O(1), space O(1).
```python
def is_power_of_two(n):
    return n > 0 and n & (n - 1) == 0
```
@followup Why "n > 0"? For 0 the second part is also true.
@checks
is_power_of_two(16) == True
is_power_of_two(18) == False
is_power_of_two(0) == False
is_power_of_two(1) == True

=== numbers
### Largest common divisor | Easy | Euclid
Return the largest number that divides both a and b.
@hint If a number divides a and b, it also divides the remainder of a / b.
@approach Replace (a, b) by (b, a % b) until b is 0. Then a is the answer.
@cost Time O(log(min(a, b))), space O(1).
```python
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a
```
@followup The smallest common multiple is `a // gcd(a, b) * b`. Divide first, so that the number stays small.
@checks
gcd(12, 18) == 6
gcd(7, 5) == 1
gcd(5, 0) == 5
### Is it prime? | Easy | Test up to the root
Return `True` if n is a prime number.
@hint If n = a x b, can both be larger than the root of n?
@approach Test 2, 3, 4 and so on while d x d is not larger than n. A divisor above the root has a partner below it.
@cost Time O(sqrt(n)), space O(1).
```python
def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True
```
@followup For all primes up to n, use the sieve. For one number with hundreds of digits, use Miller-Rabin.
@checks
is_prime(29) == True
is_prime(49) == False
is_prime(1) == False
is_prime(2) == True

=== concurrent
### A counter for many threads | Easy | Lock
Build a counter with `add(n)` and `value()` that stays correct when many threads use it.
@hint `count += 1` is three steps: read, add, write. What can happen between them?
@approach Put a lock around the change. `with` gives the lock back, also when an error happens.
@cost O(1) for each call, plus waiting for the lock.
```python
import threading

class SafeCounter:
    def __init__(self):
        self._count = 0
        self._lock = threading.Lock()

    def add(self, n=1):
        with self._lock:
            self._count += n

    def value(self):
        with self._lock:
            return self._count
```
@followup If the lock becomes slow, give each thread group its own counter and add them up when you read.
@checks
> c = SafeCounter()
> for _ in range(10): c.add()
c.value() == 10
> c.add(5)
c.value() == 15

=== scale
### Which keys must move? | Easy | Hash and remainder
Keys are divided over servers with `key % servers`. Return how many of the given keys belong to another server when the number of servers changes from `old` to `new`.
@hint Calculate the server of each key before and after.
@approach Compare `key % old` with `key % new` for each key, and count the differences.
@cost Time O(keys), space O(1).
```python
def keys_moved(keys, old, new):
    return sum(k % old != k % new for k in keys)
```
@followup From 10 to 11 servers, about 91% of the keys move. With consistent hashing it is about 9%.
@checks
keys_moved(range(110), 10, 11) == 100
keys_moved([1, 2, 3], 5, 5) == 0
keys_moved([4], 4, 5) == 1

=== mst
### Pick the cheapest cables | Easy | Sort and join
Cables are (cost, a, b). Go through them from cheap to expensive. Return the list of costs of the cables you keep, when you skip each cable that connects two places which are already connected.
@hint You need to know if two places are already connected. Give each place a group name.
@approach Sort by cost. If both ends have different group names, keep the cable and rename one group.
@cost Time O(E log E + V^2) with simple renaming. Union-find makes the joins almost free.
```python
def keep_cables(n, cables):
    group, kept = list(range(n)), []
    for cost, a, b in sorted(cables):
        if group[a] != group[b]:
            old, new = group[a], group[b]
            group = [new if g == old else g for g in group]
            kept.append(cost)
    return kept
```
@followup If fewer than n - 1 cables are kept, not all places can be connected.
@checks
keep_cables(3, [(5, 0, 1), (1, 1, 2), (2, 0, 2)]) == [1, 2]
keep_cables(2, []) == []

=== topo
### Which tasks can start now? | Easy | Count what is missing
There are n tasks. A pair (a, b) means: a must be finished before b. Return the tasks that need nothing, in order.
@hint For each task, count how many others must come first.
@approach Count the incoming pairs of each task. A count of 0 means it can start now.
@cost Time O(n + pairs), space O(n).
```python
def ready(n, pairs):
    missing = [0] * n
    for a, b in pairs:
        missing[b] += 1
    return [t for t in range(n) if missing[t] == 0]
```
@followup If the answer is empty although there are tasks, what do you know? There is a circle.
@checks
ready(4, [(0, 1), (0, 2), (1, 3)]) == [0]
ready(2, []) == [0, 1]
ready(2, [(0, 1), (1, 0)]) == []

=== paths
### Fewest minutes to a neighbour | Easy | One step of Dijkstra
`best` holds the best known time to each place. You are at `place`, which is finished. `roads[place]` lists pairs (other, minutes). Improve `best` with these roads and return it.
@hint A way through the current place costs `best[place]` plus the road. When is it an improvement?
@approach For each road, compare the known time with the time through this place, and keep the smaller one. This step is called relaxing.
@cost Time O(roads of this place), space O(1).
```python
def relax(best, roads, place):
    for other, minutes in roads.get(place, []):
        time = best[place] + minutes
        if time < best.get(other, float("inf")):
            best[other] = time
    return best
```
@followup Dijkstra repeats this for the unfinished place with the smallest time. Why must no road have negative minutes?
@checks
relax({"a": 0}, {"a": [("b", 4), ("c", 1)]}, "a") == {"a": 0, "b": 4, "c": 1}
relax({"a": 0, "b": 4, "c": 1}, {"c": [("b", 2)]}, "c") == {"a": 0, "b": 3, "c": 1}
relax({"a": 0}, {}, "a") == {"a": 0}
