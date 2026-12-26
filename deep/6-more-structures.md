=== hashset
title: Hash sets (HashSet)
short: Hash set
kind: Data structure
summary: A bag of unique things that answers "is it in there?" in one step.
viz: hashset
use: Removing duplicates; Asking "have I seen this before?"; Comparing two groups: what is common, what is missing
avoid: You need a value for each key: use a hash map; You need the items in order: use a sorted set; You need to count repeats: use a hash map with counters
remember: A hash set is a hash map without values; add tells you if the item was new; Build the set once, then ask many times
problems: Longest consecutive run
take: hashing:1
## Concept
### The operations
| Operation | Average | Worst | Python | Java |
|---|---|---|---|---|
| Add | O(1) | O(n) | `s.add(x)` | `s.add(x)`, returns true if new |
| Contains | O(1) | O(n) | `x in s` | `s.contains(x)` |
| Remove | O(1) | O(n) | `s.discard(x)` | `s.remove(x)` |
| Union of a and b | O(a + b) | | `a \| b` | `a.addAll(b)` changes a |
| Common items | O(smaller) | | `a & b` | `a.retainAll(b)` changes a |
| Items only in a | O(a) | | `a - b` | `a.removeAll(b)` changes a |

### Set or map?
Ask what you want to know about an item. If the answer is only yes or no, use a set. If the answer is a position, a count or a record, use a map. "Is there a pair with sum 9?" needs a set. "*Where* is the pair?" needs a map from value to position.

### Names in different languages
`set` in Python, `HashSet` in Java and C#, `unordered_set` in C++, `Set` in JavaScript. Go has no set type, so people use `map[T]struct{}`. In C++, plain `set` is something else: a sorted set in a tree.
## Under the hood
### It is a hash map with nothing in the values
Java's `HashSet` really contains a `HashMap`. Each item is a key, and all keys share one dummy value. So everything about hash maps is true here too: buckets, collisions, resizing, and the attack with many equal hashes.

CPython has separate code for `set`. An entry stores the hash and a pointer to the item: 16 bytes, but the table keeps free places, so in practice an item costs 30 to 70 bytes plus the item itself.

### Two rules for the items
- **Equal items must have equal hashes.** If you write your own class and define equality, you must define the hash from the same fields. If you forget, the set stores "equal" items twice.
- **An item must not change while it is in the set.** Its bucket was calculated from the old content. After a change, `contains` looks in another bucket and says no, although the item is there. This is why Python refuses lists in a set. Use a tuple or a `frozenset`.

### Intersect from the smaller side
To find common items, walk through the *smaller* set and look each item up in the larger one. For 10 items against 10 million, this is 10 lookups and not 10 million. CPython does this for you.
## Correctness
**Claim:** the set never holds two equal items.

Equal items have equal hashes, so they always lead to the same bucket. Before `add` stores an item, it compares it with every item in this bucket. If an equal one is there, nothing is stored. So a second copy could only appear if equal items had different hashes, which the first rule forbids.

**Expected cost.** With n items in m buckets and a good hash function, a lookup compares about n / m items. Doubling the table when n / m passes a limit keeps this constant.
## Code
A small hash set with buckets, resizing and the set operations.
```python
class HashSet:
    def __init__(self, items=()):
        self.buckets, self.size = [[] for _ in range(8)], 0
        for x in items:
            self.add(x)

    def _bucket(self, x):
        return self.buckets[hash(x) % len(self.buckets)]

    def __contains__(self, x):
        return x in self._bucket(x)          # looks at one short list only

    def add(self, x):
        if x in self:
            return False                     # nothing changes
        if self.size >= len(self.buckets):
            old = list(self)
            self.buckets = [[] for _ in range(2 * len(self.buckets))]
            for y in old:
                self._bucket(y).append(y)
        self._bucket(x).append(x)
        self.size += 1
        return True

    def remove(self, x):
        if x not in self:
            return False
        self._bucket(x).remove(x)
        self.size -= 1
        return True

    def __iter__(self):
        for bucket in self.buckets:
            yield from bucket

    def __len__(self):
        return self.size

    def common(self, other):
        small, large = sorted((self, other), key=len)
        return HashSet(x for x in small if x in large)

    def without(self, other):
        return HashSet(x for x in self if x not in other)
```
## Problem
You have a list of 1 million e-mail addresses and must send each person one message. Has this address been used already?

With a list of finished addresses, each check walks through the list: about 500,000 comparisons on average near the end, and hundreds of billions in total. With a hash set, each check is about one comparison: one million in total.
## Why
| You could also use | Difference |
|---|---|
| Sorted array | Lookup O(log n), very little memory. Good if the data never changes |
| Sorted set (tree) | O(log n), but also gives order, ranges and neighbours |
| Bitset | One bit per *possible* value. Best for small whole numbers |
| Bloom filter | Much less memory, but sometimes a wrong "yes" |
| Sort, then compare neighbours | No extra set, O(n log n). Good for one single pass |
## Pros and cons
+ Add, remove and contains in O(1) on average
+ Removes duplicates without any extra code
+ Makes code say what it means: "unique things"
+ Union, common items and difference are built in
- No order: you cannot ask for the smallest or for a range
- Uses several times more memory than a plain array
- Items must be hashable and must not change
- The worst case is O(n), if many hashes are equal
## Worked example
**What is the longest run of neighbours in `[100, 4, 200, 1, 3, 2]`?** Put all numbers in a set. A run can only *start* at a number whose left neighbour is missing.

| Number | Is number - 1 in the set? | Action |
|---|---|---|
| 100 | 99: no | Start. 101 is missing. Length 1 |
| 4 | 3: yes | Not a start. Skip |
| 200 | 199: no | Start. Length 1 |
| 1 | 0: no | Start. 2, 3, 4 are there. Length 4 |
| 3 | 2: yes | Skip |
| 2 | 1: yes | Skip |

The answer is 4. There is a loop inside a loop, but each number is counted in only one run, so the total is O(n). Sorting first would need O(n log n).
## Questions
? How do you check if an array contains a duplicate, and what are the choices?
Walk through it with a set, and stop at the first item that `add` refuses: O(n) time, O(n) memory. If memory matters, sort in place and compare neighbours: O(n log n) time, but no set. If the values are whole numbers from 1 to n, you can even use the array itself as marks. Say which limit decides.
? How do you find the common items of two large lists?
Put the smaller list in a set, and stream the larger one against it: O(a + b) time, memory only for the smaller one. If both are sorted, use two pointers with no extra memory. If neither fits in memory, split both by the hash of the item into parts, and handle one pair of parts at a time.
? Two objects look equal, but the set keeps both. Why?
The class defines equality without a matching hash, or not at all. Then the default uses the identity of the object. Equal objects must return equal hashes, so calculate the hash from the same fields that equality compares.
## Critical thinking
? A service keeps a set of all processed message ids to ignore repeats. It runs out of memory after a week. What do you do?
A set that only grows is a memory leak by design. Ask how late a repeat can arrive. If the answer is one hour, keep only ids of the last hour: two sets, one for this hour and one for the hour before, and drop the older one on each change. If repeats can come at any time, move the check to the database with a unique key, and put a Bloom filter in front of it.
? When is a sorted array better than a hash set, although its lookup is O(log n)?
When the data is fixed and memory or cache matters. 10 million 8-byte ids are 80 MB in an array and often 400 MB or more in a set. A lookup needs about 23 steps, but the last ones are inside one cache line. The array can also be shared between processes and mapped from a file.
? Your program gives different output on each run, although the input is the same. A set is involved. Why?
The order of a hash set is not defined. In Python, text hashes use a new random start value for each process, so the order of the strings changes between runs. Sort before you print or compare, or use a structure that keeps order. Never let a result depend on the order of a set.
? Would you use a set for ten items?
For clarity, yes. For speed, it hardly matters: comparing ten small numbers in an array takes only a few nanoseconds, while a hash must be calculated first. Measure only if this check runs in a very hot loop.
## FAQ
? What is the difference between HashSet and HashMap?
A set stores only keys. A map stores a value for each key. Inside they are the same structure.
? What is the difference between HashSet, LinkedHashSet and TreeSet in Java?
`HashSet` has no order. `LinkedHashSet` keeps the order in which items were added. `TreeSet` keeps them sorted, with O(log n) for each operation.
? Can a set contain another set?
In Python only as a `frozenset`, because a normal set can change.
? What is a multiset?
A set that counts how often each item is in it. In Python use `Counter`, in general a map from item to count.
=== matrix
title: Matrices and 2D arrays
short: Matrix, 2D array
kind: Data structure
summary: Rows and columns in one block of memory. The base of grids, images and tables.
viz: rowmajor
use: Grids, game boards, images and maps; Tables for dynamic programming; Dense numbers in science and machine learning
avoid: Almost all cells are empty: store only the filled ones; The number of rows and columns changes often
remember: Position = row x columns + column; Walk along rows, not down columns; Rotate = swap over the diagonal, then reverse each row
## Concept
### The operations
| Operation | Cost |
|---|---|
| Read or write cell (r, c) | O(1) |
| Walk through all cells | O(rows x columns) |
| Insert a row or a column | O(rows x columns) |
| Search, not sorted | O(rows x columns) |
| Search, rows and columns sorted | O(rows + columns) |

### Neighbours
Most grid questions need the cells around a cell. Keep the four directions in a list, and check the borders in **one** place:

```python
for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
    nr, nc = r + dr, c + dc
    if 0 <= nr < rows and 0 <= nc < cols:
        ...
```

This also turns a grid into a **graph**: each cell is a node, and neighbours are connected. "Count the islands" is then a depth-first search, and "shortest way out of the maze" is a breadth-first search.

