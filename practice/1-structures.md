=== basics
### Sum of a list | Easy | Loop
Add up all numbers in a list. An empty list has the sum 0.
@hint Keep one variable for the total. What is its value before the first number?
@approach Start with 0. Go through the list and add each number.
@cost Time O(n), space O(1).
```python
def total(nums):
    result = 0
    for x in nums:
        result += x
    return result
```
@followup Python has `sum(nums)` for this. In an interview, say that you know it, then write the loop if you are asked.
@checks
total([1, 2, 3]) == 6
total([]) == 0
total([-5, 5, 10]) == 10
### Largest number | Easy | Loop
Return the largest number in a list that is not empty.
@hint Do not start with 0. Think of a list with only negative numbers.
@approach Start with the first number. For each other number, keep it if it is larger.
@cost Time O(n), space O(1).
```python
def largest(nums):
    best = nums[0]
    for x in nums:
        if x > best:
            best = x
    return best
```
@followup What should happen for an empty list? Ask. Often an error is better than a wrong number.
@checks
largest([3, 9, 2]) == 9
largest([-7, -3, -8]) == -3
largest([4]) == 4
### Count a letter | Easy | Loop and if
Count how often a letter appears in a text.
@hint You need a counter and one question for each letter.
@approach Go through the text. When the letter is the one you want, add 1 to the counter.
@cost Time O(n), space O(1).
```python
def count_letter(text, letter):
    count = 0
    for ch in text:
        if ch == letter:
            count += 1
    return count
```
@followup To count *all* letters in one walk, use a dictionary from letter to count.
@checks
count_letter("banana", "a") == 3
count_letter("banana", "x") == 0
count_letter("", "a") == 0
### Fizz and buzz | Easy | Conditions
Return a list for the numbers 1 to n. Write "Fizz" for multiples of 3, "Buzz" for multiples of 5, "FizzBuzz" for multiples of both, and the number as text for all others.
@hint `x % 3 == 0` is true when x is a multiple of 3. Which case must you test first?
@approach Test "both" first. If you test 3 first, 15 becomes "Fizz" and never reaches the case for both.
@cost Time O(n), space O(n) for the answer.
```python
def fizz_buzz(n):
    out = []
    for x in range(1, n + 1):
        if x % 15 == 0:
            out.append("FizzBuzz")
        elif x % 3 == 0:
            out.append("Fizz")
        elif x % 5 == 0:
            out.append("Buzz")
        else:
            out.append(str(x))
    return out
```
@followup If more words are added later, build the text from parts, so that you do not need a case for each combination.
@checks
fizz_buzz(5) == ["1", "2", "Fizz", "4", "Buzz"]
fizz_buzz(15)[14] == "FizzBuzz"
fizz_buzz(0) == []

=== complexity
### Is there a duplicate? | Easy | Count the work
Return `True` if any value appears twice in the list.
@hint Comparing every pair works. How many pairs are there for 100,000 values?
@approach Walk through the list and keep the values already seen in a set. If a value is in the set, stop.
@cost Time O(n) expected, space O(n). Comparing all pairs is O(n^2) time and O(1) space.
```python
def has_duplicate(nums):
    seen = set()
    for x in nums:
        if x in seen:
            return True
        seen.add(x)
    return False
```
@followup With little memory, sort first and compare neighbours: O(n log n) time.
@checks
has_duplicate([3, 1, 3]) == True
has_duplicate([1, 2, 3]) == False
has_duplicate([]) == False

