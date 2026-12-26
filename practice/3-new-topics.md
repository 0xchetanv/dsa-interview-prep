=== sweep
### Most visitors at once | Easy | Two events per visit
Each visit is (start, end). Return the largest number of visitors at the same time. Who leaves at time t is gone before others come at time t.
@hint When can the number of visitors go up?
@approach Make +1 at each start and -1 at each end. Sort by time, with -1 first at equal times. Keep a counter and its largest value.
@cost Time O(n log n), space O(n).
```python
def most_visitors(visits):
    events = []
    for start, end in visits:
        events.append((start, 1))
        events.append((end, -1))
    inside = most = 0
    for _, change in sorted(events):
        inside += change
        most = max(most, inside)
    return most
```
@followup If times are minutes of one day, use a list with 1,440 counters and running totals. No sorting is needed.
@checks
most_visitors([(1, 5), (2, 4), (4, 7)]) == 2
most_visitors([]) == 0
most_visitors([(1, 2), (2, 3)]) == 1
### Total time covered | Medium | Longest end so far
Ranges (start, end) can overlap. Return the total length that is covered by at least one range.
@hint Sort by start. Which part of the next range is new?
@approach Keep the end of what is already covered. For each range, add only the part after this end.
@cost Time O(n log n), space O(n) for sorting.
```python
def covered_time(ranges):
    total, reached = 0, float("-inf")
    for start, end in sorted(ranges):
        if end > reached:
            total += end - max(start, reached)
            reached = end
    return total
```
@followup The same idea in two dimensions gives the area that is covered by many rectangles.
@checks
covered_time([(1, 5), (2, 3), (4, 7)]) == 6
covered_time([(1, 2), (5, 6)]) == 2
covered_time([]) == 0

=== euler
### Can you draw it in one line? | Easy | Count the odd points
A drawing is a list of lines (a, b), and all lines are connected with each other. Return `True` if you can draw it without lifting the pen and without drawing a line twice.
@hint Count the lines at each point. What must be true for a point in the middle of the drawing?
@approach Count the points with an odd number of lines. It works with 0 or 2 of them.
@cost Time O(lines), space O(points).
```python
def one_line(lines):
    count = {}
    for a, b in lines:
        count[a] = count.get(a, 0) + 1
        count[b] = count.get(b, 0) + 1
    odd = sum(c % 2 for c in count.values())
    return odd <= 2
```
@followup Can the number of odd points be 1? No. Each line has two ends, so the sum of all counts is even.
@checks
one_line([("a", "b"), ("b", "c"), ("c", "a")]) == True
one_line([("a", "b"), ("a", "c"), ("a", "d")]) == False
one_line([("a", "b"), ("b", "c"), ("c", "a"), ("c", "d")]) == True
### Use all tickets | Hard | Write down when stuck
Each ticket is (from, to). All tickets must be used exactly once, starting in "JFK". Return the airports in order. If several trips work, return the first in alphabetical order. At least one trip exists.
@hint If you always take the smallest goal, you can get stuck too early. Where does the stuck part belong in the trip?
@approach Walk along unused tickets, the smallest goal first. When no ticket is left at an airport, write it down and go back. Turn the list around at the end.
@cost Time O(tickets x log tickets) for sorting, space O(tickets).
```python
from collections import defaultdict

def use_all_tickets(tickets):
    goals = defaultdict(list)
    for a, b in sorted(tickets, reverse=True):
        goals[a].append(b)               # the smallest goal is last, so pop() is fast
    stack, trip = ["JFK"], []
    while stack:
        while goals[stack[-1]]:
            stack.append(goals[stack[-1]].pop())
        trip.append(stack.pop())
    return trip[::-1]
```
@followup How do you check that a trip exists? Compare the number of tickets in and out of each airport, and check that all are connected.
@checks
use_all_tickets([("JFK", "KUL"), ("JFK", "NRT"), ("NRT", "JFK")]) == ["JFK", "NRT", "JFK", "KUL"]
use_all_tickets([("JFK", "A")]) == ["JFK", "A"]

=== digitdp
### Sum of the digits | Easy | Last digit
Return the sum of the digits of a whole number that is not negative. Do not turn it into text.
@hint `n % 10` is the last digit. `n // 10` removes it.
@approach Add the last digit, remove it, and repeat until nothing is left.
@cost Time O(number of digits), space O(1).
```python
def digit_sum(n):
    total = 0
    while n > 0:
        total += n % 10
        n //= 10
    return total
```
@followup A number and its digit sum have the same remainder when you divide them by 9.
@checks
digit_sum(472) == 13
digit_sum(0) == 0
digit_sum(1000) == 1
### Numbers without a 4 | Hard | Place and tight
Return how many whole numbers from 1 to n do not contain the digit 4. n can have 18 digits.
@hint Write the number digit by digit. When is the next digit limited by n?
@approach For each place, try all digits except 4. "Tight" means that all digits so far are equal to those of n. Only then is the next digit limited. Store the answer for each (place, tight).
@cost Time O(digits x 10), space O(digits).
```python
from functools import lru_cache

def without_four(n):
    digits = [int(d) for d in str(n)]

    @lru_cache(None)
    def ways(place, tight):
        if place == len(digits):
            return 1
        top = digits[place] if tight else 9
        return sum(ways(place + 1, tight and d == top)
                   for d in range(top + 1) if d != 4)

    return ways(0, True) - 1             # do not count 0
```
@followup Without DP: read the number in base 9. Digits above 4 become one smaller. Why does this fail if n itself contains a 4?
@checks
without_four(10) == 9
without_four(50) == 36
without_four(10 ** 18) == 9 ** 18

=== geometry
### Left, right or straight? | Easy | Cross product
You walk from a to b and then to c. Return "left", "right" or "straight". Points are pairs (x, y), and y grows upwards.
@hint You need no angle. Compare two products.
@approach Calculate the cross product of (b - a) and (c - a). Its sign is the answer.
@cost Time O(1), space O(1).
```python
def which_turn(a, b, c):
    cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if cross > 0:
        return "left"
    if cross < 0:
        return "right"
    return "straight"
```
@followup On a screen, y grows *downwards*. Then left and right change places.
@checks
which_turn((0, 0), (4, 0), (4, 3)) == "left"
which_turn((0, 0), (4, 0), (4, -2)) == "right"
which_turn((0, 0), (4, 0), (9, 0)) == "straight"
### Do two rectangles touch? | Easy | Two overlaps
A rectangle is (left, bottom, right, top). Return `True` if two rectangles share some area. Touching only at a border does not count.
@hint First solve it for two ranges on a line.
@approach They overlap if they overlap in x *and* in y. For each direction: each starts before the other ends.
@cost Time O(1), space O(1).
```python
def rectangles_overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
```
@followup Among 100,000 rectangles, do not test every pair. Use a sweep line or a grid.
@checks
rectangles_overlap((0, 0, 2, 2), (1, 1, 3, 3)) == True
rectangles_overlap((0, 0, 1, 1), (1, 0, 2, 1)) == False
rectangles_overlap((0, 0, 9, 9), (3, 3, 4, 4)) == True
