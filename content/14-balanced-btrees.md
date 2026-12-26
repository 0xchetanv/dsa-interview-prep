# Balanced trees, B-trees and LSM trees
id: btrees
viz: btree
summary: How ordered data stays fast in memory, and on disk.
---
## The problem it solves
A plain search tree becomes a slow line when data arrives in order, and real data often does: ids, dates, log numbers. **Balanced trees** repair their shape after each change, so the height stays O(log n).

On disk there is a second problem. Each step down the tree can be a separate read. A binary tree with a billion keys has about 30 levels, so up to 30 reads. A **B-tree** puts hundreds of keys in each node, so 3 or 4 levels are enough.

A third problem is writing. Updating B-tree pages in place causes scattered writes. An **LSM tree** collects writes in memory and saves them as sorted files, which turns many small writes into large sequential ones.

## How it works
**Rotation** is the basic repair. It makes a child the new parent, moves one subtree across, and keeps the sorted order. It changes a fixed number of pointers: O(1).

**AVL tree:** the heights of the two sides differ by at most 1. Shorter, so slightly faster reads, but more repair work.

**Red-black tree:** nodes are coloured, and the rules keep the longest path at most twice the shortest. Less strict, so changes need fewer rotations.

**Skip list:** a linked list with random express lanes above it. Expected O(log n), and simple to make concurrent. Redis sorted sets use one.

**B+ tree:** inner nodes hold only keys, to guide the search. All data is in the leaves, and the leaves are linked. A range scan finds the start and then reads leaf after leaf.

**LSM tree:** write to a log for safety and to a sorted table in memory. When full, save it as an immutable sorted file (SSTable). In the background, merge files and drop old versions (*compaction*). A read checks memory, then files from newest to oldest. Bloom filters skip files that cannot contain the key.

## Cost
| | Red-black tree | B+ tree | LSM tree |
|---|---|---|---|
| Lives in | Memory | Disk or SSD | Disk or SSD |
| Point read | O(log2 n) | O(log_B n) page reads | Several files, helped by Bloom filters |
| Range read | Good | Excellent | Good, must merge files |
| Write | O(log n) | Finds and rewrites a page | Append, then merge later |
| Used in | Java `TreeMap` | PostgreSQL, MySQL InnoDB | RocksDB, Cassandra |

B is the number of keys in one page, often hundreds.

## Pros and cons
+ Balanced trees guarantee O(log n), even for sorted input
+ B-trees give predictable reads and excellent range scans
+ LSM trees accept very high write rates and compress well
- Balanced trees are hard to write correctly, so use the library
- B-trees do scattered writes, and page splits leave empty space
- LSM trees rewrite data many times in the background, and compaction can slow live traffic

## At principal level
- **The three amplifications.** *Read*: how many places you look for one item. *Write*: how many bytes hit the disk for each byte you store. *Space*: how much disk you use compared with the real data. You can improve two, usually by making the third worse. This is the best way to frame a storage engine question.
- **Random keys hurt B-trees.** Random UUID keys touch pages everywhere, so few pages stay in cache. Time-ordered ids (such as UUIDv7) add to the right edge. But then all writes hit one spot, which is bad for a cluster split by range.
- **An index is not free.** Each one adds work to every write. Remove indexes that no query uses.
- **Deletes in LSM trees are writes.** A delete adds a marker (tombstone). Many markers make range scans slow until compaction removes them.

## Traps
- **Saying "B-tree means binary tree".** It does not. A node has many children.
- **Claiming LSM is always better for writes.** If the disk is already busy, compaction falls behind and writes stall.
- **Trying to code a full red-black tree in 45 minutes.** Explain rotations and the guarantee, and code something simpler, such as a treap or a skip list.

## Problems
### Treap: a balanced tree you can write in an interview | Hard | Randomised balance
Build an ordered set with insert, search and in-order reading, in expected O(log n).
@hint A BST built from a random order is balanced on average. How do you get that effect for any order?
@approach Give each node a random priority. Keep BST order on keys and heap order on priorities. When a child has a higher priority, rotate it up. The shape is as if keys arrived in random order.
@cost Expected O(log n) for insert and search. Space O(n).
```python
import random

class TreapNode:
    def __init__(self, key):
        self.key = key
        self.priority = random.random()
        self.left = self.right = None

def rotate_right(y):
    x = y.left
    y.left, x.right = x.right, y
    return x

def rotate_left(x):
    y = x.right
    x.right, y.left = y.left, x
    return y

def treap_insert(node, key):
    if node is None:
        return TreapNode(key)
    if key < node.key:
        node.left = treap_insert(node.left, key)
        if node.left.priority > node.priority:
            node = rotate_right(node)
    elif key > node.key:
        node.right = treap_insert(node.right, key)
        if node.right.priority > node.priority:
            node = rotate_left(node)
    return node

def treap_contains(node, key):
    while node and node.key != key:
        node = node.left if key < node.key else node.right
    return node is not None
```
@followup Compare it with a skip list. Both use randomness instead of strict rules. Both are expected, not guaranteed.
### Height-balanced check | Easy | Postorder
Check that for every node, the heights of the two sides differ by at most 1.
@hint Calling height() at every node repeats work. Can one walk return both facts?
@approach Return the height, or -1 if any part below is not balanced.
@cost Time O(n), space O(h). The simple way is O(n^2) in the worst case.
```python
def is_balanced(root):
    def height(node):
        if node is None:
            return 0
        left = height(node.left)
        right = height(node.right)
        if left < 0 or right < 0 or abs(left - right) > 1:
            return -1
        return 1 + max(left, right)
    return height(root) >= 0
```
@followup This is the AVL condition. Ask yourself which rotation repairs each of the four broken shapes.

## Q&A
? Why do databases use B-trees and not red-black trees?
Storage is read in pages, often 4 to 16 KB. A B-tree node fills a whole page with keys, so one read cuts the search hundreds of ways and not two. Billions of rows need only 3 to 5 levels, and the top levels stay in memory.
? B-tree or LSM tree for a new service?
B-tree for read-heavy work, range scans and steady latency. LSM for very high write rates and large data. Then I check the real numbers: read/write ratio, item size, latency target, and what the team already runs well.
? Why does a B+ tree keep all values in the leaves?
Inner nodes then hold more keys, so the tree is shorter. And linked leaves let a range scan move sideways without going back up.
? How does an LSM tree avoid reading every file for a missing key?
Each file has a Bloom filter in memory. If it says "not here", that is always true, so the file is skipped. With about 10 bits per key, only about 1% of checks are wasted.
? AVL or red-black: which and why?
AVL is more strictly balanced, so lookups are slightly faster. Red-black does fewer rotations on changes. Most general libraries choose red-black as the middle ground.

## Quiz
? A B+ tree node holds 500 keys. Roughly how many levels hold 100 million keys?
* 3
- 27
- 100
- 1
= 500^3 is 125 million, so about 3 levels are enough. A binary tree needs about 27.
? What does compaction do in an LSM tree?
* Merges sorted files and removes old versions
- Balances the tree with rotations
- Compresses keys in memory
- Rebuilds the Bloom filter only
= It lowers read and space cost, and pays with extra background writes.
