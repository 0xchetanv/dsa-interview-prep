=== prob
use: A cheap check before a slow lookup; Skipping files or servers that cannot have the key; Large sets where a few wrong "yes" answers are fine
avoid: A wrong "yes" loses money or data; You must delete keys or list them; The number of keys is unknown and grows
remember: "No" is certain, "yes" is probable; About 10 bits per key give 1% errors; Filled past its plan, it fails silently
hide: race
title: Bloom filters
short: Bloom filters
kind: Data structure
summary: A tiny set that answers "surely not" or "probably yes".
viz: bloom
problems: Bloom filter
drop: 2,3
## Under the hood
### The formulas and where they come from
Insert n keys with k hash functions into m bits. A given bit stays 0 with probability (1 - 1/m)^(kn), about e^(-kn/m). A false positive needs k bits that are all 1:

`p = (1 - e^(-kn/m))^k`

The best k is (m/n) x ln 2: then exactly half of the bits are 1. The filter is full of information, like a fair coin. This gives `m = n x 1.44 x log2(1/p)`.

| Bits per key | Best k | False positives |
|---|---|---|
| 4.8 | 3 | 10% |
| 9.6 | 7 | 1% |
| 14.4 | 10 | 0.1% |
| 19.2 | 13 | 0.01% |

Each factor of 10 costs 4.8 more bits per key. The size of the keys does not matter at all.

The theoretical minimum is log2(1/p) bits per key. So a Bloom filter uses 44% more than necessary, and newer structures improve on this.

### Two hashes are enough
Use position i = h1 + i x h2. This has nearly no effect on the error rate, and saves calculation. In practice take one 128-bit hash and split it.

### Blocked filters
Seven bits at random places are seven cache misses. A **blocked** filter puts all bits of a key into one 64-byte block: one miss. Blocks fill unevenly, so it needs a bit more space for the same error. RocksDB and others do this.

### Alternatives
| Structure | Delete | Bits per key at 1% | Notes |
|---|---|---|---|
| Bloom | No | 9.6 | Simple, can be merged with OR |
| Counting Bloom | Yes | about 38 | 4-bit counters |
| Cuckoo filter | Yes | about 10 to 12 | Stores fingerprints. Inserts can fail when nearly full |
| Quotient filter | Yes | about 10 to 12 | Good cache use, can grow |
| Xor / binary fuse | No, fixed set | about 9 / 8 (at about 0.4%) | Small and fast to read |

### Joining filters
OR of two filters with the same size and hashes is exactly the filter of the union. AND is *not* the filter of the intersection: it has more 1 bits.
## Correctness
**No false negatives:** an insert sets all k bits of the key. No operation ever clears a bit. So a later check finds all k bits set. This is also why deletes are forbidden: clearing a bit could break another key.

**Error with a system:** the filter returns "yes" for all n real keys and for a share p of the others. If 99% of the questions are about missing keys, and p = 1%, then 98% of all questions never reach the disk.
## Code
A filter sized from the target error, with union, and a counting version.
```python
from hashlib import blake2b
from math import ceil, log

class SizedBloom:
    def __init__(self, items, error):
        self.m = max(8, ceil(-items * log(error) / log(2) ** 2))
        self.k = max(1, round(self.m / items * log(2)))
        self.bits = bytearray(self.m // 8 + 1)

    def _places(self, key):
        d = blake2b(str(key).encode(), digest_size=16).digest()
        a, b = int.from_bytes(d[:8], "big"), int.from_bytes(d[8:], "big") | 1
        return ((a + i * b) % self.m for i in range(self.k))

    def add(self, key):
        for p in self._places(key):
            self.bits[p >> 3] |= 1 << (p & 7)

    def __contains__(self, key):
        return all(self.bits[p >> 3] >> (p & 7) & 1 for p in self._places(key))

    def merge(self, other):                  # same size and same hashes only
        assert (self.m, self.k) == (other.m, other.k)
        self.bits = bytearray(a | b for a, b in zip(self.bits, other.bits))

    def estimated_count(self):               # from the share of 1 bits
        ones = sum(b.bit_count() for b in self.bits)
        return -self.m / self.k * log(1 - ones / self.m) if ones < self.m else float("inf")

class CountingBloom(SizedBloom):             # allows delete, one byte per counter
    def __init__(self, items, error):
        super().__init__(items, error)
        self.bits = bytearray(self.m)

    def add(self, key):
        for p in self._places(key):
            self.bits[p] = min(255, self.bits[p] + 1)

    def remove(self, key):                   # only for keys that were really added
        for p in self._places(key):
            if self.bits[p] < 255:           # a full counter must stay
                self.bits[p] -= 1

    def __contains__(self, key):
        return all(self.bits[p] for p in self._places(key))
```
## Why
| Condition | Bloom filter fits? |
|---|---|
| Most questions are about missing items | Yes, this is where it saves work |
| Most questions are about existing items | No, it nearly always says yes |
| A false "yes" only costs time | Yes |
| A false "yes" blocks a user or loses money | No, or check exactly afterwards |
| The set fits in memory | Use a hash set |
| Items must be removed | Cuckoo or counting filter |
| You must list the items | No |
## Worked example
**m = 10 bits, k = 2. h1(x) = x mod 10, h2(x) = (3x + 1) mod 10.**

| Action | Places | Bits set |
|---|---|---|
| add 4 | 4 and 3 | 3, 4 |
| add 7 | 7 and 2 | 2, 3, 4, 7 |
| check 5 | 5 and 6 | bit 5 is 0: surely not |
| check 14 | 4 and 3 | both are 1: "probably", but it is **wrong** |

14 has the same places as 4. With 4 of 10 bits set, a random key is a false positive with probability about 0.4^2 = 16%.

**Sizing for 100 million URLs at 1%:** 9.6 bits x 10^8 = 120 MB, with k = 7. A hash set of the URLs themselves at 80 bytes each would need 8 GB before any overhead.
## Critical thinking
? The filter was sized for 10 million keys at 1%, and now holds 40 million. What happens?
kn/m grows 4 times: e^(-4 x 0.69) = 0.0625 of the bits are still 0. p = 0.9375^7 = 64%. The filter is nearly useless, but nothing fails and no error is logged. Monitor the share of 1 bits, and rebuild at 50%. A *scalable* filter adds new layers with a smaller error for each, so the total stays limited.
? An LSM tree has 6 levels with filters at 1% each. How many useless disk reads does a missing key cause?
0.06 on average, so 6 of 100 lookups read one block in vain. Without filters it would be 6 reads each time. The last level holds about 90% of the keys and so uses 90% of the filter memory. Dropping *its* filter saves most of the memory, but costs one read per missing key. If most lookups find their key in the last level, that trade is good. RocksDB has an option for it.
? Can an attacker abuse a Bloom filter in a public service?
Yes, if the hash is known. They can choose keys that set many different bits and fill the filter, or find keys that are always false positives and so force expensive lookups. Use a keyed hash with a secret seed. Also, a filter that you hand to clients leaks information: anyone can test guesses against it.
? You send a filter of revoked certificates to all browsers. A false positive blocks a valid site. How do you solve this?
All valid certificates are known too, so build a second filter with the *false positives* of the first, then a third with the false positives of the second, and so on. This filter cascade is exact for the known set and very small. This was the first design of CRLite, the revocation check in Firefox. The newer version keeps the idea of levels, but uses smaller Ribbon filters in place of Bloom filters. The lesson: if you know the complete universe, you can remove the errors.
## FAQ
? Can I find out how many items are in it?
Approximately, from the share of 1 bits, as in the code.
? Can I make it larger later?
No. The original keys are gone. Rebuild from the source or add another layer.
? What if I check the same key twice?
You get the same answer. Errors are fixed per key, not random per question, so repeating does not help.