=== arrays
### Move zeros to the end | Easy | Read and write position
Move all zeros to the end of the list. The other numbers keep their order. Change the list itself and return it.
@hint Use two positions: one reads every item, and one marks where the next kept item goes.
@approach When the reader finds a number that is not 0, swap it to the write position and move that position by one.
@cost Time O(n), space O(1).
```python
def move_zeros(nums):
    write = 0
    for read in range(len(nums)):
        if nums[read] != 0:
            nums[write], nums[read] = nums[read], nums[write]
            write += 1
    return nums
```
@followup Deleting each zero and adding it at the end also works, but each delete moves up to n items: O(n^2).
@checks
move_zeros([0, 5, 0, 7, 2]) == [5, 7, 2, 0, 0]
move_zeros([0, 0]) == [0, 0]
move_zeros([1, 2]) == [1, 2]
### Remove duplicates from a sorted list | Easy | Read and write position
The list is sorted. Return it with each value once, in O(1) additional space.
@hint In a sorted list, equal values are neighbours.
@approach Keep a write position. Copy a value only if it is different from the last kept one. Cut off the rest at the end.
@cost Time O(n), space O(1).
```python
def unique_sorted(nums):
    write = 0
    for x in nums:
        if write == 0 or nums[write - 1] != x:
            nums[write] = x
            write += 1
    del nums[write:]
    return nums
```
@followup If each value may appear at most twice, compare with `nums[write - 2]`.
@checks
unique_sorted([1, 1, 2, 3, 3, 3]) == [1, 2, 3]
unique_sorted([]) == []
unique_sorted([7, 7]) == [7]
### Second largest number | Easy | One walk
Return the second largest *different* value, or `None` if there is none.
@hint Keep two numbers while you walk. What happens to the old largest when you find a larger one?
@approach A new largest value pushes the old one to second place. A value between the two replaces only the second.
@cost Time O(n), space O(1).
```python
def second_largest(nums):
    first = second = None
    for x in nums:
        if first is None or x > first:
            first, second = x, first
        elif x != first and (second is None or x > second):
            second = x
    return second
```
@followup For the k-th largest, keep a heap with k items.
@checks
second_largest([4, 9, 7]) == 7
second_largest([5, 5]) == None
second_largest([9, 9, 3]) == 3

=== matrix
### Turn rows into columns | Easy | Two loops
Return a new matrix in which the rows of the old one are the columns.
@hint The value at row r and column c goes to row c and column r.
@approach For each column of the old matrix, build one new row.
@cost Time O(rows x columns), space the same for the answer.
```python
def transpose(grid):
    rows, cols = len(grid), len(grid[0])
    return [[grid[r][c] for r in range(rows)] for c in range(cols)]
```
@followup For a square matrix you can do it in place: swap each pair above and below the diagonal once.
@checks
transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
transpose([[7]]) == [[7]]
### Is this sudoku legal so far? | Medium | Three groups of sets
A 9 x 9 board has digits as text, and "." for empty cells. Return `True` if no digit appears twice in a row, a column or a 3 x 3 box. It does not have to be solvable.
@hint Which box does the cell (r, c) belong to? Try `r // 3` and `c // 3`.
@approach Put three facts for each digit into one set: "digit in row r", "digit in column c", "digit in box b". If a fact is already there, the board is wrong.
@cost Time O(81), space O(81): a constant.
```python
def valid_sudoku(board):
    seen = set()
    for r in range(9):
        for c in range(9):
            d = board[r][c]
            if d == ".":
                continue
            facts = [("row", r, d), ("col", c, d), ("box", r // 3, c // 3, d)]
            if any(f in seen for f in facts):
                return False
            seen.update(facts)
    return True
```
@followup To solve the board, add backtracking: put a digit in an empty cell, check, and take it back if you get stuck.
@checks
valid_sudoku(["."* 9] * 9) == True
valid_sudoku(["5.......5"] + ["." * 9] * 8) == False
valid_sudoku(["5........", ".5......."] + ["." * 9] * 7) == False
valid_sudoku(["5........", "...5....."] + ["." * 9] * 7) == True

