=== basics
title: Before you start: reading code
short: Reading code
kind: Method
summary: Variables, loops, functions, lists and dictionaries: everything you need to read the code on this site.
viz: trace
use: You have never written a program; You know another language and want to read Python
avoid: You already write Python: go on to the next page
remember: Read code line by line, and write down each variable; Text after # is for people, not for the computer; If you cannot follow a loop, try it with only three items
## Concept
### The signs that you will see
| Code | Meaning |
|---|---|
| `x = 5` | Put 5 into x |
| `x == 5` | Is x equal to 5? The answer is `True` or `False` |
| `x != 5` | Is x different from 5? |
| `x += 1` | Make x larger by 1 |
| `7 // 2` | Divide and drop the rest: 3 |
| `7 % 2` | Only the rest of the division: 1 |
| `2 ** 10` | 2 to the power of 10: 1024 |
| `a, b = b, a` | Swap a and b |
| `nums[0]` | The first item |
| `nums[-1]` | The last item |
| `nums[1:4]` | The items at positions 1, 2 and 3 |
| `len(nums)` | How many items |

### Four kinds of boxes
A **list** `[4, 7, 7]` keeps an order. A **dictionary** `{"Ana": 31}` finds a value by its key. A **set** `{4, 7}` knows only what is in it. A **tuple** `(3, 5)` is a small list that never changes, often used for a pair.

### Two ways to repeat
`for x in nums:` takes each item once. `while x > 0:` repeats as long as the condition is true. If the condition never becomes false, the program never ends. That is the most common mistake with `while`.
## Under the hood
### Names point to objects
In Python a variable is a name tag, and not a box. After `b = a`, both names point to the *same* list. If you change the list through `b`, you also see the change through `a`. For a real copy, write `b = a[:]`.

### A function that calls itself
Each call of a function has its own variables. When a function calls itself, the computer keeps the first call waiting, and works on the new one. This is *recursion*. It needs one case that is answered directly, or it never ends.
## Problem
The explanations on this site use pictures and words. But an interview asks for code, and small details matter: is it `<` or `<=`? You need about ten building blocks to read all samples here. This page has them all.
## Why
**Why Python?** It has few signs, and reads almost like English. The ideas are the same in Java, C++, JavaScript and Go. The page "Other languages" shows the names of the structures there.
## Pros and cons
+ Ten building blocks are enough for almost every sample
+ You can run and change the code on this site
- Reading is not the same as writing: do the four small problems below
- This is not a full course in Python: files, modules and classes are only touched
## Worked example
Read this function for the list `[3, 8, 5]`. Write down the variables after each step.

| Step | x | best | Why |
|---|---|---|---|
| Start | - | 3 | `best = nums[0]` |
| 1 | 3 | 3 | 3 is not larger than 3 |
| 2 | 8 | 8 | 8 is larger, so keep it |
| 3 | 5 | 8 | 5 is not larger |

The function returns 8. This method is called a *trace*. Interviewers do it with your code, so do it first.
## Code
A small program with all building blocks. Change it and run it.
```python
def count_words(text):
    """Counts how often each word appears."""
    counts = {}                          # an empty dictionary
    for word in text.lower().split():    # one word after the other
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1
    return counts


def countdown(n):
    """A function that calls itself."""
    if n == 0:                           # the direct answer
        return ["go"]
    return [n] + countdown(n - 1)        # a smaller task of the same kind


print(count_words("the cat and the dog"))
print(countdown(3))
```
## Questions
? What is the difference between `=` and `==`?
`=` stores a value under a name. `==` asks if two values are equal.
## Critical thinking
? After `a = [1, 2]`, `b = a` and `b.append(3)`, what is `a`?
`[1, 2, 3]`. Both names point to the same list. This surprises almost everybody once.
? A `while` loop runs for ever. What do you check first?
The variable in the condition. Does each round change it, and does it move *towards* the end?
## FAQ
? Must I learn Python to use this site?
You must be able to read it, not to master it. In an interview you may normally choose your language.
? How long does this page take?
About 20 minutes, with the four small problems about an hour.