### Useful facts about positions
- All cells on one falling diagonal have the same `r - c`. All on one rising diagonal have the same `r + c`. The queens puzzle uses this.
- Cell number i is in row `i // columns` and column `i % columns`. So a matrix can be searched like one long array.
- The 3 x 3 box of a Sudoku cell is `(r // 3, c // 3)`.
## Under the hood
### Two ways to store it
**One block (row-major).** All rows stand one after the other. C, C++ and NumPy do this by default. Fortran, MATLAB and Julia store column after column (*column-major*).

**An array of arrays.** Each row is its own block, and an outer array holds the addresses. Java and Python lists do this. Rows may have different lengths, but each access needs two steps.

A classic Python error comes from this: `[[0] * 3] * 2` creates *one* row and refers to it twice. Changing one row changes both. Write `[[0] * 3 for _ in range(2)]`.

### Why the direction of the loop matters
A cache line has 64 bytes: 16 numbers of 4 bytes. Walking along a row, one load serves 16 cells. Walking down a column of a wide matrix, every cell is in another line, so each needs its own load. The number of steps is the same, but the second loop can be 10 times slower or worse for large matrices.

For operations that need both directions, such as multiplying or transposing, work in small square blocks that fit in the cache (*blocking*). All fast libraries do this.

### When most cells are empty
A matrix of 1 million users and 100,000 films has 100 billion cells, and perhaps 0.1% are filled. Store only those: as a map from (row, column) to value while you build it, and in *compressed row* form (CSR) for calculations. CSR keeps the values, their columns, and for each row the place where it begins.
## Correctness
**Rotating by 90 degrees to the right.** The cell (r, c) must move to (c, n - 1 - r). Swapping over the main diagonal moves (r, c) to (c, r). Reversing each row moves column r to column n - 1 - r. Together: (c, n - 1 - r). So the two simple steps are exactly the rotation, and no second matrix is needed.

**Searching from the top right corner.** All rows and columns are sorted. Look at the cell (r, c) in the top right corner of the part that is left. If it is too large, everything below it in this column is larger still: drop the column. If it is too small, everything to its left in this row is smaller still: drop the row. Each step removes one row or one column, so there are at most rows + columns steps.
## Code
Three classic tasks: rotate in place, read in a spiral, search a sorted matrix.
```python
def rotate(m):
    n = len(m)
    for r in range(n):
        for c in range(r + 1, n):            # only above the diagonal
            m[r][c], m[c][r] = m[c][r], m[r][c]
    for row in m:
        row.reverse()


def spiral(m):
    out, top, left = [], 0, 0
    bottom, right = len(m) - 1, len(m[0]) - 1
    while top <= bottom and left <= right:
        out += [m[top][c] for c in range(left, right + 1)]
        out += [m[r][right] for r in range(top + 1, bottom + 1)]
        if top < bottom and left < right:    # one row or one column has no way back
            out += [m[bottom][c] for c in range(right - 1, left - 1, -1)]
            out += [m[r][left] for r in range(bottom - 1, top, -1)]
        top, left, bottom, right = top + 1, left + 1, bottom - 1, right - 1
    return out


def find_sorted(m, x):
    r, c = 0, len(m[0]) - 1                  # top right corner
    while r < len(m) and c >= 0:
        if m[r][c] == x:
            return r, c
        if m[r][c] > x:
            c -= 1                           # the whole column is too large
        else:
            r += 1                           # the whole row is too small
    return None
```
## Problem
Some data has two directions: a chess board, a photo, a table of distances between cities. In a plain list you would have to calculate for yourself which item is above which.

A matrix gives each cell two numbers, row and column. Its neighbours are one step away in each direction, and reading any cell stays O(1).
## Why
| You could also use | When it is better |
|---|---|
| Map from (row, column) to value | Few cells are filled, or the size is not known |
| CSR (compressed rows) | Few cells are filled, and you calculate with them |
| Adjacency list | The matrix describes a graph with few edges |
| One array per column | A table where you read few columns of many rows |
## Pros and cons
+ O(1) access to each cell
+ Very little extra memory: only the numbers
+ Fast in order, and easy to split among processors or a graphics card
- Memory for all cells, also for empty ones
- Adding a row or column in the middle moves a lot of data
- The wrong loop order is much slower, and nothing warns you
## Worked example
**Rotate this 3 x 3 matrix to the right, without a second matrix.**

| Step | Row 0 | Row 1 | Row 2 |
|---|---|---|---|
| Start | 1 2 3 | 4 5 6 | 7 8 9 |
| Swap over the diagonal | 1 4 7 | 2 5 8 | 3 6 9 |
| Reverse each row | 7 4 1 | 8 5 2 | 9 6 3 |

Check one cell: the 1 was at the top left and is now at the top right. The first column 7, 4, 1 (read from below) has become the first row. Right.

To rotate to the *left*, reverse each row first and then swap over the diagonal.
## Questions
? How do you search in a matrix where each row is sorted and starts after the end of the row before?
Then the whole matrix is one sorted list. Do one binary search over the positions 0 to rows x columns - 1, and turn a position into a cell with `i // columns` and `i % columns`. This is O(log(rows x columns)).
? And if rows and columns are sorted, but rows can overlap?
Start in the top right corner. Too large: go left. Too small: go down. O(rows + columns). Starting in the top left does not work, because both directions get larger there and you would not know where to go.
? Set the whole row and column to 0 wherever a cell is 0, with O(1) extra memory. How?
Use the first row and the first column as notes. First remember in two variables if they contain a 0 themselves. Then mark `m[r][0]` and `m[0][c]` for each 0 in the rest. Fill the inner cells from the marks, and only at the end clear the first row and column.
## Critical thinking
? Two loops add up the same matrix. One is 8 times slower. Where do you look first?
At the loop order. If the inner loop changes the row index of a row-major matrix, each step jumps by one full row and misses the cache. Swap the loops. If the algorithm needs both directions, use blocks. A profiler that shows cache misses confirms it.
? An interviewer gives you a grid and a question about "groups" or "distance". What do you say first?
"I see the grid as a graph. Each cell is a node, and there is an edge between free neighbours." Then choose: groups mean DFS or union-find, the smallest number of steps means BFS, different costs per cell mean Dijkstra. Ask if diagonal neighbours count. This is the most common trap.
? A recommendation system has 1 million users and 100,000 products. Do you store the matrix?
No. 100 billion cells of 4 bytes are 400 GB, and almost all are empty. Store only the real ratings in compressed rows. If you need predictions for all cells, store two thin matrices (one row of about 100 numbers per user and per product) and calculate a cell only when you need it.
? Can you transpose a matrix that is larger than memory?
Yes, in blocks. Read a square block that fits in memory, transpose it, and write it to its new place. Doing it cell by cell would cause one disk access per number, because either the reading or the writing goes against the storage order.
## FAQ
? What is the difference between a matrix and a 2D array?
"2D array" is the storage. "Matrix" is the mathematical object with operations such as multiplication. In interviews both words mean the same.
? Why do we write row first and then column?
It is a convention from mathematics. Note that pictures often use x (column) first. Mixing both is a common bug.
? How do I count the cells of all diagonals?
There are rows + columns - 1 diagonals in each direction.
? Do I need a "visited" matrix?
Often you can mark the cell itself, for example change '1' to '0'. Ask first if you may change the input.
=== text
title: Strings as a data structure
short: Strings
kind: Data structure
summary: An array of characters, usually one that cannot be changed.
viz: concat
use: Names, messages, codes and keys; Input that you must read, split or compare
avoid: You change single letters often: use a list of characters; You insert in the middle of a very long text: use a rope or a gap buffer
remember: Strings usually cannot be changed, so each change makes a copy; Collect the parts in a list and join them once; One visible letter can be several code points and many bytes
## Concept
### The operations
| Operation | Cost | Note |
|---|---|---|
| Read the letter at position i | O(1) | In UTF-8 only by *byte* position |
| Length | O(1) | Stored next to the data |
| Compare two strings | O(length) | Stops at the first difference |
| Join a and b | O(a + b) | Copies both |
| Take a part | O(length of the part) | Copies in Python and Java |
| Add letters n times with `+=` | O(n^2) in total | Use a list and `join` |
| Hash | O(length) | Python and Java remember the result |

Note the third line. "Look up a string in a hash map" is not really O(1). Hashing and comparing read the whole string: O(length).

### The four most common techniques
- **Count letters.** An array with 26 counters, or a map. Two words are anagrams if the counts are equal.
- **Two pointers.** From both ends for palindromes, or one for reading and one for writing.
- **Sliding window.** The longest or shortest part with some property.
- **A canonical form.** Give all similar strings the same key: sorted letters for anagrams, small letters without spaces for names.
## Under the hood
### Why strings cannot be changed
In Python, Java, C#, Go and JavaScript a string never changes. "Changing" creates a new one. This has large advantages: a string is a safe key in a hash map, many threads can read it without a lock, its hash can be stored, and equal strings can share memory (*interning*).

The price is copying. That is why each language has a builder: a list with `join` in Python, `StringBuilder` in Java, `strings.Builder` in Go. A builder is a dynamic array of characters, so adding is O(1) on average.

### Letters, code points and bytes
Unicode gives each character a number, the **code point**. An **encoding** says how to write this number as bytes.

| Text | Code points | Bytes in UTF-8 | Length in Java and JavaScript |
|---|---|---|---|
| a | 1 | 1 | 1 |
| é | 1 (or 2, as e + accent) | 2 (or 3) | 1 (or 2) |
| 中 | 1 | 3 | 1 |
| 😀 | 1 | 4 | 2 |

So "reverse this string" is a real question: if you reverse the code points, an accent can land on the wrong letter. And the same visible word can be stored in two ways. *Normalise* text before you compare it.

