# Big-O and real cost
id: complexity
summary: How to predict whether code will be fast enough before you run it.
viz: growth,doubling
---
## The problem it solves
Your code runs in 10 ms with 1,000 records. Will it work with 1,000,000? You cannot answer by timing it on your laptop, because timing depends on the machine and the test data.

Big-O answers a different question: **when the input grows, how fast does the work grow?** That lets you reject a bad design on a whiteboard, before anyone builds it.

## How it works
Count the steps as a function of n. Keep only the part that grows fastest. Drop constant factors.

- Two loops, one after another: O(n) + O(n) = O(n).
- A loop inside a loop, both over n: O(n^2).
- Halving the problem each step: O(log n).
- Halving, with O(n) work at every level: O(n log n).
- Trying "take or skip" for each item: O(2^n).

**Big-O is an upper bound.** Big-Omega is a lower bound. Big-Theta means both match. In interviews people say "Big-O" when they often mean Theta. Give the tightest bound you can.

**Worst, average and amortized are different ideas.**

- *Worst case*: the most expensive single input or operation.
- *Average or expected case*: the mean over random inputs, or over random choices the algorithm makes.
- *Amortized*: the average per operation over any long sequence, even the worst sequence. There is no luck involved.

### Why appending to a dynamic array is O(1) amortized
When the array is full, it doubles and copies everything. The copies cost 1 + 2 + 4 + ... + n, which is less than 2n. So n appends cost O(n) in total, or O(1) each on average. One single append can still cost O(n), which matters if you have a strict latency limit.

### Recursive cost
Multiply the number of calls by the work in each call. For divide and conquer of the form T(n) = a T(n/b) + O(n^d), compare d with log_b(a):

| Case | Result | Example |
|---|---|---|
| d > log_b(a) | O(n^d) | T(n) = T(n/2) + n gives O(n) |
| d = log_b(a) | O(n^d log n) | Merge sort: 2T(n/2) + n gives O(n log n) |
| d < log_b(a) | O(n^log_b(a)) | Tree walk: 2T(n/2) + 1 gives O(n) |

## Space cost
Count the extra memory you allocate, and **count the recursion stack**. A recursive walk of a tree uses O(h) space, where h is the height. For a tree shaped like a list, that is O(n).

## Pros and cons
+ Compares designs without building them
+ Does not depend on machine or language
+ Shows which part of a system will break first as data grows
- Hides constant factors: an O(n) scan of an array can beat an O(log n) tree when n is small
- Ignores memory layout, although a trip to main memory can cost around 100 times more than an L1 cache hit
- Says nothing about disk, network, or contention between threads

## Traps
- **Hidden loops.** In Python, `x in some_list`, `list.pop(0)`, slicing `a[1:]`, and `s += "x"` in a loop can each cost O(n).
- **Two inputs, one letter.** If you loop over users and orders, it is O(u * o), not O(n^2).
- **Forgetting key length.** Hashing a string of length L costs O(L), not O(1).
- **log base.** It does not matter in Big-O, because changing the base only changes a constant.

## At principal level
Big-O selects the candidates. Measurement selects the winner. Say both.

- **Tail latency.** Amortized O(1) can still give one slow request during a resize. Real-time systems spread the resize across many operations. Redis does this with its hash tables.
- **Which resource is the limit?** For a job over 5 TB, count disk reads and bytes sent over the network, not comparisons.
- **Capacity thinking.** "1 billion 8-byte ids is 8 GB as a packed array. In a typical hash set it is several times that." This kind of estimate often decides the design.
- **Attackers choose the worst case.** If users control the input, average-case promises are not safe by themselves.

## Problems
### Growable array | Easy | Amortized analysis
Build a dynamic array with `append` and `get`. Explain the cost of n appends. Do not use the built-in `append`.
@hint What happens to the total copy cost if you grow by 1 each time? What if you double?
@approach Keep a fixed-size block. When full, make a block twice as large and copy. Growing by a constant amount costs O(n^2) in total. Growing by a constant *factor* costs O(n).
@cost Append O(1) amortized and O(n) worst case. Get O(1). Space O(n), up to about half unused.
```python
class DynamicArray:
    def __init__(self):
        self.size = 0
        self.block = [None]          # pretend this has a fixed size

    def append(self, value):
        if self.size == len(self.block):
            bigger = [None] * (2 * len(self.block))
            for i in range(self.size):
                bigger[i] = self.block[i]
            self.block = bigger
        self.block[self.size] = value
        self.size += 1

    def get(self, i):
        if not 0 <= i < self.size:
            raise IndexError(i)
        return self.block[i]
```
@followup If you also shrink, shrink to half only when one quarter full. If you shrink at half full, alternating push and pop at the border causes a copy every time.

## Q&A
? Is O(n) always better than O(n log n)?
No. It is better once n is large enough. For real sizes, a smaller constant or better cache use can win. This is why good sort libraries switch to insertion sort, an O(n^2) algorithm, for very small ranges.
? What is the difference between amortized and average cost?
Average cost depends on probability: random input or random choices. Amortized cost is a guarantee over a whole sequence of operations, with no probability. Dynamic array append is amortized. Hash lookup is expected.
? Why is building a heap O(n) and not O(n log n)?
Most nodes are near the bottom and can move down only a little. Half the nodes move 0 levels, a quarter move at most 1, an eighth at most 2. The sum is bounded by a constant times n.
? What is the lower bound for sorting, and when can you beat it?
Any sort that only compares items needs about n log n comparisons in the worst case, because there are n! possible orders and each comparison gives one bit. Counting sort and radix sort beat it because they use the values themselves, not only comparisons.
? How do you give the complexity of a graph algorithm?
Use both V (nodes) and E (edges). BFS is O(V + E) with an adjacency list, and O(V^2) with a matrix. In a dense graph E is close to V^2, so the choice of algorithm can change.

## Quiz
? A loop runs i = 1, 2, 4, 8, ... while i < n. Inside it, a second loop runs i times. What is the total cost?
* O(n)
- O(n log n)
- O(log n)
- O(n^2)
= The work is 1 + 2 + 4 + ... up to n, which is less than 2n. Multiplying the two loop counts gives a bound that is true but not tight.
? You append n items to a doubling array. What is the worst cost of one single append?
* O(n)
- O(1)
- O(log n)
- O(n^2)
= One append may trigger a full copy. The amortized cost is O(1), but the worst single operation is O(n).
? What is the space cost of a recursive walk over a balanced binary tree with n nodes?
* O(log n)
- O(1)
- O(n log n)
- O(n^2)
= The stack holds one path from the root, which is the height. For a balanced tree that is O(log n).