=== text
### Same forwards and backwards? | Easy | Two pointers
Return `True` if a text reads the same in both directions. Ignore spaces, punctuation and the difference between capital and small letters.
@hint Compare the first letter with the last one, then move inwards.
@approach Keep only letters and digits in lower case. Compare from both ends until the pointers meet.
@cost Time O(n), space O(n) for the cleaned text.
```python
def reads_same(text):
    s = [ch.lower() for ch in text if ch.isalnum()]
    left, right = 0, len(s) - 1
    while left < right:
        if s[left] != s[right]:
            return False
        left += 1
        right -= 1
    return True
```
@followup For O(1) space, do not clean first. Skip the other characters while the pointers move.
@checks
reads_same("Never odd or even") == True
reads_same("hello") == False
reads_same("") == True
### Longest common beginning | Easy | Compare column by column
Return the longest beginning that all words share.
@hint The answer cannot be longer than the shortest word.
@approach Take the first word. At each position, check that all other words have the same letter. Stop at the first difference.
@cost Time O(all letters), space O(1).
```python
def common_beginning(words):
    if not words:
        return ""
    for i, ch in enumerate(words[0]):
        for word in words:
            if i == len(word) or word[i] != ch:
                return words[0][:i]
    return words[0]
```
@followup If you ask this for many groups of the same words, build a trie.
@checks
common_beginning(["flower", "flow", "flight"]) == "fl"
common_beginning(["dog", "car"]) == ""
common_beginning(["abc"]) == "abc"
common_beginning(["ab", "abc"]) == "ab"

=== lists
### Join two sorted lists | Easy | Empty first node
Two linked lists are sorted. Join them into one sorted list and return its first node.
@hint The next node is always the smaller of the two first nodes. How do you avoid a special case for the very first one?
@approach Start with an empty node. Always attach the smaller first node behind the last one. When one list is empty, attach the rest of the other.
@cost Time O(n + m), space O(1).
```python
class ListNode:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def join_sorted(a, b):
    start = last = ListNode(0)
    while a and b:
        if a.val <= b.val:
            last.next, a = a, a.next
        else:
            last.next, b = b, b.next
        last = last.next
    last.next = a or b
    return start.next
```
@followup For k lists, use a heap with the first node of each list.
@checks
> def make(vals):
>     head = None
>     for v in reversed(vals): head = ListNode(v, head)
>     return head
> def read(n):
>     out = []
>     while n: out.append(n.val); n = n.next
>     return out
read(join_sorted(make([1, 4]), make([2, 3, 9]))) == [1, 2, 3, 4, 9]
read(join_sorted(make([]), make([5]))) == [5]
read(join_sorted(make([]), make([]))) == []

=== dlist
### Back and forward in a browser | Medium | Linked pages
Build a history with `visit(page)`, `back(steps)` and `forward(steps)`. A visit removes all pages ahead of the current one. `back` and `forward` stop at the ends and return the current page.
@hint Each page needs two neighbours. What must happen to "next" when you visit a new page?
@approach Each page is a node with `prev` and `next`. A visit links a new node behind the current one. The old pages ahead are no longer reachable, so they are gone.
@cost `visit` O(1). `back` and `forward` O(steps).
```python
class Page:
    def __init__(self, name, prev=None):
        self.name, self.prev, self.next = name, prev, None

class History:
    def __init__(self, home):
        self.now = Page(home)

    def visit(self, name):
        self.now.next = Page(name, self.now)
        self.now = self.now.next

    def back(self, steps):
        while steps and self.now.prev:
            self.now, steps = self.now.prev, steps - 1
        return self.now.name

    def forward(self, steps):
        while steps and self.now.next:
            self.now, steps = self.now.next, steps - 1
        return self.now.name
```
@followup An array with a current position makes `back(steps)` O(1). When is the list still better?
@checks
> h = History("home"); h.visit("a"); h.visit("b")
h.back(1) == "a"
h.back(9) == "home"
h.forward(1) == "a"
> h.visit("c")
h.forward(5) == "c"
h.back(1) == "a"