=== sweep
title: Sweep line
short: Sweep line
kind: Algorithm
summary: Sort all starts and ends, then walk through them once from left to right.
viz: sweep
use: Busiest moment of a day; Free times that several calendars share; Total length covered by many ranges
avoid: Ranges arrive while you answer questions: use an interval tree; Only one resource, choose the most meetings: use greedy
remember: Turn each range into two events: +1 at the start, -1 at the end; Decide what happens first when an end and a start are equal; Between two events nothing changes
## Concept
### Three questions, one walk
Between two events nothing changes. So you must look only at the events, and never at every minute.

- **How many at most?** Keep a counter. The largest value is the answer. This is also the smallest number of rooms.
- **How long is something covered?** Add the time since the last event whenever the counter was above 0.
- **When is everybody free?** The free times are where the counter is 0.

### What to keep while you walk
A counter is enough if you only need "how many". If you need "which is the highest" (the skyline problem) or "the cheapest offer now", keep the active items in a heap or a sorted map.
## Under the hood
### Equal times
At 10:00 one meeting ends and another starts. If the end is handled first, they can share a room. If the start is handled first, you count two rooms. With pairs (time, change) and changes of -1 and +1, normal sorting handles the ends first, because -1 is smaller than +1. For ranges that *include* their last day, you need the opposite: put the end at day + 1.

### Without sorting
If times are small whole numbers, such as minutes of a day, use a *difference array*: add 1 at the start and subtract 1 at the end, then take running totals. This is O(n + 1,440), with no sorting.
## Correctness
**Claim:** the largest number of active ranges appears directly after some start event.

**Proof.** The counter goes up only at starts. So it reaches its maximum at a start. Between events it does not change, so no moment in between can be better.
## Code
```python
def busiest(ranges):
    """The largest number of ranges that are active at the same time."""
    events = sorted([(s, 1) for s, e in ranges] + [(e, -1) for s, e in ranges])
    active = most = 0
    for _, change in events:
        active += change
        most = max(most, active)
    return most


def covered(ranges):
    """The total length that is covered by at least one range."""
    events = sorted([(s, 1) for s, e in ranges] + [(e, -1) for s, e in ranges])
    active, total, last = 0, 0, 0
    for time, change in events:
        if active:
            total += time - last
        active += change
        last = time
    return total


def free_times(calendars, day_start, day_end):
    """Times in which nobody has a meeting."""
    free, reached = [], day_start
    for start, end in sorted(m for c in calendars for m in c):
        if start > reached:
            free.append((reached, min(start, day_end)))
        reached = max(reached, end)
        if reached >= day_end:
            break
    if reached < day_end:
        free.append((reached, day_end))
    return free
```
## Problem
A hotel has 10,000 bookings. How many rooms were used at the busiest moment? Checking every minute of a year means 525,600 minutes x 10,000 bookings = 5 billion checks. But the answer can only change when somebody arrives or leaves: 20,000 moments. Sort them, and walk through once.
## Why
**An interval tree** answers many questions while data changes. **A sweep** answers one question about all data, with much less code. **Greedy by end time** answers a different question: how many meetings fit into *one* room?
## Pros and cons
+ O(n log n) for many questions that look like O(n^2)
+ Short code: sort, then one loop
+ The same idea works for rectangles and skylines
- All data must be known before
- Equal times need care
- For each new kind of question, you must decide what to keep
## Worked example
Meetings: 9-12, 10-11, 11-14.

| Event | Counter after it | Largest |
|---|---|---|
| 9, start | 1 | 1 |
| 10, start | 2 | 2 |
| 11, end | 1 | 2 |
| 11, start | 2 | 2 |
| 12, end | 1 | 2 |
| 14, end | 0 | 2 |

