=== method
kind: Method
## Under the hood
An interviewer usually fills in a form with separate signals: problem solving, coding, verification, communication. Strong work on one signal does not repair a missing one. This is why a perfect solution written in silence can still fail.

**Spend time where the signal is.** In 45 minutes you have about 35 minutes of real work. A useful budget is 5 to clarify, 5 to 10 to design, 15 to code, 5 to test, 5 to discuss. If you reach minute 20 with no agreed plan, implement the simple solution. Working slow code beats a half-finished fast idea.

### A systematic way to find the optimisation
Write the brute force, then label its waste. There are only a few kinds:

| Kind of waste | What it looks like | What removes it |
|---|---|---|
| Repeated search | An inner loop that looks for a value | Hash map, sorted order, index |
| Repeated computation | The same sub-answer again | Memo, prefix sums |
| Work on impossible candidates | Checking choices that cannot win | Pruning, two pointers, monotonic stack |
| Too much order | Sorting when only the top matters | Heap, quickselect |
| Too much precision | Exact answer when approximate is enough | Sketches, sampling |

### Work backwards from the bound
If n is 10^5, O(n^2) is 10^10 steps, so you need O(n log n) or better. That leaves few families: sorting, heap, balanced tree, binary search on the answer, divide and conquer, or a linear scan. Naming this list aloud is itself a strong signal.
## Worked example
**Question:** "Given a list of events with user and time, find users with 3 or more events within any 10 minutes."

1. **Clarify.** Is the list sorted by time? How many events, and how many users? Is "within 10 minutes" inclusive? Does it arrive as a stream?
2. **Example.** Ana at 1, 5, 9 gives yes. Ben at 1, 5, 12 gives no, because 12 - 1 = 11.
3. **Brute force.** For each event, scan all others from the same user: O(n^2).
4. **Name the waste.** For sorted times, we only need the event two positions earlier. If `t[i] - t[i-2] <= 10`, three events fit.
5. **Plan.** Group by user, sort each group, check pairs two apart. O(n log n) time, O(n) space.
6. **Test.** Exactly 10 apart, fewer than 3 events, equal times.
7. **Extend.** For a stream, keep the last two times per user: O(1) per event. Late events break this, so discuss a buffer and a lateness limit. At high scale, partition by user.

Notice that step 7 is where a principal-level conversation happens. The code itself is about ten lines.
## Critical thinking
? The interviewer gives a vague question: "Design a structure for recent searches". What do you do in the first two minutes?
Turn it into operations with frequencies. "I hear three operations: add a search, list the last k, and remove duplicates. Is reading more frequent than writing? Is k small, like 10?" The operation list decides the structure. With k = 10, a small array per user is better than a linked list plus map, and saying so shows judgement.
? You see the optimal solution at once. Should you skip the brute force?
Mention it in one sentence with its cost, then move on. The value is not the brute force itself. It is a baseline, a correctness oracle for testing, and a fallback. Also say why you recognise the pattern, or it can look memorised.
? Your solution is correct, but the interviewer looks unconvinced. What are the likely reasons?
You may have misread a constraint, skipped a proof, or used a structure whose worst case matters here. Ask directly: "Is there a part you want me to justify?" Then give the invariant. Do not defend the code first. Find the actual concern first.
? When is it right to push back on the question?
When a constraint makes the problem pointless or unsafe. Example: exact distinct counts over a trillion events in 1 MB is impossible. State why, then offer the nearest possible contract, such as a 1% error. Principal engineers are expected to renegotiate requirements, with reasons.
## FAQ
? How many problems should I solve?
Depth beats count. Many people do well with 100 to 150 problems if they can re-solve each one a week later and explain the invariant. Track repeats, not totals.
? Which language should I use?
The one you can write without looking things up. Know the cost of its standard containers, and which it lacks. Python has no built-in balanced tree, for example.
? Is it acceptable to use library functions?
Usually yes for sorting, heaps and maps. Say what it does and what it costs. If the function *is* the question, implement it.
=== complexity
kind: Method
## Under the hood
### The precise definition
f(n) is O(g(n)) if there are constants c > 0 and n0 such that f(n) <= c x g(n) for every n >= n0. Two consequences matter in practice. First, O is only an upper bound, so "this O(n) algorithm is O(n^2)" is true but useless. Second, c can be huge. Some algorithms with the best known Big-O are never used because c is enormous.

### Three ways to prove an amortized bound
Take a doubling array.

- **Aggregate.** Total copies are 1 + 2 + 4 + ... < 2n. Divide by n.
- **Accounting.** Charge 3 coins for each append: one to write it, one to move it later, one to move an older item that has already spent its coins. The bank never goes below zero.
- **Potential.** Define potential = 2 x size - capacity. A normal append costs 1 and raises the potential by 2, so 3. A resize at size m costs m + 1, and the potential falls from m to 2, so the amortized cost is m + 1 + 2 - m = 3.

The potential method is the strongest, because it also explains *why* shrinking at half full is wrong: the potential would be zero at the moment you pay for a copy.

### The memory hierarchy breaks the simple model
Big-O assumes every memory access costs the same. In reality an L1 hit is about 1 ns and main memory about 100 ns. The **external memory model** counts block transfers of size B instead. Scanning costs n/B. Binary search costs about log2(n/B). A B-tree costs log_B(n). Merge sort with memory M costs (n/B) x log_{M/B}(n/B). This model explains why databases look the way they do.

### Lower bounds
An algorithm gives an upper bound. An *argument* gives a lower bound. The three to know:

- **Decision tree:** n! possible orders and 2 outcomes per comparison, so sorting needs at least log2(n!) which is about n log2 n - 1.44 n comparisons.
- **Adversary:** finding a maximum needs n - 1 comparisons, because every other item must lose at least once.
- **Reduction:** if a fast solution to your problem would also solve a known hard problem fast, do not expect one.
## Worked example
**What does this cost?**

```
i = 1
while i < n:
    for j in range(0, n, i): work()
    i *= 2
```

The outer loop runs log2(n) times, and it is tempting to answer O(n log n). Count instead. The inner loop runs n, n/2, n/4, ... times. The sum is less than 2n, so the answer is **O(n)**.

Change `i *= 2` to `i += 1`. Now the inner loop runs n/1 + n/2 + n/3 + ... = n x (1 + 1/2 + 1/3 + ...), which is about n ln n. That is **O(n log n)**. This *harmonic sum* appears in the prime sieve and in many "for each multiple" loops.

**Recursion.** For `T(n) = 2T(n/2) + n log n`, the simple three-case rule does not apply. Draw the tree: level k costs n x log(n / 2^k). Summing over log n levels gives **O(n log^2 n)**.
## Critical thinking
? Your service uses a hash map with O(1) lookups, yet p99.9 latency has spikes of 200 ms. Give three explanations that Big-O hides.
A resize that rehashes millions of entries inside one request. Garbage collection caused by many small nodes. Page faults or cache misses because the map no longer fits in memory. Each has a different fix: pre-size or resize incrementally, use flat storage, or shard. The point is that amortized and average bounds say nothing about a single operation.
? An algorithm does n^1.58 multiplications and another does n^2. When do you use the slower one?
Karatsuba multiplication is the real example. Below some tens of machine words, the simple method wins because it has less overhead. Libraries choose the crossover by measurement. Good design often means a hybrid: the asymptotic winner at the top, the simple method at the base.
? Can an algorithm be O(1) and still be too slow?
Yes. "Constant" means independent of n, not small. A network call is O(1) and takes a million times longer than a cache hit. Always ask what the unit of work is.
? How can worst-case O(n) be dangerous in a public API when the average is O(1)?
The attacker chooses the input. If 100,000 crafted keys collide in a table, building it takes about 5 x 10^9 comparisons from one small request. For public input, ask for worst-case bounds, randomised hashing with a secret seed, or input limits.
## FAQ
? Is O(log n) the same for base 2 and base 10?
Yes in Big-O, because the bases differ by a constant of about 3.32. It is not the same in practice on disk: base 500 gives 3 reads and base 2 gives 27 for 10^8 keys.
? What does "pseudo-polynomial" mean?
Polynomial in the *value* of a number, but exponential in its length in bits. Knapsack in O(n x W) is the standard example.
? Do I count the output?
State it separately. Listing all subsets needs O(n x 2^n) output. Usually you say "extra space, not counting the output".
=== arrays
title: Arrays and dynamic arrays
short: Arrays
kind: Data structure
viz: doubling, kadane
problems: Growable array; Maximum subarray; Product of all others
skip: How it works; The problem it solves
hide: race
## Concept
### Four techniques that solve most array questions
**1. Read and write in the same array.** To remove items without a second array, use two positions. One reads every item. The other marks where the next kept item goes. Removing the zeros from `[5, 0, 7, 0, 2]` writes 5, 7, 2 into the first three places. This is one walk, O(n), while deleting each zero separately moves items again and again: O(n^2).

**2. Work from the end.** If you must merge or insert in place, start at the back, where the free places are. Then you never overwrite a value that you still need.

**3. Best run that ends here (Kadane).** To find the subarray with the largest sum, ask one question at each item: is it better to add this item to the run before it, or to start new here? One walk, O(n).

**4. Prepare once, answer often.** Running totals make each range sum one subtraction. This idea has its own page: prefix sums.

### Arrays with rows and columns
Memory has only one direction, so a table is stored row after row. The item in row r and column c is at `start + (r x columns + c) x size`. Walking along a row reads neighbours and is fast. Walking down a column jumps by a whole row each time. For a large table this can be many times slower, although both loops do the same number of steps.

### Ranges: include the start, not the end
Write a range as `[start, end)`. Then the length is `end - start`, an empty range is `start == end`, and two neighbouring ranges share one number with no overlap. Using this rule everywhere prevents most errors by one.
## Problem
A program has 1,000 scores. With separate variables `score1`, `score2`, and so on, you cannot write a loop, and you cannot ask for "the score number k", because k is only known while the program runs.

An array gives all of them **one name and a number**. `scores[k]` works for any k, and costs the same for the first and the last item. A loop can visit them all in the order in which the memory is fastest.

The dynamic array solves the second problem: you often do not know in advance how many items will come. It grows when needed, and you never choose a size.
## Under the hood
### Memory layout decides the speed
Item i lives at `base + i x size`. Three hardware features make a linear scan fast. A **cache line** (64 bytes) brings 16 neighbouring 4-byte integers at once. The **prefetcher** notices the pattern and loads the next lines early. And **SIMD** instructions handle 4 to 16 items in one step. A linked list gets none of these.