=== bitset
### Does it use every letter? | Easy | One bit per letter
Return `True` if a text contains each letter from a to z at least once.
@hint There are only 26 possible letters. How many bits do you need?
@approach Set bit 0 for a, bit 1 for b, and so on. At the end all 26 bits must be 1.
@cost Time O(n), space O(1): one number.
```python
def uses_all_letters(text):
    seen = 0
    for ch in text.lower():
        if "a" <= ch <= "z":
            seen |= 1 << (ord(ch) - ord("a"))
    return seen == (1 << 26) - 1
```
@followup Which letters are missing? They are the bits that are 0: `~seen & ((1 << 26) - 1)`.
@checks
uses_all_letters("The quick brown fox jumps over the lazy dog") == True
uses_all_letters("hello") == False
uses_all_letters("") == False

=== hashing
### Same letters? | Easy | Count
Return `True` if two words use exactly the same letters equally often, such as "listen" and "silent".
@hint The order does not matter. What is left if you ignore it?
@approach Count each letter of the first word. Subtract the letters of the second. No count may go below 0.
@cost Time O(n), space O(different letters).
```python
def same_letters(a, b):
    if len(a) != len(b):
        return False
    count = {}
    for ch in a:
        count[ch] = count.get(ch, 0) + 1
    for ch in b:
        if count.get(ch, 0) == 0:
            return False
        count[ch] -= 1
    return True
```
@followup Sorting both words also works in O(n log n), and is one line.
@checks
same_letters("listen", "silent") == True
same_letters("aab", "abb") == False
same_letters("a", "ab") == False
### First letter that appears once | Easy | Count, then look
Return the position of the first letter that appears only once, or -1.
@hint Can you decide this at the first look at a letter? What do you need to know first?
@approach Walk once to count all letters. Walk a second time and stop at the first letter with count 1.
@cost Time O(n), space O(different letters).
```python
def first_single(text):
    count = {}
    for ch in text:
        count[ch] = count.get(ch, 0) + 1
    for i, ch in enumerate(text):
        if count[ch] == 1:
            return i
    return -1
```
@followup For an endless stream you cannot walk twice. Keep the candidates in a linked list with a hash map.
@checks
first_single("swiss") == 1
first_single("aabb") == -1
first_single("z") == 0

=== hashset
### What do two lists share? | Easy | Set lookup
Return the values that appear in both lists, each once and in sorted order.
@hint For each value of one list, you ask "is it in the other one?" Make that question fast.
@approach Turn one list into a set. Go through the other and collect what is found, in a second set.
@cost Time O(n + m) plus sorting the answer, space O(n + m).
```python
def shared(a, b):
    known = set(a)
    both = set()
    for x in b:
        if x in known:
            both.add(x)
    return sorted(both)
```
@followup If both lists are sorted and very long, two pointers need no additional memory.
@checks
shared([1, 2, 2, 3], [2, 3, 4]) == [2, 3]
shared([1], [2]) == []
shared([], []) == []
### Which number is missing? | Easy | Set or sum
A list has n different numbers from 0 to n. Exactly one is missing. Return it.
@hint You know what the full set looks like. You can also use the sum.
@approach The sum of 0 to n is n x (n + 1) / 2. Subtract the sum of the list. A set also works, with more memory.
@cost Time O(n), space O(1).
```python
def missing_number(nums):
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)
```
@followup In languages with fixed number sizes the sum can overflow. XOR of all positions and values avoids this.
@checks
missing_number([3, 0, 1]) == 2
missing_number([0]) == 1
missing_number([1]) == 0

=== stacks
### Typing with a delete key | Easy | Stack of letters
In a text, "#" means: delete the letter before it. Return the final text. On an empty text, "#" does nothing.
@hint Which letter is deleted: the oldest or the newest?
@approach Push each letter. For "#", pop one if there is one.
@cost Time O(n), space O(n).
```python
def typed(text):
    stack = []
    for ch in text:
        if ch != "#":
            stack.append(ch)
        elif stack:
            stack.pop()
    return "".join(stack)
```
@followup Compare two such texts with O(1) space: walk both from the end and count the deletes.
@checks
typed("ab#c") == "ac"
typed("##a") == "a"
typed("abc###") == ""