Two rooms are enough. With the start first at 11:00, the counter would reach 3, which is wrong.
## Questions
? How do you find the busiest moment of a day from start and end times?
Make two events for each visit, +1 and -1, and sort them by time. Walk through with a counter and keep the largest value.
? What changes if the end is included, such as "from 3 May to 5 May"?
The person leaves *after* 5 May. So put the -1 at 6 May, or handle starts before ends.
## Critical thinking
? You have 10 billion log entries with start and end, too many for one machine. How do you find the busiest second?
Count changes per second on each machine (+1, -1), and add the small tables together. A year has only 31.5 million seconds, so the joined table fits in memory. Then one running total gives the answer.
? Why is it enough to check at the starts?
The number of active ranges can only grow there.
## FAQ
? Is "merge intervals" a sweep?
Yes. Sort by start, and keep the end of the current block. It is a sweep without a counter.
? Is a sweep a kind of greedy?
No. It makes no choices. It only looks at the events in a good order.

=== euler
title: Euler paths and circuits
short: Euler path
kind: Algorithm
summary: Use every road exactly once, without lifting the pen.
viz: euler
use: Use every edge exactly once; Join small overlapping pieces into one text; Routes for street cleaning or post
avoid: Visit every place once: that is the Hamilton path, a much harder problem; Find the shortest way: use BFS or Dijkstra
remember: Count the edges at each node first; Two odd nodes or none: possible, if the edges are connected; Write a node down when you are stuck, then turn the list around
## Concept
### When is it possible?
Each time you walk through a place, you use two of its roads: one in, one out. So every place in the middle of the walk needs an **even** number of roads. Only the first and the last place may have an odd number.

- **No odd place:** you can start anywhere, and end where you started. This is a *circuit*.
- **Exactly two odd places:** start at one of them, and end at the other.
- **More than two:** impossible.

All roads must also be connected with each other.

### With one-way roads
Now count "out" and "in" for each place. For a circuit both are equal everywhere. For a path, the start has one more "out", the end has one more "in", and all others are equal.
## Under the hood
### Hierholzer's method
Walk along unused roads until you are stuck. You can only get stuck at the correct end. Then write the place down, go one step back, and continue from there if there is an unused road. The places are written down in reverse order, so turn the list around at the end.

Removing a used road must be O(1). With one-way roads, `pop()` from the list of a place does this. With two-way roads, each road needs a number and a mark "used", because it is in two lists.
## Correctness
**Why can you only get stuck at the end?** Enter a place with an even number of roads. You have used an odd number of them, so at least one is left. So you can always leave, except at the one place where the count allows the walk to end.

**Why are no roads lost?** When you go back, every place with unused roads is visited again. The detour from there must come back to the same place, for the same reason. So it is inserted at the right point.
## Code
```python
from collections import defaultdict


def euler_path(roads):
    """Two-way roads. Returns the places in order, or None if it is impossible."""
    near = defaultdict(list)
    for number, (a, b) in enumerate(roads):
        near[a].append((b, number))
        near[b].append((a, number))
    odd = [p for p in near if len(near[p]) % 2]
    if len(odd) > 2:
        return None
    if not roads:
        return []
    used = [False] * len(roads)
    stack, path = [odd[0] if odd else roads[0][0]], []
    while stack:
        place = stack[-1]
        while near[place] and used[near[place][-1][1]]:
            near[place].pop()                     # used from the other side
        if near[place]:
            other, number = near[place].pop()
            used[number] = True
            stack.append(other)
        else:
            path.append(stack.pop())              # stuck: write it down
    return path[::-1] if len(path) == len(roads) + 1 else None
```
## Problem
A machine cleans the streets of a town. Each street must be cleaned once, and driving through a street twice is a waste. Trying all orders is impossible: 20 streets have more than 2 x 10^18 orders. Euler's rule tells you in one count whether a perfect route exists, and Hierholzer's method finds it in O(streets).
## Why
**Every edge once** (Euler) is easy: O(E). **Every node once** (Hamilton) is NP-hard, and nobody knows a fast method. The two sound almost equal. In an interview, say aloud which one you have.

