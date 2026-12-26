# Bit manipulation and number tricks
id: bits
summary: Use single bits as tiny flags, and let integers do many steps at once.
viz: bits
---
## The problem it solves
Storing "is user i active today?" for a billion users as normal booleans can take 1 GB or more. As bits it takes 125 MB, and you can combine two days with AND, 64 users at a time.

Bit tricks also solve some puzzles in O(1) space that otherwise need a hash set.

## How it works
| Goal | Expression |
|---|---|
| Read bit i | `(x >> i) & 1` |
| Set bit i | `x \| (1 << i)` |
| Clear bit i | `x & ~(1 << i)` |
| Flip bit i | `x ^ (1 << i)` |
| Remove the lowest 1 bit | `x & (x - 1)` |
| Keep only the lowest 1 bit | `x & -x` |
| Is x a power of two? | `x > 0 and x & (x - 1) == 0` |

**XOR facts:** `a ^ a = 0`, `a ^ 0 = a`, and order does not matter. So if you XOR a list where everything appears twice except one item, only that item is left.

**Fast power.** To compute x^n, square x for each bit of n, and multiply when the bit is 1. That is O(log n) multiplications.

**GCD (Euclid).** `gcd(a, b) = gcd(b, a % b)`. The numbers shrink quickly: O(log min(a, b)) steps.

## Pros and cons
+ Up to 8 times less memory than bytes, and more against larger types
+ One instruction works on 64 flags
+ A small set stored in one integer is a perfect DP state or hash key
- Hard to read, so put it in well-named functions
- Depends on integer size and sign rules
- Wasteful when only a few flags are set in a huge range

## Traps
- **Order of operators.** In C and Java, `x & 1 == 0` means `x & (1 == 0)`. Python differs, but always use brackets.
- **Negative numbers.** Python integers have no fixed size, so `~x` is `-x - 1` and `-1 >> 1` stays -1. Use a mask such as `& 0xFFFFFFFF` to act like 32 bits.
- **Shifting too far.** Shifting a 32-bit integer by 32 is undefined in C, and in Java it shifts by 0.
- **Overflow in modulo.** `(a * b) % m` can overflow before the `%` in fixed-size languages.

## At principal level
- **Bitmap indexes** answer "active AND paid AND in France" with fast AND operations. They work best for columns with few different values and few updates.
- **Compressed bitmaps** (Roaring) choose a format for each block of 65,536 values: a sorted array if sparse, plain bits if dense, runs if continuous. Lucene and Spark use them.
- **Feature flags and permissions** as bits are compact, but hard to change and to debug. Reserve space and document each bit.
- **Do not write tricks the compiler already knows.** `x * 2` is as fast as `x << 1` in optimised code, and clearer.

## Problems
### Single number | Easy | XOR
Every number appears twice except one. Find it in O(1) space.
@hint What does a number become when you XOR it with itself?
@approach XOR everything. Pairs cancel out.
@cost Time O(n), space O(1).
```python
def single_number(nums):
    out = 0
    for x in nums:
        out ^= x
    return out
```
@followup If *two* numbers appear once, XOR everything to get `a ^ b`. Pick any 1 bit in it, where a and b differ, split the list by that bit, and XOR each group.
### Count bits for 0 to n | Easy | Bits + DP
Return the number of 1 bits for every number from 0 to n.
@hint How does the bit count of i compare with the count of i // 2?
@approach `i >> 1` is i without its last bit, so `count[i] = count[i >> 1] + (i & 1)`.
@cost Time O(n), space O(n) for the output.
```python
def count_bits(n):
    count = [0] * (n + 1)
    for i in range(1, n + 1):
        count[i] = count[i >> 1] + (i & 1)
    return count
```
@followup For one number, `x & (x - 1)` removes one 1 bit each time, so the loop runs once per 1 bit. Processors also have a popcount instruction.
### Power with modulo | Medium | Fast power
Compute `base^exp mod m` for a very large exponent.
@hint x^13 = x^8 x x^4 x x^1. How does that relate to 13 in binary?
@approach Go through the bits of the exponent. Square each time, and multiply when the bit is 1.
@cost O(log exp) multiplications, space O(1).
```python
def power_mod(base, exp, m):
    result = 1 % m
    base %= m
    while exp:
        if exp & 1:
            result = result * base % m
        base = base * base % m
        exp >>= 1
    return result
```
@followup The same method with matrices gives the n-th Fibonacci number in O(log n) multiplications. For cryptography, use a library: this version leaks information through its timing.
### Count primes | Medium | Sieve
How many primes are less than n?
@hint Instead of testing each number, cross out multiples.
@approach Start with all numbers marked as prime. For each prime p, cross out multiples from p x p, because smaller ones are already crossed out.
@cost Time O(n log log n), space O(n).
```python
def count_primes(n):
    if n < 3:
        return 0
    prime = bytearray([1]) * n
    prime[0] = prime[1] = 0
    p = 2
    while p * p < n:
        if prime[p]:
            for multiple in range(p * p, n, p):
                prime[multiple] = 0
        p += 1
    return sum(prime)
```
@followup For very large n, process one block at a time that fits in cache (a segmented sieve).

## Q&A
? Why does `x & (x - 1)` remove the lowest 1 bit?
Subtracting 1 changes the lowest 1 to 0 and all the zeros below it to 1. Everything above stays the same. AND then clears that whole low part.
? How do you find a missing number from 0 to n in O(1) space?
XOR all positions 0 to n with all values. Pairs cancel and the missing number is left. The sum formula also works but can overflow in fixed-size integers.
? When is a bitmap worse than a hash set?
When few items are present in a big range. Ten ids below 4 billion need 512 MB as a plain bitmap. Use a hash set or a compressed bitmap.
? How do you go through all subsets of a set stored as bits?
Count from 0 to 2^n - 1. To go through the subsets of one mask, use `sub = (sub - 1) & mask` until it reaches 0.
? How do you find the top bit or round up to a power of two?
Use the language's bit length function. The next power of two for x >= 1 is `1 << (x - 1).bit_length()` in Python.

## Quiz
? What is 12 & 11?
* 8
- 11
- 12
- 1
= 1100 AND 1011 is 1000. It is also x & (x - 1), which removes the lowest 1 bit from 12.
? About how much memory do 1 billion yes/no flags need as bits?
* 125 MB
- 1 GB
- 8 GB
- 12.5 MB
= 10^9 bits divided by 8 is 125 million bytes.
