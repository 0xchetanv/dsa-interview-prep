# Probabilistic structures
id: prob
summary: Accept a small, known error and save a huge amount of memory.
viz: bloom
---
## The problem it solves
Count the unique visitors of a site with a billion users. An exact hash set needs many gigabytes. For each page and each day, that is impossible.

But does the business need "482,113,907", or is "about 482 million" enough? If a **small and known** error is fine, a few kilobytes will do.

These structures also **merge**. Each machine builds its own, and you combine them at the end. Exact unique counts cannot be combined by adding, because one user may appear on two machines.

## How it works
| Question | Structure | Kind of error |
|---|---|---|
| Have I seen this item? | Bloom filter | Sometimes "yes" by mistake. Never "no" by mistake |
| How many different items? | HyperLogLog | A few percent or less, high or low |
| How often did this item appear? | Count-Min Sketch | Can be too high, never too low |
| A fair random sample of a stream? | Reservoir sampling | None: the sample is exactly uniform |
| What is the p99? | t-digest, KLL | Small error in rank |

**Bloom filter.** A bit array and k hash functions. To add an item, set k bits. To check, look at the same k bits. If any is 0, the item was **definitely never added**. If all are 1, it was *probably* added. About 10 bits per item with 7 hash functions gives close to 1% false positives, for items of any size.

**HyperLogLog.** Hash each item. A hash that starts with 20 zeros is rare, so seeing one suggests about a million different items. One such guess is very noisy, so split items into m groups and combine. The typical error is 1.04 / sqrt(m). With 16,384 groups that is about 0.8%, in 12 KB.

**Count-Min Sketch.** A few rows of counters, each row with its own hash. Add 1 in every row. To read, take the *smallest* value, because collisions only add.

**Reservoir sampling.** Keep the first k items. For item number i (from 1, with i > k), keep it with probability k / i, replacing a random one. At the end every item had the same chance.

## Pros and cons
+ Constant or very small memory, even for billions of items
+ Can be merged across machines and time periods
+ The error can be calculated in advance
- Answers are not exact, so do not use them for billing or security decisions alone
- A normal Bloom filter cannot delete and cannot list its items
- You must choose the size before you know the data

## Traps
- **Mixing up the error direction.** A Bloom filter has false *positives*, never false negatives.
- **Filling a Bloom filter past its planned size.** The error grows quickly, with no warning.
- **Merging sketches with different sizes or hash functions.** It gives nonsense.
- **Count-Min for rare items.** The error depends on the *total* count, so small counts can be very wrong.

## At principal level
- **Ask what a wrong answer costs.** A Bloom filter in front of a disk is safe: a false positive only costs one extra read. The same filter to decide "this payment was already processed" would drop real payments.
- **Choosing sizes.** For n items and false positive rate p, the bits needed are `-n x ln(p) / (ln 2)^2`, and the number of hashes is `(bits / n) x ln 2`. Halving p costs about 1.44 more bits per item.
- **Unions are easy, intersections are not.** HyperLogLog merges well for "A or B". The size of "A and B" from sketches can have a large relative error when the overlap is small.

## Problems
### Bloom filter | Medium | Bit array + hashes
Build a Bloom filter for an expected number of items and a target error.
@hint You need k different positions. Do you need k different hash functions?
@approach Compute the size and k from the formulas. Get k positions from two hashes: `h1 + i x h2`.
@cost Add and check O(k). About 9.6 bits per item for 1%.
```python
import hashlib
import math

class BloomFilter:
    def __init__(self, expected, error=0.01):
        self.m = max(8, math.ceil(-expected * math.log(error) / math.log(2) ** 2))
        self.k = max(1, round(self.m / expected * math.log(2)))
        self.bits = bytearray((self.m + 7) // 8)

    def _positions(self, item):
        digest = hashlib.sha256(item.encode()).digest()
        h1 = int.from_bytes(digest[:8], "big")
        h2 = int.from_bytes(digest[8:16], "big") | 1
        return [(h1 + i * h2) % self.m for i in range(self.k)]

    def add(self, item):
        for p in self._positions(item):
            self.bits[p // 8] |= 1 << (p % 8)

    def might_contain(self, item):
        return all(self.bits[p // 8] >> (p % 8) & 1
                   for p in self._positions(item))
```
@followup SHA-256 is slow for this job. Real systems use fast non-cryptographic hashes such as xxHash or MurmurHash. If you need deletes, look at counting Bloom filters or cuckoo filters.
### Random sample of a stream | Medium | Reservoir sampling
Choose k items uniformly from a stream of unknown length, reading once.
@hint For k = 1: when item number i arrives, with what probability should it replace the current choice?
@approach Keep the first k. For each later item, pick a random position among all items so far. If it falls inside the reservoir, replace that slot.
@cost Time O(n), space O(k).
```python
import random

def reservoir_sample(stream, k):
    sample = []
    for i, item in enumerate(stream):
        if i < k:
            sample.append(item)
        else:
            j = random.randint(0, i)         # both ends included
            if j < k:
                sample[j] = item
    return sample
```
@followup Proof for k = 1: item i is chosen with probability 1/i and survives with i/(i+1) x (i+1)/(i+2) x ... x (n-1)/n. The product is 1/n for every item.
### Count-Min Sketch | Medium | Rows of counters
Estimate how often each item appears in a huge stream.
@hint Collisions can only make a counter too high. Which row should you trust?
@approach Several rows, each with its own hash. Add in all rows. Return the smallest.
@cost O(rows) for each operation. Space rows x width. With width = e / eps and rows = ln(1 / delta), the overcount is at most eps x total with probability at least 1 - delta.
```python
import hashlib

class CountMin:
    def __init__(self, width=2000, rows=5):
        self.width = width
        self.table = [[0] * width for _ in range(rows)]

    def _column(self, row, item):
        data = hashlib.blake2b(item.encode(), digest_size=8,
                               salt=row.to_bytes(8, "big")).digest()
        return int.from_bytes(data, "big") % self.width

    def add(self, item, count=1):
        for r, line in enumerate(self.table):
            line[self._column(r, item)] += count

    def estimate(self, item):
        return min(line[self._column(r, item)]
                   for r, line in enumerate(self.table))
```
@followup To find the top k items, keep a heap of candidates next to the sketch.

## Q&A
? How would you check if a username is taken, for a billion users?
Use a Bloom filter in front of the database. "No" is always right, so a new name is confirmed without a read. "Maybe" goes to the database. Still use a unique constraint for the final insert, because two people may ask at the same time.
? Why can a Bloom filter not delete?
One bit may be shared by many items. Clearing it could make another item look absent, which breaks the promise of no false negatives. Counting filters use small counters in place of bits.
? How do you count unique users per day and also per month?
Store one HyperLogLog per day and merge 30 of them for the month. You cannot add daily counts, because the same user returns on different days.
? How do you find the most popular items in a stream with little memory?
Use Misra-Gries or Space-Saving, which keep a fixed number of counters, or Count-Min plus a heap. All find items above a chosen share of the total, with a known error.
? When do you refuse to use these structures?
When the exact answer has legal or money consequences, when the data is small enough for an exact set, or when nobody can say what error is acceptable.

## Quiz
? A Bloom filter says "not present". What do you know?
* The item was never added
- The item was probably never added
- The filter is full
- You must check the database
= Adding would have set all its bits. One zero bit proves it was not added.
? Two servers each report 1,000 unique visitors. How many together?
* Between 1,000 and 2,000, so merge sketches to estimate it
- Exactly 2,000
- Exactly 1,000
- It can never be known
= Visitors may overlap. A merged HyperLogLog counts each visitor once.