## Concept
Take an array of m bits, all 0, and k hash functions.

- **Add a key:** calculate k positions and set these bits to 1.
- **Check a key:** look at its k positions. If any bit is 0, the key was **certainly never added**, because adding it would have set the bit. If all are 1, it was **probably** added: other keys may have set the same bits.

So there are false positives, but never false negatives. The error depends only on the number of bits per key and on k, not on the size of the keys. With 9.6 bits per key and 7 hashes, about 1% of the unknown keys get a wrong "yes". An 80-byte URL and an 8-byte id cost the same.

## Problem
A database has 1 billion keys in files on disk. Many requests ask for keys that do not exist. Each one costs a slow disk read, only to learn "not here". Keeping all keys in memory would avoid this, but with 40 bytes per key it needs 40 GB.

A Bloom filter needs about 1.2 GB for the same keys and answers 99 of 100 such requests without the disk. The 1 remaining request does an unnecessary read. It is slower, but never wrong, because the disk still decides.

## Pros and cons
+ About 10 bits per key for 1% error, for keys of any length
+ No false "no", so it is safe in front of a slower exact check
+ Two filters of the same shape merge with a bitwise OR
- A wrong "yes" is possible, so it cannot decide alone
- You cannot delete keys, list them or make the filter larger later
- k random memory reads per check. Blocked filters repair this and need slightly more bits

=== hll
borrow: race=prob
title: HyperLogLog
short: HyperLogLog
kind: Data structure
summary: Count billions of different items with a few kilobytes and an error of about 1%.
viz: hll
use: Unique users, IP addresses or search words; Counts per hour that are later joined per day
avoid: Exact counts for billing; Small sets that fit in memory; Intersections of sets
remember: Duplicates never change it; Error is about 1.04 / sqrt(m); Merge = maximum of each register
take: prob:2
## Concept
Hash each item to random bits. A hash that starts with k zeros appears with probability 1 / 2^k. So if the longest run of leading zeros you have seen is 10, you have probably seen about 2^10 different items. Repeated items have the same hash, so they change nothing.

One such value is very noisy. So split the items into m groups by the first bits of the hash, and keep the largest run per group (a **register**). Combine the registers with a *harmonic mean*, which reduces the effect of lucky large values.
## Under the hood
### The estimate
`E = alpha x m^2 / sum over registers of 2^(-register)`

alpha corrects a known bias (about 0.7213 / (1 + 1.079/m) for m >= 128). The standard error is about **1.04 / sqrt(m)**.

| Registers m | Memory at 6 bits | Error |
|---|---|---|
| 1,024 | 768 bytes | 3.25% |
| 4,096 | 3 KB | 1.6% |
| 16,384 | 12 KB | 0.81% |

Halving the error costs four times the memory. A register needs only 6 bits, because it stores a run length up to 64. The name comes from this: log log n bits.

### Small and large ranges
For few items, many registers are still 0, and the formula overestimates. Then use **linear counting**: E = m x ln(m / number of zero registers). With a 32-bit hash there is also a correction near 4 billion. A 64-bit hash removes this problem. HLL++ adds a bias table and a *sparse* form that stores only registers that are not zero.

### Merging
The union of two sets has registers max(a, b). The result is exactly the sketch you would get from reading both streams. So sketches can be stored per hour, per country, per server, and combined later in any way. This is the main reason why databases and analytics systems offer it.

### Intersections are weak
|A and B| = |A| + |B| - |A or B|. The errors of large numbers remain, although the result is small. With |A| = |B| = 10 million, 1% error, and a true intersection of 50,000, the error is larger than the answer. Use Theta sketches or MinHash for this.
## Correctness
**Duplicates and order:** a register is the maximum over a set of values that depend only on the item. Maximum is commutative, associative and idempotent. So order, repetition and splitting over machines do not matter.

**Why 2^max estimates the count:** among n random hashes, the chance that none has k leading zeros is (1 - 2^-k)^n. This is nearly 1 for 2^k much larger than n, and nearly 0 for 2^k much smaller. So the maximum lies near log2 n. With m groups the noise is averaged, which gives the 1/sqrt(m) error.
## Code
```python
from hashlib import blake2b
from math import log

class HyperLogLog:
    def __init__(self, bits=12):             # m = 2^bits registers
        self.bits, self.m = bits, 1 << bits
        self.reg = bytearray(self.m)

    def add(self, item):
        h = int.from_bytes(blake2b(str(item).encode(), digest_size=8).digest(), "big")
        group = h >> (64 - self.bits)
        rest = h & ((1 << (64 - self.bits)) - 1)
        run = 64 - self.bits - rest.bit_length() + 1     # leading zeros + 1
        self.reg[group] = max(self.reg[group], run)

    def merge(self, other):
        assert self.bits == other.bits
        self.reg = bytearray(map(max, self.reg, other.reg))

    def count(self):
        alpha = 0.7213 / (1 + 1.079 / self.m)            # for m >= 128
        raw = alpha * self.m ** 2 / sum(2.0 ** -r for r in self.reg)
        zeros = self.reg.count(0)
        if raw <= 2.5 * self.m and zeros:
            return self.m * log(self.m / zeros)          # few items
        return raw
```
## Problem
"How many different visitors did we have this month?" You must remember who you have seen. A hash set of 500 million ids needs tens of gigabytes. And daily counts cannot be added, because the same person comes on many days. HyperLogLog needs 12 KB per day, and days can be merged.
## Why
| Need | Tool |
|---|---|
| Exact, small set | Hash set |
| Exact, dense integer ids | Bitmap, Roaring |
| Approximate distinct count, merge | HyperLogLog |
| Approximate intersection | Theta sketch, MinHash |
| Is this item in the set? | Bloom filter |
| How often did this item appear? | Count-Min sketch |
## Pros and cons
+ Fixed, tiny memory for any number of items
+ Merging is exact with respect to one big sketch
+ Insert is O(1), and order and duplicates do not matter
- Never exact, and the error is random
- Cannot list or remove items
- Poor for intersections and differences
- Two sketches must use the same hash and size
## Worked example
**4 registers (2 bits for the group). Hashes of 6 items, 8 bits each.**

| Hash | Group | Rest | Run (zeros + 1) |
|---|---|---|---|
| 00 000110 | 0 | 000110 | 4 |
| 01 100000 | 1 | 100000 | 1 |
| 10 001011 | 2 | 001011 | 3 |
| 11 010000 | 3 | 010000 | 2 |
| 00 100101 | 0 | 100101 | 1 |
| 01 011111 | 1 | 011111 | 2 |

Registers: [4, 2, 3, 2]. Sum of 2^(-r) = 0.0625 + 0.25 + 0.125 + 0.25 = 0.6875. m^2 / sum = 16 / 0.6875 = 23.3. With alpha for m = 4 (about 0.53) this is **12.4**, while the truth is 6.

