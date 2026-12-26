=== sparse
title: Sparse tables
short: Sparse tables
kind: Data structure
summary: Prepare answers for every range whose length is a power of two. Then any minimum takes two lookups.
viz: sparse
use: Minimum, maximum or gcd on data that never changes; Lowest common ancestor queries
avoid: Values change: use a segment tree; Sums: overlap would count twice, use prefix sums
remember: O(n log n) to build, O(1) to ask; Works because min(x, x) = x; Any update means a rebuild
take: ranges:3
## Concept
Let `t[k][i]` be the minimum of the block that starts at i and has length 2^k. A block of length 2^k is two blocks of half the length, so:

`t[k][i] = min(t[k-1][i], t[k-1][i + 2^(k-1)])`

For a range of length m, take the largest k with 2^k <= m. Two blocks of this length, one from the left end and one from the right end, cover the range. They may overlap, and for a minimum this is harmless.
## Under the hood
### The property that makes it O(1)
An operation is **idempotent** if x combined with x is x. Minimum, maximum, gcd, AND and OR are. Sum and XOR are not. For those, you can still split a range into *separate* power-of-two blocks, but that needs O(log n) lookups.

A **disjoint sparse table** gives O(1) for any associative operation. It stores running results outward from the middle of each block. The highest bit in which L and R differ tells the level where the middle lies between them. Then the answer is one suffix combined with one prefix.

### Reducing the memory
The table needs n log2 n cells: for 10 million 4-byte values about 24 levels, 960 MB. Split the data into blocks of about log n items and build the table only over block minimums. Then only n / log n x log n = O(n) cells are needed. Inside a block use a small bitmask or a scan. With more care this gives O(n) build and O(1) queries.

### Lowest common ancestor
Walk the tree and write down each visited node with its depth (an *Euler tour*, 2n - 1 entries). The lowest common ancestor of u and v is the node with the smallest depth between their first positions. So LCA is a range minimum question. The reverse is also true, through the Cartesian tree. The two problems are equivalent.
## Correctness
**Cover:** let m = R - L + 1 and k = floor(log2 m). Then 2^k <= m < 2^(k+1). The first block is [L, L + 2^k - 1] and the second [R - 2^k + 1, R]. Both lie inside the range since 2^k <= m. They leave no gap since 2 x 2^k > m, so the first ends at or after the start of the second.

**Result:** the minimum over both blocks is the minimum of the union, because repeated items do not change it.
## Code
A sparse table, and a disjoint version for any associative operation.
```python
class SparseTable:                           # idempotent: min, max, gcd
    def __init__(self, data, combine=min):
        self.f, self.t = combine, [list(data)]
        half = 1
        while 2 * half <= len(data):
            prev = self.t[-1]
            self.t.append([combine(prev[i], prev[i + half])
                           for i in range(len(data) - 2 * half + 1)])
            half *= 2

    def query(self, left, right):            # both ends included
        k = (right - left + 1).bit_length() - 1
        return self.f(self.t[k][left], self.t[k][right - (1 << k) + 1])

class DisjointTable:                         # any associative operation
    def __init__(self, data, combine):
        self.f, n = combine, len(data)
        self.t, half = [list(data)], 1
        while half < n:
            row = list(data)
            for mid in range(half, n, 2 * half):
                for i in range(mid - 2, mid - half - 1, -1):
                    row[i] = combine(data[i], row[i + 1])      # to the left of mid
                for i in range(mid + 1, min(mid + half, n)):
                    row[i] = combine(row[i - 1], data[i])      # to the right
            self.t.append(row)
            half *= 2

    def query(self, left, right):
        if left == right:
            return self.t[0][left]
        level = (left ^ right).bit_length()  # the highest bit that differs
        return self.f(self.t[level][left], self.t[level][right])
```
## Problem
A genome tool asks for the lowest quality score in a range, 100 million times, on data that never changes. Scanning is O(n) per question. A segment tree needs about 20 to 40 steps. Storing all n^2 answers is impossible. Storing only ranges with power-of-two length is enough to answer all of them at once.
## Why
| | Build | Query | Update | Memory | Operations |
|---|---|---|---|---|---|
| Sparse table | O(n log n) | O(1) | Rebuild | n log n | Idempotent |
| Disjoint table | O(n log n) | O(1) | Rebuild | n log n | Any associative |
| Segment tree | O(n) | O(log n) | O(log n) | 2n | Any associative |
| Prefix sums | O(n) | O(1) | O(n) | n | With an inverse |
| Square-root blocks | O(n) | O(sqrt n) | O(sqrt n) or better | n | Any associative |
## Pros and cons
+ The fastest queries: two reads and one comparison
+ Simple code without recursion
+ Safe to read from many threads, since it never changes
- No updates
- n log n memory, which is often more than the data
- The two reads are far apart: usually two cache misses for large data
- Sums need another method
## Worked example
**Data `[5, 2, 4, 7, 1, 3]`.**

| k | Length | Blocks starting at 0, 1, 2, ... |
|---|---|---|
| 0 | 1 | 5 2 4 7 1 3 |
| 1 | 2 | 2 2 4 1 1 |
| 2 | 4 | 2 1 1 |

**Minimum of positions 1 to 5:** the length is 5, so k = 2. Blocks of 4 start at 1 and at 5 - 4 + 1 = 2. t[2][1] = 1 and t[2][2] = 1. Answer 1.

**With sums this would be wrong:** positions 2 to 4 are in both blocks and would be counted twice.
## Critical thinking
? Data changes once per hour and there are 50,000 queries per second. Sparse table or segment tree?
A sparse table, rebuilt each hour in the background. Build the new one beside the old one and switch one pointer, so readers never wait. For 1 million items the rebuild touches 20 million cells: well under a second in compiled code. "Never changes" really means "changes rarely enough to rebuild".
? The benchmark shows the O(log n) segment tree beating the O(1) sparse table on 100 million items. How is that possible?
The table takes about 27 x 400 MB = 10.8 GB. Each query then reads two random far places: cache misses, TLB misses, perhaps even disk. The tree takes 800 MB, and its upper levels stay in cache. O(1) counts lookups, not their price. Use a block version to reduce the memory.
? Queries are all known in advance. Is there something with less memory?
Yes. Sort the queries by right end and sweep with a monotonic stack. The answer for (L, R) is the first stack position >= L, found with binary search or union-find. O(n + q log n) time with O(n) memory. Knowing all the queries (*offline*) often removes the need for a heavy structure.
? How would you support a range "gcd" with updates?
A segment tree. gcd is associative, so it works, with O(log n) gcd calls per query. The total is O(log n + log(max value)) steps for the gcds, because the running value can shrink only log(max) times. Idempotence was only needed for the overlap trick, not for trees.
## FAQ
? How do I get floor(log2 m) quickly?
Use `m.bit_length() - 1` in Python, or count leading zeros in other languages.
? Can it work in two dimensions?
Yes: four overlapping blocks, with n m log n log m memory.
? Is it asked in interviews?
Sometimes as a follow-up: "what if the array never changes?"
=== bits
title: Bit manipulation and bitmaps
short: Bits
kind: Algorithm
viz: bits
problems: Single number; Count bits for 0 to n
## Under the hood
### Two's complement
In n bits, -x is stored as 2^n - x, which is the same as ~x + 1. So one adder circuit works for signed and unsigned numbers. Results: the range is not symmetric (in 8 bits -128 to 127), -(-128) overflows to itself, and `x & -x` isolates the lowest 1 bit.