But "array" does not always mean flat. A Python list or a Java `ArrayList<Integer>` is a flat array *of references*. The objects may be anywhere. For truly flat numbers use NumPy or `array` in Python, or `int[]` in Java.

### Growth policy
A dynamic array keeps (pointer, size, capacity). When full, it allocates `capacity x g`. The growth factor g is a real trade-off:

- Total copies per item tend to 1 / (g - 1). For g = 2 that is 1. For g = 1.125 it is 8.
- Wasted space is at most a fraction (g - 1) / g. For g = 2 that is 50%. For g = 1.125 it is 11%.
- With g below the golden ratio (about 1.618), a simple allocator can eventually reuse the joined blocks freed earlier. With g = 2, the old blocks together are always too small.

Real choices: CPython lists grow by about 1/8, Java's `ArrayList` by 1.5, and Go slices by 2 when small and moving towards 1.25 when large.

### Pointers into the array become invalid
Growing moves the block. In C++, any iterator or reference is then dangling. In Go, two slices can share one block until one grows, and after that writes to one are no longer seen by the other. This causes real production bugs.
## Correctness
**Claim:** starting from an empty array, any sequence of appends and pops costs O(1) amortized if you double when full and halve when *one quarter* full.

**Proof idea.** After any resize the array is exactly half full. To trigger the next grow you must append capacity/2 items. To trigger the next shrink you must pop capacity/4 items. So at least capacity/4 cheap operations pay for one copy of at most capacity items: at most 4 units each.

If you shrink at *half* full, one append and one pop at the border can each cause a copy. Then n operations cost O(n^2). This is called thrashing.
## Code
A dynamic array that also shrinks safely.
```python
class ShrinkingArray:
    def __init__(self):
        self.size, self.block, self.copies = 0, [None], 0

    def _resize(self, capacity):
        block = [None] * capacity
        for i in range(self.size):
            block[i] = self.block[i]
        self.copies += self.size
        self.block = block

    def append(self, x):
        if self.size == len(self.block):
            self._resize(2 * self.size)
        self.block[self.size] = x
        self.size += 1

    def pop(self):
        if self.size == 0:
            raise IndexError("pop from empty array")
        self.size -= 1
        x, self.block[self.size] = self.block[self.size], None   # drop the reference
        if 0 < self.size == len(self.block) // 4:
            self._resize(len(self.block) // 2)
        return x
```
## Why
| Need | Best choice | Reason |
|---|---|---|
| Scan or index quickly | Array | Cache lines, prefetch, O(1) address |
| Insert at both ends | Deque (ring buffer or blocks) | An array shifts everything at the front |
| Insert in the middle, large data | Balanced tree or rope | O(log n) and not O(n) |
| Items must never move | Linked nodes or block list | Growing an array moves items |
| Strict latency for every append | Block list | No single large copy |
| Read one field of many records | Struct of arrays | No unused bytes in the cache line |
## Worked example
**Maximum subarray of `[4, -1, 2, -7, 5]`.** `here` is the best sum that ends at this item.

| Item | Extend | Start again | here | best |
|---|---|---|---|---|
| 4 | - | 4 | 4 | 4 |
| -1 | 3 | -1 | 3 | 4 |
| 2 | 5 | 2 | 5 | 5 |
| -7 | -2 | -7 | -2 | 5 |
| 5 | 3 | 5 | 5 | 5 |

The answer is 5. Two subarrays reach it: `[4, -1, 2]` and `[5]`. If the interviewer wants the longest or the first, the comparison `>` or `>=` decides. Ask.

**Why it is correct.** Every subarray ends somewhere. For each end position, the best one either has length 1 or extends the best one ending just before. So `here` is exact for every position, and the maximum over all positions is the answer.
## Critical thinking
? You must keep a sorted list of 1 million items with constant inserts. A colleague says "use a linked list, inserts are O(1)". What is wrong, and what do you propose?
The O(1) is only true once you are at the position. Finding it costs O(n), with a cache miss per node. A sorted array finds the place in 20 steps, but shifts on average 500,000 items. For 8-byte items that is 4 MB, roughly 0.1 to 0.5 ms of memmove. A balanced tree or B-tree gives O(log n) for both. A list of sorted blocks (about sqrt(n) size each) is the simple middle way, and is what Python's `sortedcontainers` does.
? Why might deleting items by "swap with the last" be a serious bug or a great trick?
It makes deletion O(1), but destroys the order and changes the index of one item. It is great for unordered sets and entity lists in games. It is a bug if someone else stores indexes, unless you also update their map.
? You process 100 million records with 20 fields but use only 2. Reading is slow. How do you restructure, and what do you lose?
Store each field in its own array. If a record is 160 bytes, a scan of two 8-byte fields then touches 16 bytes per record, 10 times less data, and it can use SIMD and compress well. You lose cheap access to a whole record, and an insert now touches 20 places. This is row store against column store.
? An append-only log in memory shows a 300 ms pause about once an hour. The team wants a faster machine. What do you suspect?
The array is doubling at a large size, copying gigabytes. A faster machine only halves the pause. Use a list of fixed-size blocks: appends never copy old data, and indexing is still O(1) with `block = i / B, offset = i % B`.
## FAQ
? What is the difference between size and capacity?
Size is how many items you stored. Capacity is how many fit before the next copy. If you know the final size, reserve it and avoid all copies.
? Why is `insert(0, x)` slow in a Python list?
It moves every reference one place. Use `collections.deque` for work at the front.
? Is a 2D array one block or many?
It depends. In C and NumPy it is one block, stored row by row. In Java and in Python lists it is an array of separate rows. Loop over rows first and columns second, or each step may miss the cache.
=== prefix
title: Prefix sums and difference arrays
short: Prefix sums
kind: Algorithm
summary: Prepare running totals once, then answer any range question with one subtraction.
viz: prefix
use: Many range questions on data that does not change; Counting subarrays with an exact sum; Many range updates, then one read
avoid: Values change between questions: use a Fenwick tree; The operation cannot be undone, such as minimum
remember: sum(L..R) = P[R+1] - P[L]; Difference arrays do the reverse: cheap updates, one final pass; It works for any operation that has an inverse
problems: Subarray sum equals k
take: arrays:2
## Concept
Let `P[0] = 0` and `P[i] = a[0] + ... + a[i-1]`. Then the sum of positions L to R is `P[R+1] - P[L]`.

This is the discrete version of calculus. The prefix sum is the integral, and the **difference array** `D[i] = a[i] - a[i-1]` is the derivative. Each undoes the other. That is why one makes range *reads* cheap and the other makes range *writes* cheap.
## Under the hood
### What property is really needed
Subtraction works because addition has an inverse. In general you need a **group**: an associative operation where each value can be undone.

| Operation | Works? | Why |
|---|---|---|
| Sum, count | Yes | Undo by subtracting |
| XOR | Yes | XOR undoes itself |
| Product | Only without zeros | You cannot divide by 0. Count zeros separately |
| Product modulo a prime | Yes, for values that are not 0 modulo it | A modular inverse exists |
| Minimum, maximum, gcd | No | Nothing can undo them. Use a sparse table |

### Two dimensions
Let `P[r][c]` be the sum of the rectangle above and to the left. Any rectangle is four lookups: total, minus the strip above, minus the strip on the left, plus the corner that was removed twice. This is *inclusion and exclusion*. In d dimensions you need 2^d lookups.

### Prefix sum plus hash map
"Count subarrays with sum k" asks for pairs i < j with `P[j] - P[i] = k`. That is Two Sum on prefix values. The same idea with a different key solves a family of problems:

- Sum divisible by k: key is `P[j] mod k`.
- Equal numbers of 0 and 1: treat 0 as -1, key is P[j].
- Every vowel appears an even number of times: key is a bitmask of parities.

### Parallel prefix sums
A prefix sum looks sequential, but it can be done in O(log n) rounds with many processors (a *scan*). It is a basic building block on GPUs, for example to decide where each thread writes its output.
## Correctness
**Claim:** the hash map version counts every subarray with sum k exactly once.

When we are at end position j, the map holds the count of each prefix value P[i] for all i <= j-1, and also P[0] = 0. A subarray from i to j-1 has sum k exactly when P[i] = P[j] - k. So `seen[P[j] - k]` is the number of valid starts for this end. Each subarray has one end, so it is counted once. Reading before inserting is what prevents counting the empty subarray when k = 0.
## Code
Range sums in two dimensions, and many range updates.
```python
class Grid:
    def __init__(self, g):
        rows, cols = len(g), len(g[0])
        self.p = [[0] * (cols + 1) for _ in range(rows + 1)]
        for r in range(rows):
            for c in range(cols):
                self.p[r+1][c+1] = (g[r][c] + self.p[r][c+1]
                                    + self.p[r+1][c] - self.p[r][c])

    def total(self, r1, c1, r2, c2):         # all corners included
        p = self.p
        return p[r2+1][c2+1] - p[r1][c2+1] - p[r2+1][c1] + p[r1][c1]

def apply_updates(n, updates):               # (left, right, add), inclusive
    diff = [0] * (n + 1)
    for left, right, add in updates:
        diff[left] += add
        diff[right + 1] -= add
    out, running = [], 0
    for d in diff[:n]:
        running += d
        out.append(running)
    return out
```
## Problem
A dashboard asks "sales from day L to day R" thousands of times per second. Adding the days each time costs O(n) per question. The waste is that overlapping ranges add the same days again and again.

The difference array solves the mirror problem. "Add 5 to every seat from row 100 to 90,000" a million times is slow if each update touches every row. Store only where the change starts and where it ends.
## Why
| Structure | Build | Range sum | Update one item | Add to a range |
|---|---|---|---|---|
| Plain array | - | O(n) | O(1) | O(n) |
| Prefix sums | O(n) | O(1) | O(n) | O(n) |
| Difference array | O(n) | O(n) | O(n) in effect | O(1) |
| Fenwick tree | O(n) | O(log n) | O(log n) | O(log n) with two trees |

Choose by the ratio of reads to writes. With no writes, nothing beats prefix sums.
## Pros and cons
+ O(1) range answers after one pass
+ Very small code and easy to verify
+ Extends to grids, counts, XOR and modular keys
+ The totals can be stored on disk or in a database column
- One changed value makes all later totals wrong
- Totals can overflow fixed-size integers even when each range is small
- With floating point numbers, subtracting two large totals loses precision
- Does not work for minimum or maximum
## Worked example
**Count subarrays of `[3, 4, -7, 1, 3, 3]` with sum 7.**