=== queue
### Calls in the last minute | Easy | Queue as a window
Each call of `ping(t)` has a time in seconds, never smaller than the one before. Return how many calls came in the last 60 seconds, from t - 60 to t.
@hint Old calls never matter again. At which end of the row are they?
@approach Add the new time at the back. Remove times at the front while they are too old. The length is the answer.
@cost O(1) amortized for each call: each time is added once and removed once.
```python
from collections import deque

class RecentCalls:
    def __init__(self):
        self.times = deque()

    def ping(self, t):
        self.times.append(t)
        while self.times[0] < t - 60:
            self.times.popleft()
        return len(self.times)
```
@followup With a million calls per second, store one count for each second and not each call.
@checks
> r = RecentCalls()
r.ping(1) == 1
r.ping(50) == 2
r.ping(61) == 3
r.ping(62) == 3
r.ping(200) == 1

=== deque
### The last one in the circle | Easy | Rotate
Children 1 to n stand in a circle. Count from child 1. Every k-th child leaves, and counting continues with the next one. Who is the last?
@hint Move children who stay from the front to the back.
@approach Rotate the row by k - 1, so the k-th child is at the front, and remove it. Repeat until one is left.
@cost Time O(n x k), space O(n).
```python
from collections import deque

def last_child(n, k):
    row = deque(range(1, n + 1))
    while len(row) > 1:
        row.rotate(-(k - 1))
        row.popleft()
    return row[0]
```
@followup There is an O(n) formula without any list: for m from 2 to n, `winner = (winner + k) % m`, starting with 0.
@checks
last_child(5, 2) == 3
last_child(7, 3) == 4
last_child(1, 9) == 1

=== heaps
### Smash the heaviest stones | Easy | Max-heap
Take the two heaviest stones and smash them. If they are equal, both are gone. If not, a stone with the difference is left. Repeat. Return the weight of the last stone, or 0.
@hint You need the largest value again and again, while new values arrive.
@approach Python has a min-heap, so store negative weights. Pop two, and push the difference if it is not 0.
@cost Time O(n log n), space O(n).
```python
import heapq

def last_stone(stones):
    heap = [-w for w in stones]
    heapq.heapify(heap)
    while len(heap) > 1:
        a = -heapq.heappop(heap)
        b = -heapq.heappop(heap)
        if a != b:
            heapq.heappush(heap, -(a - b))
    return -heap[0] if heap else 0
```
@followup What if you may choose *any* two stones and want the smallest result? That is a different problem: splitting into two equal sums.
@checks
last_stone([2, 7, 4, 1, 8, 1]) == 1
last_stone([3, 3]) == 0
last_stone([5]) == 5

=== trees
### How deep is the tree? | Easy | Recursion
Return the number of levels of a binary tree. An empty tree has 0.
@hint If you knew the depth of the left and the right side, what would be the answer?
@approach The depth is 1 plus the larger depth of the two sides. An empty side has depth 0, and there the recursion stops.
@cost Time O(n), space O(height) for the calls.
```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def depth(node):
    if node is None:
        return 0
    return 1 + max(depth(node.left), depth(node.right))
```
@followup A tree like a long chain can break the recursion limit. Walk level by level with a queue.
@checks
depth(None) == 0
depth(TreeNode(1)) == 1
depth(TreeNode(1, TreeNode(2, TreeNode(3)), TreeNode(4))) == 3
### Mirror a tree | Easy | Recursion
Swap left and right at every node, and return the root.
@hint What is the smallest piece of work at one node?
@approach Swap the two children, then do the same for each of them.
@cost Time O(n), space O(height).
```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def mirror(node):
    if node:
        node.left, node.right = mirror(node.right), mirror(node.left)
    return node
```
@followup How do you test that a tree is its own mirror? Compare two nodes at a time: left of one with right of the other.
@checks
> def show(n): return (n.val, show(n.left), show(n.right)) if n else None
show(mirror(TreeNode(1, TreeNode(2), TreeNode(3)))) == (1, (3, None, None), (2, None, None))
mirror(None) == None