### Counting bits without a loop
```
x = x - ((x >> 1) & 0x5555...)                    pairs
x = (x & 0x3333...) + ((x >> 2) & 0x3333...)      groups of 4
x = (x + (x >> 4)) & 0x0F0F...                    bytes
result = (x * 0x0101...) >> 56                    add all bytes
```
This adds neighbours in a tree: *SIMD within a register*. Modern processors have one `popcnt` instruction for it.

### Compressed bitmaps
A plain bitmap for ids up to 4 billion needs 512 MB, even for three ids. **Roaring bitmaps** split ids by their high 16 bits. Each group of 65,536 is stored in the smallest form: a sorted array of 16-bit values when it has at most 4,096 items, a bitmap of 8 KB when it has more, or runs. The limit is natural: 4,096 x 2 bytes = 8 KB. AND and OR work group by group. Lucene, Spark, Druid and others use it.

### Rank and select
`rank(i)` = number of 1 bits before position i. Store running totals per block and use popcount inside. With about 3 to 25% more memory it takes O(1). This is the base of *succinct* structures: trees in 2 bits per node, compressed text indexes, and the packed children of array mapped tries.

### Branch-free code
`min(a, b) = b ^ ((a ^ b) & -(a < b))`. No branch, so no wrong prediction, and the time does not depend on the data. Security code needs this: comparing secrets with an early exit tells an attacker how many bytes are correct.
## Correctness
**`x & (x - 1)` clears the lowest 1 bit.** Write x as A 1 0...0, with the lowest 1 followed by zeros. Then x - 1 is A 0 1...1. The AND is A 0 0...0.

**XOR of all items leaves the single one.** XOR is commutative and associative, x ^ x = 0 and x ^ 0 = x. So reorder: pairs cancel.

**Two single numbers a and b:** the XOR of everything is a ^ b, which is not 0. Take any 1 bit of it. a and b differ there, so splitting all numbers by this bit puts a and b in different groups, and each pair stays together. XOR each group.
## Code
A bitmap with rank, two single numbers, and "all others appear three times".
```python
class RankBitmap:
    def __init__(self, positions, size):
        self.words = [0] * (size // 64 + 1)
        for p in positions:
            self.words[p >> 6] |= 1 << (p & 63)
        self.before = [0]                    # number of 1 bits before each word
        for w in self.words:
            self.before.append(self.before[-1] + w.bit_count())

    def has(self, p):
        return self.words[p >> 6] >> (p & 63) & 1 == 1

    def rank(self, p):                       # how many positions are < p
        inside = self.words[p >> 6] & ((1 << (p & 63)) - 1)
        return self.before[p >> 6] + inside.bit_count()

def two_singles(nums):                       # all others appear exactly twice
    both = 0
    for x in nums:
        both ^= x
    bit, a = both & -both, 0
    for x in nums:
        if x & bit:
            a ^= x
    return {a, a ^ both}

def single_among_triples(nums):              # counts each bit modulo 3
    ones = twos = 0
    for x in nums:
        ones = (ones ^ x) & ~twos
        twos = (twos ^ x) & ~ones
    return ones
```
## Why
| Need | Tool |
|---|---|
| Set of small integers, dense | Bitmap |
| Set of integers, uneven density | Roaring bitmap |
| Set with any keys | Hash set |
| Flags in one record | One integer with masks |
| Combine many filters over the same rows | Bitmap index, AND and OR |
| State of up to 20 items in DP | Bitmask |
## Worked example
**All numbers appear twice, except 3 and 5: `[1, 3, 1, 5, 2, 2]`.**

1. XOR of all: 3 ^ 5 = 011 ^ 101 = 110.
2. Lowest 1 bit: 110 & -110 = 010.
3. Numbers with this bit: 3, 2, 2. Their XOR is 3.
4. The other one: 3 ^ 110 = 101 = 5.

**A bitmap query:** 100 million users. "Active this week AND in Germany AND not premium" is three bitmaps of 12.5 MB. The processor handles 64 users per operation: about 1.6 million words, some milliseconds. A row by row filter would read many gigabytes.
## Critical thinking
? A colleague packs 5 booleans and 3 small numbers into one 64-bit integer to "save memory". When do you agree?
When there are hundreds of millions of records, or when the value must change atomically with one compare-and-swap. Otherwise the reading cost for humans is higher than the gain. If you do it, hide it behind functions, document the layout, reserve bits for a version, and test the limits of each field: an overflow in one field silently changes its neighbour.
? You need the number of users who were active on all of the last 7 days. Which design, and where does it fail?
One bitmap per day, AND over 7, then popcount. It is exact and takes milliseconds. It needs user ids that are dense integers, so keep a mapping. It fails when ids are random 64-bit values, or when you need counts per user. For approximate answers over huge sets, intersections of HyperLogLog are poor. Theta sketches or MinHash are better.
? Why is `x / 2` not the same as `x >> 1` for negative numbers?
An arithmetic shift rounds toward minus infinity: -7 >> 1 = -4. Division in C and Java rounds toward zero: -7 / 2 = -3. In Python `//` rounds down like the shift. Compilers handle this for you, so write the operation you mean. In Java and JavaScript `>>>` is another shift that fills with zeros.
? Two processes write different flags in the same byte of shared memory, and sometimes a flag is lost. Why?
Setting a bit is read, change, write. Both read the same old byte, and the second write overwrites the first. Use an atomic OR, or give the flags separate bytes. The same bug exists in databases when flags share one column and the application writes the full value.
## FAQ
? Are bit tricks faster than normal code?
Compilers already do the simple ones. The big gains come from handling 64 items at once.
? How do I test, set, clear and flip bit i?
`x >> i & 1`, `x | 1 << i`, `x & ~(1 << i)`, `x ^ 1 << i`.
? How do Python integers differ?
They have no fixed size. Negative numbers behave as if they had endless 1 bits on the left. Use a mask such as `& 0xFFFFFFFF` to copy 32-bit behaviour.
=== numbers
title: Number algorithms: gcd, modular power, primes
short: Number tricks
kind: Algorithm
summary: Greatest common divisor, fast powers and prime numbers: the small tools behind hashing and cryptography.
viz: sieve
use: Large powers and counts modulo a prime; Finding all primes up to a limit; Fractions, cycles and schedules
avoid: Writing your own cryptography; Floating point values
remember: gcd(a, b) = gcd(b, a mod b); Power by squaring needs log2(exponent) steps; Division modulo a prime = multiply by the inverse
problems: Power with modulo; Count primes
## Concept
**Euclid's gcd:** any number that divides a and b also divides a - b, and so a mod b. So replace the pair (a, b) by (b, a mod b) until b is 0.

**Fast power:** x^13 = x^8 * x^4 * x^1, because 13 is 1101 in binary. Square x again and again, and multiply the powers where the bit is 1. That is about 2 x log2(n) multiplications.

**Sieve of Eratosthenes:** write all numbers up to n. For every prime p, cross out p^2, p^2 + p, p^2 + 2p, .... What remains is prime.

**Modular arithmetic:** you may reduce after each addition, subtraction and multiplication. Division needs an *inverse*.
## Under the hood
### How fast is Euclid?
After two steps the larger number is at least halved, so at most about 2 log2 n steps. The worst inputs are neighbouring Fibonacci numbers (Lamé). The extended version also finds x and y with a x + b y = gcd(a, b), which gives inverses for any modulus that shares no factor with a.

