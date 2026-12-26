# Linked lists
id: lists
summary: Items joined by pointers, so you can remove or move one without touching the rest.
viz: reverse,cycle,lru
---
## The problem it solves
A cache must remove its oldest item and move a used item to the front, thousands of times per second. With an array, each move shifts many items: O(n).

In a doubly linked list, each item knows its neighbours. Removing an item you already hold means changing a few pointers: O(1). Nothing else moves.

## How it works
Each **node** holds a value and a pointer to the next node. A *doubly* linked list also points to the previous node. You keep a pointer to the **head**, and often the **tail**.

Three techniques solve most questions:

- **Dummy head.** Put a fake node before the real head. Then deleting or inserting at the front is no longer a special case.
- **Slow and fast pointers.** Fast moves two steps, slow moves one. When fast reaches the end, slow is in the middle. If they ever meet, there is a cycle.
- **Reverse by walking.** Keep `prev`, `node` and `next`. Save `next` *before* you change the pointer.

### Why slow and fast must meet in a cycle
Once both are inside the cycle, the gap between them shrinks by exactly one each step. A gap that shrinks by one must reach zero. It cannot jump over.

## Cost
| Operation | Singly linked | Doubly linked |
|---|---|---|
| Add or remove at head | O(1) | O(1) |
| Remove a given node | O(n), need the previous one | O(1) |
| Find by value or position | O(n) | O(n) |
| Extra memory per item | One pointer | Two pointers |

## Pros and cons
+ O(1) insert and remove when you hold the node
+ Items never move in memory, so pointers to them stay valid
+ No large copy when it grows, so latency is steady
- No fast access by position, and no binary search
- Poor cache use: each step may be a trip to main memory
- Extra memory for pointers and allocation

## Traps
- **Losing the rest of the list.** Save `next` before changing it.
- **Forgetting to end the list.** After reordering, set the last `next` to `None`, or you create a cycle.
- **Comparing values instead of nodes.** Cycle and intersection questions need identity (`is` in Python).

## At principal level
- **Measured against arrays.** Even for middle inserts, a dynamic array often wins at small and medium sizes, because finding the place in a list costs a cache miss per step.
- **Intrusive lists.** The Linux kernel stores the pointers inside the object itself. This avoids a separate allocation and lets one object sit in several lists.
- **LRU at scale.** Strict LRU changes the list on every *read*, so every read needs a lock. Real caches use approximations: Redis samples a few keys, and others use the CLOCK algorithm or split the cache into shards.

## Problems
### Reverse a linked list | Easy | Pointer walk
Reverse a singly linked list in place.
@hint At each node you need three things: where you came from, where you are, and where you go next.
@approach Walk once. Point each node back to the previous one. At the end, `prev` is the new head.
@cost Time O(n), space O(1). A recursive version uses O(n) stack.
```python
class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def reverse_list(head):
    prev = None
    while head:
        following = head.next        # save it first
        head.next = prev
        prev = head
        head = following
    return prev
```
@followup Reverse in groups of k: reverse k nodes, then connect the previous group's tail to the new head.
### Find where a cycle starts | Medium | Slow and fast
Return the node where a cycle begins, or `None` if the list ends.
@hint After slow and fast meet, start a new pointer at the head. How far is each from the cycle start?
@approach Let `a` be the steps from head to cycle start, `b` from there to the meeting point, and `c` the cycle length. Slow walked `a + b`. Fast walked twice that. The difference, `a + b`, is a multiple of `c`. So walking `a` more steps from the meeting point lands on the cycle start, which is exactly where a pointer from the head arrives after `a` steps.
@cost Time O(n), space O(1). A hash set is simpler but uses O(n) space.
```python
def cycle_start(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            slow = head
            while slow is not fast:
                slow = slow.next
                fast = fast.next
            return slow
    return None
```
@followup The same idea finds the repeated number in an array of n + 1 values from 1 to n, by treating each value as a pointer.
### LRU cache | Medium | Hash map + doubly linked list
Build a cache with `get` and `put` in O(1). When it is full, remove the item used longest ago.
@hint Which structure finds a key fast? Which one keeps order and moves an item fast? You need both.
@approach The map goes from key to node. The list keeps nodes from oldest to newest. Each use moves the node to the newest end. Two fake end nodes remove all special cases.
@cost `get` and `put` are O(1) average. Space O(capacity).
```python
class LRUCache:
    class Entry:
        __slots__ = ("key", "val", "prev", "next")
        def __init__(self, key=None, val=None):
            self.key, self.val = key, val
            self.prev = self.next = None

    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self.map = {}
        self.old, self.new = self.Entry(), self.Entry()   # fake ends
        self.old.next, self.new.prev = self.new, self.old

    def _remove(self, e):
        e.prev.next, e.next.prev = e.next, e.prev

    def _add_newest(self, e):
        last = self.new.prev
        last.next = self.new.prev = e
        e.prev, e.next = last, self.new

    def get(self, key):
        if key not in self.map:
            return None
        e = self.map[key]
        self._remove(e)
        self._add_newest(e)
        return e.val

    def put(self, key, val):
        if key in self.map:
            self._remove(self.map[key])
        elif len(self.map) == self.capacity:
            oldest = self.old.next
            self._remove(oldest)
            del self.map[oldest.key]
        e = self.Entry(key, val)
        self.map[key] = e
        self._add_newest(e)
```
@followup Make it thread safe. One lock is correct but slow under load. Options: shard by key hash, or record reads in a buffer and apply them to the list later. Also discuss expiry times and limiting by bytes instead of count.

## Q&A
? Why does an LRU cache need a doubly linked list and not a singly linked one?
To remove a node in O(1) you must change the pointer in the node before it. A singly linked list would need a walk to find that node.
? Why does the list node in an LRU cache store the key as well?
When you remove the oldest node, you must also delete its entry from the map. The node is all you have, so it must know its key.
? When is LRU a bad policy?
During a large scan. Reading many items once pushes out all the useful ones. LFU, or designs that ask items to prove they are used twice, resist this.
? How do you find the middle of a list in one pass?
Move fast two steps and slow one step. When fast reaches the end, slow is in the middle. For an even count, decide which of the two middles you want and set the loop condition for it.
? How do you check whether two lists join?
Walk pointer A through list A then list B, and pointer B through list B then list A. Both walk the same total length, so they meet at the join, or both reach the end together.

## Quiz
? Fast moves 2 steps and slow moves 1 inside a cycle. Why can fast not jump over slow forever?
* The gap shrinks by exactly 1 each step
- Fast stops at the cycle start
- The cycle length is always even
- Slow waits for fast
= A gap that reduces by one each time must reach zero.
? Which job suits a linked list best?
* Moving an item you already hold to the front
- Reading the item at position 500
- Binary search
- Adding up all values as fast as possible
= Pointers make the move O(1). The other jobs all suit an array better.