So 4 registers are far too few: the expected error is about 1.04 / 2 = 52%, and small sets need the linear counting rule. The example shows the mechanism, and also why real sketches use thousands of registers.
## Critical thinking
? The marketing report says 1,013,000 unique users with HyperLogLog, and the exact count is 1,002,000. The team says it is broken. What do you answer?
The difference is 1.1%. With 0.81% standard error, about 1 in 6 results is off by this much or more. It is normal. Show the number as "about 1.01 million", state the error in the report, and use exact counts where money depends on it. The deeper problem is that nobody told the readers that it is an estimate.
? You count unique visitors for 10 million web pages. 12 KB per page is 120 GB. What now?
Most pages have few visitors. Use the sparse form: store the few hashes directly until this is larger than the dense form. Most pages then need some tens of bytes. This mix (exact when small, sketch when large) is the standard design in Redis and in databases.
? "Users who did A but not B" from two sketches gives a negative number. Why?
The result is a difference of three estimates: |A or B| - |B|. If the true answer is small, the errors are larger. Return a range or "too small to measure". If these questions are common, store Theta sketches, or keep a consistent *sample* of users (all users with hash mod 100 = 0), which answers any question about them with known error.
? Can someone manipulate the count?
Yes. With a known hash function, an attacker can find a few items with very long zero runs and send them, so 10,000 requests look like billions of users. Use a secret seed if input is not trusted. But sketches with different seeds cannot be merged, so all parts of the system must share the secret.
## FAQ
? Why the harmonic mean?
A few very large registers would dominate a normal mean. The harmonic mean gives them little weight.
? Does the memory grow with the data?
Only with log log n, so practically never: 6 bits per register are enough for all 64-bit hashes.
? Can I use it in SQL?
Many databases offer `APPROX_COUNT_DISTINCT` or something similar. Some let you store the sketch itself.
=== cms
title: Count-Min sketch and heavy hitters
short: Count-Min sketch
kind: Data structure
summary: Estimate how often each item appears in a huge stream, with small fixed memory.
viz: cms
use: Finding the most frequent items in a stream; Rate limits and abuse detection; Deciding what to cache
avoid: Rare items: the noise is larger than the count; Exact numbers are needed
remember: It never underestimates; Width controls the error, depth controls the confidence; Misra-Gries finds heavy hitters without hashing
problems: Count-Min Sketch
take: prob:3
## Concept
The sketch is a table with d rows and w columns of counters. Each row has its own hash function. To add an item, increase one counter in **each** row. To ask, read the item's counters and take the **minimum**.

Every counter contains the true count plus the counts of other items that share it. So no counter is too small, and the minimum is the best available estimate.
## Under the hood
### Choosing the size
Let N be the total of all counts. With w = e / eps columns and d = ln(1 / delta) rows: the estimate is at most eps x N too high, with probability at least 1 - delta.

*Example:* eps = 0.001 and delta = 0.01 give w = 2,719 and d = 5: 13,595 counters, 54 KB. For N = 100 million the error is at most 100,000. So only items with counts well above this are measured usefully: the sketch is for **heavy hitters**.

### Conservative update
Increase only those counters that are equal to the current minimum. The others are already too high. This reduces the error clearly, at no extra memory, but then you can no longer subtract or merge exactly.

### Count sketch
Add +1 or -1, chosen by a second hash, and take the *median* of the rows. Collisions cancel on average, so the estimate is not biased. The error depends on the square root of the sum of squared counts, which is much smaller for skewed data. The estimate can be too low, too.

### Finding the heavy hitters
The sketch cannot list items. Keep a small heap of the top k beside it. Or use counter-based methods, without hashing collisions:

- **Misra-Gries** with k counters finds every item that appears more than N / (k + 1) times. If all counters are used and a new item comes, reduce all by 1. Boyer-Moore majority vote is the case k = 1.
- **Space-Saving:** the new item *replaces* the smallest counter and takes its value + 1. It is often the best choice for top-k.

### Aging
To give weight to new data, halve all counters from time to time. The W-TinyLFU cache policy does this: a sketch with 4-bit counters decides if a new item is more popular than the one it would replace.
## Correctness
**Lower bound:** each time x arrives, each of its counters grows by 1, and nothing is subtracted. So every counter >= true count.

**Upper bound:** in one row, the expected noise in x's counter is at most N / w = eps x N / e. By Markov's inequality, the noise exceeds eps x N with probability at most 1/e. For the minimum to be bad, all d independent rows must be bad: at most e^(-d) = delta.

**Misra-Gries:** each "reduce all" step removes k + 1 different occurrences together (k counters and the new item). This can happen at most N / (k + 1) times. So an item with more occurrences than that must remain.
## Code
Conservative update, and two ways to find heavy hitters.
```python
import random
from hashlib import blake2b

class CountMinCU:                            # conservative update
    def __init__(self, width, depth):
        self.w, self.rows = width, [[0] * width for _ in range(depth)]

    def _cells(self, key):
        for i, row in enumerate(self.rows):
            d = blake2b(str(key).encode(), digest_size=8, salt=i.to_bytes(8, "big")).digest()
            yield row, int.from_bytes(d, "big") % self.w

    def add(self, key, n=1):
        target = self.count(key) + n
        for row, j in self._cells(key):
            row[j] = max(row[j], target)     # others are already high enough

    def count(self, key):
        return min(row[j] for row, j in self._cells(key))

def misra_gries(stream, k):                  # keeps every item with count > N / (k + 1)
    count = {}
    for x in stream:
        if x in count:
            count[x] += 1
        elif len(count) < k:
            count[x] = 1
        else:
            for y in list(count):
                count[y] -= 1
                if count[y] == 0:
                    del count[y]
    return count                             # candidates: check them in a second pass

def space_saving(stream, k):                 # estimate and largest possible error
    count, error = {}, {}
    for x in stream:
        if x in count:
            count[x] += 1
        elif len(count) < k:
            count[x], error[x] = 1, 0
        else:
            old = min(count, key=count.get)  # a real one uses O(1) bucket lists
            low = count.pop(old)
            del error[old]
            count[x], error[x] = low + 1, low
    return {x: (count[x], error[x]) for x in count}
```
## Problem
A router sees 10 million packets per second from millions of addresses. Which address sends too much? A hash map with one counter per address grows without limit, and an attacker can fill it with fake addresses. The sketch has a fixed size that no input can change.
## Why
| Need | Tool |
|---|---|
| Exact counts, few different items | Hash map |
| Count for *any* item asked later | Count-Min sketch |
| Only the top k | Space-Saving or Misra-Gries |
| Counts that go up and down | Count sketch, or plain Count-Min |
| Number of different items | HyperLogLog |
| Percentiles | t-digest, KLL, histograms |
## Pros and cons
+ Fixed memory, whatever arrives
+ O(d) time for add and ask, with d about 4 to 7
+ Plain sketches can be merged by adding the tables
+ Never underestimates
- The error depends on the total stream, so rare items get useless values
- Cannot list the items
- Even an item that never appeared can get a count above 0
- Conservative update cannot be merged or reversed exactly
## Worked example
**2 rows, 4 columns. Stream: A A A B C A. Hash places: A (0, 2), B (0, 1), C (3, 2).**

| | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Row 1 | 5 (A + B) | 0 | 0 | 1 (C) |
| Row 2 | 0 | 1 (B) | 5 (A + C) | 0 |

- A: min(5, 5) = 5, true 4. One too high: a different item disturbs it in each row.
- B: min(5, 1) = 1. Exact.
- C: min(1, 5) = 1. Exact.