### Inverses
For a prime p, Fermat's theorem says a^(p-1) = 1 modulo p, if p does not divide a. So the inverse of a is a^(p-2). To compute many binomials C(n, k) modulo p, prepare factorials and inverse factorials once: O(n), and then each one is O(1). Inverse factorials need only *one* power: go down from the largest.

### Why the sieve costs n log log n
The crossings for prime p are n / p. The sum of 1/p over all primes up to n is about ln ln n: for n = 10^9 that is about 3. So the sieve is nearly linear. In practice memory matters more: a **segmented** sieve works in blocks that fit in the L1 or L2 cache and needs only the primes up to sqrt(n).

### Is this large number prime?
Trial division is hopeless for 200 digits. **Miller-Rabin** tests a property that all primes have. A composite number passes one random round with probability at most 1/4, so 40 rounds leave less than 2^-80. For 64-bit numbers a fixed set of 12 bases gives an exact answer.

### Overflow
Two 32-bit values multiply into 64 bits. For 64-bit moduli you need 128-bit products or Montgomery multiplication. In Java and C++ this is the most frequent bug here.
## Correctness
**Euclid:** the common divisors of (a, b) and (b, a mod b) are the same *set*: if d divides both a and b, it divides a - q b. If d divides b and a - q b, it divides a. So the largest is also the same. The second number falls each time, so it ends at (g, 0).

**Fast power invariant:** result x base^exponent never changes. If the exponent is odd, move one factor into the result. Then base^(2m) = (base^2)^m. At exponent 0 the result is the answer.

**Sieve:** each composite m <= n has a prime factor p <= sqrt(m), so p^2 <= m and m is crossed out by p. Starting at p^2 is safe, because smaller multiples have a smaller prime factor. No prime is ever crossed out.
## Code
Extended gcd, binomials modulo a prime, an exact primality test, and a segmented sieve.
```python
from math import isqrt

def extended_gcd(a, b):                      # (g, x, y) with a * x + b * y == g
    x0, y0, x1, y1 = 1, 0, 0, 1
    while b:
        q, a, b = a // b, b, a % b
        x0, x1, y0, y1 = x1, x0 - q * x1, y1, y0 - q * y1
    return a, x0, y0

class Binomials:
    def __init__(self, n, p):                # p prime and larger than n
        self.p, self.fact = p, [1] * (n + 1)
        for i in range(1, n + 1):
            self.fact[i] = self.fact[i - 1] * i % p
        self.inv = [1] * (n + 1)
        self.inv[n] = pow(self.fact[n], p - 2, p)    # one power is enough
        for i in range(n, 0, -1):
            self.inv[i - 1] = self.inv[i] * i % p

    def choose(self, n, k):
        if k < 0 or k > n:
            return 0
        return self.fact[n] * self.inv[k] % self.p * self.inv[n - k] % self.p

def is_prime(n):                             # exact for n < 2^64
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if n < 2:
        return False
    for p in small:
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d, r = d // 2, r + 1
    for a in small:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False                     # certainly composite
    return True

def primes_between(lo, hi):                  # lo <= p < hi, small memory
    root = isqrt(max(hi - 1, 0))
    base = bytearray([1]) * (root + 1)
    keep = bytearray([1]) * max(hi - lo, 0)
    for p in range(2, root + 1):
        if base[p]:
            for m in range(p * p, root + 1, p):
                base[m] = 0
            for m in range(max(p * p, (lo + p - 1) // p * p), hi, p):
                keep[m - lo] = 0
    return [lo + i for i, k in enumerate(keep) if k and lo + i > 1]
```
## Problem
2^1,000,000,007 has 300 million digits. You need only its remainder. A loop needs a billion multiplications, squaring needs about 60. Encryption does this with exponents of 2,048 bits, where a simple loop would not finish before the end of the universe.
## Why
| Question | Tool |
|---|---|
| All primes up to 10^8 | Sieve |
| Is this one number prime? | Trial division up to 10^12, else Miller-Rabin |
| Factor of a 64-bit number | Pollard's rho |
| Count modulo a prime | Factorials and inverses |
| When do two cycles meet? | lcm = a / gcd x b, Chinese remainder theorem |
| n-th term of a linear recurrence | Matrix power |
## Pros and cons
+ Exact results with small numbers all the way
+ Logarithmic time for powers and gcd
+ Sieves are very fast for whole ranges
- Overflow is easy to miss in languages with fixed-size integers
- Division needs an inverse, which may not exist
- A sieve needs memory for the full range, unless it is segmented
- Factoring large numbers has no known fast method on classical computers
## Worked example
**gcd(252, 105) with x and y.**

| a | b | q | a mod b |
|---|---|---|---|
| 252 | 105 | 2 | 42 |
| 105 | 42 | 2 | 21 |
| 42 | 21 | 2 | 0 |

gcd = 21. Backwards: 21 = 105 - 2 x 42 = 105 - 2 x (252 - 2 x 105) = 5 x 105 - 2 x 252.

**3^13 mod 7:** 13 = 1101. Squares of 3 modulo 7: 3^1 = 3, 3^2 = 2, 3^4 = 4, 3^8 = 16 mod 7 = 2. Multiply the ones for 8, 4 and 1: 2 x 4 x 3 = 24 mod 7 = **3**. Check with Fermat: 3^6 = 1, so 3^13 = 3^1 = 3.
## Critical thinking
? Why do so many interview problems ask for the answer modulo 1,000,000,007?
It is prime, so inverses exist for all values that are not 0. It fits in 32 bits, and the product of two residues fits in 64 bits. The answer stays small, so the test checks your method and not your big number library. Note that you may not compare or take minimums of reduced values.
? A teammate writes `pow(x, y) % m` for large y. What are the two problems?
It first builds the complete number, which can use gigabytes of memory, and in languages with floats it silently loses precision. Use the three-argument `pow(x, y, m)`. For secrets there is a third problem: the time depends on the bits of the exponent, which can leak a private key. Cryptographic libraries use constant-time ladders.
? Two servers run jobs every 12 and every 18 minutes and disturb each other when they start together. How often does this happen?
Every lcm(12, 18) = 36 minutes, if they start in phase. If their offsets differ by something that is not a multiple of gcd = 6, they never meet. So shift one by 3 minutes. Cicadas with 13 and 17 year cycles are the same idea: cycles without a common factor rarely meet.
? Is a random 1024-bit odd number likely to be prime?
Primes near N have density 1 / ln N. ln(2^1024) is about 710, so 1 of 355 odd numbers. Key generation tests a few hundred candidates, most of which fail quickly on small primes. This short estimate shows why random search for primes works at all.
## FAQ
? Is 1 a prime?
No. If it were, factorisation into primes would not be unique.
? How do I compute the lcm without overflow?
Divide first: `a // gcd(a, b) * b`.
? Is `x % m` negative for negative x?
In Python never, for positive m. In C, C++ and Java it can be negative, so add m.
=== strings
use: Text that arrives as a stream; Input from users who may try to make you slow; Questions about repeats and periods inside one text
avoid: Normal short searches: use the library; Many different words at once: use Aho-Corasick; Many searches in one fixed text: use a suffix array
title: KMP and the Z-function
short: KMP, Z-function
kind: Algorithm
viz: kmp
summary: Find a pattern in a long text without ever moving backwards in the text.
problems: Find all matches
drop: 2,3,4
## Under the hood
### Borders and periods
A **border** of a string is a proper prefix that is also a suffix. `fail[i]` is the length of the longest border of the first i + 1 letters. Borders and periods are the same thing seen from two sides: if a string of length m has a border of length b, it has period m - b. So KMP's table also answers "what is the shortest repeating unit?": it is m - fail[m-1], if that divides m.