Often you can choose what is a node and what is an edge. If pieces of a text are the *edges*, joining them is an Euler path. If they are the nodes, it is a Hamilton path.
## Pros and cons
+ A simple count tells you whether it is possible
+ Finds the route in O(E)
+ Turns some problems that look very hard into easy ones
- Only for "every edge exactly once"
- Easy to forget the check that everything is connected
- If it is impossible, finding the cheapest route with repeated streets is another problem
## Worked example
Roads: A-B, B-C, C-A, C-D. Counts: A 2, B 2, C 3, D 1. The odd places are C and D, so start at C.

| Stack | Written down | What happens |
|---|---|---|
| C | | Take the road to D |
| C D | | D has no road left: write it down |
| C | D | Take the road to A |
| C A | D | Take the road to B |
| C A B | D | Take the road to C |
| C A B C | D | Stuck: write everything down |
| | D C B A C | Finished |

Turned around: C, A, B, C, D. All four roads are used once. The first walk ended too early at D, and the rest was inserted before it.
## Questions
? How do you know if a drawing can be made without lifting the pen?
Count the lines at each point. It works if the drawing is connected and has zero or two points with an odd count.
? You have airline tickets (from, to) and must use all of them once. How do you find the trip?
Tickets are one-way edges, so the trip is an Euler path. Use Hierholzer: walk, and write an airport down when no ticket is left there. For the first trip in the alphabet, always take the smallest unused goal.
## Critical thinking
? The town has six odd crossings. What do you tell the client?
No perfect route exists. Three streets or more must be driven twice. The best choice pairs the odd crossings so that the added distance is smallest. This is the Chinese postman problem, and it can still be solved efficiently.
? Why do programs that read DNA use Euler paths?
Pieces of DNA overlap. If each piece is an *edge* between its first and last letters, joining all pieces means using each edge once.
## FAQ
? Euler path or Euler circuit?
A circuit ends where it started. A path may end somewhere else.
? Can I simply walk and never go back?
No. You can reach the end too early, while a circle of unused roads is left. That is why you write places down only when you are stuck.

=== digitdp
title: Digit DP
short: Digit DP
kind: Algorithm
summary: Count numbers with a property by building them digit by digit.
viz: digits
use: How many numbers up to N have this property?; N has 18 digits or more; The property depends on the digits
avoid: N is small: simply test each number; The property is about size or divisors only: use a formula
remember: Count from 0 to N, then subtract for a range; Keep one flag: am I still equal to the beginning of N?; The state must hold everything that the property needs
## Concept
### The state
You write a number from left to right. After some digits, only a few facts matter for the rest:

- **The position:** how many digits are left?
- **Tight:** are all digits so far equal to the digits of N? If yes, the next digit may not be larger than the one in N. If no, it can be anything from 0 to 9.
- **What the property needs:** the last digit, the sum of the digits, the remainder by 7, a flag "have I seen a 3?".
- **Started:** if zeros at the beginning must not count as digits.

All numbers with the same facts can be continued in the same ways. So count once and reuse the result.

### From a range to two counts
Numbers from A to B are count(B) - count(A - 1).
## Under the hood
### How much work is it?
The number of states is digits x 2 x (facts), and each state tries 10 digits. For 18 digits and a digit sum up to 162, that is 18 x 2 x 163 x 10 = about 59,000 steps, for a quintillion numbers.

