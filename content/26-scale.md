# Data structures at scale
id: scale
summary: What changes when there are many threads, many machines, and too much data.
viz: ring
---
## The problem it solves
Everything so far assumed one thread, one machine, and data that fits in memory. Principal-level interviews often remove those assumptions: "Good. Now make it work for 100 servers." or "Now 64 threads call it at once."

The algorithm stays, but the **cost model changes**. You now count network trips, disk reads and waiting for locks.

## How it works
### Rough speeds to remember
These are orders of magnitude, not exact values.

| Action | About |
|---|---|
| Read from L1 cache | 1 ns |
| Read from main memory | 100 ns |
| Random read from an SSD | 100 us |
| Round trip inside a data centre | 500 us |
| Seek on a spinning disk | 5-10 ms |
| Round trip between continents | 100-200 ms |

### Too much data for memory
Split, solve each part, merge. *Sort:* external merge sort. *Count or join:* partition by hash, so equal keys go to the same part. *Search:* a sparse index in memory that points to blocks on disk.

### Many machines
**Consistent hashing.** Put servers and keys on a circle. A key belongs to the next server clockwise. When a server is added or removed, only the keys next to it move: about 1/n of them. Give each server many points on the circle (virtual nodes), so the load is even.

### Many threads
1. **One lock.** Correct and simple. Start here.
2. **Split locks.** One lock per part of the data. Threads rarely meet.
3. **Do not share.** Each thread has its own data, merged later. Often the fastest.
4. **Lock-free.** Use compare-and-swap. Powerful, but very hard to get right. Use a library.

## Pros and cons
+ Partitioning gives nearly unlimited size
+ Consistent hashing makes adding servers cheap
+ Splitting locks gives large gains for small code changes
- Every partition key makes some queries slow, because they must ask all partitions
- Uneven keys create hot spots that no hash function can fix
- More threads and machines bring failures that are hard to reproduce

## Traps
- **Check then act.** `if key not in map: map[key] = ...` is not safe with threads, even when each call alone is safe. Use one atomic operation.
- **Taking locks in different orders.** This causes deadlock. Always lock in the same global order.
- **Sharding too early.** One large machine handles more than most people think. Ask for the numbers first.
- **Trusting clocks** on different machines to agree.

## At principal level
Use this order for "now scale it" questions:

1. **Numbers.** Items, bytes per item, requests per second, read/write ratio, latency target.
2. **Does one machine work?** If yes, say so, and explain when it stops working.
3. **Choose the partition key** from the most important query. Name the query that becomes slow.
4. **Handle skew.** What if one key gets 20% of the traffic?
5. **Handle failure.** What is lost if a machine dies now? What does the user see?
6. **Operate it.** What do you measure? How do you move data while it is running?