### KMP as an automaton
The state is "how many letters match now". For each state and letter there is exactly one next state. With a full table (m x alphabet) each text letter costs exactly one step: useful in hardware and for DP over texts ("count strings of length n that do not contain this pattern"). The fail table is a compressed form of it.

KMP needs O(1) *amortized* per letter, but one letter can cost up to O(m) with the simple table, or O(log m) with the improved one. For real-time streams use the automaton.

### The Z-function
z[i] = length of the longest common start of s and s[i:]. Keep the matched window [l, r) that reaches furthest right. For i < r, start with min(r - i, z[i - l]) and extend only from there. To search, compute z of `pattern + separator + text`.

### What libraries really do
Most `find` functions compare few letters, because typical text mismatches quickly. **Boyer-Moore** compares from the *end* of the pattern and can skip up to m letters at once, so it can read fewer than n letters. Fast versions look for a rare byte with SIMD (memchr) and then check. CPython's `find` uses the Two-Way algorithm for larger inputs: linear time and constant memory.
## Correctness
**KMP invariant:** after reading text[i], k is the length of the longest prefix of the pattern that is a suffix of the text read so far.

On a mismatch at k, any shorter candidate must be a prefix of the pattern and a suffix of text, so also a border of pattern[:k]. fail[k-1] is the *longest* border, so we try candidates in falling order and skip none. No match can be missed.

**Linear time:** k grows by at most 1 for each letter, and each step of the inner loop reduces k by at least 1. So there are at most n reductions in total.
## Code
The Z-function, the shortest period, and a real-time automaton.
```python
def z_function(s):
    z, l, r = [0] * len(s), 0, 0
    for i in range(1, len(s)):
        if i < r:
            z[i] = min(r - i, z[i - l])
        while i + z[i] < len(s) and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        if i + z[i] > r:
            l, r = i, i + z[i]
    if s:
        z[0] = len(s)
    return z

def z_search(text, pattern):
    m = len(pattern)
    z = z_function([*pattern, None, *text])      # None can equal no letter
    return [i for i in range(len(text)) if z[m + 1 + i] == m]

def failure(p):
    fail, k = [0] * len(p), 0
    for i in range(1, len(p)):
        while k and p[i] != p[k]:
            k = fail[k - 1]
        k += p[i] == p[k]
        fail[i] = k
    return fail

def smallest_unit(s):                        # "ababab" gives "ab"
    unit = len(s) - failure(s)[-1]
    return s[:unit] if len(s) % unit == 0 else s

def automaton(p, alphabet):                  # table[state][letter] = next state
    fail, table = failure(p), []
    for state in range(len(p) + 1):
        row = {}
        for ch in alphabet:
            if state < len(p) and ch == p[state]:
                row[ch] = state + 1
            else:
                row[ch] = table[fail[state - 1]][ch] if state else 0
        table.append(row)
    return table
```
## Why
| Situation | Choose |
|---|---|
| One pattern, normal text | The library's find |
| Untrusted input, guaranteed time | KMP or Two-Way |
| Stream that cannot be read again | KMP |
| Prefix, border and period questions | KMP table or Z |
| Many patterns together | Aho-Corasick |
| Many patterns over time, same text | Suffix array |
| Wildcards or classes | Bit-parallel (Shift-And), regular expressions |
## Worked example
**Fail table for `ababac`.**

| i | Letter | Longest border of the first i + 1 letters | fail |
|---|---|---|---|
| 0 | a | - | 0 |
| 1 | b | - | 0 |
| 2 | a | a | 1 |
| 3 | b | ab | 2 |
| 4 | a | aba | 3 |
| 5 | c | - (tries 3, then 1, then 0) | 0 |

**Search in `abababac`.** Five letters `ababa` match, and then text has b where the pattern has c. k = 5 falls to fail[4] = 3: the last three letters `aba` are still a good start. b matches pattern[3], so k = 4. Then a, then c: match, starting at position 2. The text pointer never moved back.
## Critical thinking
? You need to find a 16-byte marker in a network stream that arrives in random pieces. What must you handle?
The marker can be split over two pieces. KMP handles it naturally, since its complete state is one number, k, that you keep between pieces. With a library's find you must keep the last 15 bytes and search again over the border. Forgetting this gives a bug that appears once in a million packets.
? Show an input where naive search is quadratic, and explain why it may still be the right choice.
Text a^n, pattern a^(m-1) b. On normal text the expected number of comparisons per position is close to 1 / (1 - 1/alphabet), so it is nearly linear, with no table and good SIMD support. It is right for short patterns and trusted text. For untrusted text, the quadratic case is an attack.
? "Is string B a rotation of A?" One candidate uses `B in A + A`. Discuss it.
It is correct if the lengths are equal, because every rotation of A is a substring of A + A. The cost depends on `in`: linear with modern CPython, but quadratic in the worst case in some languages. With KMP it is guaranteed O(n), and the doubled string need not be built: use the index modulo n.
? How many strings of length 50 over 26 letters avoid the word "abab"? How does KMP help?
Use the automaton as a DP: `count[state]` for states 0 to 3 (state 4 = found, forbidden). For each new letter move the counts along the table. 50 x 4 x 26 steps. The structure of a search algorithm becomes the state space of a counting problem. Without it people try inclusion-exclusion and get overlaps wrong.
## FAQ
? KMP or Z: which should I learn?
One is enough. Z is easier to explain. KMP works directly on streams.
? Why is it called the failure function?
It says where to continue when the match fails.
? What if the pattern is empty?
Decide first. Most libraries return position 0, and many hand-written versions crash.

## Concept
Suppose 7 letters of the pattern matched and the 8th does not. You know these 7 text letters already: they are the first 7 letters of the pattern. So the next possible start can be calculated **from the pattern alone**, before the search begins.

The **prefix table** stores this. `table[i]` is the length of the longest proper beginning of the pattern that is also an ending of `pattern[0..i]`. For `ababd` it is 0 0 1 2 0.

1. The letters are equal: go one step further in both.
2. They differ, and k letters matched so far: set k to `table[k-1]` and compare again. The text pointer stays.
3. They differ and nothing matched: go to the next text letter.
4. All letters matched: report it, and continue with `table[k-1]`.

The **Z-function** is a sister method. `z[i]` is how many letters from position i on agree with the beginning of the text. Both methods are O(n + m).

## Pros and cons
+ O(n + m) for *every* input, also for text made by an attacker
+ Never goes back in the text, so it works on a network stream
+ The table answers other questions too: periods, borders, the shortest repeating unit
- For normal text a tuned library search is faster, because it skips letters and uses SIMD
- The table is easy to get wrong under pressure
- One pattern only, and exact matches only