### Memory
Python stores each string with 1, 2 or 4 bytes per code point, depending on the largest one. One emoji in a long English text can make it 4 times larger. Java uses 1 byte per letter if all letters are Latin-1, and otherwise 2.

### Very long texts that change
An editor cannot copy a 100 MB file for each key you press. A **gap buffer** keeps free space at the cursor. A **rope** is a balanced tree with pieces of text in its leaves, so inserting costs O(log n). A **piece table** never changes the original text, and only lists which pieces to show.
## Correctness
**Why `+=` in a loop is quadratic.** The step number i copies the i - 1 letters that exist already. The total is 0 + 1 + 2 + ... + (n - 1) = n(n - 1) / 2. For 100,000 letters this is 5 billion copies. (CPython can sometimes avoid the copy if nobody else uses the string. Do not rely on it.)

**Why a builder is linear.** It doubles its block when it is full, so all copies together are fewer than 2n. The final `join` copies each letter once more. That is O(n).

**Why sorted letters find anagrams.** Two words are anagrams exactly if they have the same letters with the same counts. Sorting depends only on these counts, so the sorted forms are equal exactly for anagrams.
## Code
A string builder, reversing the words in place, and a palindrome check.
```python
class StringBuilder:
    def __init__(self):
        self.block, self.size, self.copies = [""] * 8, 0, 0

    def add(self, text):
        for ch in text:
            if self.size == len(self.block):
                self.copies += self.size             # moving to a block of double size
                self.block = self.block + [""] * len(self.block)
            self.block[self.size] = ch
            self.size += 1
        return self

    def build(self):
        return "".join(self.block[:self.size])


def reverse_words(text):
    """'the red car' becomes 'car red the', with O(1) extra memory on the list."""
    a = list(text)

    def flip(i, j):
        while i < j:
            a[i], a[j] = a[j], a[i]
            i, j = i + 1, j - 1

    flip(0, len(a) - 1)                              # everything backwards
    start = 0
    for i in range(len(a) + 1):
        if i == len(a) or a[i] == " ":               # each word back to normal
            flip(start, i - 1)
            start = i + 1
    return "".join(a)


def is_palindrome(text):
    """Ignores everything that is not a letter or a digit, and the size of letters."""
    i, j = 0, len(text) - 1
    while i < j:
        if not text[i].isalnum():
            i += 1
        elif not text[j].isalnum():
            j -= 1
        elif text[i].lower() != text[j].lower():
            return False
        else:
            i, j = i + 1, j - 1
    return True
```
## Problem
A computer stores only numbers. A string is the agreement that a row of numbers means letters, together with a set of operations: find, split, compare, join.

The second problem is safety. If a name is used as a key in a map, and another part of the program changes the name, the map breaks. A string that never changes makes this impossible.
## Why
| You could also use | When |
|---|---|
| List of characters or a byte array | You change many single letters |
| String builder | You build a long text from many parts |
| Whole numbers as ids | You compare the same few strings millions of times |
| Trie | You search many strings by their beginning |
| Rope or piece table | A very long text with changes in the middle |
## Pros and cons
+ Compact, and fast to read in order
+ Cannot be changed by accident, and is safe as a key and between threads
+ Every language has many tested functions for it
- Each change makes a copy
- Length, order and comparison depend on language and encoding
- As a key, it costs O(length) and not O(1)
## Worked example
**Reverse the words of "the red car" without a second list.**

| Step | Letters |
|---|---|
| Start | `the red car` |
| Reverse everything | `rac der eht` |
| Reverse the first word | `car der eht` |
| Reverse the second word | `car red eht` |
| Reverse the third word | `car red the` |

After the first step the words are in the right *order*, but each is written backwards. Reversing each word repairs this. Each letter moves twice: O(n) time and O(1) extra memory. Then ask: what about two spaces next to each other, or spaces at the end? The interviewer wants to hear this question.
## Questions
? How do you check if two strings are anagrams?
If the lengths differ, stop. Then count the letters of the first and subtract those of the second. All counts must be 0. That is O(n) time, with a small fixed array for the letters a to z, or a map for Unicode. Sorting both is shorter to write, but O(n log n).
? Why are strings immutable in Java and Python?
They can be shared, used as keys, and read by many threads without danger. The hash can be stored. In Java it also matters for security: a file name cannot change between the check and the use. The price is copying, so builders exist.
? How do you find the first letter that does not repeat?
Two passes. The first one counts each letter. The second walks through the string and returns the first letter with count 1. O(n) time. For a *stream*, keep a queue of letters that appeared once, and remove from its front when the front has repeated.
## Critical thinking
? A program that builds a report is fast for 1,000 rows and takes minutes for 200,000. What do you suspect?
A string that grows with `+=` in a loop. 200 times more rows give 40,000 times more copying. Collect the parts in a list and join at the end, or better, write each part directly to the file, so that the whole report is never in memory.
? "The user name may have at most 20 characters." What do you ask?
Characters as the user sees them, code points, or bytes? A flag emoji is one visible character, but two code points and 8 bytes in UTF-8. The database column may count bytes, the browser counts UTF-16 units, and the server code points. Choose one definition, check it on the server, and make the column large enough.
? You compare 50 million URLs again and again. How do you make it faster?
Give each different URL a number once, and compare numbers from then on. This is called interning or dictionary encoding. It saves memory too, because each URL is stored once. If exact comparison is needed only seldom, compare a 64-bit hash first and the text only when the hashes are equal.
? Why does a hash map with long string keys sometimes lose against a trie or a sorted array?
The map must read the whole key to calculate the hash, and read it again to compare. A trie stops at the first letter that does not fit. A sorted array of similar keys can skip the common beginning. The map wins for short keys and exact lookups.
## FAQ
? Is a string an array?
Inside, yes. In many languages it is a read-only array. In C it is an array that ends with a zero byte, so finding its length is O(n).
? Should I use a map or an array of 26 to count letters?
The array, if only a to z can appear. It is faster and simpler. Ask about the letters first.
? Substring or subsequence?
A *substring* is continuous. A *subsequence* may skip letters but keeps the order. "ace" is a subsequence of "abcde", but not a substring.
? Is comparing strings with `==` safe?
In Python, yes. In Java `==` compares addresses, so use `equals`.
=== dlist
title: Doubly linked lists
short: Doubly linked list
kind: Data structure
summary: A chain in which every node knows both neighbours, so any node can leave in O(1).
viz: dlist
use: You hold a node and must remove or move it at once; An order that changes all the time, as in an LRU cache
avoid: You mostly read or search: use an array; You only add and remove at the ends: a deque on an array is faster
remember: Removing a node that you hold is O(1); Two sentinel nodes remove all special cases; Change four links to insert, two to remove
## Concept
### The operations
| Operation | Doubly linked | Singly linked | Array |
|---|---|---|---|
| Add at the front | O(1) | O(1) | O(n) |
| Add at the end | O(1) | O(1) with a tail link | O(1) amortized |
| Remove the last item | O(1) | O(n) | O(1) |
| Remove a node that you hold | O(1) | O(n), because you need the one before | O(n) |
| Read item number i | O(n) | O(n) | O(1) |
| Walk backwards | Yes | No | Yes |

### Sentinels: the most useful trick
Without help, the first and the last node are special: they have no neighbour on one side, and every operation needs extra `if` lines. Put an empty node before the first and one after the last. These two never leave. Now each real node always has two neighbours, and all special cases disappear. Your code gets shorter and right at the same time.
## Under the hood
### The order of the changes
To insert N between A and B, first set the links **of N** (to A and to B). Then set the links of A and B. If you change A first, you may lose the way to B.

To remove N: `N.prev.next = N.next` and `N.next.prev = N.prev`. Only two links change. It is good practice to clear N's own links afterwards, so that removing it twice fails early.

### Links inside the object
A normal list creates one extra object per item. An **intrusive** list puts the two links directly inside the item. The Linux kernel does this everywhere. It saves one allocation and one memory access. And the item itself can leave the list without any search. One item can also be in several lists, with one pair of links for each.

### The cost of memory
Two links of 8 bytes for each item, plus what the allocator needs. For a 4-byte number this can be 32 bytes in C, and more than 60 in Python. The nodes also lie anywhere in memory, so walking through the list can cost one cache miss per node.

### Many threads
Removing one node changes both neighbours. If two threads remove neighbouring nodes at the same time without a lock, one change can be lost. This is why lock-free lists are usually *singly* linked, and caches use a lock, or collect many changes and apply them together.
## Correctness
**Invariant:** for each node N except the end sentinel, `N.next.prev` is N. For each node except the start sentinel, `N.prev.next` is N.

**Insert** sets N.prev = A, N.next = B, A.next = N, B.prev = N. All pairs that were touched, (A, N) and (N, B), fulfil the rule. **Remove** connects A and B in both directions, so (A, B) fulfils it. No other pair changes. So the rule holds after each operation.