| x | prefix P | need P - 7 | seen before? | count |
|---|---|---|---|---|
| 3 | 3 | -4 | 0 | 0 |
| 4 | 7 | 0 | 1 (the empty prefix) | 1 |
| -7 | 0 | -7 | 0 | 1 |
| 1 | 1 | -6 | 0 | 1 |
| 3 | 4 | -3 | 0 | 1 |
| 3 | 7 | 0 | 2 (start, and after -7) | 3 |

The three subarrays are `[3,4]`, `[1,3,3]` and the whole array `[3,4,-7,1,3,3]`. A sliding window would miss this, because the negative number breaks the monotonic rule.
## Critical thinking
? Your totals are floats, and the sum of a tiny range far to the right comes out as 0. Why, and how do you fix it?
A 64-bit float has about 16 digits. If the total is 10^12 and the range sum is 10^-5, the subtraction loses it completely. Options: store integers (cents, not euros), keep totals per block so numbers stay small, or use a tree, which adds only nearby values. Compensated summation helps to build the totals but does not fully fix the subtraction.
? A table has daily totals and late data arrives for a day two months ago. How do you design it?
A single prefix chain would need 60 updates. Use two levels: prefix sums inside each month, and one over months. A late event then touches one month and the later month totals. This is a square-root style split, and leads naturally to a Fenwick tree if updates become frequent.
? Can you answer "how many distinct values in L..R" with prefix sums?
Not directly, because distinct counts cannot be subtracted: the same value may appear in both parts. Offline, sort queries by R and keep a Fenwick tree with a 1 at the *last* position of each value. The lesson is to test whether your measure is reversible before choosing the structure.
? How would you find the longest subarray with sum k, instead of the count?
Store the *first* position of each prefix value, not the count. The earliest start gives the longest subarray. For the shortest one, store the last position. The same loop answers three questions, depending on what the map keeps.
## FAQ
? Why have an extra 0 at the front?
It makes ranges that start at 0 behave like all others. Without it you need an `if`, which is where most bugs are.
? Is this the same as a cumulative sum?
Yes. SQL calls it a window function: `SUM(x) OVER (ORDER BY day)`. NumPy calls it `cumsum`.
? Can I store it in place?
Yes, if you no longer need the originals. You can recover them with `P[i+1] - P[i]`.
=== hashing
title: Hash maps (hash tables)
kind: Data structure
drop: 3
## Under the hood
### From key to slot
A good hash function has two properties: every output bit depends on every input bit (*avalanche*), and it is fast. Then the hash must become an index. `hash % prime` uses all the bits but division is slow. `hash & (2^k - 1)` is one instruction but uses only the low bits, so weak hashes cluster. That is why Java's `HashMap` XORs the high half into the low half first, and CPython's probing gradually mixes the higher bits in.

### Open addressing in detail
All entries live in one array. On a collision, probe other slots.