=== rabinkarp
title: Rolling hashes (Rabin-Karp)
short: Rolling hash
kind: Algorithm
summary: Turn each piece of text into a number that can be updated in one step as the window moves.
viz: rolling
use: Finding repeated or common parts; Many patterns of the same length; Comparing two parts of a text in O(1)
avoid: One wrong answer is unacceptable and you cannot verify; Attackers know your base
remember: New hash = (old - first x power) x base + new; Equal hashes do not prove equal text; Choose the base at random
problems: Longest repeated part
take: strings:3,4
## Concept
Read a string as a number in base B modulo a large prime p:

`hash(s) = s[0] x B^(m-1) + s[1] x B^(m-2) + ... + s[m-1]   (mod p)`

Moving the window one step: remove the first letter, multiply by B, add the new letter. O(1).

With **prefix hashes** you get the hash of any part in O(1): `H[r] - H[l] x B^(r-l)`. This is the string version of prefix sums.
## Under the hood
### How likely is a collision?
Two different strings of length m have equal hashes only if B is a root of a polynomial with degree below m. Such a polynomial has fewer than m roots. So for a **random** B the probability is less than m / p. For m = 10^6 and p near 10^9 that is only 1/1000 per comparison: too weak. With p = 2^61 - 1 it is about 4 x 10^-13.

If you compare *many* strings with each other (finding duplicates among n), the birthday effect counts all n^2 / 2 pairs. For n = 10^6 substrings and p near 10^9, collisions are certain. This is the most common mistake with rolling hashes. Use 61 bits or verify.

### Do not use overflow as modulus
Working modulo 2^64 by overflow is fast, but the *Thue-Morse* string gives collisions for **every** base. Test authors know this.

### Content-defined chunking
A backup tool cuts a file where the rolling hash of the last 48 bytes has, say, 13 zero bits. On average each chunk is 8 KB. When you insert one byte at the start, the cuts move with the content, so nearly all later chunks stay the same and are not stored again. With fixed blocks everything after the change would be new.

### MinHash and SimHash
For "similar, not equal" texts, take the set of hashes of all 5-word parts (*shingles*). MinHash keeps the smallest value for each of k hash functions. The share of equal values estimates the Jaccard similarity. Locality-sensitive hashing then finds similar pairs without comparing all.
## Correctness
**Rolling step:** H = sum of s[i+j] x B^(m-1-j). Remove s[i] x B^(m-1), multiply by B, add s[i+m]. The result is exactly the definition for the window at i + 1. All steps are ring operations, so doing them modulo p is allowed.

**Search with checking (Las Vegas):** always right, expected O(n + m). **Without checking (Monte Carlo):** always fast, and wrong with small probability. Say which one you wrote.
## Code
Substring hashes with a random base, longest common part, and chunking.
```python
import random

class TextHash:
    P = (1 << 61) - 1
    B = random.randrange(256, P - 1)         # secret and random

    def __init__(self, s):
        self.h, self.pw = [0], [1]
        for ch in s:
            self.h.append((self.h[-1] * self.B + ord(ch) + 1) % self.P)
            self.pw.append(self.pw[-1] * self.B % self.P)

    def part(self, l, r):                    # hash of s[l:r]
        return (self.h[r] - self.h[l] * self.pw[r - l]) % self.P

def longest_common_part(a, b):               # O((n + m) log(min)), then checked
    ha, hb = TextHash(a), TextHash(b)
    lo, hi, best = 0, min(len(a), len(b)), ""
    while lo < hi:
        size = (lo + hi + 1) // 2
        seen = {ha.part(i, i + size): i for i in range(len(a) - size + 1)}
        hit = next((a[seen[h]:seen[h] + size] for j in range(len(b) - size + 1)
                    if (h := hb.part(j, j + size)) in seen
                    and a[seen[h]:seen[h] + size] == b[j:j + size]), None)
        if hit is None:
            hi = size - 1
        else:
            lo, best = size, hit
    return best

def chunks(data, window=16, mask=0x3F):      # cut where the content says so
    P, B, out, start, h = (1 << 61) - 1, 1_000_003, [], 0, 0
    top = pow(B, window, P)
    for i, byte in enumerate(data):
        h = (h * B + byte + 1) % P
        if i >= window:
            h = (h - (data[i - window] + 1) * top) % P
        if i - start + 1 >= window and h & mask == 0:
            out.append(data[start:i + 1])
            start = i + 1
    if start < len(data):
        out.append(data[start:])
    return out
```
## Problem
Are there two equal parts of 1,000 letters in a text of 1 million? Comparing all pairs costs 5 x 10^11 comparisons of 1,000 letters. A set of all substrings needs 1 GB of letters. A rolling hash gives one number per position in O(1), and a set of a million numbers is small.
## Why
| Task | Rolling hash | Alternative |
|---|---|---|
| One pattern | Works | KMP or library find is better |
| 1,000 patterns of equal length | Excellent: one set of hashes | Aho-Corasick for mixed lengths |
| Longest repeated part | O(n log n), simple | Suffix array: exact, longer code |
| Are s[a:b] and s[c:d] equal? | O(1) | Suffix array with range minimum |
| Two-dimensional patterns | Easy: hash rows, then columns | Hard with other methods |
| Similar texts | Shingles with MinHash | Edit distance is too slow |
## Pros and cons
+ O(1) comparison of any two parts after O(n) preparation
+ Works in two dimensions and on streams
+ Very flexible: palindromes, periods, deduplication
- Equal hashes are not proof
- Weak parameters fail exactly when someone attacks
- Large modular products are slower than plain comparisons
- Overflow errors are easy in fixed-size integers
## Worked example
**Base 10, modulus 13, window 3 over the digits `3 1 4 1 5`.**

| Window | Calculation | Hash |
|---|---|---|
| 314 | 314 mod 13 | 2 |
| 141 | (2 - 3 x 9) x 10 + 1 = -249, mod 13 | 11 |
| 415 | (11 - 1 x 9) x 10 + 5 = 25, mod 13 | 12 |

Here 10^2 mod 13 = 9. Check: 141 = 13 x 10 + 11, and 415 = 13 x 31 + 12. Correct.

**A false match:** 145 mod 13 is also 2, the same as 314. With such a small modulus this happens all the time, so letters must be compared.
## Critical thinking
? Your duplicate finder uses a 32-bit hash for 1 million documents. How many false duplicates do you expect?
Pairs: 5 x 10^11. Divided by 2^32 = 4.3 x 10^9, that is about 116 false pairs. With 64 bits it is about 3 x 10^-8. The number of *pairs* matters, not the number of items. As a rule, use at least twice as many bits as the logarithm of the number of items, plus a safety margin.
? A storage system treats blocks with equal SHA-256 as identical and does not compare them. Is this acceptable?
Yes. An accidental collision is far less likely than a hardware error that goes unnoticed. With SHA-1 it is no longer acceptable for untrusted data, since collisions have been built on purpose. A rolling hash is never enough alone: use it to *find* cuts or candidates, and a strong hash to decide.
? Users upload images that are nearly equal to blocked ones. Can a rolling hash find them?
No. One changed pixel gives a completely different hash. You need a *perceptual* hash, where similar inputs give similar hashes, and a search by Hamming distance. Ordinary hashing answers "equal", similarity hashing answers "near". Choosing the wrong kind is a common design error.
? In a deduplicating backup some customers can see if another customer already stores a file. How?
If the client sends a hash first and the server answers "already have it", the upload time leaks the information. Deduplicate only inside one customer, or always upload fully and deduplicate on the server. A performance feature became a privacy leak, which is a good topic for a principal-level discussion.
## FAQ
? Why add 1 to each letter value?
If a letter had value 0, then "a" and "aa" would have the same hash.
? Is Rabin-Karp used in practice?
The rolling hash is: rsync, backup tools, plagiarism detection. For plain search, other methods are faster.
? One modulus or two?
Two moduli near 10^9 or one of 2^61 - 1. Both give about 60 bits.
=== ahocorasick
title: Aho-Corasick
short: Aho-Corasick
kind: Algorithm
summary: Search for thousands of words at the same time, in one pass over the text.
viz: aho
use: Word lists: filters, virus signatures, tags; Many patterns with different lengths
avoid: One pattern: use find or KMP; The words change all the time
remember: Trie + KMP links; Links point to the longest suffix that is also a prefix; Follow output links to report shorter words
take: strings:2
## Concept
Put all words in a trie. Read the text letter by letter and move down. When no child fits, do not start again. Follow the **failure link** to the node for the *longest proper suffix* of the current path that is also a path in the trie.