**With conservative update:** when B arrives (after A A A), its counters are 3 and 0, the minimum is 0, so the target is 1. Row 1 stays 3 because 3 >= 1. For C: 0 and 3, target 1, row 2 stays 3. At the end A = 4: exact.
## Critical thinking
? A rate limiter uses a Count-Min sketch per minute. Which users suffer, and is that fair?
Users who share counters with heavy users in all rows can be blocked although they did nothing. The probability is delta per user, so with 10 million users and delta = 0.01%, about 1,000 innocent users in each window. Change the hash seeds every window, so that it is never always the same people, and check exactly before you block: use the sketch only to find suspects.
? You need the top 100 products per hour over 200 servers. Each server sends its top 100. What can go wrong?
A product that is number 101 on every server is never reported, yet can be number 1 in total. Send more than k from each server together with a sketch, merge the sketches, and then ask for all candidates. With Space-Saving the error bounds tell you if the order is certain. "Merge the top lists" is a common mistake that looks right in tests.
? The stream is uniform: each of 10 million items appears about 10 times. Is a sketch useful?
No. There are no heavy hitters, and with N = 10^8 the noise is far larger than 10. Sketches work because real data is skewed. Look at the distribution before you choose, for example on a sample of an hour.
? Is a random sample not simpler than a sketch?
Often yes. A 1% sample gives the top items well, can be stored, and also answers questions that nobody thought of before. Sketches are better when every event must be processed at line rate with tiny memory, or for smaller relative counts. Say this in an interview: choosing the simplest sufficient tool is the point.
## FAQ
? Can I delete items?
In the plain version you can subtract, if every item's count stays at or above 0.
? What does the "min" stand for?
For the minimum over the rows.
? How many rows are common?
4 to 7. More width helps more than more depth.
=== reservoir
title: Reservoir sampling and shuffling
short: Reservoir sampling
kind: Algorithm
summary: Take a fair random sample from a stream when you do not know how long it is.
viz: reservoir
use: Fair samples from logs and streams; Shuffling; Choosing one of many without a second pass
avoid: You need rare events: a small sample will miss them; Every k-th item is good enough and the data has no pattern
remember: Keep with probability k / i, replace a random one; One pass, O(k) memory; Shuffle: swap with a random position from the rest
problems: Random sample of a stream
## Concept
You want k random items, and each possible group of k should be equally likely. If n is known, choose k random positions. In a stream n is unknown until the end.

**Algorithm R:** keep the first k items. For item number i (counted from 1, i > k), choose a random number from 1 to i. If it is at most k, the new item replaces the one in that place.

**Fisher-Yates shuffle** is a relative: for each position from the end, swap with a random position that is not later. All n! orders have the same probability.
## Under the hood
### Skipping instead of asking
Algorithm R needs one random number per item. After a million items with k = 10, nearly all are rejected. **Algorithm L** computes directly how many items to skip until the next replacement. It needs only O(k x (1 + log(n / k))) random numbers. For files where you can jump, it reads only the needed lines.

### Weights
Give each item the key `u^(1/w)`, with u random between 0 and 1 and w its weight, and keep the k largest keys with a heap (Efraimidis and Spirakis). For equal weights it is the same as sorting by random numbers. In logs, `log(u) / w` is numerically safer.

### Merging samples
Two machines have samples of size k from streams with n1 and n2 items. To merge, choose each output item from sample 1 with probability n1 / (n1 + n2), reducing the counts as you go. Taking half from each is wrong if the streams have different lengths. The version with random keys is simpler: keep the k largest keys overall, because keys can be compared across machines.

### Common shuffle mistakes
- Swapping each position with *any* position gives n^n equally likely paths for n! orders. For n = 3: 27 paths for 6 orders, which cannot be equal.
- Sorting with a random comparison function gives uneven results, and may break the sort.
- A random generator with 32 bits of state can produce at most 2^32 orders, but 52 cards have about 2^226. For real money use a cryptographic generator.
## Correctness
**Claim:** after i items (i >= k), each of them is in the sample with probability k / i.

*Start:* i = k, probability 1. *Step:* the new item enters with probability k / (i + 1). An old item was in with probability k / i. It is thrown out if the new one enters **and** chooses its place: k / (i + 1) x 1 / k = 1 / (i + 1). So it stays with probability i / (i + 1), in total k / i x i / (i + 1) = k / (i + 1).

A similar argument shows that each *group* of k items is equally likely, which is stronger.

**Fisher-Yates:** the last position gets each item with probability 1/n, the one before each of the rest with 1/(n - 1), and so on: every order has probability 1 / n!.
## Code
```python
import heapq
import random
from math import exp, floor, log

def sample_with_skips(stream, k):            # Algorithm L
    it, out = iter(stream), []
    for x in it:
        out.append(x)
        if len(out) == k:
            break
    else:
        return out
    w = 1.0
    while True:
        w *= exp(log(1.0 - random.random()) / k)
        skip = floor(log(1.0 - random.random()) / log(1.0 - w)) if w < 1 else 0
        for _ in range(skip):
            if next(it, it) is it:           # the stream has ended
                return out
        x = next(it, it)
        if x is it:
            return out
        out[random.randrange(k)] = x

def weighted_sample(stream, k):              # (item, weight), without repeats
    heap = []
    for i, (item, weight) in enumerate(stream):
        key = log(1.0 - random.random()) / weight
        if len(heap) < k:
            heapq.heappush(heap, (key, i, item))
        elif key > heap[0][0]:
            heapq.heapreplace(heap, (key, i, item))
    return [item for _, _, item in heap]

def shuffle(a):                              # Fisher-Yates
    for i in range(len(a) - 1, 0, -1):
        j = random.randrange(i + 1)          # i itself is allowed
        a[i], a[j] = a[j], a[i]
```
## Problem
You want 1,000 random log lines from today, but the day is not over, so you do not know how many lines there will be. Storing all lines to choose later needs terabytes. Taking the first 1,000 shows only midnight. The sample must be fair at *every* moment, with room for only 1,000 lines.
## Why
| Situation | Method |
|---|---|
| Length known, random access | Choose positions |
| Unknown length, one pass | Reservoir |
| About 1% of everything, stateless | Keep each item with probability 1% |
| Same users on all machines | Hash of the id mod 100 = 0 |
| Each group must be represented | One reservoir per group (stratified) |
| Newest data matters more | Reservoir with time weights, or per time window |
## Pros and cons
+ Exactly fair without knowing n
+ O(k) memory and one pass
+ A valid sample exists at every moment
- Rare events are usually missing
- Two runs give different samples, unless the seed is fixed
- The basic version calls the random generator for each item
- Samples of connected data (events of one user) lose the connections
## Worked example
**k = 2, stream A B C D. What is the probability that A is in the final sample?**

| Item | Enters with | A survives this step |
|---|---|---|
| A, B | 1 | 1 |
| C | 2/3 | 1 - 2/3 x 1/2 = 2/3 |
| D | 2/4 | 1 - 2/4 x 1/2 = 3/4 |

A: 1 x 2/3 x 3/4 = **1/2** = k / n. For C: 2/3 x 3/4 = 1/2. For D: 2/4 = 1/2. All are equal, although they arrived at different times.
## Critical thinking
? Errors are 0.01% of all requests. You keep a reservoir of 10,000 requests per day. How many errors will you see?
About 1. Useless for debugging. Keep separate reservoirs: one for errors, one for slow requests, one for normal ones, and store the weights (how many each sample stands for) so that totals can still be computed. Tracing systems call this tail-based sampling, because you decide after you know the result.
? You sample 1% of *requests* to study user behaviour. What is the problem?
Heavy users are over-represented, and you see only fragments of each session. "Average requests per user" from this sample is wrong. Sample *users* with a hash of the user id: then you get full sessions, and all services choose the same users without talking to each other. First decide what the unit of sampling is.
? A colleague shuffles with `array.sort(() => Math.random() - 0.5)`. Is that acceptable?
No. The comparison is not consistent, so the result depends on the sort algorithm, and some orders appear several times more often. For ads, tests or games this bias is real money. Fisher-Yates is three lines. Show the bias with a count of 3 items over 100,000 runs, which convinces better than theory.
? How would you test a random function?
Count how often each result appears for a tiny input, and compare with the expected number with a chi-square test and a fixed seed, so that the test never fails by chance. Also test the parts that are not random: size, no repeats, streams shorter than k. A pure "looks random" check catches nothing.
## FAQ
? What if the stream has fewer than k items?
You return all of them. State it in the contract.
? Can an item be chosen twice?
No, this is sampling without replacement. For "with replacement", run k independent reservoirs of size 1.
? How do I pick a random node from a linked list?
A reservoir with k = 1: replace the answer with node i with probability 1/i.
=== ring
title: Consistent hashing
short: Consistent hashing
kind: Data structure
summary: Spread keys over servers so that adding or removing one server moves only a few keys.
viz: ring
use: Sharded caches and storage; Load balancing with sticky keys; Servers come and go
avoid: Fixed number of servers; One very popular key: hashing cannot split it
remember: Only about 1/n of the keys move; Virtual nodes make the load even; Rendezvous hashing is simpler and needs no ring
problems: Consistent hash ring
take: hashing:3
## Concept
With `server = hash(key) % n`, a change from 10 to 11 servers moves about 10 of 11 keys. For a cache this means that nearly everything is missing at once, and the database gets all the traffic.