=== treemap
### Price at a given time | Easy | Floor
`times` is sorted, and `prices[i]` is valid from `times[i]` on. Return the price at time t, or `None` if there was none yet.
@hint You need the last time that is not later than t.
@approach `bisect_right` gives the number of times that are not later than t. The one before that position is the answer.
@cost Time O(log n), space O(1).
```python
from bisect import bisect_right

def price_at(times, prices, t):
    i = bisect_right(times, t)
    return prices[i - 1] if i else None
```
@followup If prices arrive in any order, use a sorted map, so that adding is also fast.
@checks
price_at([9, 12, 15], [50, 52, 51], 13) == 52
price_at([9, 12, 15], [50, 52, 51], 12) == 52
price_at([9, 12, 15], [50, 52, 51], 8) == None
price_at([9, 12, 15], [50, 52, 51], 99) == 51

=== skiplist
### How many levels does it get? | Easy | Count the ones
A skip list flips a coin for each new item and goes one level up for each head in a row. Real programs flip all coins at once: they take one random number, and each 1 at its right end is a head. Return the level, starting at 1 and at most `limit`.
@hint `x & 1` is the last bit. `x >> 1` removes it.
@approach Start at level 1. While the last bit is 1 and the limit is not reached, go up one level and remove the bit.
@cost Time O(level), on average 2 steps. Space O(1).
```python
def level_of(coins, limit):
    level = 1
    while coins & 1 and level < limit:
        level += 1
        coins >>= 1
    return level
```
@followup Half of all numbers end in 0. So half of the items stay on level 1, a quarter reach level 2 only, and so on.
@checks
level_of(0b0100, 16) == 1
level_of(0b0111, 16) == 4
level_of(0b1111, 3) == 3

=== btrees
### How many levels does the index need? | Easy | Grow by a factor
One page holds `fanout` entries. Return how many levels an index needs for `rows` rows.
@hint One level can reach `fanout` rows. How many can two levels reach?
@approach Multiply the reach by `fanout` until it is enough, and count the levels.
@cost Time O(log rows), space O(1).
```python
def levels(rows, fanout):
    count, reach = 1, fanout
    while reach < rows:
        reach *= fanout
        count += 1
    return count
```
@followup Do not use `math.log` here: rounding errors give a wrong answer exactly at the borders, such as 1,000 rows with fanout 10.
@checks
levels(1000, 10) == 3
levels(1001, 10) == 4
levels(5, 500) == 1
levels(100000000, 500) == 3

=== lsm
### Merge two files, the newest wins | Easy | Two pointers
Two sorted lists hold pairs (key, value). `new` is newer than `old`. Return one sorted list. If a key is in both, keep the newer value. A value of `None` means "deleted": leave that key out.
@hint Compare the two first keys. There are three cases.
@approach Take the smaller key. If both are equal, take the newer one and move both pointers. Then drop the deleted ones.
@cost Time O(n + m), space O(n + m) for the answer.
```python
def compact(new, old):
    out, i, j = [], 0, 0
    while i < len(new) or j < len(old):
        if j == len(old) or i < len(new) and new[i][0] <= old[j][0]:
            if j < len(old) and new[i][0] == old[j][0]:
                j += 1
            pair, i = new[i], i + 1
        else:
            pair, j = old[j], j + 1
        if pair[1] is not None:
            out.append(pair)
    return out
```
@followup When must you *keep* the marker for a deleted key? When a still older file, which is not part of this merge, may contain the key.
@checks
compact([("a", 1), ("c", 3)], [("b", 2)]) == [("a", 1), ("b", 2), ("c", 3)]
compact([("a", 9)], [("a", 1), ("b", 2)]) == [("a", 9), ("b", 2)]
compact([("a", None)], [("a", 1)]) == []
compact([], [("z", 1)]) == [("z", 1)]