### Only free states need to be stored
There is exactly one tight way: the digits of N itself. So a tight state is visited once, and storing it does not help. The free states are the ones that repeat.
## Correctness
**Why is no number counted twice or forgotten?** Every number from 0 to N, written with zeros in front, is exactly one row of digits. The function tries each allowed digit at each position. "Tight" allows exactly the rows that are not larger than N. So rows and numbers match one to one.
## Code
```python
from functools import lru_cache


def count_digit_sum(n, wanted):
    """How many numbers from 0 to n have the digit sum 'wanted'?"""
    digits = [int(d) for d in str(n)]

    @lru_cache(None)
    def ways(place, left, tight):
        if left < 0:
            return 0
        if place == len(digits):
            return left == 0
        top = digits[place] if tight else 9
        return sum(ways(place + 1, left - d, tight and d == top) for d in range(top + 1))

    return int(ways(0, wanted, True))


def count_without(n, bad):
    """How many numbers from 1 to n do not contain the digit 'bad' (1 to 9)?"""
    digits = [int(d) for d in str(n)]

    @lru_cache(None)
    def ways(place, tight):
        if place == len(digits):
            return 1
        top = digits[place] if tight else 9
        return sum(ways(place + 1, tight and d == top) for d in range(top + 1) if d != bad)

    return ways(0, True) - 1                      # 0 itself is not counted
```
## Problem
How many numbers up to 10^18 have the digit sum 50? Testing each one at a billion per second takes more than 30 years. But the numbers share their beginnings: after "4 7 1", it does not matter that it was 4, 7, 1 and not 7, 4, 1. Only the sum 12 matters.
## Why
**Testing every number** is right for N up to some ten million: less code, fewer bugs. **A formula** is better if one exists, for example for "divisible by 7". Digit DP is for properties of the digits, with large N.
## Pros and cons
+ Turns 10^18 numbers into some thousand states
+ One pattern for many questions
- The flags are easy to get wrong
- Zeros at the beginning need care
- Rare in interviews, common in contests
## Worked example
How many numbers from 0 to 25 have the digit sum 5? N has the digits 2 and 5.

| First digit | Still tight? | Second digit may be | Needed | Fits? |
|---|---|---|---|---|
| 0 | no | 0 to 9 | 5 | yes: 05 |
| 1 | no | 0 to 9 | 4 | yes: 14 |
| 2 | yes | 0 to 5 | 3 | yes: 23 |

The answer is 3: the numbers 5, 14 and 23.
## Questions
? How do you count the numbers from A to B with a property?
Write a function that counts from 0 to N. The answer is count(B) - count(A - 1).
? What does "tight" mean, and why do you need it?
It means that all digits so far are equal to those of N. Then the next digit is limited by N. Without it you would also count numbers above N.
## Critical thinking
? The property is "divisible by 7 and has no digit 4". What is in the state?
The place, tight, and the remainder by 7 so far. A new digit d changes the remainder r to (10 r + d) % 7. The digit 4 is simply never tried.
? Why can you not store only the place and the sum?
A tight state allows fewer digits than a free one. If both share one stored answer, the count is wrong.
## FAQ
? Do I need this for interviews?
Rarely. Learn it after the other DP pages, or if you apply where contest problems are common.
? Can the base be 2?
Yes. Counting numbers with k ones in binary up to N is the same method with two digits.

=== geometry
title: Geometry: turns and hulls
short: Geometry
kind: Algorithm
summary: One small multiplication tells you left, right or straight. Many shape problems need nothing else.
viz: hull
use: Is a point inside a shape?; Do two lines cross?; The outer border of many points
avoid: Things near me on a map: use a spatial index; Exact work with decimal numbers, if whole numbers are possible
remember: Cross product above 0: left turn. Below 0: right turn. 0: straight; Avoid division and angles; Test points on the border and three points on one line
## Concept
### Left, right or straight
Walk from a to b, then on to c. Calculate

`(b.x - a.x) x (c.y - a.y) - (b.y - a.y) x (c.x - a.x)`

This is the **cross product**. Above 0 means a left turn, below 0 a right turn, and 0 means that the three points are on one line. It needs two multiplications, no division and no angle. With whole numbers it is exact.