A word can hide inside another: while matching `she` you also see `he`. **Output links** connect each node with the nearest shorter word that ends here.
## Under the hood
### Building the links
Use BFS, so all shorter paths are complete first. For the child of u by letter c: go to fail(u). If it has a child c, that is the link. If not, go to fail(fail(u)), and so on, down to the root. This is exactly the KMP table, on a tree.

If you fill in *all* missing transitions while you build (goto automaton), each letter costs exactly one table read. Memory is nodes x alphabet. For bytes and a million nodes that is 1 GB with 4-byte entries, so real engines compress.

### Cost
| Part | Time |
|---|---|
| Trie and links | O(total length of the words), times a factor for child storage |
| Search | O(n + number of matches) |

The number of matches can be larger than n. For words a, aa, aaa, ... every position ends many words. If you only need "is there any match?", store one flag per node and stop early.

### In real systems
Early intrusion detection systems and `fgrep` made the algorithm popular. Modern engines such as Hyperscan use SIMD filters first: most of the text cannot match, so a cheap test skips it, and only candidates go to the exact automaton. A different approach, Wu-Manber, skips ahead with blocks of letters like Boyer-Moore, and is good when all words are long.

### DP over the automaton
"Count strings of length n without any forbidden word": the states are the nodes that do not end a word. It is the KMP trick for many patterns.
## Correctness
**Invariant:** after reading some text, the current node is the longest suffix of the text that is a path in the trie (a prefix of some word).

Let the current path be w and the next letter c. The new longest suffix must be some suffix of w, followed by c. Failure links list all suffixes of w that are in the trie, from long to short. So the first one with a child c gives the longest. **All matches:** a word ends here if and only if it is a suffix of the text, so also a suffix of the current path. The chain of links visits all such suffixes in the trie.

**Linear:** depth grows by at most 1 per letter and each failure step reduces it. The same argument as for KMP.
## Code
```python
from collections import deque

class WordFinder:
    def __init__(self, words):
        self.next, self.fail, self.word, self.out = [{}], [0], [None], [0]
        for w in words:
            node = 0
            for ch in w:
                if ch not in self.next[node]:
                    self.next[node][ch] = len(self.next)
                    self.next.append({})
                    self.fail.append(0)
                    self.word.append(None)
                    self.out.append(0)
                node = self.next[node][ch]
            if node:                         # ignore empty words
                self.word[node] = w
        queue = deque(self.next[0].values())
        while queue:                         # BFS: shorter paths first
            u = queue.popleft()
            f = self.fail[u]
            self.out[u] = f if self.word[f] is not None else self.out[f]
            for ch, v in self.next[u].items():
                self.fail[v] = self._step(f, ch)
                queue.append(v)

    def _step(self, node, ch):
        while node and ch not in self.next[node]:
            node = self.fail[node]
        return self.next[node].get(ch, 0)

    def find(self, text):                    # yields (start, word)
        node = 0
        for i, ch in enumerate(text):
            node = self._step(node, ch)
            hit = node if self.word[node] is not None else self.out[node]
            while hit:
                yield i - len(self.word[hit]) + 1, self.word[hit]
                hit = self.out[hit]          # the next shorter word ending here
```
## Problem
A chat service checks each message against 50,000 forbidden words. Running a search per word reads the message 50,000 times. Aho-Corasick reads it once, and the speed does not depend on the number of words, only on memory effects.
## Why
| Situation | Choose |
|---|---|
| Few words, short text | Loop with the library's find |
| Many words, any length | Aho-Corasick |
| Many words, all the same length | Rolling hash with a set |
| Match full words only | Split the text and use a hash set |
| Patterns with wildcards | Regular expression engine with automata (RE2, Hyperscan) |
| The text is fixed, the words change | Suffix array or inverted index |
## Pros and cons
+ One pass, whatever the number of words
+ Finds overlapping and nested words
+ Works on streams: the state is one node number
- Building takes time and memory
- Changing the list usually needs a rebuild
- Large automata cause cache misses for each letter
- Exact matches only: `b4d` does not match `bad`
## Worked example
**Words: he, she, his, hers. Text: `ushers`.**

| Letter | Node after | Reported |
|---|---|---|
| u | root | |
| s | s | |
| h | sh | |
| e | she | **she** (at 1), and through the output link **he** (at 2) |
| r | she has no child r. Its link is `he`, which has one: her | |
| s | hers | **hers** (at 2) |

The link from `she` to `he` is the important moment: the letters h and e are used again, although the text pointer does not move back.
## Critical thinking
? The forbidden word list changes every minute and the service handles 100,000 messages per second. How do you deploy updates?
Build the new automaton in the background and switch the pointer atomically. Running requests finish on the old one. If building is slow, keep a big automaton for the stable list and a small one for recent changes, and check both. This is the LSM idea again: a large static part plus a small dynamic part. Add a version to the logs to explain decisions later.
? The filter blocks "Scunthorpe" because it contains a bad word. Is the algorithm wrong?
It does what it should: it finds substrings. The rule is wrong. Check word borders, keep a list of exceptions, and treat a match as a *signal* and not as a decision. Also consider languages without spaces, and letters that look alike in Unicode: normalise the text first, and keep a map to the original positions.
? With 1 million signatures the search is 20 times slower than with 1,000, although the theory says it does not depend on the number. Why?
The automaton no longer fits in cache, so each letter costs a memory access of up to 100 ns. Compress nodes, put frequently used states together, or use a first filter that fits in the L1 cache (for example a bitmap of 2-byte pairs) and rejects most positions. Big-O hides the memory hierarchy.
? How would you allow one typing error per word?
Adding all variants multiplies the list by about 50 x word length. It works for small lists. Otherwise split every word in two halves: with one error at least one half is exact. Search for the halves with Aho-Corasick and check the surroundings with a banded edit distance. This "filter, then verify" pattern appears everywhere in text search.
## FAQ
? Is it the same as a trie?
A trie answers questions about *one* word from its start. Aho-Corasick searches at every position of a text.
? Why BFS for the links and not DFS?
A link goes to a shorter path. BFS has completed all shorter paths, but DFS has not.
? Is it hard to write in an interview?
About 30 lines. If you know the trie and KMP, you can derive it.
=== suffix
title: Suffix arrays
short: Suffix arrays
kind: Data structure
summary: Sort all endings of a text once. Then any pattern can be found by binary search.
viz: suffix
use: Many searches in one large fixed text; Longest repeated part, number of different parts; DNA and full text tools
avoid: The text changes often; You search only once
remember: Sorted positions, not sorted copies; Neighbours in the order share the longest starts; LCP array + suffix array can do what a suffix tree does
## Concept
A suffix is the text from position i to the end. A text with n letters has n suffixes. The **suffix array** is the list of start positions in the alphabetical order of their suffixes. It needs only n integers.