=== tries
### Words that start with | Easy | Nested maps
Return all words that start with `prefix`, in sorted order. Use a trie.
@hint First walk down to the end of the prefix. Then collect everything below.
@approach Each node is a dictionary from letter to node. The key "" marks the end of a word. Visit the letters in sorted order.
@cost Building O(all letters). A search O(prefix + letters below it).
```python
def suggest(words, prefix):
    root = {}
    for word in words:
        node = root
        for ch in word:
            node = node.setdefault(ch, {})
        node[""] = True

    node = root
    for ch in prefix:
        if ch not in node:
            return []
        node = node[ch]

    out = []
    def collect(node, word):
        for ch in sorted(node):
            if ch == "":
                out.append(word)
            else:
                collect(node[ch], word + ch)
    collect(node, prefix)
    return out
```
@followup A real search box shows only the best 10. Store the 10 most popular words in each node.
@checks
suggest(["car", "card", "cat", "dog"], "car") == ["car", "card"]
suggest(["car", "cat"], "x") == []
suggest(["b", "a"], "") == ["a", "b"]

=== suffix
### All endings in order | Easy | Sort the starts
Return the start positions of all endings (suffixes) of a text, sorted by the ending.
@hint Sort the positions, not the texts. What do you compare?
@approach Position i stands for `text[i:]`. Sort the positions with this as the key.
@cost Time O(n^2 log n) in the worst case, because each comparison can read n letters. Fine for short texts.
```python
def suffix_order(text):
    return sorted(range(len(text)), key=lambda i: text[i:])
```
@followup For long texts, sort by the first 1, 2, 4, 8 letters and use the last result each time: O(n log^2 n).
@checks
suffix_order("banana") == [5, 3, 1, 0, 4, 2]
suffix_order("aaa") == [2, 1, 0]
suffix_order("") == []

=== sparse
### Smallest value in a range, many times | Medium | Two overlapping blocks
The list never changes. Build a class with `query(left, right)` that returns the smallest value from left to right, both included, in O(1).
@hint For the minimum, it does no harm to look at an item twice.
@approach Store the minimum of every block with length 1, 2, 4, 8 and so on. Cover each range with two blocks that may overlap.
@cost Building O(n log n) time and space. A query O(1).
```python
class RangeMin:
    def __init__(self, nums):
        self.rows = [list(nums)]
        size = 1
        while 2 * size <= len(nums):
            last = self.rows[-1]
            self.rows.append([min(last[i], last[i + size]) for i in range(len(last) - size)])
            size *= 2

    def query(self, left, right):
        k = (right - left + 1).bit_length() - 1
        return min(self.rows[k][left], self.rows[k][right - (1 << k) + 1])
```
@followup Why does this not work for sums? Items in the overlap would be counted twice.
@checks
> r = RangeMin([5, 2, 8, 6, 1, 9])
r.query(0, 5) == 1
r.query(2, 3) == 6
r.query(0, 2) == 2
r.query(5, 5) == 9

=== itree
### Do these meetings overlap? | Easy | One condition
Two meetings are (start, end). Return `True` if they overlap. Meetings that only touch, such as 9-10 and 10-11, do not.
@hint When do they *not* overlap? There are only two cases.
@approach They do not overlap if one ends before or when the other starts. The opposite is: each starts before the other ends.
@cost Time O(1), space O(1).
```python
def overlap(a, b):
    return a[0] < b[1] and b[0] < a[1]
```
@followup Find any overlap among n meetings: sort by start and compare neighbours, O(n log n).
@checks
overlap((9, 11), (10, 12)) == True
overlap((9, 10), (10, 11)) == False
overlap((8, 18), (12, 13)) == True
overlap((14, 15), (9, 10)) == False