### What you can build from it
- **Do two lines cross?** The ends of each line must be on different sides of the other line.
- **The area of a shape:** add the cross products of neighbouring corners, and divide by 2.
- **Is a point inside?** Send a ray to the right, and count how many sides it crosses. An odd number means inside.
- **The convex hull:** walk around, and remove each point that causes a wrong turn.
## Under the hood
### Why decimals are dangerous
With decimal numbers, 0.1 + 0.2 is not exactly 0.3. Three points on one line can give a tiny number that is not 0, and the program sees a turn where none is. Use whole numbers if you can: centimetres, not metres. If not, treat very small results as 0.

### Overflow
Multiplying two differences can need twice as many bits. With coordinates up to 10^9, the product reaches about 10^18, close to the limit of 64 bits. Python has no such limit, but C++ and Java do.
## Correctness
**The hull (Andrew's method).** Sort the points from left to right. Keep a list that makes only left turns. A new point p removes the last point q if the way "before q, q, p" does not turn left. Then q lies on or above the straight line from the point before it to p. So q cannot be a corner of the lower border. The upper border works in the same way from right to left.

Each point is added once and removed at most once. So the walk is O(n), and sorting makes it O(n log n).
## Code
```python
def turn(a, b, c):
    """Above 0: left turn. Below 0: right turn. 0: on one line."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def hull(points):
    """The corners of the outer border, against the clock."""
    points = sorted(set(points))
    if len(points) < 3:
        return points

    def half(points):
        out = []
        for p in points:
            while len(out) >= 2 and turn(out[-2], out[-1], p) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]                           # the last one starts the other half

    return half(points) + half(points[::-1])


def area(corners):
    total = 0
    for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
        total += x1 * y2 - x2 * y1
    return abs(total) / 2


def inside(corners, p):
    """Is p inside the shape? Points exactly on the border can go either way."""
    x, y, result = p[0], p[1], False
    for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
        if (y1 > y) != (y2 > y):                  # this side crosses the height of p
            if x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                result = not result
    return result
```
## Problem
A map shows 10,000 places where a phone network works. You want to draw the border around them. Which points are corners? Testing every line between two points against all others is O(n^3): a trillion steps. With one sort and the question "left or right?", it takes about 130,000 comparisons for the sort, and one walk.
## Why
**Angles** look natural, but `atan2` is slow and not exact. The cross product answers the same question with whole numbers. For "what is near me", geometry is the wrong tool: a grid or a quadtree saves you from looking at all points.
## Pros and cons
+ One formula solves many problems
+ Exact with whole numbers
+ No angles, no roots, almost no division
- Many special cases: equal points, points on one line, points on the border
- Decimal numbers give small errors
- Rare in general interviews, common for maps, games and robots
## Worked example
Points: (0,0), (2,1), (4,0), (4,4), (0,4). The lower border, from left to right. The sorted order is (0,0), (0,4), (2,1), (4,0), (4,4).

| New point | Turn | List afterwards |
|---|---|---|
| (0,0) | | (0,0) |
| (0,4) | | (0,0) (0,4) |
| (2,1) | right: remove (0,4) | (0,0) (2,1) |
| (4,0) | right: remove (2,1) | (0,0) (4,0) |
| (4,4) | left: keep | (0,0) (4,0) (4,4) |

The upper border adds (0,4). The point (2,1) is inside, and is not a corner.
## Questions
? How do you find out if three points turn left or right?
With the sign of the cross product. No angle and no division are needed.
? How do you test if a point is inside a shape?
Send a ray in one direction, and count the sides it crosses. Odd means inside. For a convex shape, you can also check that the point is on the left of every side.
## Critical thinking
? A delivery area has 5 corners, and you must test 10 million addresses. What do you do first?
A cheap test: is the address in the rectangle around the area? Most are not, and need no more work. Do the exact test only for the rest. Spatial databases work in the same two steps.
? Your hull is wrong for some inputs with decimals. Why?
Three points almost on one line give a result close to 0 with a random sign. Use whole numbers, or treat small values as 0.
## FAQ
? Does it work on the round earth?
For a city, yes. For countries and oceans use a library that calculates on a sphere.
? Which hull method should I learn?
Andrew's method, as shown here. It needs only sorting and the turn test.