**Consistent hashing** gives each server positions on a circle of hash values. A key belongs to the first server clockwise. A new server takes over only the piece between it and the one before. All other keys stay.
## Under the hood
### Why virtual nodes?
With one point per server the pieces are random. The largest is about ln n times the average: for 100 servers, some server gets 4 to 5 times the load. With v points per server the spread of the load is about 1 / sqrt(v): 100 points give about 10%, 1,000 points about 3%. Virtual nodes also spread the load of a *failed* server over many others, and not only on its neighbour. And stronger servers can get more points.

### Alternatives
| Method | Lookup | Memory | Change | Notes |
|---|---|---|---|---|
| Ring with virtual nodes | O(log(n v)) | n x v points | Any server | Dynamo, Cassandra |
| Rendezvous (highest random weight) | O(n) | n | Any server | Very simple, perfect balance on average, easy weights and replicas |
| Jump hash | O(log n) | None | Only at the end of the list | For numbered shards |
| Maglev | O(1) table | Table of e.g. 65,537 | Small extra movement | Network load balancers |
| Fixed slots | O(1) | Slot table | Move slots by plan | Redis Cluster: 16,384 slots |

**Fixed slots** are often the best choice for databases: key → slot by hash, slot → server by a table. The table is under your control, so you can move single slots, and there are no surprises.

### Bounded loads
Set a limit, for example 1.25 x the average. If the next server is full, go on to the following one. This guarantees the maximum load and moves only a few keys more. It is available in HAProxy and in Google's load balancing.

### Replicas
Take the next r *different physical* servers on the ring, and skip virtual nodes of the same machine. For safety, also choose different racks or zones.
## Correctness
**Monotone:** when server S is added, a key changes its owner only if S is now the first clockwise. So keys move only *to* S, and never between old servers.

**How many:** by symmetry, each of the n + 1 servers owns on average 1 / (n + 1) of the circle. So this share of the keys moves. That is the minimum for an even distribution, because the new server must receive this share.

**Rendezvous:** a key belongs to the server with the largest hash(server, key). If a server is removed, only the keys for which it was the largest need a new owner, and for these the second largest takes over. The order of all others stays the same.
## Code
Rendezvous with weights and replicas, jump hash, and bounded loads.
```python
from bisect import bisect_right
from hashlib import blake2b
from math import ceil, log

def h(*parts):                               # stable on all machines
    text = "|".join(map(str, parts)).encode()
    return int.from_bytes(blake2b(text, digest_size=8).digest(), "big")

def owners(key, servers, replicas=1):        # servers: {name: weight}
    def score(name):
        u = (h(name, key) + 0.5) / 2 ** 64
        return -servers[name] / log(u)       # larger weight, better chance
    return sorted(servers, key=score, reverse=True)[:replicas]

def jump_hash(key, buckets):                 # key: 64-bit integer
    b, j = -1, 0
    while j < buckets:
        b = j
        key = (key * 2862933555777941757 + 1) & (2 ** 64 - 1)
        j = int((b + 1) * (2 ** 31 / ((key >> 33) + 1)))
    return b

class BoundedRing:
    def __init__(self, servers, points=100, slack=1.25):
        self.ring = sorted((h(s, i), s) for s in servers for i in range(points))
        self.load, self.slack, self.where = {s: 0 for s in servers}, slack, {}

    def place(self, key):
        # rounding up matters: without it, all servers could be full at once
        limit = ceil(self.slack * (len(self.where) + 1) / len(self.load))
        i = bisect_right(self.ring, (h(key),))
        while self.load[self.ring[i % len(self.ring)][1]] + 1 > limit:
            i += 1                           # full: try the next one
        server = self.ring[i % len(self.ring)][1]
        self.load[server] += 1
        self.where[key] = server
        return server
```
## Problem
A cache cluster with 20 servers holds 1 TB. One server fails at noon. With modulo, 95% of all keys now point to other servers, the hit rate falls from 95% to about 5%, and the database receives about 19 times its normal load. With consistent hashing only 5% of the keys are missing: the hit rate falls to about 90%, and the load doubles.
## Why
| Situation | Choose |
|---|---|
| Few servers (< 100), simple code | Rendezvous |
| Storage with planned moves | Fixed slots with a table |
| Many servers, peers join and leave | Ring with virtual nodes |
| Shards numbered 0 to n - 1 | Jump hash |
| Millions of packets per second | Maglev table |
| Range queries by key | Range partitioning, not hashing |
## Pros and cons
+ Minimal movement when servers change
+ No central directory needed for lookups
+ Weights and replicas fit naturally
- Destroys key order, so range queries ask all servers
- One hot key still goes to one server
- Uneven without virtual nodes
- All clients must agree on the server list. Different views send the same key to different places
## Worked example
**Circle 0 to 99. Servers A at 10, B at 40, C at 80. Keys at 5, 25, 60, 90.**

| Key | Next server clockwise |
|---|---|
| 5 | A (10) |
| 25 | B (40) |
| 60 | C (80) |
| 90 | after 99 back to 0: A (10) |