With sentinels, A and B always exist. This is why no case is missing.
## Code
A list with two sentinels. It returns the node, so that you can remove it later.
```python
class DoublyLinkedList:
    class Node:
        __slots__ = ("value", "prev", "next")
        def __init__(self, value=None):
            self.value, self.prev, self.next = value, None, None

    def __init__(self):
        self.head, self.tail, self.size = self.Node(), self.Node(), 0
        self.head.next, self.tail.prev = self.tail, self.head

    def _link(self, node, before, after):
        node.prev, node.next = before, after         # first the new node
        before.next = after.prev = node              # then its neighbours
        self.size += 1
        return node

    def push_front(self, value):
        return self._link(self.Node(value), self.head, self.head.next)

    def push_back(self, value):
        return self._link(self.Node(value), self.tail.prev, self.tail)

    def remove(self, node):
        if node.next is None:
            raise ValueError("node is not in the list")
        node.prev.next, node.next.prev = node.next, node.prev
        node.prev = node.next = None
        self.size -= 1
        return node.value

    def move_to_front(self, node):
        self.remove(node)
        self._link(node, self.head, self.head.next)

    def __iter__(self):
        node = self.head.next
        while node is not self.tail:
            yield node.value
            node = node.next
```
## Problem
A cache holds 100,000 items in the order of their last use. Someone reads item number 60,000, so it must move to the front. In an array, 60,000 items move. In a singly linked list, you must first walk to the node *before* it. In a doubly linked list the item knows both neighbours, so it leaves and moves with six link changes.
## Why
| You need | Best choice |
|---|---|
| Remove or move a known item, O(1) | Doubly linked list |
| Only add and remove at both ends | Deque on an array: same cost, far fewer cache misses |
| Only a stack of free blocks | Singly linked list: half of the links |
| Sorted order with fast search | Balanced tree or skip list |
| Key lookup and order of use | Hash map **and** doubly linked list |
## Pros and cons
+ Removing or moving a node that you hold is O(1)
+ Works from both ends and in both directions
+ Nodes never move in memory, so their addresses stay valid
- Finding an item is O(n)
- Two links per item, and slow walking because of cache misses
- Easy to break: one forgotten link gives a bug that shows much later
## Worked example
**The list is A, B, C, D. Move C to the front.**

| Step | Links that change | List |
|---|---|---|
| Start | | A B C D |
| B.next = D | C is skipped forwards | A B D (C still points to both) |
| D.prev = B | C is skipped backwards | A B D |
| C.prev = head, C.next = A | C looks at its new neighbours | A B D |
| head.next = C, A.prev = C | The neighbours look at C | C A B D |