All suffixes that start with a pattern P are next to each other. So two binary searches find the first and the last: the range gives the number of occurrences, and the entries give the positions.

The **LCP array** stores how many letters each suffix shares with the one before it in the order.
## Under the hood
### Building it
| Method | Time | Idea |
|---|---|---|
| Sort with string comparison | O(n^2 log n) worst | Fine for short or random text |
| Prefix doubling | O(n log^2 n), or O(n log n) with radix sort | Sort by the first 1, 2, 4, ... letters |
| SA-IS, DC3 | O(n) | Recursion on a chosen part of the suffixes |

**Prefix doubling:** if you know the order by the first k letters as ranks, then the order by 2k letters is the order of the pairs (rank[i], rank[i + k]). After log2 n rounds all ranks differ.

### LCP in O(n): Kasai
Take suffixes in *text* order. If suffix i shares h letters with its neighbour in the order, then suffix i + 1 shares at least h - 1 with its own neighbour. So h falls by at most 1 per step, and the total number of comparisons is at most about 2n.

### What you get
- **Longest repeated part:** the largest LCP value.
- **Number of different parts:** n(n+1)/2 minus the sum of all LCP values.
- **Longest common part of two texts:** join them with a separator, and find the largest LCP between neighbours from different texts.
- **Common start of any two suffixes:** range minimum over the LCP array, O(1) with a sparse table.

### BWT and the FM-index
The **Burrows-Wheeler transform** is the letter before each suffix, in sorted order. It groups equal letters, so it compresses well (bzip2). With rank counters it also allows searching backwards in O(m) *without the text*. Such an FM-index of the human genome (3 billion letters) takes a few gigabytes or less, where a suffix tree would need tens. DNA read aligners such as BWA and Bowtie are built on it.
## Correctness
**Search:** suffixes are sorted, so "suffix >= P" is monotonic: first false, then true. Also "suffix starts with P or is smaller than P" is monotonic. So both borders can be found by binary search. Every occurrence of P at i means that suffix i starts with P, and the reverse.

**Kasai:** let j be the neighbour before i in the order, with h > 1 common letters. Remove the first letter of both: suffixes i + 1 and j + 1 share h - 1 letters, and j + 1 still comes before i + 1. The direct neighbour before i + 1 lies between them or is j + 1, so it shares at least h - 1.
## Code
```python
from bisect import bisect_left, bisect_right

def suffix_array(s):                         # prefix doubling, O(n log^2 n)
    n, k = len(s), 1
    order, rank = list(range(n)), [ord(c) for c in s]
    while True:
        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)
        order.sort(key=key)
        new = [0] * n
        for a, b in zip(order, order[1:]):
            new[b] = new[a] + (key(a) != key(b))
        rank = new
        if n == 0 or rank[order[-1]] == n - 1:
            return order
        k *= 2

def lcp_array(s, order):                     # lcp[r]: shared with order[r - 1]
    n = len(s)
    rank, lcp, h = [0] * n, [0] * n, 0
    for r, i in enumerate(order):
        rank[i] = r
    for i in range(n):
        if rank[i] == 0:
            h = 0
            continue
        j = order[rank[i] - 1]
        while i + h < n and j + h < n and s[i + h] == s[j + h]:
            h += 1
        lcp[rank[i]] = h
        h = max(h - 1, 0)
    return lcp

def occurrences(s, order, pattern):          # O(m log n)
    cut = lambda i: s[i:i + len(pattern)]
    return sorted(order[bisect_left(order, pattern, key=cut):
                        bisect_right(order, pattern, key=cut)])

def longest_repeat(s):
    order = suffix_array(s)
    lcp = lcp_array(s, order)
    r = max(range(len(s)), key=lcp.__getitem__, default=0)
    return s[order[r]:order[r] + lcp[r]] if s else ""

def count_different_parts(s):
    n = len(s)
    return n * (n + 1) // 2 - sum(lcp_array(s, suffix_array(s)))
```
## Problem
You have one genome with 3 billion letters and 100 million short reads to find in it. KMP would read the whole genome for every read: 3 x 10^17 steps. The text never changes, so prepare the *text* and not the pattern. After that, each search costs about 32 comparisons of a short string.
## Why
| | Suffix array | Suffix tree | Inverted index | Aho-Corasick |
|---|---|---|---|---|
| Prepares | Text | Text | Text, by word | Patterns |
| Find any part | O(m log n) | O(m) | Only whole words | - |
| Memory | 4 to 8 bytes per letter, plus text | 10 to 20 bytes per letter or more | Small | By patterns |
| Updates | Rebuild | Hard | Easy | Rebuild |
| Typical use | Genomes, repeats | Theory, teaching | Search engines | Filters |
## Pros and cons
+ Finds any part, not only words
+ Much smaller than a suffix tree
+ Solves many "repeat" and "common part" problems with one tool
- No updates
- Binary search jumps in memory: several cache misses per search
- The linear construction is hard to write
- For normal document search, an inverted index is better
## Worked example
**`banana`**

| Order | Start | Suffix | LCP |
|---|---|---|---|
| 0 | 5 | a | 0 |
| 1 | 3 | ana | 1 |
| 2 | 1 | anana | 3 |
| 3 | 0 | banana | 0 |
| 4 | 4 | na | 0 |
| 5 | 2 | nana | 2 |

- **Find `an`:** rows 1 and 2, so positions 3 and 1. Two occurrences.
- **Longest repeat:** the largest LCP is 3, `ana`. Its two occurrences overlap.
- **Different parts:** 6 x 7 / 2 - (1 + 3 + 2) = 21 - 6 = **15**.
## Critical thinking
? Would you build the search of a web shop on a suffix array?
No. Users search for words, want ranking, spelling correction and synonyms, and products change all the time. An inverted index with n-grams fits. A suffix array is right for exact parts in fixed text without word borders: DNA, logs in cold storage, source code archives. Match the tool to the *kind of question*.
? You must find the longest common part of 10 documents. How do you extend the idea?
Join all with *different* separators and build the array. Slide a window over the order such that it contains suffixes from all 10 documents, and take the smallest LCP inside: a sliding window minimum with a monotonic deque. Three patterns together give O(N) after sorting. Different separators prevent matches across borders.
? A new line is added to the log every second. Can you keep the suffix array up to date?
Not directly, since new letters change the order of many suffixes. Build arrays for finished blocks, search the current block with a simple scan, and merge blocks at night. Queries ask each block, and matches across borders need care: keep an overlap of the maximum pattern length. Again a static part plus a small dynamic part.
? Prefix doubling is slow on a file of 1 GB. Where do you look first?
Memory access. Each round reads rank[i + k] at random places. n log^2 n with cache misses can take hours. Use an SA-IS library with linear time, or sort by the first 8 bytes with radix sort and only then refine groups that are equal. Also check if 4-byte positions are enough (up to 4 GB of text).
## FAQ
? What is the difference between a suffix array and a suffix tree?
The tree has all suffixes in a compressed trie. The array is the order of its leaves. With the LCP array you can simulate the tree.
? Why add a `$` at the end of the text?
It is smaller than all letters, so no suffix is a prefix of another. Some algorithms need this.
? Should I build it in an interview?
The simple `sorted(range(n), key=lambda i: s[i:])` is usually enough, if you state its cost.
=== palindrome
title: Palindromes and Manacher's algorithm
short: Palindromes
kind: Algorithm
summary: Find all parts that read the same in both directions, first in O(n^2), then in O(n).
viz: manacher
use: Longest or number of palindromic parts; Questions about symmetry in text or DNA
avoid: Subsequences with gaps: use interval DP; Short text: expanding from the centre is enough
remember: 2n - 1 centres; Expanding is O(n^2) and easy; Manacher copies the mirror and extends only at the border
problems: Longest palindrome part
## Concept
A palindrome reads the same forwards and backwards. It has a **centre**: a letter (odd length) or a gap between two letters (even length). A text has 2n - 1 centres.