=== spatial
### The k nearest places | Easy | Compare squared distances
Return the k places nearest to (0, 0), the nearest first. A place is a pair (x, y).
@hint Do you need the square root to compare two distances?
@approach If one distance is larger, its square is larger too. So compare x x x + y x y and take the k smallest.
@cost Time O(n log k) with a heap, space O(k).
```python
import heapq

def nearest(places, k):
    return heapq.nsmallest(k, places, key=lambda p: p[0] ** 2 + p[1] ** 2)
```
@followup With millions of places and many questions, use a grid and look only at the cells near the point.
@checks
nearest([(3, 3), (1, 0), (-2, 2)], 2) == [(1, 0), (-2, 2)]
nearest([(5, 5)], 1) == [(5, 5)]
nearest([], 3) == []

=== graphs
### Can you get there? | Easy | Visit and mark
Roads connect places 0 to n - 1 in both directions. Return `True` if you can get from `start` to `goal`.
@hint Roads can form a circle. How do you avoid walking in it for ever?
@approach Store the neighbours of each place. Visit from the start, and mark each place when you first see it.
@cost Time O(n + roads), space O(n + roads).
```python
def can_reach(n, roads, start, goal):
    near = [[] for _ in range(n)]
    for a, b in roads:
        near[a].append(b)
        near[b].append(a)
    seen, todo = {start}, [start]
    while todo:
        place = todo.pop()
        if place == goal:
            return True
        for other in near[place]:
            if other not in seen:
                seen.add(other)
                todo.append(other)
    return False
```
@followup For many questions on the same map, use union-find: each answer is then almost O(1).
@checks
can_reach(4, [(0, 1), (1, 2)], 0, 2) == True
can_reach(4, [(0, 1), (1, 2)], 0, 3) == False
can_reach(1, [], 0, 0) == True

=== unionfind
### How many groups of friends? | Easy | Count the joins
There are n people and a list of friendships. Friends of friends are in the same group. Return the number of groups.
@hint At the start everybody is alone: n groups. What does one friendship change?
@approach Join the two groups of each friendship. If they were different groups, there is one group less.
@cost Almost O(n + friendships), space O(n).
```python
def friend_groups(n, pairs):
    boss = list(range(n))

    def find(x):
        while boss[x] != x:
            boss[x] = boss[boss[x]]      # make the way shorter
            x = boss[x]
        return x

    groups = n
    for a, b in pairs:
        a, b = find(a), find(b)
        if a != b:
            boss[a] = b
            groups -= 1
    return groups
```
@followup How do you also report the largest group? Store the size at each boss, and add the sizes when you join.
@checks
friend_groups(5, [(0, 1), (1, 2)]) == 3
friend_groups(3, []) == 3
friend_groups(3, [(0, 1), (1, 2), (0, 2)]) == 1

=== hll
### Zeros at the end of a number | Easy | Bit trick
HyperLogLog looks at how many zeros stand in a row in a hash. Return the number of zeros at the right end of the binary form of x. For x = 0 return `width`.
@hint `x & -x` keeps only the lowest 1.
@approach The lowest 1 is at the position that equals the number of zeros behind it. `bit_length` gives this position plus 1.
@cost Time O(1) for numbers of normal size, space O(1).
```python
def zeros_at_end(x, width=32):
    if x == 0:
        return width
    return (x & -x).bit_length() - 1
```
@followup If the longest row of zeros you ever saw is 10, about 2^10 different items passed by. That is the whole idea, before the averaging.
@checks
zeros_at_end(0b1000) == 3
zeros_at_end(7) == 0
zeros_at_end(0) == 32
