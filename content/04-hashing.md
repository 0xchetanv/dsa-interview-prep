# Hash tables
id: hashing
summary: Find anything by its key in O(1) on average.
viz: hash,twosum
---
## The problem it solves
You have 10 million users and need the one with email `a@b.com`. A list needs up to 10 million checks. A sorted array needs about 24 checks, but adding a user means moving many others.

A hash table does find, add and delete in O(1) on average. It turns the key into a number, and uses the number to go almost directly to the right place.

This is the most useful tool in interviews. Many O(n^2) solutions become O(n) by asking **"have I seen the thing I need?"**

## How it works
1. A **hash function** turns the key into a large integer.
2. The integer is reduced to a bucket number, for example `hash % number_of_buckets`.
3. Two keys can land in the same bucket. This is a **collision**, and every table must handle it.

| | Separate chaining | Open addressing |
|---|---|---|
| Idea | Each bucket holds a small list | Look for the next free slot in the same array |
| Good | Simple delete, works when very full | Cache friendly, no extra pointers |
| Bad | Pointer chasing, more memory | Delete needs markers, slows sharply when nearly full |
| Example | Java `HashMap` | Python `dict` |

**Load factor** is items divided by buckets. When it passes a limit (0.75 by default in Java's `HashMap`), the table grows and every key is placed again. That one insert costs O(n), but the amortized cost stays O(1).

**The key rule:** if two keys are equal, their hashes must be equal. The opposite is not true. And a key must not change while it is in the table, or you will look for it in the wrong bucket.

## Cost
| Operation | Average | Worst |
|---|---|---|
| Find, add, delete | O(1) | O(n) |
| Find smallest, or all keys in a range | O(n) | O(n) |
| Hash a string of length L | O(L) | O(L) |

## Pros and cons
+ O(1) average find, add and delete
+ Works for any key you can hash and compare
+ Turns many nested loops into one pass
- No order: no "next key", no range search, no minimum
- Worst case is O(n), and attackers can cause it
- Uses more memory than an array, because some slots stay empty
- Resizing causes a latency spike

## Traps
- **Mutable keys.** Use a tuple in Python, not a list. In Java, override `equals` and `hashCode` together.
- **Check before you insert.** In Two Sum, inserting first can match an item with itself.
- **Relying on order.** Python dicts keep insertion order. Many other tables do not, and Go randomises it on purpose.
- **Floating point keys.** `0.1 + 0.2` is not equal to `0.3`.

## At principal level
- **Hash flooding.** If an attacker sends keys that all collide, one request can use a whole CPU. Defences are a secret random seed per process (such as SipHash) or a tree inside the bucket. Java's `HashMap` turns a long chain into a red-black tree once it reaches 8 items and the table has at least 64 buckets.
- **Spreading data over machines.** `hash(key) % servers` moves almost every key when the server count changes. Consistent hashing moves only about 1/n of them.
- **Hot keys.** A perfect hash still sends one famous user to one shard. Fix it with a local cache, key splitting, or replicas.
- **When a tree is better.** If you need ranges, ordered scans, or predictable worst cases, choose a balanced tree or B-tree. This is why B-tree indexes are the usual default in databases.

## Problems
### Two sum | Easy | Seen before?
Return the positions of two numbers that add up to `target`, or `None`.
@hint For each number x, exactly one other value works. What is it?
@approach For each x you need `target - x`. Keep a map from value to position for everything already passed. Look first, then store.
@cost Time O(n) expected, space O(n).
```python
def two_sum(nums, target):
    position = {}
    for i, x in enumerate(nums):
        if target - x in position:
            return [position[target - x], i]
        position[x] = i
    return None
```
@followup If the array is sorted, two pointers do it in O(1) space. If it does not fit in memory, partition by hash so that x and target - x go to the same partition.
### Group anagrams | Medium | Canonical key
Group words that use the same letters.
@hint What can you compute from a word that is the same for all its anagrams?
@approach Build a key that ignores order. Sorting the letters costs O(L log L). Counting 26 letters costs O(L). Use the key in a hash map.
@cost Time O(total letters), space O(total letters), for lowercase a-z.
```python
from collections import defaultdict

def group_anagrams(words):
    groups = defaultdict(list)
    for word in words:
        counts = [0] * 26
        for ch in word:
            counts[ord(ch) - ord('a')] += 1
        groups[tuple(counts)].append(word)
    return list(groups.values())
```
@followup For full Unicode, use sorted code points as the key, and ask whether text must be normalised first.
### Longest consecutive run | Medium | Set + start only
Given unsorted numbers, find the length of the longest run of consecutive values, such as 1, 2, 3, 4. Do it in O(n).
@hint Counting up from every number is slow. Which numbers are worth starting from?
@approach Put all numbers in a set. Start counting only from x when `x - 1` is missing, because then x begins a run. Each number is visited at most twice.
@cost Time O(n) expected, space O(n).
```python
def longest_consecutive(nums):
    values = set(nums)
    best = 0
    for x in values:
        if x - 1 in values:
            continue                 # x is not the start of a run
        end = x
        while end + 1 in values:
            end += 1
        best = max(best, end - x + 1)
    return best
```
@followup Why is this not O(n^2) with a loop inside a loop? The inner loop only runs for run starts, and runs do not overlap.

## Q&A
? Why is hash table lookup O(1) only on average?
It assumes the hash spreads keys evenly and the load factor stays limited. If all keys land in one bucket you search a list, which is O(n).
? How would you design a hash map with insert, delete and get-random in O(1)?
Use a dynamic array of values and a map from value to its index. To delete, move the last array item into the hole and update its index. Get-random picks a random array index.
? Hash map or balanced tree: how do you choose?
Hash map if you only need exact lookup. Tree if you need order, ranges, nearest key, or a guaranteed O(log n) worst case.
? What happens to `hash(key) % n` when you add a server, and what do you do instead?
Nearly all keys map to a different server, so caches go cold at once. Consistent hashing or rendezvous hashing moves only about 1/n of the keys.
? Why do some tables use a power of two for the number of buckets?
Then `hash % size` becomes a fast bit operation. The risk is that only the low bits are used, so weak hashes cluster. Such tables mix the high bits in first.

## Quiz
? Two objects have the same hash. What do you know?
* Nothing certain: they may or may not be equal
- They are equal
- They are different
- The table must resize
= Equal keys must have equal hashes, but different keys can also share one. The table always checks equality after the hash.
? You need "all orders between two dates" quickly. Which is best?
* A sorted structure such as a B-tree
- A hash table keyed by date
- A Bloom filter
- A stack
= A hash destroys order, so a range becomes a full scan.