**Simple method:** from each centre move outward while both sides are equal. O(n^2) in the worst case, O(1) memory.

**Manacher:** remember the palindrome that reaches furthest to the right. A new centre inside it has a mirror centre on the left, whose result is known. Start from this value and not from zero.
## Under the hood
### One form for odd and even
Put a separator between all letters: `abba` becomes `#a#b#b#a#`. Now every palindrome has odd length with a centre at some position. The radius in the new text equals the length in the original one.

### The three cases
Let [L, R] be the furthest palindrome with centre C, and let i be a new centre with i < R. The mirror is j = 2C - i.

1. The palindrome at j lies strictly inside [L, R]: the one at i is exactly the same. No comparison.
2. It reaches over L: the one at i ends exactly at R. If it went further, the big palindrome would be larger.
3. It ends exactly at L: start at R and try to extend.

The code `radius[i] = min(R - i, radius[j])` followed by an extension covers all three.

### Other tools
- **Hash forwards and backwards:** a check of any part in O(1). With binary search the longest one per centre costs O(log n).
- **Palindromic tree (eertree):** each different palindrome is one node. A text of n letters has at most n different palindromic parts. It is built in O(n) and counts occurrences.
- **Suffix array** of `text + separator + reversed text`, with range minimum.

### Subsequence is a different problem
The longest palindromic *subsequence* may skip letters. It is the LCS of the text and its reverse, or interval DP: O(n^2).
## Correctness
**Mirror:** inside [L, R] we have s[C + d] = s[C - d]. A palindrome around j that lies inside is reflected to an equal one around i = 2C - j. So radius[i] is at least min(R - i, radius[j]).

**Linear time:** extension starts at R, and each successful comparison moves R to the right by one. R never goes back, and there is at most one failed comparison per centre. In total at most 2 x (length) comparisons.
## Code
```python
def palindrome_lengths(s):                   # result[c]: longest one at centre c
    t = [None, *(x for ch in s for x in (ch, None))]   # a separator around letters
    radius, centre, right = [0] * len(t), 0, 0
    for i in range(len(t)):
        if i < right:
            radius[i] = min(right - i, radius[2 * centre - i])     # the mirror
        while (i - radius[i] - 1 >= 0 and i + radius[i] + 1 < len(t)
               and t[i - radius[i] - 1] == t[i + radius[i] + 1]):
            radius[i] += 1
        if i + radius[i] > right:
            centre, right = i, i + radius[i]
    return radius                            # the radius is the length in s

def longest_palindrome(s):
    radius = palindrome_lengths(s)
    c = max(range(len(radius)), key=radius.__getitem__)
    start = (c - radius[c]) // 2
    return s[start:start + radius[c]]

def count_palindromes(s):                    # all parts, with repeats
    return sum((r + 1) // 2 for r in palindrome_lengths(s))

def fewest_palindromes(s):                   # cut s into the fewest palindromes
    n, radius = len(s), palindrome_lengths(s)
    best = [0] + [n] * n
    for end in range(1, n + 1):
        for start in range(end):
            if radius[start + end] >= end - start:       # s[start:end] is one
                best[end] = min(best[end], best[start] + 1)
    return best[n]
```
## Problem
There are n(n+1)/2 parts in a text. Checking each one costs O(n), so O(n^3) in total: 10^15 steps for 100,000 letters. Expanding from centres reduces it to O(n^2), and that is still 10^10 for a text such as `aaaa...`. The waste: we compare the same letters again for neighbouring centres.
## Why
| Situation | Method |
|---|---|
| Interview, n up to a few thousand | Expand from the centre |
| n up to millions, or attackers | Manacher |
| Many questions "is s[l:r] a palindrome?" | Manacher's table, O(1) each |
| Cut into the fewest palindromes | DP with the table |
| Letters may be skipped | Interval DP |
| Different palindromes and their counts | Palindromic tree |
## Pros and cons
+ Linear time and simple loops
+ The table answers every later question in O(1)
+ Handles odd and even with one trick
- The index calculation is easy to get wrong
- Rarely needed: the simple method is fast on normal text
- Exact only: no wildcards or errors without other tools
## Worked example
**`abaab`, expanded: `# a # b # a # a # b #`**

| Centre | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Letter | # | a | # | b | # | a | # | a | # | b | # |
| Radius | 0 | 1 | 0 | 3 | 0 | 1 | 4 | 1 | 0 | 1 | 0 |

- Centre 3 (`b`): radius 3, `aba`. It covers positions 0 to 6.
- Centre 5: the mirror of 5 around 3 is 1, with radius 1. min(6 - 5, 1) = 1: it touches the border, so try to extend. Position 3 is b, position 7 is a: stop.
- Centre 6: the mirror is 0. Extend from 6: a = a, # = #, b = b, # = #. Radius 4: `baab`.

The longest is `baab`, starting at (6 - 4) / 2 = 1.
## Critical thinking
? Should you write Manacher in an interview?
Usually write the centre expansion, state O(n^2), and say that O(n) exists with Manacher by using mirrors. Offer it if there is time. A clean, tested simple version scores higher than a broken clever one. If you do write it, first explain the three mirror cases.
? How do you find the smallest number of letters to add at the *front* to make a palindrome?
Find the longest palindrome that starts at position 0. Everything after it must be mirrored to the front. With KMP: the longest border of `s + separator + reversed(s)`. O(n). The reversed problem (letters at the end) uses the longest palindromic *suffix*. Recognising a palindrome question as a border question is the skill tested here.
? The text is Unicode. Is "é" a palindrome? What breaks?
"é" can be one code point, or "e" plus an accent mark. Reversing code points puts the accent in front of the letter. Flags and family emoji are several code points too. Normalise the text and work on *grapheme clusters* (what users see as one letter). For the interview, ask: "May I assume simple letters?"
? In DNA, a palindrome means equal to its reverse *complement*. Does Manacher still work?
Yes, with another comparison: instead of equal, test if the letters are partners (A-T, C-G). The mirror argument needs care: reflection swaps partners, and partners of partners are the letters themselves, so an inner palindrome is still reflected to one. Odd lengths are impossible, because the middle letter would have to be its own partner.
## FAQ
? How many palindromic parts can a text have?
Counting repeats up to n(n+1)/2 (all letters equal). Different ones: at most n.
? Can I check a number for palindrome without converting it?
Yes. Reverse its second half with division and remainder, and compare.
? What about spaces and capital letters?
Ask first. Usually you skip everything that is not a letter or digit, and ignore case.