- **Linear probing** checks the next slot. Best cache use, but groups of full slots grow (*primary clustering*).
- **Double hashing** jumps by a second hash. No clustering, but every probe may be a cache miss.
- **Robin Hood** lets a far-from-home key take the slot of a closer one. This makes probe lengths nearly equal.
- **Swiss tables** (Abseil, Rust's standard map, and Go maps since 1.24) keep one control byte per slot with 7 bits of the hash, and compare 8 or 16 of them at once.

**Expected probes for linear probing** at load a: about (1 + 1/(1-a)) / 2 for a hit and (1 + 1/(1-a)^2) / 2 for a miss.

| Load a | Hit | Miss |
|---|---|---|
| 0.50 | 1.5 | 2.5 |
| 0.75 | 2.5 | 8.5 |
| 0.90 | 5.5 | 50.5 |

Misses explode first. This is why open addressing tables resize early.

### Deletion needs a tombstone
If you simply empty a slot, a later search stops there and misses keys that were pushed past it. Mark it "deleted": searches continue, inserts may reuse it. Too many tombstones make every miss slow, so count them when you decide to rebuild.

### CPython's dict
It has a small index table and a dense entries array in insertion order. This saves memory and is why order is kept. The probe sequence is `i = 5i + perturb + 1`, where perturb brings in higher hash bits. It resizes when two thirds full.
## Correctness
**Expected cost with chaining.** Take a random hash function from a *universal* family: any two different keys collide with probability at most 1/m. Searching for x, the expected number of other keys in its bucket is at most n/m = a. So the expected cost is O(1 + a), and constant when a is limited. This holds for **any** set of keys, because the randomness is in the function and not in the data.

**The worst bucket is not constant.** With n keys in n buckets, the longest chain is about ln n / ln ln n on average. If you put each key in the shorter of *two* random buckets, it falls to about log2(log2 n). This "power of two choices" is also used in load balancers.
## Code
Open addressing with linear probing, tombstones and resizing.
```python
class OpenHashMap:
    EMPTY, DELETED = object(), object()

    def __init__(self):
        self.slots = [self.EMPTY] * 8
        self.live = self.used = 0            # used also counts tombstones

    def _find(self, key):
        mask = len(self.slots) - 1
        i, free = hash(key) & mask, None
        while self.slots[i] is not self.EMPTY:
            if self.slots[i] is self.DELETED:
                free = i if free is None else free
            elif self.slots[i][0] == key:
                return i, True
            i = (i + 1) & mask
        return (i if free is None else free), False

    def get(self, key, default=None):
        i, found = self._find(key)
        return self.slots[i][1] if found else default

    def put(self, key, value):
        i, found = self._find(key)
        if not found:
            self.live += 1
            self.used += self.slots[i] is self.EMPTY
        self.slots[i] = (key, value)
        if self.used * 3 >= len(self.slots) * 2:
            self._rebuild()

    def remove(self, key):
        i, found = self._find(key)
        if found:
            self.slots[i] = self.DELETED
            self.live -= 1
        return found

    def _rebuild(self):
        old = [s for s in self.slots if s is not self.EMPTY and s is not self.DELETED]
        size = 8
        while size < 3 * len(old):
            size *= 2
        self.slots = [self.EMPTY] * size
        self.live = self.used = 0
        for key, value in old:
            self.put(key, value)
```
## Why
| Need | Choose | Reason |
|---|---|---|
| Exact lookup, any key | Hash table | O(1) expected |
| Ranges, order, nearest key | Balanced tree or B-tree | A hash destroys order |
| Keys are small integers 0..k | Plain array | No hashing, no collisions |
| Only "is it in the set?", little memory | Bloom filter | About 10 bits per key |
| Fixed set of keys, known in advance | Perfect hash | No collisions at all |
| Shared by many threads | Sharded or concurrent map | Avoids one global lock |
## Worked example
**Trace the open table with 8 slots, keys 1, 9, 17, using `key % 8`.**

1. Put 1: slot 1.
2. Put 9: 9 % 8 = 1 is taken, so slot 2.
3. Put 17: slot 1 and 2 are taken, so slot 3.
4. Remove 9: slot 2 becomes a tombstone.
5. Get 17: slot 1 holds 1, slot 2 is a tombstone so continue, slot 3 holds 17. Found.

If step 4 had set slot 2 to empty, step 5 would stop at slot 2 and report "not found". The key is still in the table but can never be reached. This is the classic bug in hand-written tables.
## Critical thinking
? Your map has 10 million entries and you delete 9.9 million. Lookups for missing keys become very slow. Why?
In open addressing the slots are now tombstones, so a miss walks through long runs of them. The load of *live* items is low, but the load of *used* slots is high. The fix is to rebuild when used slots pass the limit, choosing the new size from live items. Iteration is slow for the same reason: it visits every slot.
? Design a hash map where no single insert is slow.
Resize incrementally. Keep an old and a new table. Each operation moves a few buckets from old to new, and lookups check both until the old one is empty. You pay extra memory during the move and two lookups on a miss. Redis does this. The alternative is extendible hashing, which splits one bucket at a time and is used on disk.
? Is it safe to use a user's text directly as a key in a public service?
Not with a predictable hash. In 2011 many web platforms were shown to be vulnerable: a few hundred kilobytes of colliding form fields could keep a CPU busy for minutes. Use a keyed hash with a secret random seed, limit the number of fields, and prefer a table whose worst bucket is a tree.
? Two services hash the same key and get different shards. What went wrong?
Probably a per-process random seed. Python's `hash("a")` changes between runs, and Go and Rust also seed their maps. In-memory hashes must never leave the process. For data that is stored or sent, choose a named, stable function such as xxHash or MurmurHash3, fix the seed, and write test vectors that every language must pass.
? How much memory does a map of 100 million 8-byte ids to 8-byte values need?
Raw data is 1.6 GB. A flat open table at load 0.7 needs about 2.3 GB. A chained table with a separate node per entry (header, hash, key reference, value reference, next) and boxed values can need 7 GB or more. This estimate often decides the language or library, not only the structure.
## FAQ
? What makes a good key?
It never changes, equality is cheap, and its hash covers the fields that differ. Avoid floats and mutable objects.
? Should the number of buckets be prime?
With `%` and weak hashes, a prime helps. With a well-mixed hash, a power of two is fine and faster.
? Can a hash table be sorted?
No. Sort its keys in O(n log n) when needed, or keep a tree beside it.
? What is a hash set?
A hash table that stores only keys. All costs are the same.
=== twoptr
title: Two pointers
short: Two pointers
kind: Algorithm
summary: Two positions move through the data, and each move rules out many pairs at once.
viz: pairsum
use: Pairs or triples in sorted data; Comparing or merging two sorted lists; Editing an array in place
avoid: Data is unsorted and you need the original positions; You cannot prove which pointer to move
remember: Each move must rule out one position; Sort first if positions do not matter; Say the proof, not only the pattern
problems: Three numbers that sum to zero; Container with most water
take: windows:3
## Concept
There are n(n-1)/2 pairs in an array. Two pointers look at fewer than n of them. This is possible only because the input has structure, usually sorted order, that lets one comparison rule out a whole row or column of pairs.

There are three forms:

- **Opposite ends:** start wide and move inward. Used for pair sums and container problems.
- **Two sequences:** one pointer in each sorted list. Used for merging, intersection and comparing.
- **Reader and writer:** one pointer reads, one marks where to write. Used for removing or compacting in place.
## Under the hood
### See it as a search in a grid
Draw a grid where cell (i, j) holds `a[i] + a[j]` for a sorted array. Values grow to the right and downward. Start at the top right corner, which is the smallest i and the largest j.

- If the value is too large, every cell below in this column is even larger. Drop the column: j moves left.
- If the value is too small, every cell to the left in this row is even smaller. Drop the row: i moves down.

Each step removes a full row or column, so there are at most 2n steps. This picture is called *saddleback search*. It also solves "find x in a matrix with sorted rows and columns" in O(rows + columns). Once you see the grid, you can judge new problems: you need values that are monotonic in both directions.

### Reader and writer invariant
Everything before `write` is final output. Everything from `write` to `read` is free to overwrite. Since `write <= read`, you never destroy an item you have not read yet. If the output can be *longer* than the input read so far, work from the back instead, as in merging into the end of an array.
## Correctness
**Pair sum.** Claim: if a valid pair exists, the pointers never move past it. Suppose the pair is (p, q), and the left pointer reaches p while the right one is at r > q. Then `a[p] + a[r] >= a[p] + a[q] = target`. If it is equal, we found an answer. If it is larger, the algorithm moves the right pointer. So the left one stays at p until the right one reaches q. The other case is symmetric.

**Container.** Let the left wall be shorter. For any other partner k between them, the width is smaller, and the water height is at most the left wall. So no pair with this left wall can beat the current one, and we may drop it.
## Code
Remove duplicates in place, and merge into the free end of an array.
```python
def dedupe_sorted(a):
    write = 0
    for x in a:
        if write == 0 or a[write - 1] != x:
            a[write] = x
            write += 1
    return write                     # a[:write] is the result

def merge_into(a, m, b):             # a has m items, then len(b) free slots
    i, j = m - 1, len(b) - 1
    for k in range(m + len(b) - 1, -1, -1):
        if j < 0:
            break                    # the rest of a is already in place
        if i >= 0 and a[i] > b[j]:
            a[k] = a[i]
            i -= 1
        else:
            a[k] = b[j]
            j -= 1
```
## Problem
"Which two prices add to exactly 100?" The obvious loop checks every pair. For 100,000 prices that is 5 billion pairs. Most of those checks are wasteful: if the cheapest item plus the most expensive is already below 100, the cheapest item cannot work with *anything*.
## Why
| Situation | Two pointers | Hash map | Binary search per item |
|---|---|---|---|
| Sorted already | O(n), O(1) space | O(n), O(n) space | O(n log n), O(1) space |
| Not sorted | O(n log n) for the sort | O(n), O(n) space | O(n log n) |
| Need closest, not exact | Works | Does not work | Works |
| One list tiny, one huge | O(n + m) | O(n + m) | O(n log m), best here |
| Count all pairs below a limit | Works, adds many pairs in one step | Does not work | Works |
## Pros and cons
+ Usually O(n) time and O(1) space
+ Handles "closest" and "count of pairs below x", which a hash map cannot
+ Sequential access from both ends is cache friendly
- Needs sorted or otherwise monotonic data
- Sorting loses the original positions, unless you carry them along
- Duplicates need careful skipping
- Easy to apply by habit where the proof does not hold
## Worked example
**Count pairs with sum less than 10 in `[1, 3, 5, 6, 8]`.**

| lo | hi | Sum | Action | Count |
|---|---|---|---|---|
| 1 | 8 | 9 | Less than 10. So 1 works with 3, 5, 6 and 8: add 4 | 4 |
| 3 | 8 | 11 | Too large, move hi | 4 |
| 3 | 6 | 9 | 3 works with 5 and 6: add 2 | 6 |
| 5 | 6 | 11 | Too large, move hi | 6 |

The pointers meet. The answer is 6. One comparison counted four pairs at once: that is where the speed comes from.
## Critical thinking
? Can two pointers solve 4Sum in O(n^2)?
Not directly: fixing two numbers and using two pointers gives O(n^3). With O(n^2) memory you can store all pair sums in a hash map and look for the partner sum, giving O(n^2) plus output. Know the trade: one factor of n in time against n^2 memory. For n = 10,000 the map would need 50 million entries.
? Intersect a list of 1,000 ids with one of 100 million. Is the merge the right choice?
No. The merge reads all 100 million. Use galloping: for each small id, jump 1, 2, 4, 8 positions ahead in the big list, then binary search. This costs about m log(n/m), here roughly 17,000 steps and not 100 million. Search engines do this when they intersect word lists, and Timsort does it when it merges.
? An interviewer changes Container With Most Water: walls can now have negative positions and different thickness. What do you check?
Whether the discard proof still holds. It uses two facts: moving inward never increases the width, and the shorter wall limits the height. Uneven positions are fine, as long as they are sorted. If thickness reduces the inner width, moving inward still cannot increase it, so the argument survives. If walls could be *moved*, it would not.
? Why is there no hash map solution for "closest pair sum to target"?
A hash answers only exact questions. "Closest" needs order, so you need sorted data. This is the general rule for choosing between hashing and ordering.
## FAQ
? Do the pointers have to start at the ends?
No. For two lists, or for reader and writer, both start at the front.
? What about duplicates in 3Sum?
After you use a value, skip all equal ones at the same role. Do it for the first number and for the pair.
? Is a sliding window the same thing?
It is the same-direction form, where the *part between* the pointers is what you measure.
=== windows
use: Longest or shortest continuous part that follows a rule; A fixed number of neighbours, such as 7-day totals; Counts inside a moving part of a stream
avoid: Sums when numbers can be negative; Parts that do not need to be continuous; Rules that can become true again when the part grows
remember: Grow on the right, shrink on the left; Both sides only move forward, so it is O(n); First check that shrinking always helps to repair the rule
title: Sliding window
short: Sliding window
kind: Algorithm
viz: window
problems: Longest substring without repeats; Minimum window substring
## Under the hood
### The monotonic condition, stated exactly
Define `valid(l, r)` for the part from l to r. A "longest" window works if validity is **inherited by smaller parts**: when (l, r) is valid, so is every part inside it. Then for each r there is a smallest valid start `L(r)`, and L never decreases as r grows. The left pointer simply follows L(r).

A "shortest" window needs the opposite: validity is inherited by *larger* parts.

### What state must support
You need two operations: add on the right and remove on the left. This is the real limit of the method.

| Measure | Can you remove? | Structure |
|---|---|---|
| Sum, count | Yes | One number |
| Number of distinct items | Yes | Count map plus a counter |
| Maximum or minimum | Not directly | Monotonic deque |
| Median | Yes, with work | Two heaps with lazy delete, or an ordered set |
| gcd, matrix product | No inverse | Two-stack queue, O(1) amortized |

The **two-stack trick** builds a queue from two stacks, each storing running aggregates. It gives a sliding window over *any* associative operation, even without an inverse.

### "Exactly k" is not monotonic
A window with exactly k distinct values can become invalid by growing *or* by shrinking. Count `at_most(k) - at_most(k - 1)` instead. Each part is monotonic.

### The window that never shrinks
For "longest" questions, you may move left by one only when the window is invalid, so its size never falls. The window can be invalid for a while, but its size always equals the best found so far. This removes the inner loop, but is harder to explain. Mention it, and write the clear version.
## Correctness
**Invariant:** after the inner loop, `left` is the smallest start for which `[left, right]` is valid.

Start: true for one item. Step: adding an item can only make validity worse, so the new smallest start is at or after the old one. The inner loop stops at the first valid start, which is therefore the smallest. Since the longest valid window ending at `right` starts at `left`, taking the maximum over all `right` is correct.

**Cost:** left and right each move at most n times. With O(1) work per add and remove, the total is O(n).
## Code
Exactly k distinct values, and a window over any associative operation.
```python
from collections import Counter

def count_exactly_k(a, k):
    def at_most(k):
        count, left, total = Counter(), 0, 0
        for right, x in enumerate(a):
            count[x] += 1
            while len(count) > k:
                count[a[left]] -= 1
                if count[a[left]] == 0:
                    del count[a[left]]
                left += 1
            total += right - left + 1        # windows that end at right
        return total
    return at_most(k) - (at_most(k - 1) if k > 0 else 0)

class WindowAggregate:                       # works for gcd, max, matrix product
    def __init__(self, combine):
        self.f, self.front, self.back, self.back_all = combine, [], [], None

    def push(self, x):
        self.back.append(x)
        self.back_all = x if self.back_all is None else self.f(self.back_all, x)

    def pop(self):                           # removes the oldest
        if not self.front:
            total = None
            while self.back:
                x = self.back.pop()
                total = x if total is None else self.f(x, total)
                self.front.append(total)
            self.back_all = None
        self.front.pop()

    def value(self):
        if not self.front:
            return self.back_all
        top = self.front[-1]
        return top if self.back_all is None else self.f(top, self.back_all)
```
## Why
| Question | Best tool | Why not a window |
|---|---|---|
| Longest part with at most k distinct | Sliding window | - |
| Subarrays with sum k, negatives allowed | Prefix sum + map | Sum is not monotonic |
| Shortest part with sum at least k, negatives allowed | Prefix sums + monotonic deque | Same reason |
| Best subsequence (gaps allowed) | Dynamic programming | Not continuous |
| Fixed-size window maximum | Monotonic deque | A plain window cannot remove a maximum |
## Worked example
**Shortest window of `s = "ADOBECODEBANC"` that contains A, B and C.**

| Right reaches | Window becomes enough | Shrink to | Length |
|---|---|---|---|
| C at 5 | `ADOBEC` | `ADOBEC` (A is needed) | 6 |
| A at 10 | after dropping the first A at 5, enough again at 10 | `CODEBA` | 6 |
| C at 12 | after dropping C at 5, enough again at 12 | `BANC` | 4 |

At right = 10 the window is `DOBECODEBA`. Letters D, O, B, E at the front are extra, so it shrinks to `CODEBA`. The answer is `BANC`. Note that extra letters are kept as *negative* needs, which is what lets the loop know they can be dropped.
## Critical thinking
? Design a rate limiter: at most 100 requests per user in any 60 seconds, for 50 million users.
An exact window stores up to 100 timestamps per user: 8 bytes x 100 x 50 million = 40 GB in the worst case. An approximation keeps two counters per user: the last full minute and the current one. Estimate = current + previous x (share of the old minute still in the window). It assumes even traffic inside a minute, so it can be wrong, but uses about 16 bytes per user. State the error and ask if it is acceptable.
? The window works on text in memory. Now events arrive up to 5 minutes late. What changes?
Arrival order is no longer event order. You need event time, a *watermark* that says "I believe everything before T has arrived", and a rule for later data: drop it, or correct the old result. Memory grows with the allowed lateness. This is the core design of stream processors such as Flink.
? Find the shortest subarray with sum at least k when values may be negative. Why does the window fail, and what replaces it?
With a negative value, shrinking can increase the sum, so stopping at the first failure is wrong. Use prefix sums P and find the closest i < j with P[j] - P[i] >= k. Keep a deque of candidate i with increasing P. Drop from the back any P[i] >= P[j], since j is later and smaller. Pop from the front while the condition holds. O(n).
? Someone optimises by checking validity with `len(set(window))` at every step. The tests pass. What do you say in review?
It is O(n x window). With window size near n it is quadratic, and tests with short strings hide that. Ask for a count map with O(1) update, and add a performance test with one long input.
## FAQ
? Fixed-size or variable-size: how do I know?
If the size is given, add one and remove one each step. If the size is the answer, use the grow and shrink form.
? Where do I update the answer?
Longest: after shrinking, when the window is valid. Shortest: inside the shrink loop, while it is still valid.
? Does it work on linked lists or streams?
Yes, if you can keep the current window. Both ends only move forward.

## Concept
A **window** is a continuous part of the input, from `left` to `right`. You keep a small summary of what is inside, such as a sum or a count for each letter.

1. Move `right` one step and add the new item to the summary.
2. While the window breaks the rule, remove the item at `left` from the summary and move `left` one step.
3. Now the window is the longest valid one that ends at `right`. Compare it with the best so far.

For the *shortest* part that reaches a goal, turn it around: shrink while the window is still good, and record the answer before each shrink.

The loop inside a loop looks like O(n^2), but `left` never moves back. In total it makes at most n steps, so the whole run is O(n).

## Problem
"Find the longest part of a log without a repeated user." "Find the shortest period in which sales passed one million." There are about n^2 / 2 continuous parts. For 100,000 items this is 5 billion parts, and checking each one costs even more.

Neighbouring parts are almost the same. The part from 5 to 20 and the part from 5 to 21 differ in *one* item. The simple way forgets this and starts again each time. A window reuses it.

## Pros and cons
+ O(n) time, and memory only for the summary
+ Works on streams: items are read once and in order
+ One template solves "longest", "shortest" and "count" questions
- Needs a rule that shrinking can repair. Negative numbers break this for sums
- The summary must support *removing* an item. Counts and sums do, a maximum does not (use a monotonic deque)
- It is easy to record the answer at the wrong moment

=== lists
title: Linked lists
kind: Data structure
viz: reverse
problems: Reverse a linked list
drop: 0,1,2,3
## Under the hood
### What a node really costs
On a 64-bit machine a singly linked node with an 8-byte value holds 16 bytes, and the allocator usually adds more. In Java, a node with a header, a value reference and two links takes 24 to 40 bytes, plus the boxed value. An array of the same integers needs 4 to 8 bytes each.

Speed is worse than size. Each `node.next` depends on the previous load, so the processor cannot start the next one early. If the nodes are spread in memory, each step may cost about 100 ns. An array scan reads many items per nanosecond.

### Variants worth knowing
- **Sentinel nodes:** a fake head and tail so that insert and remove never check for null. This is the best practical trick for correct code.
- **Circular list:** the tail points to the head. Good for round-robin schedulers.
- **Intrusive list:** the links live inside your object. No extra allocation, and one object can be in several lists. Used in the Linux kernel.
- **Unrolled list:** each node holds a small array. Most of the cache speed of arrays, with cheap inserts.
- **Skip list:** extra levels of links give O(log n) search.

### Concurrency
Linked nodes suit lock-free code because one compare-and-swap can publish a change. A lock-free stack swaps its head. The danger is the **ABA problem**: a thread reads head A, others remove A, remove B, and put A back. The swap then succeeds although B is gone. Fixes are version counters on the pointer, hazard pointers, or garbage collection.
## Correctness
**Reversal invariant:** before each step, `prev` is the head of the reversed first part, `head` is the start of the untouched rest, and together they contain every node exactly once.

Start: prev is empty and head is the full list. Step: we save the rest, point the node at prev, and move both. No node is lost, because the rest was saved first. End: head is empty, so prev holds all nodes in reverse order. The rest gets shorter by one each time, so it stops.
## Code
Reverse in groups of k, using a sentinel. It combines the usual pointer skills in one problem.
```python
class ListNode:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def reverse_groups(head, k):
    dummy = before = ListNode(None, head)
    while True:
        end = before
        for _ in range(k):                   # find the end of this group
            end = end.next
            if end is None:
                return dummy.next            # a short last group stays as it is
        first, after = before.next, end.next
        prev, node = after, first
        while node is not after:             # reverse inside the group
            node.next, prev, node = prev, node, node.next
        before.next = end                    # connect the earlier part
        before = first                       # first is now the last of its group
```
## Why
| Operation | Array list | Linked list | Winner in practice |
|---|---|---|---|
| Read position k | O(1) | O(k) | Array |
| Scan all | O(n), cached | O(n), cache misses | Array, often 10 times or more |
| Insert at front | O(n) | O(1) | List, or a deque |
| Remove a node you hold | O(n) | O(1) doubly linked | List |
| Split or join two lists | O(n) | O(1) with the nodes in hand | List |
| Keep pointers to items valid | No, growth moves them | Yes | List |

The short version: choose a linked list for **stable identity and O(1) moves**, not for speed of traversal.
## Worked example
**Reverse `1 → 2 → 3 → 4 → 5` in groups of 2.**

1. Group 1, 2. `before` is the sentinel, `after` is 3. Reverse: 2 → 1 → 3. List: 2 → 1 → 3 → 4 → 5.
2. `before` is now node 1. Group 3, 4, `after` is 5. Reverse: 4 → 3 → 5. List: 2 → 1 → 4 → 3 → 5.
3. `before` is node 3. Only one node remains, so stop.

Result: 2 → 1 → 4 → 3 → 5. Starting `prev` at `after`, not at None, connects the group to the rest without extra code.
## Critical thinking
? A textbook says "inserting in the middle: list O(1), array O(n)". Measurements show the array winning up to thousands of items. Explain.
The O(1) ignores finding the place, which is O(n) with a likely cache miss per step. The array's O(n) shift is a memmove that moves tens of bytes per nanosecond. With 1,000 items of 8 bytes, the shift touches 8 KB, all in L1 cache. The Big-O is equal once you include the search, and the constants favour the array heavily.
? How do you delete a node from a singly linked list if you have only a pointer to that node?
Copy the next node's value into it, then remove the next node. It fails for the last node, and it silently breaks anyone who held a pointer to the next node. It is a clever interview answer and a dangerous production one. Say both.
? You need a list that many threads read and one thread sometimes changes. How do you avoid locks for readers?
Copy the changed node, prepare it fully, then switch one pointer atomically. Readers see the old or the new version, never a mix. The hard part is when to free the old node: wait until all readers that could hold it are finished. This is RCU (read-copy-update) in the Linux kernel. In a garbage-collected language the collector does it for you.
? Recursion makes list reversal elegant. Why might you refuse it in review?
It uses O(n) stack. A list with 100,000 nodes will crash many programs, and the input length is often controlled by users. The iterative version is just as short and uses O(1) space.
## FAQ
? Singly or doubly linked?
Doubly if you must remove a given node or walk backwards. It costs one more pointer per node and more updates per change.
? What does Java's `LinkedList` or Python's `deque` use?
Java's `LinkedList` is doubly linked. Python's `deque` is a doubly linked list of 64-item blocks, so it is an unrolled list.
? Can I binary search a sorted linked list?
You could halve the comparisons, but reaching the middle costs O(n), so there is no gain. Add levels and you have a skip list.
? How do I sort a linked list?
Merge sort: O(n log n) time and no random access. Splitting uses the slow and fast pointers.
=== fastslow
title: Fast and slow pointers
short: Fast, slow pointers
kind: Algorithm
summary: Two pointers at different speeds find cycles, middles and lengths with constant memory.
viz: cycle
use: Finding a loop with O(1) memory; Finding the middle in one pass; Sequences where the next value depends only on the current one
avoid: You can afford a visited set and want simple code; Graphs where a node has several next nodes
remember: Phase 1: they meet if there is a loop; Phase 2: restart one from the head to find the loop start; The method needs exactly one "next" per item
problems: Find where a cycle starts
take: lists:3
## Concept
Any sequence where each item has exactly one next item is a *functional graph*. Because the number of items is finite, it either ends or enters a loop. Its shape is like the Greek letter rho: a tail of length a, then a cycle of length c.

A visited set finds the loop with O(n) memory. Floyd's method uses two pointers and O(1) memory.
## Under the hood
### Where they meet
Let slow and fast meet after t steps. Slow is at position t, and fast at 2t. They are at the same node, so the difference t is a multiple of c. So t is the first multiple of c that is at least a (or c itself when a = 0). This is never more than a + c, so phase 1 takes at most n steps.

### Why phase 2 finds the start
Slow has walked t steps, a multiple of c. From there, a more steps bring it to position t + a. That is a steps plus whole loops, which is the start of the cycle. A pointer from the head also arrives there after a steps. Before that, the head pointer is still on the tail, so they cannot meet earlier.

### Brent's method
Keep a saved position and move one pointer. At steps 1, 2, 4, 8, ... save the current position. When the moving pointer returns to the saved one, the distance is the cycle length. It evaluates "next" about a third fewer times than Floyd on average, which matters when "next" is expensive, for example a hash function.

### Pollard's rho
To factor n, follow x → x^2 + 1 modulo n. Modulo an unknown factor p, this sequence enters a loop after about sqrt(p) steps, by the birthday effect. Floyd's method finds it without storing anything, and a gcd reveals p. This is a serious number theory algorithm built on this simple trick.
## Correctness
**They always meet in a loop.** When both are in the cycle, let g be the distance from fast forward to slow, between 0 and c - 1. Each step fast gains one, so g becomes g - 1. After at most c - 1 steps g is 0. Fast cannot jump over slow, because the gap changes by exactly 1.

**What about speeds 1 and 3?** The gap changes by 2. If c is even and the gap is odd, they may never meet from that position. Speed 2 is the choice that always works.
## Code
Find a repeated number without changing the array, and split a list at the middle.
```python
def find_duplicate(nums):            # n + 1 values, each from 1 to n
    slow = fast = 0
    while True:
        slow, fast = nums[slow], nums[nums[fast]]
        if slow == fast:
            break
    slow = 0
    while slow != fast:
        slow, fast = nums[slow], nums[fast]
    return slow

def cycle_shape(step, start):        # Brent: (tail length, cycle length)
    power = length = 1
    saved, x = start, step(start)
    while saved != x:
        if power == length:
            saved, power, length = x, power * 2, 0
        x, length = step(x), length + 1
    a = b = start
    for _ in range(length):
        b = step(b)
    tail = 0
    while a != b:
        a, b, tail = step(a), step(b), tail + 1
    return tail, length
```
## Problem
A list walk that never ends freezes a program. Checking "have I been here?" with a set costs memory proportional to the list, and needs hashing by identity. In small devices, in debuggers that inspect broken memory, or in number theory with 10^12 steps, that memory is not available.
## Why
| Method | Time | Memory | Best when |
|---|---|---|---|
| Visited set | O(n) | O(n) | Simple code, general graphs |
| Mark the nodes | O(n) | One bit per node | You may change the data |
| Floyd | O(n), about 3 "next" calls per step | O(1) | Read-only data |
| Brent | O(n), fewer calls | O(1) | "next" is expensive |
| DFS with colours | O(V + E) | O(V) | Several next nodes |
## Pros and cons
+ O(1) memory and does not change the data
+ One pass finds a middle or the k-th item from the end
+ Works on any repeated function, not only lists
- Only for sequences with one successor per item
- More steps than a visited set, so sometimes slower
- The proof is not obvious, so readers need a comment
- "Middle" is ambiguous for an even length
## Worked example
**Find the duplicate in `[1, 3, 4, 2, 2]`.** Read each value as "go to this index". From index 0: 0 → 1 → 3 → 2 → 4 → 2 → 4 → ...

- The tail is 0, 1, 3 and the cycle is 2, 4. Two indexes hold the value 2 (index 3 and index 4), so two arrows point to index 2. The cycle start is the duplicate.
- Phase 1: slow visits 1, 3, 2, 4 and fast visits 3, 4, 4, 4. They meet at 4.
- Phase 2: slow restarts at 0. Pairs (slow, fast): (1, 2), (3, 4), (2, 2). They meet at **2**.

Index 0 is safe as a start because no value is 0, so nothing points back to it.
## Critical thinking
? Why can this not detect cycles in a general directed graph?
A node may have several outgoing edges, so "the next node" is not defined. A single walk could miss the cycle completely. You need to explore all edges and know which nodes are on the current path: DFS with three colours.
? A nightly job follows "parent" links in a customer table, and sometimes hangs. How do you find and prevent the problem?
A bad update created a loop. For detection, walk with fast and slow pointers, or limit the depth and report the row. For prevention, check on write: when setting parent of x to p, walk up from p and refuse if you reach x. With concurrent writers, two valid changes can create a loop together, so the check needs a lock or a serializable transaction.
? A random number generator with 32 bits of state repeats earlier than expected. How long is its cycle likely to be?
If "next" behaves like a random function on N states, the tail and cycle are each about sqrt(pi x N / 8) on average. For N = 2^32, that is about 41,000, not 4 billion. Good generators use a *bijection* designed to have one full cycle. Brent's method can measure this.
? You use fast and slow to find the middle of a list for merge sort. Your sort never ends for two items. Why?
If fast starts at the head, slow stops at the *second* of two items, and splitting after slow gives a list of 2 and a list of 0. The recursion never shrinks. Start fast at `head.next`, so slow stops at the first middle.
## FAQ
? How do I find the length of the cycle?
From the meeting point, walk until you return, and count.
? How do I find the k-th node from the end?
Move one pointer k steps ahead, then move both. When the first one ends, the second is at the k-th from the end. Check for lists shorter than k.
? Must the start be the head?
Yes for phase 2. The proof uses the distance from the head.
=== lru
title: LRU cache
short: LRU cache
kind: Data structure
summary: Keep the most recently used items, and remove the one unused for longest, in O(1).
viz: lru
use: Repeated reads with recent items popular again; A slow source behind a small fast memory
avoid: Large scans read each item once; All items are equally popular; Correct data must always be fresh
remember: Map for finding, list for order; Reads change the order, so reads need a lock; Measure the hit rate before you tune anything
problems: LRU cache
take: lists:0,1,2
## Concept
A cache works because of **locality**: what was used recently is likely to be used again. LRU turns that idea into a rule for what to remove.

Two structures share the same nodes. The hash map answers "where is key k?" The doubly linked list keeps nodes from oldest to newest use. Every operation is a few pointer changes.
## Under the hood
### How good is LRU?
- **Belady's rule** (remove the item needed furthest in the future) is optimal but needs to know the future. It is used to judge other policies.
- With size k, LRU makes at most k times more misses than the best possible policy on *any* sequence, plus a constant. No deterministic policy can guarantee better (Sleator and Tarjan). If you compare with an optimal cache of *half* the size, LRU has at most about twice the misses.
- LRU is a **stack algorithm**: a larger cache always contains everything the smaller one would. So more memory never lowers the hit rate. FIFO does not have this property (*Belady's anomaly*).

That stack property has a practical use. For each access, count how many different keys were used since the last access to this key (*reuse distance*). A cache of size k hits exactly when this distance is less than k. One pass over a log therefore gives the hit rate for **every** cache size at once.

### Where LRU fails, and what replaced it
A scan of k + 1 items in a loop gives a hit rate of zero. One nightly report can empty the whole cache.

| Policy | Idea | Used in |
|---|---|---|
| CLOCK | One "used" bit per item, a hand sweeps around | Operating systems, databases |
| Segmented or midpoint LRU | New items start in the middle or in a trial area | MySQL InnoDB |
| Sampled LRU | Check a few random keys, remove the oldest | Redis |
| ARC, LIRS | Balance recent use against frequent use | Storage systems |
| W-TinyLFU | A Count-Min sketch decides if a new item deserves the place | Caffeine (Java) |

### Concurrency
In strict LRU a *read* moves a node, so every read needs the lock. This limits throughput more than the policy helps. Solutions: shards with separate locks, a "used" bit in place of moving, or a buffer of reads that is applied in batches.
## Correctness
**Invariant:** the map and the list hold exactly the same nodes, and the list is ordered by last use.

`get` moves one node to the newest end, so the order stays correct. `put` on a full cache removes the first real node, which is the least recently used by the invariant, and deletes the same key from the map. Every step changes both structures or neither. If your language can throw between the two changes, this is where the bug will be.
## Code
LFU in O(1): remove the least *frequently* used, and the oldest among equals. A common follow-up.
```python
from collections import OrderedDict, defaultdict

class LFUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.value, self.count = {}, {}
        self.groups = defaultdict(OrderedDict)   # count -> keys, oldest first
        self.lowest = 0

    def _touch(self, key):
        c = self.count[key]
        del self.groups[c][key]
        if not self.groups[c]:
            del self.groups[c]
            if self.lowest == c:
                self.lowest = c + 1              # this key moves to c + 1
        self.count[key] = c + 1
        self.groups[c + 1][key] = None

    def get(self, key):
        if key not in self.value:
            return None
        self._touch(key)
        return self.value[key]

    def put(self, key, value):
        if self.capacity <= 0:
            return
        if key in self.value:
            self.value[key] = value
            self._touch(key)
            return
        if len(self.value) == self.capacity:
            old, _ = self.groups[self.lowest].popitem(last=False)
            if not self.groups[self.lowest]:
                del self.groups[self.lowest]
            del self.value[old], self.count[old]
        self.value[key], self.count[key], self.lowest = value, 1, 1
        self.groups[1][key] = None
```
## Problem
A database read takes 1 ms and a memory read takes 100 ns. If 95% of reads hit the cache, the average is about 0.05 ms, 20 times better. But memory is limited, so you must choose what to remove. A hash map alone has no idea of age. A list alone cannot find a key without scanning.
## Why
| Structure | Find key | Move to newest | Remove oldest |
|---|---|---|---|
| Hash map with timestamps | O(1) | O(1) | O(n) scan |
| Sorted tree by time | O(log n) with a map | O(log n) | O(log n) |
| Array in order of use | O(n) | O(n) | O(1) or O(n) |
| Map + doubly linked list | O(1) | O(1) | O(1) |

In Python, `OrderedDict` with `move_to_end` is exactly this. In Java, `LinkedHashMap` in access order is.
## Pros and cons
+ Every operation is O(1)
+ Adapts quickly when popular items change
+ More memory never makes the hit rate worse
+ Easy to explain and to test
- One scan can empty it
- Ignores how *often* an item is used
- Every read changes shared state, which hurts many-core speed
- About two extra pointers and a map entry per item
## Worked example
**Capacity 2. Operations: put A, put B, get A, put C, get B.**

| Operation | Order (oldest first) | Result |
|---|---|---|
| put A | A | |
| put B | A, B | |
| get A | B, A | hit |
| put C | A, C | B is removed |
| get B | A, C | miss |

**FIFO** would remove A in step 4 and keep B, because it ignores the read. The reuse distance of the second A access is 1 (only B came between), so any cache of size 2 or more hits.
## Critical thinking
? The hit rate rises from 90% to 95%. Is this a small improvement?
Misses fall from 10% to 5%, so the load on the database is cut in **half**. With 1 ms misses and 0.01 ms hits, the average falls from about 0.109 to 0.0595 ms. Always reason about the *miss* rate. At 99%, one more percent removes all remaining misses.
? A cached item is updated in the database. Design the invalidation, and describe the race you must avoid.
Delete the key after the database commit. Race: reader R misses and reads the old value. Writer W updates and deletes the key. R then stores the old value, which now lives until it expires. Fixes: leases (memcached gives a token on a miss, and a delete cancels it), versioned values, or short expiry as a safety net. Say clearly that a cache plus a database without such rules is only eventually correct, and sometimes not even that.
? Your cache holds items from 100 bytes to 10 MB. Is LRU by count still sensible?
No. One large item may push out thousands of small useful ones. Limit by bytes and weigh the value: hits per byte, or cost to rebuild per byte (GreedyDual-Size). A simple rule such as "do not cache items above 1 MB here" often gives most of the gain.
? All 200 servers restart after a deploy. The database falls over. Why, and what do you do?
Empty caches send every read to the database, and many ask for the same key at once. Restart in small groups, let one request per key load while others wait, warm the cache from a recent key list, and limit the total load rate to the database. Treat a cache that the system cannot live without as a critical dependency, and test starting cold.
## FAQ
? LRU or LFU?
LRU adapts fast. LFU protects items that are popular for a long time, but old popularity can block new items unless counts fade. Modern caches mix the two.
? Does an LRU cache need expiry times?
They solve different problems. LRU limits memory. Expiry limits how old data can be. Most real caches need both.
? How is it different from a hash map with a size limit?
The size limit alone does not say *what* to remove. The policy is the interesting part.
? Is strict order important?
Rarely. Sampling 5 to 10 random keys and removing the oldest of them comes close to true LRU and needs no list.
=== stacks
use: Nested things: brackets, tags, function calls; Undo, and going back; Turning recursion into a loop
avoid: Fair waiting lines: use a queue; You need items from the middle; You need the smallest or largest item: use a heap
remember: The newest item leaves first; A dynamic array is the best stack; Check for an empty stack before each pop
hide: race
title: Stacks
short: Stacks
kind: Data structure
viz: brackets
problems: Valid brackets
drop: 0,3,4
skip: Traps
## Under the hood
### The call stack is a stack
Every function call pushes a *frame*: return address, saved registers and local variables. The return pops it. This is why recursion depth is limited: the stack has a fixed size, often 8 MB for the main thread on Linux and 512 KB to 1 MB for others. With 100-byte frames, 8 MB allows about 80,000 calls. Python adds its own limit of about 1,000.

Any recursion can become a loop with your own stack. Push what the frame would hold: the arguments, and *where to continue*. That second part is what people forget in postorder walks.

### Two implementations
| | Dynamic array | Linked nodes |
|---|---|---|
| Push | O(1) amortized | O(1) worst case |
| Cache use | Excellent | Poor |
| Memory | Some free capacity | One pointer per item |
| Lock-free version | Hard | Simple with compare-and-swap (Treiber stack) |

Use the array unless you need lock-free or strict latency.

### Stacks and languages
A stack recognises nested structure that a fixed number of counters or states cannot. This is the difference between regular languages and context-free ones, and it is why you cannot check arbitrary nested brackets with a classical regular expression. The JVM and CPython's bytecode are stack machines: `a + b * c` becomes push a, push b, push c, multiply, add.
## Correctness
**Bracket matching invariant:** the stack holds exactly the opening brackets that are not yet closed, in order.

An opening bracket adds itself. A closing bracket must close the *most recent* open one, which is the top. If it does not match, no continuation can repair the text, so we may stop. At the end, the text is valid only if nothing is open.
## Code
Evaluate an expression with precedence and brackets, using two stacks.
```python
import re

def evaluate(text):
    rank = {"+": 1, "-": 1, "*": 2, "/": 2}
    numbers, ops = [], []

    def apply():
        op, b, a = ops.pop(), numbers.pop(), numbers.pop()
        numbers.append(a + b if op == "+" else a - b if op == "-"
                       else a * b if op == "*" else a / b)

    for token in re.findall(r"\d+|[-+*/()]", text):
        if token.isdigit():
            numbers.append(int(token))
        elif token == "(":
            ops.append(token)
        elif token == ")":
            while ops[-1] != "(":
                apply()
            ops.pop()
        else:                                # left to right for equal rank
            while ops and ops[-1] != "(" and rank[ops[-1]] >= rank[token]:
                apply()
            ops.append(token)
    while ops:
        apply()
    return numbers[0]

class MinStack:
    def __init__(self):
        self.items = []                      # (value, minimum so far)

    def push(self, x):
        self.items.append((x, min(x, self.items[-1][1]) if self.items else x))

    def pop(self):
        return self.items.pop()[0]

    def minimum(self):
        return self.items[-1][1]
```
## Why
| Situation | Structure | Reason |
|---|---|---|
| Finish the newest work first | Stack | Nesting |
| Serve in order of arrival | Queue | Fairness |
| Serve by importance | Heap | Order by priority |
| Undo and redo | Two stacks | Undo pops one and pushes to the other |
| Next larger item | Monotonic stack | Drops items that can never win |
## Worked example
**Evaluate `2 + 3 * (4 - 1)`.**

| Token | Numbers | Operators | Why |
|---|---|---|---|
| 2 | 2 | | |
| + | 2 | + | |
| 3 | 2 3 | + | |
| * | 2 3 | + * | * is stronger than +, so + waits |
| ( | 2 3 | + * ( | |
| 4 | 2 3 4 | + * ( | |
| - | 2 3 4 | + * ( - | A bracket stops the comparison |
| 1 | 2 3 4 1 | + * ( - | |
| ) | 2 3 3 | + * | 4 - 1 = 3 |
| end | 11 | | 3 * 3 = 9, then 2 + 9 = 11 |

The operator stack always has increasing strength between brackets. It is itself a monotonic stack.
## Critical thinking
? Convert recursive postorder traversal to a loop. Why is it harder than preorder?
In preorder the work is done before the children, so nothing remains to do after them. In postorder the parent must run *after* both children, so the stack must remember which stage each node is in. Push (node, visited) pairs: the first time push it back as visited, then its children. The second time, output it.
? Users can undo in a document editor with several people editing at once. Is a stack enough?
No. A global stack would undo someone else's change. Each user needs their own history, and undoing an older action means changing it to fit all later edits (operational transformation or CRDTs). The stack models one timeline. Shared editing has many.
? Your parser crashes on a customer file with 50,000 nested arrays. It is valid input. What are your options?
Set a documented depth limit and return a clear error, which is what many JSON libraries do. Or use an explicit stack so depth is limited by heap memory. Or run on a thread with a larger stack, which only moves the limit. For public input choose a limit in any case, because deep nesting is a cheap attack.
? Can you sort with only stacks?
With two stacks, yes, in O(n^2): move items to the second stack, keeping it sorted. With one stack you can only produce some orders: exactly those without the pattern "2, 3, 1" in the input. This was shown by Knuth, and the count of sortable orders of n items is the Catalan number.
## FAQ
? Why is a stack overflow different from running out of memory?
The call stack is a separate, small, fixed area. You can overflow it while gigabytes of heap are free.
? Does Java have a good stack class?
Use `ArrayDeque`. The old `Stack` class locks on every call and exposes index access.
? Is a stack always LIFO?
Yes, by definition. If you need the middle, you need another structure.

## Concept
A **stack** has two main operations. `push` puts an item on top. `pop` takes the top item away. `peek` looks at the top without taking it. This order is called LIFO: last in, first out.

A dynamic array is enough: the end of the array is the top. Adding and removing at the end moves nothing, so both are O(1) (amortized for push).

The power is in the limit. Because only the top can be touched, the stack always shows **what is still open, with the most recent first**. A closing bracket must match the top. A function that ends returns to the top. An undo reverses the top.

## Problem
You are in the middle of something. A smaller task starts, and you must finish it before you can go back. Inside it, an even smaller one starts. How do you remember where to return to?

With separate variables you would need one for each level, and you do not know the number of levels in advance. If you scan back to look for the last open bracket, each step can cost O(n). A stack holds any depth and always has the right answer on top.

## Pros and cons
+ Every operation is O(1), and all work is at one end of one array: very fast
+ The small interface prevents mistakes and makes the order clear
+ An explicit stack replaces recursion, so deep input cannot overflow the call stack
- No access to items in the middle, and no search
- Under heavy load, the oldest work can wait forever at the bottom
- Hidden state: a missing pop on an error path breaks everything after it

=== queue
title: Queues and ring buffers
short: Queues
kind: Data structure
summary: First in, first out. The structure that stands between fast producers and slow consumers.
viz: ringbuf
use: Fair processing in arrival order; Connecting two parts that run at different speeds; BFS and sliding windows
avoid: Some items are more urgent: use a heap; You need to search or remove from the middle
remember: Every queue needs a size limit; Waiting time explodes near full load; Never use list.pop(0)
problems: Bounded blocking queue
take: stacks:0,3
## Concept
A queue gives two promises: order (first in, first out) and *decoupling*. The producer does not wait for the consumer, as long as there is room.

A **ring buffer** is the best implementation in memory. It is a fixed array with two counters. `head` is the next item to read, `tail` the next free slot. When a counter passes the end, it wraps to the start. Nothing is ever moved.

A **deque** allows adding and removing at both ends.
## Under the hood
### Full or empty?
If head and tail are *positions*, then head == tail means both "empty" and "full". There are three solutions: keep a separate size, leave one slot unused, or let the counters grow forever and take them modulo the capacity only when you access the array. With the last one, size is `tail - head`. If the capacity is a power of two, `& (capacity - 1)` replaces the slow modulo, and counter overflow is harmless.

### Fast between two threads
With **one producer and one consumer**, no lock is needed. Only the producer writes `tail`, and only the consumer writes `head`. The producer writes the item first and then publishes `tail` with release ordering. The consumer reads `tail` with acquire ordering. Two details give large gains:

- Put head and tail on **different cache lines**. Otherwise each write invalidates the other core's copy (*false sharing*).
- Each side keeps a local copy of the other's counter and refreshes it only when the queue looks full or empty.

This is the design of the LMAX Disruptor and of network card rings.

### Why queues fill up
For random arrivals and random service times (the M/M/1 model), the average wait in the queue is `S x u / (1 - u)`, where S is the service time and u the utilisation.

| Utilisation | Average wait |
|---|---|
| 50% | 1 x S |
| 80% | 4 x S |
| 90% | 9 x S |
| 99% | 99 x S |

This is the most useful formula in capacity planning. It explains why a system that is "only 90% busy" already feels slow.
## Correctness
**Ring buffer invariant:** `0 <= tail - head <= capacity`, and the live items are at positions head, head + 1, ..., tail - 1, all modulo the capacity.

Push requires `tail - head < capacity`, so slot `tail % capacity` is not live and nothing is overwritten. Pop requires `head < tail`. Each operation changes one counter by one, so the invariant holds, and items leave in the order they entered.

**Queue from two stacks:** each item is pushed at most twice and popped at most twice. So n operations cost O(n) in total: O(1) amortized, although one pop can cost O(n).
## Code
A ring buffer that grows, usable at both ends.
```python
class RingDeque:
    def __init__(self, capacity=8):          # must be a power of two
        self.block, self.head, self.size = [None] * capacity, 0, 0

    def _slot(self, i):
        return (self.head + i) & (len(self.block) - 1)

    def _grow(self):
        items = [self.block[self._slot(i)] for i in range(self.size)]
        self.block = items + [None] * len(self.block)
        self.head = 0

    def push_back(self, x):
        if self.size == len(self.block):
            self._grow()
        self.block[self._slot(self.size)] = x
        self.size += 1

    def push_front(self, x):
        if self.size == len(self.block):
            self._grow()
        self.head = self._slot(-1)
        self.block[self.head] = x
        self.size += 1

    def pop_front(self):
        if not self.size:
            raise IndexError("empty")
        x, self.block[self.head] = self.block[self.head], None
        self.head = self._slot(1)
        self.size -= 1
        return x

    def pop_back(self):
        if not self.size:
            raise IndexError("empty")
        self.size -= 1
        i = self._slot(self.size)
        x, self.block[i] = self.block[i], None
        return x
```
## Problem
A web server receives bursts. Ten requests arrive in 1 ms, and each takes 5 ms. Without a queue you drop nine of them, or the callers block. With a queue the burst is absorbed and served in order.

The naive queue, an array with removal at index 0, moves every item on each removal. Draining n items costs O(n^2).
## Why
| Implementation | Push | Pop | Memory | Use when |
|---|---|---|---|---|
| Array, shift on pop | O(1) | O(n) | Tight | Never |
| Linked list | O(1) | O(1) | Pointer per item, allocations | Lock-free, many producers |
| Ring buffer | O(1) | O(1) | Fixed | Known limit, low latency |
| Growing ring or block deque | O(1) amortized | O(1) | Some slack | General use |
| Log on disk (Kafka) | O(1) | O(1), by position | Disk | Several readers, replay |
## Pros and cons
+ O(1) at both ends, with no movement of items
+ A ring buffer allocates nothing after start, so no garbage collection pauses
+ Smooths short bursts and separates components
+ Easy to observe: queue length and age tell you the health of a system
- Cannot fix a consumer that is slower *on average*: the queue only delays the failure
- Strict order means one slow item blocks all behind it (head-of-line blocking)
- A fixed size needs a decision about what happens when it is full
- Items in memory are lost if the process stops
## Worked example
**Ring of 4 slots: push A B C, pop twice, push D E F.**

| Step | Slots 0 to 3 | head | size |
|---|---|---|---|
| push A B C | A B C _ | 0 | 3 |
| pop, pop | _ _ C _ | 2 | 1 |
| push D | _ _ C D | 2 | 2 |
| push E | E _ C D | 2 | 3 |
| push F | E F C D | 2 | 4 |

E went to slot 0: (2 + 2) % 4. Reading from head gives C, D, E, F. The order is right although the array looks mixed. Now the ring is full, and a bounded queue must refuse, block or drop.
## Critical thinking
? Your queue grows for an hour every evening and then drains. Should you add consumers?
Perhaps not. Ask what the promise is. If work may be up to two hours old, the queue is doing its job, and is cheaper than more machines. If users wait for the result, you must size for the peak. Compute the largest delay: backlog divided by the drain rate. Alert on the *age of the oldest item*, not on the length.
? Under overload, all requests time out although the server is 100% busy. Explain and fix.
Clients wait 5 seconds, but the queue holds 10 seconds of work. The server processes only requests whose callers have already left: high throughput, zero useful work. Fixes: limit the queue to less than the timeout, drop expired items before starting them, serve newest first during overload, and make clients retry with backoff and a retry budget.
? You need "exactly once" processing from a queue. Is it possible?
Not as pure delivery: after a crash, the consumer cannot know if its acknowledgement arrived. You choose between "at most once" and "at least once". In practice, use at least once and make the *effect* happen once: idempotency keys, or storing the result and the queue position in the same transaction.
? One customer sends 1 million jobs and everyone else waits behind them. What do you change?
A single FIFO is fair to jobs, not to customers. Give each customer a queue and serve them in turn (deficit round robin if job sizes differ), or limit the number of active jobs per customer. Shuffle sharding also limits how many others one heavy customer can hurt.
## FAQ
? What is the difference between a queue and a message broker?
The broker adds storage, acknowledgements, several consumers and network access. The FIFO idea is the same, but order is usually promised only inside one partition.
? Is `collections.deque` thread safe?
Single append and popleft calls are atomic in CPython. For waiting and limits use `queue.Queue`.
? Why is BFS memory large?
The queue holds a whole level of the graph, and levels can grow exponentially.
? What is a priority queue?
Not a FIFO queue. It removes by importance and is usually a heap.
=== monostack
borrow: race=stacks
title: Monotonic stack and deque
short: Monotonic stack
kind: Algorithm
summary: Drop items that can never be an answer, and every "next larger" question becomes O(n).
viz: monostack
use: Next or previous larger or smaller item; Largest rectangle, trapped water, stock span; Maximum of each sliding window
avoid: You need all larger items, not the nearest; Items change after you have processed them
remember: The stack holds items that still wait for an answer; Pop order tells you two answers: the next and the previous; Decide what equal values do
problems: Days until warmer; Largest rectangle in a histogram; Sliding window maximum
take: stacks:4; windows:4
## Concept
Two items i < j compete to be "the nearest larger item to the right" for things before i, or "the maximum" for later windows. If the later one is at least as large, the earlier one is **dominated**: it leaves earlier and is not larger. It can never win again, so delete it.

What remains is always sorted. That is why the structure is called monotonic. The sorted order is a *result* of removing dominated items, not something you enforce for its own sake.
## Under the hood
### One pass gives two answers
Keep a stack with decreasing values. When x arrives and pops item p:

- x is the **next larger** item of p.
- The item now under p in the stack is the **previous larger or equal** item of p.

So at the moment of popping you know both borders of the range in which p is the maximum. The largest rectangle uses this with smaller values. So does "sum of subarray minimums": an item is the minimum of (distance to left border) x (distance to right border) subarrays.

### Equal values
If you count subarrays, each one must be assigned to exactly one minimum. Use strict on one side and non-strict on the other: "previous *strictly* smaller" and "next smaller *or equal*". With strict on both sides, subarrays with two equal minimums are counted twice.

### The hidden tree
The parent links of "previous smaller" form a **Cartesian tree**: heap order on values, inorder gives positions. The range minimum of (i, j) is the lowest common ancestor of i and j. The stack builds this tree in O(n). The same tree with random priorities is a treap.

### From stack to deque
A sliding window also needs to forget the *oldest* item. That is at the bottom of the stack, so use a deque: pop dominated items at the back, expired items at the front. The front is always the maximum.
## Correctness
**Invariant:** the stack holds exactly those positions whose next larger item has not been seen, in order, with values that never increase from bottom to top.

When x arrives, every waiting item smaller than x has its answer now, because nothing between was larger (otherwise it would have been popped earlier). These items are all at the top, because the stack is ordered. Items that are not smaller keep waiting. Then x itself waits.

**Cost:** each position is pushed once and popped at most once. Total at most 2n stack operations.
## Code
Sum of the minimums of all subarrays, and trapped rain water.
```python
def sum_of_minimums(a):
    total, stack = 0, []
    for i in range(len(a) + 1):
        # pop on >= : the right border is "next smaller or equal"
        while stack and (i == len(a) or a[stack[-1]] >= a[i]):
            m = stack.pop()
            left = stack[-1] if stack else -1        # previous strictly smaller
            total += a[m] * (m - left) * (i - m)
        stack.append(i)
    return total

def trapped_water(height):
    water, stack = 0, []
    for i, h in enumerate(height):
        while stack and height[stack[-1]] < h:
            floor = height[stack.pop()]
            if not stack:
                break
            left = stack[-1]
            water += (i - left - 1) * (min(height[left], h) - floor)
        stack.append(i)
    return water
```
## Problem
For every day in a year of prices, find the next day with a higher price. The direct way scans to the right from each day. In a falling market every scan runs to the end: O(n^2). The waste is that days 1, 2 and 3 all scan the same days to find the same peak.
## Why
| Tool | Next larger item | Window maximum | Notes |
|---|---|---|---|
| Direct scan | O(n^2) | O(n k) | Fine for tiny inputs |
| Heap | O(n log n) | O(n log n) with lazy delete | More general, slower |
| Balanced tree | O(n log n) | O(n log k) | Also gives the k-th value |
| Sparse table | O(n log n) build | O(1) per query | Any ranges, fixed data |
| Monotonic stack or deque | O(n) | O(n) | Only nearest, or windows that move forward |
## Pros and cons
+ O(n) total, O(1) amortized per item
+ Gives left and right borders in the same pass
+ Works on a stream
- Only answers questions about the *nearest* larger or smaller item
- One item can cost O(n) at a moment, although the average is constant
- Strict against non-strict comparison is a frequent bug
- Hard to recognise when the question is a story
## Worked example
**Largest rectangle in `[2, 1, 5, 6, 2, 3]`.** The stack holds positions with increasing heights.

| i | Height | Popped | Width | Area |
|---|---|---|---|---|
| 0 | 2 | - | | |
| 1 | 1 | height 2 | 1 | 2 |
| 2, 3 | 5, 6 | - | | |
| 4 | 2 | height 6 | 1 | 6 |
| 4 | 2 | height 5 | 2 | **10** |
| 5 | 3 | - | | |
| end | 0 | height 3 | 1 | 3 |
| end | 0 | height 2 | 4 | 8 |
| end | 0 | height 1 | 6 | 6 |

When height 5 is popped at i = 4, the item below it is position 1. So the rectangle covers positions 2 and 3: width 4 - 1 - 1 = 2. The bar of height 2 at position 4 can extend left to position 2, because taller bars were popped before it arrived.
## Critical thinking
? Prove that the inner while loop cannot make this O(n^2), to a sceptical reviewer.
Count pops, not loop runs. An item must be pushed before it is popped, and is pushed once. So the inner loop runs at most n times over the *whole* program. A single step may pop many items, but only because earlier steps pushed without popping. This is the aggregate method of amortized analysis.
? You need the maximum over the last 5 minutes for 10 million sensors. Is a deque per sensor a good design?
In the worst case (falling values) each deque holds every reading. At one per second that is 300 entries x 16 bytes x 10 million = 48 GB. If an error of a few seconds is fine, keep one maximum per 10-second block: 30 numbers per sensor. Exactness has a price, so ask what the alert really needs.
? Rain water can also be solved with two pointers in O(1) space. Which one do you present?
Two pointers, because it needs less memory and has a neat proof: the lower side limits the water, so that side is safe to settle. But show that you know the stack version adds water in horizontal layers, while two pointers adds it in columns. In 2D (a grid), neither works, and you need a heap that floods from the border inward.
? The question becomes "next item at least twice as large". Does the stack still work?
Domination still holds: if a later item is larger, it is a better answer for anything before both. But one arrival no longer resolves a clean top part: x may resolve the smaller items at the top and must stop where `2 x top > x`. The waiting items are no longer dominated just because x arrived, so do not delete them, and the stack stops being sorted. Scan from the right instead, keep a stack of candidates (increasing towards the bottom), and binary search in it: O(n log n).
## FAQ
? Should the stack be increasing or decreasing?
Looking for the next *larger*: keep decreasing. Next *smaller*: keep increasing. Think: "who is still waiting?"
? Store values or positions?
Positions. You usually need the distance, and the value is one lookup away.
? What is the trick with the extra 0 at the end?
It is smaller than everything, so it pops all remaining items and removes a second loop.