## Problems
### Consistent hash ring | Medium | Sorted ring + binary search
Map keys to servers so that few keys move when servers change.
@hint If the points on the circle are sorted, how do you find the next one clockwise?
@approach Hash each server many times to get virtual points. Keep them sorted. Binary search for the first point after the key's hash, and wrap around at the end.
@cost Lookup O(log(servers x points)). Adding a server here is O(points x total points), because of inserts into a list.
```python
import hashlib
from bisect import bisect_right, insort

class HashRing:
    def __init__(self, points_per_server=100):
        self.points_per_server = points_per_server
        self.ring = []                       # sorted (position, server)

    @staticmethod
    def _hash(text):
        return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")

    def add(self, server):
        for i in range(self.points_per_server):
            insort(self.ring, (self._hash(f"{server}#{i}"), server))

    def remove(self, server):
        self.ring = [p for p in self.ring if p[1] != server]

    def server_for(self, key):
        if not self.ring:
            raise LookupError("no servers")
        i = bisect_right(self.ring, (self._hash(key), ""))
        return self.ring[i % len(self.ring)][1]
```
@followup For replicas, continue clockwise to the next *different* servers, ideally in other data centres. Compare with rendezvous hashing: simpler, no ring, but O(servers) per lookup.
### Token bucket rate limiter | Medium | Lazy refill
Allow on average `rate` requests per second, with short bursts up to `capacity`.
@hint Do you need a timer that adds tokens? What can you calculate when a request arrives?
@approach Store the token count and the last time. On each request, add the tokens earned since then, up to the limit. Then try to spend one.
@cost O(1) time and space for each user.
```python
import threading
import time

class TokenBucket:
    def __init__(self, rate, capacity, clock=time.monotonic):
        self.rate, self.capacity, self.clock = rate, capacity, clock
        self.tokens = capacity
        self.last = clock()
        self.lock = threading.Lock()

    def allow(self):
        with self.lock:                      # read and write together
            now = self.clock()
            earned = (now - self.last) * self.rate
            self.tokens = min(self.capacity, self.tokens + earned)
            self.last = now
            if self.tokens >= 1:
                self.tokens -= 1
                return True
            return False
```
@followup Across many servers: keep the count in one shared store with an atomic script, or give each server a part of the limit. The first is exact but adds a network trip. The second is fast but only approximate. Also decide what happens when the store is down: allow or refuse?
### Bounded blocking queue | Medium | Condition variables
Build a queue with a size limit. `put` waits when full, `get` waits when empty.
@hint After a thread wakes up, is the condition certainly still true?
@approach One lock and two conditions. Always check the condition in a `while` loop, because another thread may have acted first.
@cost O(1) for each operation, apart from waiting.
```python
import threading
from collections import deque

class BoundedQueue:
    def __init__(self, limit):
        self.items, self.limit = deque(), limit
        lock = threading.Lock()
        self.not_full = threading.Condition(lock)
        self.not_empty = threading.Condition(lock)

    def put(self, item):
        with self.not_full:
            while len(self.items) >= self.limit:
                self.not_full.wait()
            self.items.append(item)
            self.not_empty.notify()

    def get(self):
        with self.not_empty:
            while not self.items:
                self.not_empty.wait()
            item = self.items.popleft()
            self.not_full.notify()
            return item
```
@followup Add time limits and a clean way to close it. In real code, use the library queue.

## Q&A
? Find the 100 most searched words in 10 TB of logs.
Partition by hash of the word, so each word goes to one machine. Each machine counts and keeps its top 100 with a heap. Merge the lists. This is exact, because no word is split. Combine counts locally first, to reduce network traffic and soften hot words. If approximate is fine, use mergeable sketches.
? Two files hold 5 billion URLs each. Find the common ones with 4 GB of memory.
Estimate: at 64 bytes, each file is 320 GB. Hash each URL into about 1,000 small files, the same way for both inputs. Matching pairs are about 320 MB each. Load one side into a set and stream the other. If one pair is still too large, split it again with a new hash.
? How do you make an in-memory cache work with 64 threads?
Split it into shards by key hash, each with its own lock. Avoid changing the LRU list on every read: use CLOCK bits or buffer the reads. Measure lock waiting before going further.
? What is the thundering herd problem in a cache?
A popular key expires and thousands of requests go to the database together. Let one request load it while others wait or use the old value. Add random variation to expiry times.
? How do you generate unique, roughly ordered ids on many machines?
Combine time, machine id and a small counter in 64 bits, as Snowflake ids do. Discuss clocks that move backwards, how machines get their ids, and that ordered ids write to the same spot in a range-partitioned store.
? Design a leaderboard for 100 million players.
A sorted set (a skip list plus a hash map) gives rank in O(log n). A rough estimate of 100 bytes per player is 10 GB, so one machine with replicas may be enough. If not, split by score range, where rank is the count of players in higher ranges plus the local rank. For low ranks, approximate positions are usually fine.
? You are told "make it faster". What is your first step?
Measure. Find which part takes the time, and which percentile matters to users. Then choose between a better algorithm, less work (cache, batch), or more machines. Guessing usually improves the wrong part.

## Quiz
? You go from 10 to 11 servers with consistent hashing. About how many keys move?
* 1 in 11
- Almost all
- Half
- None
= The new server takes its fair share, 1/11, from the others. With `hash % n`, almost all would move.
? One celebrity key gets 20% of all requests. What helps?
* Cache it close to the users, or make copies of that key
- A better hash function
- More virtual nodes
- Consistent hashing
= One key always maps to one place. Only copies or key splitting can spread its load.