Six links changed, for a list of 4 or of 4 million nodes. D did not move, and nobody had to search.
## Questions
? Why does an LRU cache need a doubly linked list and not a singly linked one?
When a key is used, its node must leave the middle of the list. For this you must change the node before it. A doubly linked node knows it. In a singly linked list you would walk from the start: O(n). (There is a trick: let the hash map store the node *before* the key's node. It works, but the map must be corrected after each move.)
? How do you delete a node from a singly linked list if you have only this node?
Copy the value of the next node into it, and remove the next node. This looks like O(1) deletion. But it does not work for the last node, and other parts of the program that remember the next node now point to a dead one.
? How do you flatten a list in which nodes can have a child list?
Walk with a stack, or join in place: when a node has a child, find the end of the child list, connect that end with the next node, and connect the node with the child. Set both directions, and clear the child link. Each node is visited at most twice: O(n).
## Critical thinking
? Your LRU cache is slow with 32 threads, although each operation is O(1). Why?
Each *read* moves a node, and so it writes to the shared list and needs the lock. All 32 threads wait for one lock. Choices: divide the cache into 32 parts with their own locks, record the reads in a buffer and apply them in groups (Caffeine does this), or use an approximation such as CLOCK, where a read only sets one bit.
? Python's `OrderedDict` has a doubly linked list, but `dict` keeps insertion order without one. When do you need `OrderedDict`?
When you must move an existing key to one end in O(1): `move_to_end`. With a plain `dict` you delete and insert again, which also works. But removing the *oldest* key again and again can be slow in a `dict`, because it must skip deleted places at the beginning.
? An interviewer says: "Linked lists are good for inserting in the middle." Do you agree?
Only if you already hold the place. Otherwise you first walk there in O(n), with a cache miss for each node. An array also needs O(n) to move the items, but it moves them in one fast block. For small and medium sizes the array usually wins. The honest answer: lists are good when another structure gives you the node.
? How would you find a broken link in a large program?
Write a check that walks forward and tests `node.next.prev is node` for each node, and compares the count with the stored size. Call it after each operation in tests with random operations against a simple model. The bug is then found at the operation that causes it, and not much later.
## FAQ
? What is a circular doubly linked list?
The last node points to the first. With one sentinel in the circle you get the same advantage as with two sentinels.
? Does Java's `LinkedList` make sense?
Seldom. `ArrayDeque` is faster at both ends, and `ArrayList` is faster for reading. Its own class does not even give you the nodes.
? What is an XOR linked list?
It stores `prev XOR next` in one field to save memory. It is a nice puzzle, but it does not work with garbage collection and is hard to debug.
? Can I do binary search in a linked list?
Not usefully. You cannot jump to the middle. The structure that adds jumps is the skip list.
=== deque
title: Deques (double-ended queues)
short: Deque
kind: Data structure
summary: Add and remove at both ends in O(1). It is a stack and a queue in one.
viz: deque
use: Sliding windows; Work that can be added at the front or at the back; A stack or a queue in daily code
avoid: You insert or delete in the middle; You need the most urgent item: use a heap
remember: All four end operations are O(1); In Java use ArrayDeque, in Python collections.deque; Say "deck", not "de-queue"
## Concept
### The operations
| Operation | Cost | Python | Java |
|---|---|---|---|
| Add at the back | O(1) | `d.append(x)` | `d.addLast(x)` |
| Add at the front | O(1) | `d.appendleft(x)` | `d.addFirst(x)` |
| Remove from the back | O(1) | `d.pop()` | `d.pollLast()` |
| Remove from the front | O(1) | `d.popleft()` | `d.pollFirst()` |
| Look at an end | O(1) | `d[0]`, `d[-1]` | `d.peekFirst()`, `d.peekLast()` |
| Read in the middle | depends | `d[i]` is O(n) | not offered |

### One structure, three uses
- Only `append` and `pop`: it is a **stack**.
- Only `append` and `popleft`: it is a **queue**.
- Both ends: sliding windows, undo with a limit, work stealing, 0-1 BFS.

### 0-1 BFS
A graph has only roads that cost 0 or 1. Plain BFS is wrong here, and Dijkstra needs a heap. With a deque: after a road of cost 0, put the next place at the **front**, and after a road of cost 1 at the **back**. The deque stays sorted by distance by itself, so the cost is O(nodes + edges).
## Under the hood
### Three ways to build it
**Ring buffer.** One array and a front position that can go round in both directions. Java's `ArrayDeque` does this. Reading item i is O(1). When it is full, it doubles.

**Linked blocks.** Python's `deque` is a doubly linked list of blocks with 64 places each. No copying is ever needed when it grows. The ends are O(1), but reading in the middle must walk through the blocks: O(n).

**A map of blocks.** C++'s `std::deque` keeps an array of addresses of blocks. Item i is found with two steps: which block, and which place in it. So reading in the middle is O(1).

This is a real difference between languages. A loop with `d[i]` over a Python deque is O(n^2) in the worst case.

### A size limit for free
`deque(maxlen=100)` in Python keeps the last 100 items. If a new one arrives, the oldest falls out at the other end. That is a complete "last 100 log lines" in one line of code.

### Work stealing
In thread pools (Java's fork/join, Go's scheduler), each worker has its own deque. The worker takes its *newest* task from one end, because its data is still in the cache. An idle worker steals the *oldest* task from the other end, which is usually a large piece. The two ends seldom meet, so almost no locking is needed.
## Correctness
**A deque from two stacks.** Stack F holds the front part with the first item on top. Stack B holds the back part with the last item on top. The order of the deque is: F from top to bottom, then B from bottom to top.

If you remove from the front and F is empty, move the lower **half** of B to F. The order stays the same, because the lowest items of B are the first ones.

**Cost.** Let the difference of the two sizes be the saved "credit". Each normal operation changes the difference by at most 1. A move happens when one stack is empty and the other has k items: the credit is k. Afterwards the difference is at most 1. The move costs about k steps, and about k credits are used up. So all operations are O(1) amortized. If you moved *all* items and not half, alternating removals at both ends would move everything each time.
## Code
A deque from two stacks, and the shortest path with costs 0 and 1.
```python
class TwoStackDeque:
    def __init__(self):
        self.front, self.back = [], []       # the ends are at the end of each list
        self.moved = 0

    def __len__(self):
        return len(self.front) + len(self.back)

    def push_front(self, x):
        self.front.append(x)

    def push_back(self, x):
        self.back.append(x)

    def _share(self, empty, full):
        half = (len(full) + 1) // 2          # the far half goes to the other side
        empty.extend(reversed(full[:half]))
        self.moved += len(full)
        del full[:half]

    def pop_front(self):
        if not self.front:
            self._share(self.front, self.back)
        return self.front.pop()              # IndexError if the deque is empty

    def pop_back(self):
        if not self.back:
            self._share(self.back, self.front)
        return self.back.pop()


def zero_one_bfs(graph, start):
    """graph[a] is a list of (b, cost) with cost 0 or 1."""
    from collections import deque
    dist, d = {start: 0}, deque([start])
    done = set()
    while d:
        a = d.popleft()
        if a in done:
            continue
        done.add(a)
        for b, cost in graph.get(a, ()):
            if dist[a] + cost < dist.get(b, float("inf")):
                dist[b] = dist[a] + cost
                (d.append if cost else d.appendleft)(b)
    return dist
```
## Problem
A stack is open at one end only. A queue lets you add at one end and remove at the other. Some tasks need more. In a sliding window, old items leave at the front, and useless items leave at the back. An undo history adds at the back, removes at the back, and drops the oldest item at the front when it is too long.

A plain array is fast at the back, but removing at the front moves everything.
## Why
| You could also use | Difference |
|---|---|
| Dynamic array | O(1) only at the back. Better if you read in the middle |
| Doubly linked list | Also O(1) at both ends, but slower and with more memory. Needed if you remove in the middle |
| Heap | Gives the smallest item, not the oldest or newest |
| Two separate structures | More code, and the order between them is lost |
## Pros and cons
+ O(1) at both ends
+ Replaces both stack and queue, so you learn one interface
+ Fast in practice, because the items lie in blocks
- Inserting or deleting in the middle is O(n)
- Reading in the middle is O(n) in Python
- It is easy to use the wrong end, and the program still runs
## Worked example
**The largest value in each window of 3, for `[4, 2, 1, 5, 3]`.** The deque holds positions. Their values fall from front to back.

| Read | Remove at the back | Remove at the front | Deque (values) | Largest |
|---|---|---|---|---|
| 4 | | | 4 | |
| 2 | | | 4 2 | |
| 1 | | | 4 2 1 | 4 |
| 5 | 1, 2, 4 (all smaller) | | 5 | 5 |
| 3 | | | 5 3 | 5 |

Both ends are used: small values leave at the back because a newer and larger one makes them useless. Old values leave at the front. Each position enters once and leaves once, so the total is O(n).
## Questions
? How do you build a queue from two stacks, and a deque from two stacks?
Queue: push on the first stack. To remove, if the second is empty, turn the whole first stack over into it. Each item moves once, so it is O(1) amortized. For a deque, move only *half*. Otherwise removals that change between front and back move everything each time.
? Why does Java recommend `ArrayDeque` and not `Stack` or `LinkedList`?
`Stack` is old, and every call takes a lock. It also lets you insert in the middle, which breaks the idea of a stack. `LinkedList` creates one object per item and causes cache misses. `ArrayDeque` is a ring in one array: no lock, no extra objects.
? How do you keep the average of the last 1,000 values of a stream?
A deque with the values, and a running sum. Add the new value at the back and to the sum. If there are more than 1,000, remove one at the front and subtract it. O(1) per value. With decimal numbers, small rounding errors collect over time, so calculate the sum again now and then.
## Critical thinking
? A colleague uses a Python deque and reads `d[len(d) // 2]` in a loop. It is slow. Why?
Python's deque is a chain of blocks. The middle is the most distant place from both ends, so each read walks through half of the blocks: O(n). Use a list or a ring buffer if you need both ends and access by position.
? Why does an idle worker steal from the *old* end of another worker's deque?
Two reasons. Old tasks are usually larger, because big tasks divide into smaller ones over time. So one theft gives work for a long time. And the owner works at the new end, so the two seldom touch the same item. Only when one task is left must they agree, with one compare-and-swap.
? Can you support "largest item" for a deque with O(1) at both ends?
Yes. Build the deque from two stacks, where each entry also stores the largest value below it. The largest of the whole deque is the larger of the two top notes. When half of a stack moves, calculate the notes again for both parts. It stays O(1) amortized.
? When would you *not* limit the size of a deque?
When losing or refusing an item is worse than high memory, and the producer has a natural limit, for example a file of known size. In a service that receives requests, always set a limit: without one, a slow consumer becomes a crash.
## FAQ
? How do you pronounce it?
Like "deck". "Dequeue" with an e at the end is the verb: to remove from a queue.
? Deque or queue: which should I use for BFS?
In Python, `collections.deque` with `append` and `popleft`. `queue.Queue` is for threads and is slower.
? Is it safe to change a deque while looping over it?
No. Python raises an error. Loop over a copy, or use `while d:` with `popleft`.
? What is a monotonic deque?
A deque in which the values always rise or always fall. It finds the minimum or maximum of a sliding window.
=== treemap
title: Sorted maps and sorted sets (TreeMap, TreeSet)
short: TreeMap, sorted set
kind: Data structure
summary: A map that keeps its keys in order, so it can answer "what is next?" and "what is between?".
viz: floor
use: The next or the previous key; All keys in a range; The smallest and largest key, while the data changes
avoid: You only look up exact keys: a hash map is faster; The data never changes: use a sorted array
remember: Floor = largest key that is not above; Ceiling = smallest key that is not below; Everything is O(log n)
take: trees:0
## Concept
### The operations
| Question | Name in Java | Cost |
|---|---|---|
| Value for a key | `get(k)` | O(log n) |
| Add or change | `put(k, v)` | O(log n) |
| Remove | `remove(k)` | O(log n) |
| Largest key **not above** k | `floorKey(k)` | O(log n) |
| Largest key **below** k | `lowerKey(k)` | O(log n) |
| Smallest key **not below** k | `ceilingKey(k)` | O(log n) |
| Smallest key **above** k | `higherKey(k)` | O(log n) |
| Smallest and largest key | `firstKey()`, `lastKey()` | O(log n) |
| All keys from a to b | `subMap(a, b)` | O(log n + results) |

A **sorted set** (`TreeSet`) is the same without values.

### Names in different languages
`TreeMap` and `TreeSet` in Java, `std::map` and `std::set` in C++, `BTreeMap` in Rust, `SortedDictionary` in C#. **Python has none in its standard library.** Use `bisect` on a sorted list, or the package `sortedcontainers`. In an interview, say this and ask if you may use it.
## Under the hood
### What is inside
Java and C++ use a red-black tree. Rust uses a B-tree in memory, with up to 11 keys per node, because fewer jumps through memory are faster. Redis uses a skip list. Python's `sortedcontainers` uses a list of sorted lists with about 1,000 items each: inserting moves a short block, and this is very fast in practice.

### How floor works in a tree
Walk down from the root and remember the best key so far. If the key of the node is not above k, it is a candidate: remember it, and go **right** to look for a larger one. If it is above k, go **left**. At the end, the last candidate is the answer. It is one walk from top to bottom.

### Finding a rank
"How many keys are smaller than k?" is not possible in O(log n) with the standard TreeMap. Each node would have to store the size of its subtree (*order-statistic tree*). C++ has an extension for it, and `sortedcontainers` offers it with `bisect`. With small whole numbers, a Fenwick tree is simpler.

### Equal keys
A sorted map holds each key once. If you need the same key several times, use a map from key to count or to a list, or make the key unique: `(price, order number)`. The second form also gives a clear order among equal prices.
## Correctness
**Floor in a sorted array:** let i be the number of keys that are not above k. Binary search finds it in O(log n), because the answers to "is this key above k?" are first all no and then all yes. If i is 0, no key fits. Otherwise the answer is at position i - 1: it is not above k, and the next one is.

**Booking without overlap.** All stored bookings are free of overlap and sorted by start. A new booking [s, e) can only collide with the last one that starts before e. Any earlier one ends before that one starts. So **one** check is enough: find the last booking with start < e, and test if its end is after s.
## Code
The interface of a sorted map on two arrays, and a calendar that uses it. Searching is O(log n). Inserting moves items, which is O(n) but very fast for up to about 10,000 keys. A tree makes it O(log n).
```python
from bisect import bisect_left, bisect_right


class SortedMap:
    def __init__(self):
        self.keys, self.values = [], []

    def put(self, key, value):
        i = bisect_left(self.keys, key)
        if i < len(self.keys) and self.keys[i] == key:
            self.values[i] = value
        else:
            self.keys.insert(i, key)
            self.values.insert(i, value)

    def remove(self, key):
        i = bisect_left(self.keys, key)
        if i == len(self.keys) or self.keys[i] != key:
            return False
        del self.keys[i], self.values[i]
        return True

    def _item(self, i):
        return (self.keys[i], self.values[i]) if 0 <= i < len(self.keys) else None

    def floor(self, key):                    # largest key that is not above
        return self._item(bisect_right(self.keys, key) - 1)

    def lower(self, key):                    # largest key below
        return self._item(bisect_left(self.keys, key) - 1)

    def ceiling(self, key):                  # smallest key that is not below
        return self._item(bisect_left(self.keys, key))

    def between(self, low, high):            # low <= key < high
        i, j = bisect_left(self.keys, low), bisect_left(self.keys, high)
        return list(zip(self.keys[i:j], self.values[i:j]))


class Calendar:
    def __init__(self):
        self.by_start = SortedMap()

    def book(self, start, end):
        """Books [start, end) and returns True, if the time is free."""
        last = self.by_start.lower(end)
        if last and last[1] > start:
            return False
        self.by_start.put(start, end)
        return True
```
## Problem
A hash map knows the price for "exactly 10:30:00". But the last price was stored at 10:29:57. You want the *last known* price, not an exact key. A hash map would have to look at all its keys.

A sorted array finds it quickly, but new prices arrive all the time, and inserting is O(n). A sorted map does both in O(log n).
## Why
| | Hash map | Sorted map | Sorted array |
|---|---|---|---|
| Exact key | O(1) | O(log n) | O(log n) |
| Next, previous, range | O(n) | O(log n) | O(log n) |
| Insert | O(1) | O(log n) | O(n) |
| Memory per entry | Medium | High (links) | Low |
| Worst case | O(n) | O(log n), guaranteed | O(log n) to search |

For 1 million keys, a sorted map needs about 20 steps with several cache misses. A hash map is typically 5 to 10 times faster for exact lookups. So use the sorted map only if you *need* the order.
## Pros and cons
+ Finds neighbours, ranges, smallest and largest
+ Always sorted when you loop over it
+ O(log n) is guaranteed, with no slow resizing
- Slower than a hash map for exact keys
- Keys must be comparable, and always in the same way
- Not in Python's standard library
## Worked example
**A calendar has the bookings 9 to 10, 11 to 12 and 14 to 15. Which new ones fit?**

| New booking | Last start before its end | Ends at | Result |
|---|---|---|---|
| 12 to 13 | 11 | 12 | 12 is not after 12: free. Book it |
| 13 to 15 | 14 | 15 | 15 is after 13: refused |
| 10 to 11 | 9 | 10 | 10 is not after 10: free. Book it |
| 8 to 16 | 14 | 15 | 15 is after 8: refused |

Each answer needs one search, and not a comparison with every booking. For a hotel with 1 million bookings this is about 20 steps.
## Questions
? You must store (time, value) for many keys and answer "what was the value of this key at time t?" How?
A hash map from the key to a sorted list of times and values. For a question, find the largest time that is not above t. If times always arrive in order, a plain array with binary search is enough, because you only add at the end: O(1) to write and O(log n) to read. Use a TreeMap only if times can arrive late.
? How do you build an order book for a stock exchange?
Two sorted maps, one for buyers and one for sellers, from price to a queue of orders. The best price is the first or the last key. Orders with the same price are served in the order of arrival. A hash map from order id to its node allows cancelling at once.
? How can you find the closest value to x in a set that changes?
Take floor(x) and ceiling(x), and compare the two distances. Only these two can be the closest. O(log n).
## Critical thinking
? A TreeMap with your own class as key loses entries. What is wrong?
The comparison is not consistent. Perhaps it returns 0 for two different objects, for example because it compares only the price. Then the map treats them as the same key, and one replaces the other. Or the field that is compared was changed while the object was in the map, so searches go down the wrong side. Compare all fields that make the key unique, and never change them.
? When do you replace a TreeMap by something else at scale?
When the data must survive a restart or is larger than memory, a database index (B-tree) does the same job. When many threads write, use a concurrent skip list (`ConcurrentSkipListMap`), because rotations in a tree touch many nodes. When data arrives in time order and is only added, a plain array is smaller and faster.
? You need the 100 largest scores and also "what is the rank of this player?". Heap or sorted map?
A heap gives the largest ones, but not a rank, and not the neighbours. A standard TreeMap gives neighbours, but the rank only by counting. You need subtree sizes: an order-statistic tree, a skip list with distances (Redis sorted sets), or a Fenwick tree over the scores if they are small numbers.
? Is O(log n) against O(1) a real difference?
For one user request, no: 1 microsecond against 0.1. In a loop with 100 million lookups, yes. Also think of the worst case: a hash map stops for a moment when it resizes, and a tree never does. For strict response times the tree can be the better choice.
## FAQ
? What is the difference between floor and lower?
If the key itself exists, `floor` returns it, and `lower` returns the one before it.
? Can I loop and delete at the same time?
In Java only through the iterator's `remove`. In C++ `erase` returns the next position.
? TreeMap or PriorityQueue?
If you only need the smallest item, use the priority queue: it is simpler and faster. If you must also remove or find any other item, use the TreeMap.
? Why does Python not have one?
Lists with `bisect` are enough for many cases, and good packages exist.
=== bitset
title: Bitsets (bit arrays)
short: Bitset
kind: Data structure
summary: A set of small whole numbers with one bit for each possible number.
viz: bitset
use: Sets of small whole numbers, such as ids; Marking visited nodes or used seats; Combining large groups quickly with AND, OR and NOT
avoid: The numbers can be very large and only few are used; The items are not whole numbers: use a hash set
remember: Word = i / 64, bit = i % 64; One operation handles 64 items; Memory depends on the largest number, not on how many
## Concept
### The operations
| Operation | How | Cost |
|---|---|---|
| Add i | `words[i // 64] \|= 1 << (i % 64)` | O(1) |
| Remove i | `words[i // 64] &= ~(1 << (i % 64))` | O(1) |
| Contains i | `words[i // 64] >> (i % 64) & 1` | O(1) |
| Common items | AND, word by word | O(size / 64) |
| All items of both | OR, word by word | O(size / 64) |
| Only in the first | a AND NOT b | O(size / 64) |
| Count | Count the ones in each word | O(size / 64) |

"Size" is the largest possible number, and not the number of items.

### Compared with a hash set
| 1 million numbers out of 0 to 10 million | Memory | Contains |
|---|---|---|
| Hash set | about 40 to 70 MB in Python | O(1), often a cache miss |
| Sorted array of 4-byte numbers | 4 MB | about 20 steps |
| Bitset | 1.25 MB | O(1), no hash |

### Names
`BitSet` in Java, `std::bitset` (fixed size) and `vector<bool>` in C++, `BitArray` in C#. In Python a plain whole number works as a bitset of any size, because Python numbers have no limit.
## Under the hood
### Why it is so fast
There is no hash, no collision and no link. A 64-bit processor combines 64 items with one instruction. With vector instructions it is 256 or 512 items. Counting ones is one instruction as well (`popcount`). Two sets over 10 million possible numbers are combined with about 156,000 steps, often in less than 100 microseconds.

### Walk through the items
Do not test each bit. Take the lowest 1 with `w & -w`, find its position, and remove it with `w &= w - 1`. The cost depends on the number of *items* plus the number of words.

### Compressed bitsets
If only 100 numbers out of 4 billion are used, a plain bitset needs 512 MB for almost nothing. **Roaring bitmaps** solve this. They cut the range into parts of 65,536 numbers. A part with up to 4,096 items is stored as a sorted array, a fuller one as a bitset, and long runs as "from, to". Each part uses the smaller form. Lucene, Spark and many analytic databases use this.

### Bitmap index
A database stores one bitset per value: one for "country = India", one for "plan = premium". The question "premium users in India who are not active" becomes AND and AND NOT over three bitsets. This is excellent for columns with few different values and for reading. It is bad when many transactions change rows, because one compressed part covers many rows.
## Correctness
Each number i has exactly one place: word `i // 64` and bit `i % 64`. Two different numbers never share a place, because i can be calculated back as `64 x word + bit`. So there are no collisions, and no wrong answers as in a Bloom filter.

**AND gives the common items:** bit i of the result is 1 exactly if it is 1 in both words, so exactly if i is in both sets. The same argument holds for OR and AND NOT.

**`w & (w - 1)` removes the lowest 1:** subtracting 1 changes the lowest 1 to 0 and all zeros below it to 1. Everything above stays. AND keeps only what is the same above, and clears the rest.
## Code
A bitset with words of 64 bits.
```python
class Bitset:
    def __init__(self, limit, items=()):
        self.limit = limit
        self.words = [0] * ((limit + 63) // 64)
        for i in items:
            self.add(i)

    def _check(self, i):
        if not 0 <= i < self.limit:
            raise IndexError(i)

    def add(self, i):
        self._check(i)
        self.words[i >> 6] |= 1 << (i & 63)

    def remove(self, i):
        self._check(i)
        self.words[i >> 6] &= ~(1 << (i & 63))

    def __contains__(self, i):
        return 0 <= i < self.limit and self.words[i >> 6] >> (i & 63) & 1 == 1

    def _combine(self, other, op):
        assert self.limit == other.limit
        out = Bitset(self.limit)
        out.words = [op(a, b) for a, b in zip(self.words, other.words)]
        return out

    def __and__(self, other):
        return self._combine(other, lambda a, b: a & b)

    def __or__(self, other):
        return self._combine(other, lambda a, b: a | b)

    def __sub__(self, other):
        return self._combine(other, lambda a, b: a & ~b)

    def __len__(self):
        return sum(bin(w).count("1") for w in self.words)

    def __iter__(self):
        for n, w in enumerate(self.words):
            while w:
                low = w & -w                 # the lowest 1
                yield 64 * n + low.bit_length() - 1
                w ^= low
```
## Problem
A website has 100 million users with ids from 0 to 100 million. Who visited today? A hash set with all of them needs several gigabytes. "Who visited today **and** yesterday, but not the day before?" needs millions of hash lookups.

A bitset for one day needs 12.5 MB. The question needs two operations per word, about 3 million steps in total.
## Why
| Situation | Best choice |
|---|---|
| Whole numbers, small range, many used | Bitset |
| Whole numbers, huge range, few used | Hash set or sorted array |
| Whole numbers, huge range, mixed | Roaring bitmap |
| Strings or objects | Hash set, or give each a number first |
| A small error is fine | Bloom filter |
| At most 64 items | One single number |
## Pros and cons
+ One bit per possible item
+ Very fast to combine and count
+ No collisions, and always sorted
- Memory depends on the largest number
- Only for whole numbers from 0 up
- Changing neighbouring bits from several threads needs atomic operations, because they share one word
## Worked example
**Which users came on both days?** Monday: users 1, 3 and 4. Tuesday: users 3, 4 and 6. Position 0 is on the right.

| | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 | Number |
|---|---|---|---|---|---|---|---|---|---|
| Monday | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 26 |
| Tuesday | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 88 |
| AND (both) | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 24 |
| OR (at least one) | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 90 |

26 & 88 = 24, and 24 = 16 + 8 stands for the users 4 and 3. One instruction compared 8 users at once. With 64 bits it would be 64 users for the same price.
## Questions
? You have 4 billion whole numbers of 32 bits in a file, and 1 GB of memory. Find a number that is not in the file.
A bitset for all 2^32 numbers needs 512 MB. Read the file once, set the bits, and look for the first 0. With only 10 MB of memory, read the file twice: first count how many numbers fall in each block of 65,536. A block with fewer than 65,536 numbers must have a gap. Then make a bitset only for this block.
? Sort 1 million different numbers below 10 million with very little memory.
Set one bit for each number, and then read the bits in order: 1.25 MB, O(n + range). It works only because no number appears twice. If numbers can appear up to 3 times, use 2 bits for each.
? How does a bitset speed up the subset sum problem?
Let bit s mean "the sum s is possible". For each item with weight w: `possible |= possible << w`. One shift handles 64 sums at once, so O(n x target) becomes O(n x target / 64).
## Critical thinking
? User ids are random 64-bit numbers. Can you still use bitsets?
Not directly: 2^64 bits are impossible. Give each user a small number at the first visit, and store the translation in a hash map or in the database. From then on, all sets use small numbers. The price is one lookup at the border of the system, and the table must be kept for ever.
? Two threads set different bits and one bit is lost. How is that possible?
Both bits are in the same word. Setting a bit means: read the word, change it, write it back. If both threads read the old word, the second write deletes the first change. Use an atomic OR, or give each thread its own bitset and combine them at the end.
? A bitmap index makes your reports 100 times faster. Why not use it for every column?
A column with a different value in each row, such as an e-mail address, would need one bitmap per row. And each change of a row must update compressed bitmaps that cover thousands of other rows, so writers block each other. Bitmap indexes are for columns with few values and for data that is loaded in large groups.
? Bitset or Bloom filter?
A bitset is exact, but it needs one bit for each *possible* number. A Bloom filter needs about 10 bits for each *stored* item, of any kind, and is sometimes wrong. For 1,000 URLs out of infinitely many, only the Bloom filter works. For 50 million of 100 million ids, the bitset is smaller *and* exact.
## FAQ
? Why 64 and not 8 bits per word?
The processor calculates with 64 bits at once, so larger words mean fewer steps.
? Is `vector<bool>` in C++ a bitset?
Yes, it packs bits. But you cannot take the address of an item, which surprises many people.
? Can I store negative numbers?
Add a fixed value first, so that the smallest number becomes 0.
? How do I count the ones without a special instruction?
Repeat `w &= w - 1` until w is 0 and count the rounds.
=== itree
title: Interval trees
short: Interval tree
kind: Data structure
summary: Stores ranges with a start and an end, and finds all that overlap a given range.
viz: itree
use: Calendars: which meetings overlap this one?; Which rules, prices or sessions are valid at this moment?; Data that changes, with many questions
avoid: All ranges are known, and you need one pass: sort and sweep; Stored ranges never overlap: a sorted map is enough
remember: Search tree by start, plus the largest end in each subtree; Two ranges overlap if each starts before the other ends; If the largest end is too early, skip the whole side
## Concept
### When do two ranges overlap?
There are many ways in which two ranges can lie: left, right, inside, around. Do not list them. Ask when they do **not** overlap: when one ends before the other starts. So they overlap exactly if

`a.start <= b.end` and `b.start <= a.end`

This is for ranges that include both ends. For `[start, end)`, use `<` in place of `<=`. Then a meeting from 9 to 10 and one from 10 to 11 do not collide.

### The structure
It is a balanced search tree, sorted by **start**. Each node also stores one additional number: the **largest end** in its whole subtree. This one number lets you skip large parts of the tree.

### The operations
| Operation | Cost |
|---|---|
| Insert or remove a range | O(log n) |
| Is there any overlap? | O(log n) |
| Find all overlaps | O(log n + k) in good cases, and at most O(k log n), for k results |
| Build from a list | O(n log n) |
## Under the hood
### Two different trees with one name
**The augmented tree** (described here and in the textbook of Cormen and others) takes a normal balanced tree and adds the largest end. It is easy to build on an existing red-black tree, and it changes easily.

**The centred interval tree** takes the middle point of all values. Ranges that contain it stay at the root, sorted once by start and once by end. The others go left or right. It answers "which ranges contain this *point*?" in O(log n + k), but is harder to change.

### Keep the extra number correct
After an insert, delete or rotation, calculate the number again from below: `max(own end, max of left, max of right)`. Because it depends only on the node and its two children, a rotation can repair it in O(1). This is true for each value that can be calculated from the children: size, sum, minimum, maximum. This technique is called *augmenting* a tree.

### In real systems
Linux keeps such a tree to find all places where a piece of a file is used in memory. PostgreSQL offers range types with a GiST index, and even a rule "no two rows may overlap" (*exclusion constraint*). For booking systems, this is the safest solution, because it also holds when two users press the button at the same time.
## Correctness
**Skipping the left side is safe.** If the largest end in the left subtree is smaller than the start of the question, each range there ends too early. None can overlap.

**Skipping the right side is safe.** All ranges on the right start at or after the start of this node. If this node starts after the *end* of the question, all of them do too.

**Finding one overlap needs only one path.** Suppose the largest end on the left is not too early. Then go left, and never come back. If there is an overlap on the left, we find it. If there is none: some range L on the left ends late enough, and still does not overlap, so L starts after the question ends. All ranges on the right start even later. So there is none on the right either.
## Code
A fixed interval tree in arrays, built from a sorted list. The middle of each part is the root of that part.
```python
class IntervalTree:
    def __init__(self, ranges):
        self.ranges = sorted(ranges)         # by start, both ends are included
        self.top = [None] * len(self.ranges)
        self._build(0, len(self.ranges))
        self.visited = 0

    def _build(self, lo, hi):
        if lo >= hi:
            return float("-inf")
        mid = (lo + hi) // 2
        self.top[mid] = max(self.ranges[mid][1],
                            self._build(lo, mid), self._build(mid + 1, hi))
        return self.top[mid]

    def overlaps(self, start, end):
        """All stored ranges that share at least one point with [start, end]."""
        out, stack = [], [(0, len(self.ranges))]
        while stack:
            lo, hi = stack.pop()
            if lo >= hi:
                continue
            mid = (lo + hi) // 2
            self.visited += 1
            if self.top[mid] < start:        # everything here ends too early
                continue
            a, b = self.ranges[mid]
            if a <= end:                     # the right side may still start in time
                stack.append((mid + 1, hi))
                if b >= start:
                    out.append((a, b))
            stack.append((lo, mid))
        return sorted(out)
```
## Problem
A hospital has 200,000 shifts, each with a start and an end. "Who was on duty between 14:00 and 14:30 on 3 May?" If you sort by start, you find all shifts that *start* in this time. But a shift that began at 6:00 and lasted 12 hours is missed. If you sort by end, you miss others.

A range has two numbers, and a normal search tree sorts by only one. The extra number per subtree solves this.
## Why
| You could also use | When it is better |
|---|---|
| Sort and sweep over all events | Everything is known, and you need one pass (fewest rooms) |
| Sorted map by start | The stored ranges never overlap each other (one room) |
| Segment tree | You need a *sum or count* per position, not the ranges themselves |
| Difference array | Only the number of open ranges per position, small coordinates |
| Database with range index | The data must be stored and protected against parallel bookings |
## Pros and cons
+ Finds overlaps without looking at all ranges
+ Changes in O(log n), if built on a balanced tree
+ The idea (one extra number per subtree) works for many other questions
- Not in most standard libraries
- Many results still cost time: k results need at least k steps
- Easy to be wrong at the borders: do ranges that only touch overlap?
## Worked example
**Ranges: 1-4, 3-9, 6-7, 10-14, 12-13. Which overlap 8 to 11?** The root is the middle one, 6-7.

| Node | Largest end below | Decision |
|---|---|---|
| 6-7 | 14 | 14 is not before 8, so look. 7 is before 8: no overlap. Check both sides |
| 3-9 (left) | 9 | 9 is not before 8, so look. 3 <= 11 and 9 >= 8: **overlap** |
| 1-4 | 4 | 4 is before 8: skip it, and everything below it |
| 12-13 (right) | 14 | 12 is after 11: no, and nothing to its right can fit. Go left |
| 10-14 | 14 | 10 <= 11 and 14 >= 8: **overlap** |

The result is 3-9 and 10-14. If the question were 15 to 20, the first look at the root (largest end 14) would end the search at once.
## Questions
? How do you check if a person can attend all meetings?
Sort by start and compare neighbours: if a meeting starts before the one before it ends, no. O(n log n). You do not need a tree, because the question comes only once.
? And if new meetings arrive all the time?
If overlaps are not allowed, a sorted map is enough: check the neighbour before the end of the new meeting. If overlaps are allowed and you must list them, use an interval tree.
? What is the largest number of meetings at the same time?
Turn each meeting into two events: +1 at the start and -1 at the end. Sort them, and at equal times take the ends first. Walk through and remember the largest running total. For changing data, keep these events in a sorted map, or use a segment tree.
## Critical thinking
? Two users book the same room at the same moment. Your interval tree says "free" for both. What now?
The check and the insert are two steps, so both can pass the check before one inserts. The tree is not the problem. Make both steps one: a lock per room, a transaction with the right isolation, or a constraint in the database that forbids overlaps. The database rule is best, because it holds for each program that writes to it.
? A few ranges are extremely long (some users never log out). What happens to your tree?
Many subtrees now have a very large "largest end", so the search can skip almost nothing on the left side. It still finds the right answers, but visits more nodes. Move the few very long ranges to a separate list that you always check, or close sessions after a day.
? You need all active prices for 10 million products at one point in time. Interval tree?
Prices of *one* product do not overlap. So per product a sorted list by start and a binary search is enough. One huge interval tree over all products would return 10 million results from one search. Choose the structure per key first, and think about ranges only inside a key.
? How would you test the overlap logic?
Compare with the simple method: check all ranges one after the other. Create small random ranges with numbers from 0 to 10, so that touching ends, equal ranges and ranges with length 0 appear often. Large random numbers would almost never hit these cases.
## FAQ
? Interval tree or segment tree?
An interval tree stores ranges and finds which ones overlap. A segment tree stores values at positions and combines them over a range.
? Do 9 to 10 and 10 to 11 overlap?
With both ends included, yes. With `[start, end)`, no. Calendars use the second. Decide first and write it down.
? Can I do it with SQL?
Yes: `where start <= :end and end >= :start`. A normal index on `start` helps only a little. PostgreSQL has a range index for this.
? Does it work in two dimensions?
For rectangles use an R-tree, which is on the page about spatial indexes.
=== spatial
title: Spatial indexes: grid, quadtree, geohash, R-tree
short: Quadtree, geohash
kind: Data structure
summary: Finds things that are near a place, without looking at the whole map.
viz: geogrid
use: "Near me": shops, drivers, friends; Collisions in games; Maps: what is visible in this part?
avoid: A few hundred points: check them all; Many dimensions, such as text embeddings: use an approximate nearest neighbour index
remember: Cut the map into cells, and look only at your cell and its 8 neighbours; A quadtree cuts more where there is more; Always check the real distance at the end
## Concept
### Why a normal index is not enough
A database can sort drivers by latitude. "Within 1 km" then becomes a thin strip around the whole earth, with drivers from many countries. An index on longitude gives another strip. The problem: sorting works in *one* direction, and a map has two.

### The four common solutions
| Structure | Idea | Good for |
|---|---|---|
| **Grid** | Cells of equal size, in a hash map | Points that move, and are spread evenly |
| **Quadtree** | Cut a square into 4 when it has too many points | Points that are crowded in some places |
| **Geohash** | Give each cell a text. Near places often share its beginning | Normal databases and key-value stores |
| **R-tree** | Put neighbouring shapes into rectangles, and these into larger ones | Roads, parks, buildings: shapes with a size |

### Always two steps
1. **Rough:** the index gives candidates from a few cells.
2. **Exact:** calculate the real distance for each candidate, and drop those that are too far.

The first step must never lose a right answer. It may return some wrong ones. The second step removes them.
## Under the hood
### Grid
The cell of a point is `(floor(x / size), floor(y / size))`. If the cell size is at least the search radius, all results are in **9 cells**: your own and the 8 around it. Moving a point means removing it from one cell and adding it to another: O(1).

Too large cells contain too many candidates. Too small cells mean that you must visit many of them. A good start is a size close to the usual radius.

### Quadtree
Each node is a square. When it holds more than, say, 50 points, it is cut into 4 squares. A city centre gets a deep tree with tiny squares, and an ocean stays one square. The depth depends on how close points are, not on their number. So set a largest depth: a thousand points at the same place would otherwise be cut for ever.

### Geohash
Cut the world in half again and again, once by longitude and once by latitude, and write down one bit for each cut. Five bits make one letter. A cell with 5 letters is about 4.9 x 4.9 km, and one with 6 letters about 1.2 x 0.6 km.

Now "near" becomes "same beginning", and a normal sorted index can search for that. **The trap:** two points on both sides of a cell border can have completely different codes, although they are 5 metres apart. So always search the 8 neighbour cells too.

Redis stores such codes as numbers in a sorted set. Google's S2 and Uber's H3 follow the same idea with better cells: S2 projects the globe on a cube, and H3 uses hexagons, whose neighbours all have the same distance.

### R-tree
Each node stores a rectangle around everything below it. A search goes only into rectangles that touch the area. Rectangles can overlap, so sometimes it must follow several paths. PostGIS, Oracle and SQLite use R-trees.
## Correctness
**Nine cells are enough.** Let the cell size be s and the radius r <= s. If a point is at a distance of at most r, its x differs by at most s. So its column differs by at most 1. The same holds for the row. So it lies in one of the 3 x 3 cells around you.

If r is larger than s, look at `ceil(r / s)` cells in each direction.

**The quadtree misses nothing.** The four parts cover the square completely. A search skips a part only if it does not touch the area of the question. A point in the area lies in exactly one part, and this part touches the area, because the point is in both.
## Code
A grid for "who is near me?", and a quadtree for rectangles.
```python
from collections import defaultdict
from math import ceil


class Grid:
    def __init__(self, size):
        self.size, self.cells, self.where = size, defaultdict(set), {}
        self.checked = 0

    def _cell(self, x, y):
        return int(x // self.size), int(y // self.size)

    def move(self, name, x, y):              # also adds a new point
        if name in self.where:
            self.cells[self._cell(*self.where[name])].discard(name)
        self.where[name] = (x, y)
        self.cells[self._cell(x, y)].add(name)

    def near(self, x, y, radius):
        cx, cy = self._cell(x, y)
        k, found = ceil(radius / self.size), []
        for i in range(cx - k, cx + k + 1):
            for j in range(cy - k, cy + k + 1):
                for name in self.cells.get((i, j), ()):
                    self.checked += 1
                    px, py = self.where[name]
                    if (px - x) ** 2 + (py - y) ** 2 <= radius ** 2:
                        found.append(name)
        return found


class Quadtree:
    def __init__(self, x, y, size, room=4, depth=16):
        self.box, self.room, self.depth = (x, y, size), room, depth
        self.points, self.parts = [], None

    def add(self, px, py):
        if self.parts:
            return self._part(px, py).add(px, py)
        self.points.append((px, py))
        if len(self.points) > self.room and self.depth:
            x, y, size = self.box
            h = size / 2
            self.parts = [Quadtree(x + dx * h, y + dy * h, h, self.room, self.depth - 1)
                          for dy in (0, 1) for dx in (0, 1)]
            old, self.points = self.points, []
            for p in old:
                self._part(*p).add(*p)

    def _part(self, px, py):
        x, y, size = self.box
        return self.parts[(px >= x + size / 2) + 2 * (py >= y + size / 2)]

    def inside(self, x1, y1, x2, y2):
        """All points with x1 <= x <= x2 and y1 <= y <= y2."""
        x, y, size = self.box
        if x > x2 or y > y2 or x + size < x1 or y + size < y1:
            return []                        # this square does not touch the area
        found = [p for p in self.points if x1 <= p[0] <= x2 and y1 <= p[1] <= y2]
        for part in self.parts or ():
            found += part.inside(x1, y1, x2, y2)
        return found
```
## Problem
A taxi app has 9,000 drivers in a city of 30 x 30 km. A customer needs those within 1 km. Checking all means 9,000 distances for each request. With 1,000 requests per second that is 9 million per second, and the drivers move all the time.

With cells of 1 km there are 900 cells, with about 10 drivers in each. Nine cells contain about 90 candidates: 100 times less work.
## Why
| Your data | Choose |
|---|---|
| Points move every few seconds | Grid in memory |
| Points stay, but some places are very crowded | Quadtree |
| You already have Redis or a key-value store | Geohash |
| Shapes with a size: roads, countries | R-tree (PostGIS) |
| Up to a few thousand points | A plain array, and check all |
| Points in about 3 to 20 dimensions, that do not change | k-d tree |
## Pros and cons
+ Looks at a few candidates, and not at the whole map
+ A grid is simple, and moving a point is O(1)
+ Cells are also a natural way to divide the data among machines
- Crowded cells become slow (a stadium, New Year's Eve)
- Borders need care: neighbour cells, and the line where 180 degrees east meets 180 degrees west
- A degree of longitude is about 111 km at the equator and 0 at the poles, so cells do not have equal sizes
## Worked example
**Find everyone within 1 km of the point (2.4, 1.6). The cells are 1 km wide.**

| Step | Result |
|---|---|
| My cell | (2, 1) |
| Cells to check | x from 1 to 3, y from 0 to 2: nine cells |
| Ana at (2.9, 1.9), cell (2, 1) | Candidate. Distance 0.58: **yes** |
| Ben at (3.1, 0.2), cell (3, 0) | Candidate. Distance 1.57: no |
| Cho at (1.8, 2.3), cell (1, 2) | Candidate. Distance 0.92: **yes** |
| Dev at (7.0, 5.0), cell (7, 5) | Never looked at |

Cho is in *another* cell, but close enough. A search in only your own cell would miss Cho. Ben is in a neighbour cell, but too far. Without the exact check, Ben would be a wrong result.
## Questions
? Design "find drivers near me" for a large city.
Drivers send their place every 4 seconds. Keep the current places in memory, in a map from cell to drivers. A request reads its cell and the neighbours, filters by distance, and sorts by *driving time*, not by air distance. If too few are found, look at a wider ring. Divide the cells among machines by region. The data may be lost: after a restart it is complete again in 4 seconds.
? What is wrong with "all places whose geohash starts with the same 6 letters"?
Places just behind the cell border are missed, although they are very near. Calculate the 8 neighbour cells and search all 9 codes. And filter by the real distance, because the corners of the cells are farther away than the radius.
? How do you find the *nearest* place, if you do not know a radius?
Start with the own cell and add rings of cells around it. When you have found a point at distance d, continue until all cells that begin closer than d are checked. In a quadtree or R-tree, use a heap ordered by the smallest possible distance of each box, and stop when a real point comes out first.
## Critical thinking
? On New Year's Eve, 200,000 people stand in one cell. What breaks, and what do you change?
The machine with this cell is overloaded, and each request checks 200,000 candidates. Use smaller cells where it is crowded (this is what a quadtree does), and stop after enough results: nobody needs 200,000 friends. Copy hot cells to several machines for reading. More machines alone do not help, because the load is in one cell.
? Grid or quadtree for a game with 5,000 moving objects?
The grid. All objects move in each frame, so the structure changes completely 60 times per second. A grid is rebuilt with one walk and no links. A quadtree would cut and join squares all the time. If a few objects are huge, keep them in a separate list.
? Why is an index on (latitude, longitude) in a normal database not a good solution?
It is sorted by latitude first, and longitude only decides among *equal* latitudes, which hardly ever happens. So the search reads the whole strip of latitude and filters. A geohash or a space-filling curve mixes the bits of both directions, so that one sorted order respects both at least roughly.
? Your search for similar pictures uses vectors with 768 numbers. Does a k-d tree help?
No. In so many dimensions, almost all points have nearly the same distance, and the tree cannot skip anything. It becomes slower than checking all. Use an approximate method such as HNSW, which gives most of the true neighbours quickly, and measure how many it misses.
## FAQ
? Quadtree or k-d tree?
A quadtree cuts the *space* into four equal squares. A k-d tree cuts the *points* into two equal halves, once by x and once by y. The k-d tree is always balanced when it is built, but harder to change.
? How do I calculate a distance on the earth?
For a few kilometres, treat it as flat and correct the longitude with the cosine of the latitude. For long ways, use the haversine formula.
? What is an octree?
A quadtree in three dimensions: each cube is cut into 8.
? What does Uber use?
They published H3, a system of hexagon cells for the whole earth, and use it for prices and for matching supply with demand.