**Add D at 70:** only keys from 41 to 70 move: key 60 goes from C to D. **Remove A:** keys 5 and 90 go to B. Now B owns 81 to 40, that is 60% of the circle. The failed server's full load falls on *one* neighbour. With virtual nodes it would be shared by B, C and D.
## Critical thinking
? One key gets 30% of all reads. How do you fix a cluster with perfect consistent hashing?
Hashing distributes *keys*, not load. Copy the hot key to several servers (key#1 to key#8) and read a random copy, or cache it in the application for one second. Writes must then update all copies or accept a delay. Detect hot keys automatically with a Count-Min sketch, since they change every day.
? During a deploy, half of the clients see 10 servers and the other half 11. What can go wrong?
For about 1/11 of the keys the two halves use different servers. In a cache a delete reaches only one of them, so the other keeps old data for a long time. For storage it can mean lost writes. Use a versioned server list from one source (ZooKeeper, etcd), reject requests with an old version, and move data with a phase in which both owners are asked.
? A new empty server joins a cache ring. Users see a latency peak. Why, and how do you reduce it?
Its share of the keys is missing until it is filled, and all these reads go to the database. Increase its virtual nodes in steps, let it ask the previous owner on a miss, or copy hot keys before it takes traffic. Consistent hashing reduces the size of the problem but does not remove it.
? Would you use consistent hashing for a database with 6 servers and yearly growth?
Probably fixed slots. Movement is rare and planned, and you want control: move this slot now, that one tonight, and see the progress. A table with 1,024 slots is easy to inspect. Pure hashing is attractive when changes are frequent, unplanned, and nobody coordinates.
## FAQ
? How many virtual nodes should I use?
Often 100 to 200 per server. More gives a better balance but a larger table.
? What hash function?
A stable one that spreads well, such as xxHash or MurmurHash3. Never the language's built-in hash, because it can differ per process.
? Does it guarantee equal load?
No. It is equal on average for keys, and only if the keys are similarly popular.
=== ratelimit
title: Rate limiting
short: Rate limiting
kind: Algorithm
summary: Decide in microseconds if a request may pass, so that one client cannot hurt all others.
viz: bucket
use: Protecting services from overload; Fair use between customers; Controlling calls to a paid service
avoid: You must limit work in progress and not the rate: use a concurrency limit
remember: Token bucket allows bursts, leaky bucket smooths them; Calculate the refill when asked, no timer needed; Tell clients when to retry
problems: Token bucket rate limiter
## Concept
**Token bucket:** a bucket holds at most `burst` tokens and refills with `rate` tokens per second. Each request takes one. No token, no entry.

You do not need a timer. When a request arrives, compute how many tokens were added since the last one: `tokens = min(burst, tokens + passed_time x rate)`. So each client needs only two numbers.
## Under the hood
### Five methods
| Method | Memory per client | Burst behaviour | Weakness |
|---|---|---|---|
| Fixed window | 1 counter | Up to 2 x limit around the border | Border peaks |
| Sliding log | Every timestamp | Exact | Memory |
| Sliding counter | 2 counters | Nearly exact | Assumes even traffic in the old window |
| Token bucket | 2 numbers | Controlled: burst + rate x time | Two values to choose |
| Leaky bucket (queue) | Queue | Constant output | Adds waiting time |

### GCRA: token bucket with one number
Store the "theoretical arrival time" TAT: the moment when the bucket will be full again. A request at time t is allowed if `TAT - t <= tolerance`. Then TAT = max(TAT, t) + interval. One number, one comparison, and the retry time comes for free. It comes from telephone networks (ATM), and is well suited for one atomic operation in a shared store.

### Many servers
- **Central store (Redis):** exact, with one network trip per request. The read and the write must be atomic: use a script or an atomic increment. Decide what happens if the store fails.
- **Local share:** each of n servers gets limit / n. No network, but wrong if the load balancer is uneven.
- **Local with leases:** a server fetches 100 tokens at a time from the center. Nearly exact, 1% of the traffic.

### Rate is not concurrency
Little's law: requests in progress = rate x time per request. 100 requests per second at 50 ms means 5 in progress. If the database slows down to 5 seconds, it is 500, with the same rate. So a rate limit does not protect against slow dependencies. Add a concurrency limit. Adaptive versions change the limit with the measured latency, like TCP does.
## Correctness
**Token bucket limit:** in any time interval of length T, at most `burst + rate x T` requests pass. At the start there are at most `burst` tokens, at most rate x T are added, and each request uses one.

**The fixed window's 2x:** the full limit in the last moment of window 1 and again in the first moment of window 2: 2 x limit within a very short time. Each window is correct by itself, but the promise "at most L in any 60 seconds" is broken.
## Code
GCRA, a sliding counter, and fair limits per customer with a queue.
```python
from collections import deque

class GCRA:                                  # one number per client
    def __init__(self, rate, burst):
        self.interval = 1 / rate
        self.tolerance = (burst - 1) / rate
        self.tat = {}

    def allow(self, client, now):            # (allowed, seconds to wait)
        tat = max(self.tat.get(client, now), now)
        wait = tat - now - self.tolerance
        if wait > 1e-9:
            return False, wait
        self.tat[client] = tat + self.interval
        return True, 0.0

class SlidingCounter:
    def __init__(self, limit, window):
        self.limit, self.window, self.count = limit, window, {}

    def allow(self, client, now):
        slot = int(now // self.window)
        part = now / self.window - slot      # how far we are in this window
        start, old, new = self.count.get(client, (slot, 0, 0))
        if slot != start:
            old, new = (new if slot == start + 1 else 0), 0
        ok = old * (1 - part) + new + 1 <= self.limit
        self.count[client] = (slot, old, new + ok)
        return ok

def round_robin(queues, quantum):            # deficit round robin: fair by cost
    order, credit = deque(q for q in queues if queues[q]), dict.fromkeys(queues, 0)
    waiting = {name: deque(jobs) for name, jobs in queues.items()}
    while order:
        name = order.popleft()
        credit[name] += quantum
        while waiting[name] and waiting[name][0] <= credit[name]:
            cost = waiting[name].popleft()
            credit[name] -= cost
            yield name, cost
        if waiting[name]:
            order.append(name)
        else:
            credit[name] = 0                 # no saving while idle
```
## Problem
A customer's script has a bug and sends 5,000 requests per second. The service can do 6,000. All other customers become slow, then time out, then retry, which makes it worse. A limit per customer keeps one mistake from becoming an outage for everyone. The check must be much cheaper than the work it prevents.
## Why
| Goal | Method |
|---|---|
| Public API with short bursts | Token bucket or GCRA |
| Smooth output to a weak system | Leaky bucket with a queue |
| Simple quota "1,000 per day" | Fixed window |
| Protection from slow dependencies | Concurrency limit |
| Fair share between customers | Weighted fair queuing |
| Overload in general | Load shedding by priority |
## Pros and cons
+ Protects the service and other customers
+ O(1) time and one or two numbers per client
+ Makes capacity and price plans predictable
- Blocks honest users if the limits are wrong
- Exact limits over many servers cost latency
- Needs decisions: what is a client? An IP address may be a whole school
- Does not help when the total of allowed traffic is too high
## Worked example
**Token bucket: rate 2 per second, burst 3. Starts full.**

| Time | Tokens before | Result | Tokens after |
|---|---|---|---|
| 0.0 | 3 | pass | 2 |
| 0.0 | 2 | pass | 1 |
| 0.0 | 1 | pass | 0 |
| 0.2 | 0.4 | reject, retry in 0.3 s | 0.4 |
| 0.5 | 1.0 | pass | 0 |
| 3.0 | min(3, 5) = 3 | pass | 2 |

In the first 0.5 seconds 4 requests passed: 3 + 2 x 0.5 = 4. The limit burst + rate x T is reached exactly.
## Critical thinking
? The Redis that stores your limits is down. Do you let all requests through or block all?
It depends on what the limit protects. For fairness and quotas: let requests pass (*fail open*), with a rough local limit as a safety net. For password attempts or expensive paid calls: block or use a strict local limit (*fail closed*). Decide this per rule and before the incident, and test it. A limiter that takes the service down is worse than no limiter.
? You return 429 and clients retry at once. The load gets higher than before. What do you change?
Send `Retry-After` with some random spread. In your own clients use exponential backoff with *jitter* and a retry budget (at most 10% extra). On the server, make rejecting very cheap, and do it as early as possible, before authentication and parsing if you can. For clients that ignore the rule, block at the network edge.
? All customers have a limit of 100 per second. There are 1,000 customers and the capacity is 20,000. Is the service safe?
Only while fewer than 200 use their full limit at the same time. Most of the time this is true (overbooking, as with airlines). Add a global limit, and decide who is dropped first: free before paid, background before interactive. Limits per customer give fairness. They do not guarantee capacity.
? An attacker uses 100,000 IP addresses with 1 request per second each. Your limit per IP is 10. What now?
Per-IP limits do not see it. Limit by other keys: account, target resource (such as one login name), network, or behaviour. Protect expensive endpoints with a global limit, and require proof of effort or a captcha when the total is unusual. Rate limiting is one layer. It is not a complete defence.
## FAQ
? Token bucket or leaky bucket?
Token bucket allows bursts and then the average rate. Leaky bucket sends at a constant rate. The leaky bucket "as a meter" is the same as a token bucket seen from the other side.
? Which clock should I use?
A monotonic one. The wall clock can jump back. With a shared store, use the time of the store.
? Which status code?
429 Too Many Requests, with `Retry-After`.
=== concurrent
title: Concurrent data structures
short: Concurrency
kind: Data structure
summary: How to share data between threads so that it stays correct and also gets faster with more cores.
viz: cas
use: Many threads with shared caches, counters or queues; Finding out why more cores make it slower
avoid: One thread is fast enough; Writing your own lock-free code when a library exists
remember: Atomic calls do not make atomic sequences; Contention, not locking, is the usual cost; Read a snapshot, then swap the pointer
take: scale:2
## Concept
`count += 1` is three steps: read, add, write. If two threads both read 5, both write 6, and one update is lost. A shared structure needs a rule that makes each operation look as if it happens **at one moment**. This property is called *linearizability*.

There are four levels, from simple to complex: one lock, several locks, data that is not shared, and atomic instructions such as **compare-and-swap (CAS)**: "if the value is still A, make it B, and tell me if it worked".
## Under the hood
### What a shared variable really costs
Cores have their own caches. To write, a core needs the cache line *exclusively*, and the others lose their copy. An atomic add on an uncontended line takes about 5 to 20 cycles. When 32 cores fight for one line, each has to wait for the line to travel, often 100 ns or more. So the total throughput *falls* with more threads.

**False sharing** is the same effect by accident: two independent variables lie in the same 64-byte line. Padding solves it.

### Limits of scaling
Amdahl: if a share s of the work is serial, the speedup is at most 1/s. 5% serial means at most 20 times, with any number of cores. The *Universal Scalability Law* adds a cost for coordination that grows with the square of the number of threads, so throughput has a maximum and then falls.

### Structures and their methods
| Structure | Method |
|---|---|
| Counter | One cell per thread or stripe, sum on read (Java `LongAdder`) |
| Hash map | Lock or CAS per bucket (Java `ConcurrentHashMap`), or shards |
| Stack | CAS on the head (Treiber) |
| Queue, many to many | Michael-Scott, or a ring with sequence numbers |
| Queue, one to one | Ring buffer without locks |
| Sorted map | Skip list |
| Mostly read | Copy-on-write, RCU, snapshots |
| Any | Actor: one thread owns the data, others send messages |

### Memory order
Processors and compilers reorder reads and writes. Thread A writes data and then sets `ready = true`. Without the right order, thread B can see `ready` before the data. *Release* on the write and *acquire* on the read forbid this. Locks do it for you. That is another reason to use them.

### Progress guarantees
*Blocking:* if the holder of the lock stops, all wait. *Lock-free:* some thread always makes progress. *Wait-free:* every thread finishes in a limited number of steps. Lock-free does not mean faster. It means no waiting for a sleeping thread.
## Correctness
**Lock:** define an invariant ("size equals the number of items"). It may be broken only while the lock is held. Every access, reads included, takes the lock.

**CAS loop:** read the old state, compute the new one without changing anything shared, then swap. If the swap succeeds, nobody changed the state in between, so the operation happened exactly at the swap. If it fails, another thread succeeded, so the system made progress.

**The ABA hole:** CAS compares values, not history. If the value went from A to B and back to A, the swap succeeds wrongly. Add a version number, or make sure that memory is not reused while someone may still look at it.

**Deadlock** needs four conditions together: exclusive use, hold and wait, no taking away, and a circle of waiting. A global order of the locks makes the circle impossible.
## Code
Sharded map, versioned compare-and-swap, and copy-on-write.
```python
import threading

class ShardedMap:                            # threads rarely meet
    def __init__(self, shards=16):
        self.parts = [({}, threading.Lock()) for _ in range(shards)]

    def _part(self, key):
        return self.parts[hash(key) % len(self.parts)]

    def update(self, key, change, default):  # read, change and write as one step
        data, lock = self._part(key)
        with lock:
            data[key] = change(data.get(key, default))
            return data[key]

    def snapshot(self):                      # all locks, always in the same order
        for _, lock in self.parts:
            lock.acquire()
        try:
            return {k: v for data, _ in self.parts for k, v in data.items()}
        finally:
            for _, lock in self.parts:
                lock.release()

class Versioned:                             # models a CAS with a version (no ABA)
    def __init__(self, value):
        self._state, self._lock = (0, value), threading.Lock()

    def read(self):
        return self._state                   # (version, value)

    def swap(self, seen, value):             # the hardware does this in one step
        with self._lock:
            if self._state[0] != seen:
                return False
            self._state = (seen + 1, value)
            return True

    def change(self, f):                     # optimistic loop: f may run again
        while True:
            version, value = self.read()
            if self.swap(version, f(value)):
                return

class CopyOnWriteMap:                        # readers never wait
    def __init__(self):
        self._data, self._lock = {}, threading.Lock()

    def get(self, key, default=None):
        return self._data.get(key, default)  # one consistent snapshot

    def put(self, key, value):
        with self._lock:                     # writers one after the other
            new = dict(self._data)
            new[key] = value
            self._data = new                 # publish with one pointer change
```
## Problem
A service has 32 cores, but uses only 3 of them. All threads wait for one lock around a cache. Without the lock, updates are lost and sometimes the map is damaged. Both extremes are bad: "no lock" is wrong, and "one lock for everything" makes 32 cores as slow as one.
## Why
| Situation | Choose |
|---|---|
| Low traffic | One lock |
| Many keys, evenly used | Shards or a concurrent map |
| 99% reads | Copy-on-write or snapshots |
| Counters and statistics | Per thread, add later |
| Work moves in one direction | Queue between stages |
| Complex state with many rules | One owner thread (actor) |
| Changes over several keys | A database transaction |
## Pros and cons
+ Uses all cores
+ Good libraries exist for nearly every need
+ Snapshots make reads simple and fast
- Errors appear rarely and are hard to repeat
- More locks bring deadlocks
- Lock-free code needs memory reclamation and expert review
- Global operations (size, resize, iteration) become difficult or approximate
## Worked example
**Two threads increase a counter from 5 with CAS.**

| Step | Thread 1 | Thread 2 | Counter |
|---|---|---|---|
| 1 | reads 5 | | 5 |
| 2 | | reads 5 | 5 |
| 3 | CAS 5 → 6: success | | 6 |
| 4 | | CAS 5 → 6: **fails**, it is 6 now | 6 |
| 5 | | reads 6 again | 6 |
| 6 | | CAS 6 → 7: success | 7 |

Without CAS, step 4 would write 6, and one update would be lost. The price: thread 2 did its work twice. With 32 threads on one counter, most attempts fail. A counter with 32 cells has no conflicts, but a read must add 32 numbers and may see a slightly mixed state.
## Critical thinking
? You replaced one lock with 64 shards and the throughput did not change. Name three possible causes.
All traffic goes to one hot key, so to one shard. Or the real bottleneck is elsewhere: another shared thing such as a global counter, the allocator, a logger. Or the lock array suffers from false sharing. Measure lock waiting time per lock before and after. Do not guess: contention often moves to the next shared thing.
? `if key not in cache: cache[key] = load(key)` uses a thread-safe map. What goes wrong under load?
Each call is atomic, but the pair is not. 500 threads can miss at once and all call `load`. The data is right at the end, but the database gets 500 equal queries. Use an operation such as `computeIfAbsent`, or store a *future* in the map, so that the first one loads and the others wait for it. Also handle errors: a failed future must be removed.
? When is a queue with one worker thread better than locks?
When the work under the lock is long, or the rules are complex. One owner has no races, good cache use, and a clear order. Redis runs its commands on one thread and reaches over 100,000 operations per second. The limit is one core. Then you split the data over several owners by key, and operations across owners become hard.
? How do you find a race that appears once a week in production?
Do not try to repeat it by luck. Use a race detector (ThreadSanitizer, Go's `-race`), stress tests with random delays, and checks of the invariants in production. Look at each shared variable: who writes, under which lock? For small algorithms use a model checker such as TLA+ or Loom, which tries all orders. Then change the design to share less, not only this line.
## FAQ
? Is Python's dict thread safe?
Single operations are atomic in CPython. Sequences such as "check and then set" or `d[k] += 1` are not.
? Mutex or spinlock?
A mutex lets the thread sleep. A spinlock burns processor time and is only for very short sections, mostly in kernels.
? What is a read-write lock good for?
Long reads and rare writes. For short sections its own counter becomes the bottleneck.
=== scale
title: Designing data structures at scale
short: Scale
kind: Method
viz: shuffle
problems:
summary: How to think when there are many machines, too much data, and no time for perfect answers.
drop: 2
## Under the hood
### Estimate first
Three short calculations decide most designs.

- **Size:** items x bytes. 500 million users x 1 KB = 500 GB: fits on one server with an SSD, and nearly in the memory of a large one.
- **Rate:** 1 million requests per day is only 12 per second. Peaks are often 3 to 10 times the average.
- **Time:** reading 1 TB at 2 GB/s takes 8 minutes. On 100 machines 5 seconds.

### Split, solve, merge
A method can be distributed easily if partial results can be combined: the operation must be associative, and better also commutative. Sum, count, minimum, top k (with care), HyperLogLog, and sorted runs are fine. Median and distinct count are not, in exact form.

**The shuffle** is the expensive part: every machine sends data to every other one. Reduce it by combining locally before you send, by sending keys and not full rows, and by placing data that is used together on the same machine.

### Skew decides the finish time
A job is finished when its *slowest* part is finished. If one key has 10% of the data, 1,000 machines cannot make it faster than 10% of the single-machine time. Solutions: *salting* (key#1 to key#50, then merge), handling heavy keys separately (broadcast join), and starting copies of slow tasks.

### Tail latency
A request that asks 100 servers is slow if *one* is slow. If each server is slow in 1% of cases, 1 - 0.99^100 = 63% of the requests are slow. Remedies: ask fewer servers, send a second request after the 95th percentile (*hedging*), or return partial results.

### Choosing between consistency and availability
During a network split you must choose: refuse some requests (consistent) or answer with possibly old data (available). Without a split you still choose between latency and consistency (PACELC). Decide per operation: a payment is not a like counter.
## Correctness
**Hash partitioning for joins and grouping:** equal keys have equal hashes, so they land in the same part. Therefore, processing each part alone and putting the results together gives the full answer.

**Top k from parts:** if each *key* is completely in one part, the global top k is within the union of the local top k lists. If counts of one key are split over parts, this is false. So partition by key first.

**Retry safety:** in a distributed system each step may run twice. The result is right only if steps are *idempotent*, or if the output is published once, for example by an atomic rename.
## Code
Partitioned counting with local combining, and a join that handles heavy keys.
```python
import heapq
from collections import Counter, defaultdict
from zlib import crc32

def part_of(key, parts):
    return crc32(str(key).encode()) % parts      # the same on every machine

def top_words(files, k, machines=4):
    inbox = [Counter() for _ in range(machines)]
    sent = 0
    for words in files:                          # map: count locally first
        for word, n in Counter(words).items():
            inbox[part_of(word, machines)][word] += n    # shuffle by key
            sent += 1
    best = [heapq.nsmallest(k, c.items(), key=lambda x: (-x[1], x[0])) for c in inbox]
    merged = heapq.nsmallest(k, (x for b in best for x in b), key=lambda x: (-x[1], x[0]))
    return merged, sent                          # each word is in one part only

def skew_join(big, small, machines=4, heavy=100):    # lists of (key, value)
    count = Counter(k for k, _ in big)
    hot = {k for k, n in count.items() if n > heavy}
    out, load = [], [0] * machines
    parts = [(defaultdict(list), []) for _ in range(machines)]
    for k, v in small:
        for m in range(machines) if k in hot else [part_of(k, machines)]:
            parts[m][0][k].append(v)             # copy hot keys to all machines
    for i, (k, v) in enumerate(big):
        m = i % machines if k in hot else part_of(k, machines)
        parts[m][1].append((k, v))               # spread hot rows evenly
        load[m] += 1
    for table, rows in parts:
        out += [(k, v, w) for k, v in rows for w in table.get(k, ())]
    return out, load
```
## Why
| Requirement | First idea |
|---|---|
| Fits on one machine | One machine and a replica |
| Too many reads | Cache, then read replicas |
| Too many writes | Partition by key |
| Too much data to scan | Index, pre-aggregate, columns |
| Approximate is fine | Sketches and samples |
| Results by key range | Range partitioning |
| Even load, exact keys | Hash partitioning |
## Worked example
**"Count events per user for one day: 10 billion events, 100 bytes each, 200 million users."**

1. **Size:** 1 TB of input. Output: 200 million x 16 bytes = 3.2 GB. The *result* fits in the memory of one machine.
2. **One machine:** reading 1 TB at 2 GB/s is 500 seconds, plus counting: maybe 20 to 30 minutes with several cores. For a daily job this can be enough. Say so.
3. **Need 1 minute?** 50 machines: each reads 20 GB in 10 seconds and counts locally. Then the shuffle: at most min(events, users) per machine, about 125 million entries of 16 bytes = 2 GB per machine. At 1 GB/s that is 2 seconds.
4. **Skew:** one robot user with 5% of all events? After local counting it is only one entry per machine. The combiner removed the skew.
5. **Failure:** a machine dies. Its input is read again by another one. The output is written under a temporary name and then renamed.

The combiner changed the shuffle from 1 TB to 100 GB in total. That is the most important decision here, not the number of machines.
## Critical thinking
? A team wants to split its 200 GB database over 10 servers "to be ready for growth". What do you ask?
What is the limit today: CPU, memory, disk, or locks? How fast does it grow? A larger machine, better indexes, removing old data and read replicas may give years. Sharding costs joins, transactions, unique constraints, and simple backups. Prepare for it (choose ids and keys that allow it later), but do it when a measured limit is near.
? You partition orders by customer id. Now the most used screen shows "orders by product". What are the options?
Ask all shards for each view (slow, and the tail latency grows). Keep a second copy partitioned by product, updated by events (delay and more storage). Use a search index. Or change the main key, if this question is really the most important. There is no key that is good for both. Name the delay that the second copy has, and who can live with it.
? The job takes 10 minutes, but 9 of them only the last 1% of the tasks. More machines do not help. What do you do?
Look at these tasks. Is it skew (much more data) or a slow machine? For skew: split heavy keys, or change the partitioning. For slow machines: start a second copy of the task and take the first result. Show the distribution of task sizes, not the average. Adding machines only makes the other 99% finish faster and wait longer.
? Two data centres must both accept writes to the same counter, also when the connection is lost. How?
Use a CRDT: each side keeps its own counter and only increases that one. The value is the sum. Merging takes the maximum for each side, so messages can be repeated or arrive in any order. For decreases keep a second set of counters. What you lose: a rule such as "never below zero" cannot be guaranteed without coordination. For that, give each side a share of the stock in advance.
## FAQ
? When should I start to think about more than one machine?
For capacity: when data or load will exceed one large server within the planning time. For safety: always, since one machine will fail.
? Is Big-O still useful here?
Yes, but count the expensive things: network trips, bytes sent, disk reads.
? What do interviewers want to hear?
Numbers first, the simplest design that works, its limit, and what you would do at that limit.
