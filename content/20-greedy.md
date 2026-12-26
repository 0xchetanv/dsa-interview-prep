# Greedy and intervals
id: greedy
summary: Take the best step now, but only when you can prove it is safe.
viz: intervals
---
## The problem it solves
You have one meeting room and 50 requests. Which requests do you accept to fit the most meetings? Trying every subset means 2^50 choices.

A greedy method makes one choice at a time and never goes back. It is very fast. But it is correct **only for problems with the right structure**, and proving that is the real skill.

## How it works
1. Find a rule for "best next choice".
2. Prove that taking it never hurts.
3. Take it, reduce the problem, repeat.

**The exchange argument** is the most useful proof. Take any best solution. Show you can swap its first choice for the greedy choice and it is still valid and just as good. So some best solution starts with the greedy choice.

*Example:* to fit the most meetings, pick the one that **ends first**. In any best solution, replace the first meeting with the one that ends first. It ends no later, so everything after it still fits. The count is the same.

Rules that sound good but fail: earliest start, shortest meeting, fewest conflicts.

### Which way to sort intervals
| Goal | Sort by |
|---|---|
| Merge overlapping intervals | Start |
| Fit the most intervals that do not overlap | End |
| Count how many overlap at once | Separate start and end events |

## Pros and cons
+ Usually O(n log n) or O(n), with little memory
+ Simple code, and often works on a stream
+ Even when not perfect, it can be a good approximation
- Often wrong, and wrong without any error message
- Needs a proof, or at least a serious search for a counterexample
- Small rule changes break it. Give the meetings different values and you need dynamic programming

## Traps
- **Trusting examples.** Try to break your rule with 3 or 4 small items.
- **Coin change.** With coins 1, 3, 4 and amount 6, greedy gives 4+1+1 (3 coins). The best is 3+3 (2 coins).
- **Touching intervals.** Is [1,2] overlapping with [2,3]? Ask. It decides `<` or `<=`.

## At principal level
- **"Good enough" is a design choice.** The best packing of containers on servers is NP-hard. First-fit decreasing is simple and uses at most about 22% more bins than the best (plus a small constant). A fast answer now often beats a perfect one later.
- **Stable decisions matter.** The best new schedule may move everything. People and systems prefer few changes. Add the cost of moving to your goal.
- **Interval thinking in systems:** calendar booking, IP ranges, free space in memory, and reserving capacity over time.

## Problems
### Merge intervals | Medium | Sort by start
Join all overlapping intervals. Touching intervals also join.
@hint After sorting by start, which earlier interval can the next one overlap?
@approach Only the last merged one. If the next start is not after its end, extend the end. Otherwise begin a new interval.
@cost Time O(n log n), space O(n).
```python
def merge_intervals(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)    # max: it may be inside
        else:
            out.append([start, end])
    return out
```
@followup If intervals arrive one at a time, keep them in a sorted map and merge with the neighbours.
### Fewest meeting rooms | Medium | Events or heap
How many rooms are needed so no meetings clash? A room is free again exactly when a meeting ends.
@hint The answer is the largest number of meetings at one moment.
@approach Make an event +1 at each start and -1 at each end. Sort by time. At equal times, handle the end first. The highest running total is the answer.
@cost Time O(n log n), space O(n).
```python
def min_rooms(meetings):
    events = []
    for start, end in meetings:
        events.append((start, 1))
        events.append((end, -1))
    busy = most = 0
    for time, change in sorted(events):      # -1 sorts before +1
        busy += change
        most = max(most, busy)
    return most
```
@followup To say *which* room each meeting gets, use a min-heap of end times that also stores room numbers.
### Most meetings in one room | Medium | Sort by end
Return the largest number of meetings that do not overlap.
@hint Which first meeting leaves the most time for the others?
@approach Sort by end time. Accept a meeting if it starts at or after the last accepted end.
@cost Time O(n log n), space O(n) for the sorted copy.
```python
def most_meetings(meetings):
    count, free_from = 0, float("-inf")
    for start, end in sorted(meetings, key=lambda m: m[1]):
        if start >= free_from:
            count += 1
            free_from = end
    return count
```
@followup If each meeting has a value, greedy fails. Sort by end, then for each meeting choose the better of "skip" and "take plus the best before its start", using binary search. O(n log n).
### Jump game | Medium | Farthest reach
Each number is the longest jump from that position. Find the fewest jumps to reach the last position, or -1.
@hint Think in levels, like BFS. From everywhere you can reach in j jumps, how far can you get with one more?
@approach Track the end of the current level and the farthest position seen. When you pass the end of the level, use one more jump.
@cost Time O(n), space O(1).
```python
def fewest_jumps(nums):
    jumps = level_end = farthest = 0
    for i in range(len(nums) - 1):
        farthest = max(farthest, i + nums[i])
        if i == level_end:
            if farthest == i:
                return -1                    # stuck
            jumps += 1
            level_end = farthest
    return jumps
```
@followup Recognise it: this is BFS on positions without a queue, because every level is a continuous range.

## Q&A
? How do you prove a greedy algorithm?
With an exchange argument: change any best solution to use the greedy choice without making it worse. Or show the greedy solution is never behind any other at each step ("stays ahead").
? How do you find out quickly that greedy is wrong?
Write a small brute force and compare on many small random inputs. In an interview, try 3 or 4 items with extreme sizes by hand.
? Greedy or dynamic programming?
Greedy if one local choice can be proved safe. Dynamic programming if the right choice depends on what comes later. If I am not sure, I start with dynamic programming, because it checks all choices.
? Why does sorting by shortest meeting fail?
A short meeting can overlap two long ones that do not overlap each other. Taking the short one gives 1 meeting and not 2.
? Give a famous greedy algorithm and why it works.
Huffman coding joins the two rarest symbols again and again. In some best tree, the two rarest symbols are deepest and next to each other, so joining them first is safe.

## Quiz
? Fit the most non-overlapping meetings. Which one do you pick first?
* The one that ends first
- The one that starts first
- The shortest
- The one with fewest conflicts
= It leaves the most time for the rest, and the exchange argument proves it.
? Coins are 1, 3, 4. Fewest coins for 6?
* 2
- 3
- 6
- 1
= 3 + 3. Greedy takes 4 first and needs 3 coins, so it fails here.
