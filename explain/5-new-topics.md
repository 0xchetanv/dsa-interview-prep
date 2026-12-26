=== basics
### What is it?
A program is a list of instructions. The computer reads them **from top to bottom, one line at a time**. This page shows the few kinds of lines that you need. If you can already read code, skip it.

### Names for values
@ .score~=~5 .→ .score !5 :: The name `score` now stands for 5. This is called a *variable*.
@ .score~=~score~+~2 .→ .score +7 :: First the right side is calculated: 5 + 2. Then the result gets the name. The old value is gone.

### Many values in one row
@ .position 0 1 2 | .nums !4 !9 !7 :: `nums = [4, 9, 7]` is a *list*. The positions start at **0**. So `nums[0]` is 4, and `nums[2]` is 7.

### Ask a question
@ .if~9~>~5: .→ +yes .→ .do~the~lines~below :: The lines that belong to the `if` are moved to the right. They run only if the answer is yes. The lines under `else:` run if it is no.

### Repeat
Add up all numbers of the list `[4, 9, 7]`. The code is: `total = 0`, then `for x in nums:`, then, moved to the right, `total = total + x`.

@ .round .x .total | .start . 0 | .1 !4 4 | .2 !9 13 | .3 !7 +20 :: The line inside the loop runs once for each number. Each time, x is the next one. After three rounds, the total is 20.

### Give a name to a piece of work
`def double(n):` and below it `return n * 2` make a *function*. Nothing happens yet. Only when you write `double(6)`, the work is done.

@ .double(6) .→ .n~is !6 .→ .return +12 :: The 6 goes in, the 12 comes out. You do not need to know how it works inside, to use it.

### How do you read code that you do not understand?
Take a sheet of paper. Make one column for each variable. Go through the code line by line with a **small** example, and write down each change. It feels slow, but it always works. The animation below does exactly this.

=== sweep
### What is it?
You have many time ranges, such as visits to a shop. You want to know something about all of them together: when is it most crowded? A sweep line walks through time from left to right, and stops **only where something changes**: when somebody comes or goes.

### See it with real numbers
Three visitors: Ana from 1 to 5, Ben from 2 to 4, Cho from 4 to 7.

@ .time 1 2 3 4 5 6 7 | .Ana !A !A !A !A _ _ _ | .Ben _ !B !B _ _ _ _ | .Cho _ _ _ !C !C !C _ :: This is the picture. The program does not draw it. It uses only the six ends.
@ +1 .Ana~comes | +2 .Ben~comes | *4 .Ben~goes | +4 .Cho~comes | *5 .Ana~goes | *7 .Cho~goes :: Write all comings and goings in one list and sort it by time. At time 4, one goes and one comes. Who goes is handled first.
@ .time 1 2 4 4 5 7 | .change +1 +1 *-1 +1 *-1 *-1 | .inside 1 +2 1 +2 1 0 :: Walk through the list with a counter. Add 1 when somebody comes, subtract 1 when somebody goes. The largest value is 2. So there were never more than two visitors.

### Why is it fast?
Between two events, nothing changes. So you never have to look there. For 10,000 visits there are 20,000 events, and it does not matter if the visits last a minute or a year. The sorting is the most expensive part: O(n log n).

### Where does it struggle?
- **Equal times.** If the end and the start are the same moment, you must decide which one comes first. The wrong order gives a wrong answer.
- **New ranges while you work.** The list must be complete before you start. If not, use an interval tree.

=== euler
### What is it?
Can you draw a house with one line, without lifting the pen and without drawing a line twice? An Euler path is a walk that uses **every road exactly once**. You may visit a place several times.

### Look at one place
@ .in .→ !place .→ .out :: Each time you walk through a place, you use two roads: one to come and one to go. So the roads of a place are used in pairs.
@ .4~roads .→ !2 !2 .→ +all~used | .3~roads .→ !2 *1 .→ *one~left :: With an even number, the pairs fit. With an odd number, one road is left. That is only possible where the walk **starts** or **ends**.

So count the places with an odd number of roads. If there are none or two, it works. If there are more, nobody can do it, and you can stop trying.

### See it on a small map
Roads: A-B, B-C, C-A and C-D.

@ A B *C *D | .2 .2 .3 .1 :: The number of roads at each place. C and D are odd: exactly two. So the walk must start at one of them, and end at the other.
@ *C .→ D .→ .stuck! | .left: A-B B-C C-A :: Start at C and go to D. Now you are stuck, but three roads are not used. What a pity.
@ .detour C .→ A .→ B .→ C :: No problem. Go back to C, where unused roads are left. They form a circle that comes back to C.
@ +C .→ +A .→ +B .→ +C .→ +D :: Put the detour in front of D. Now all four roads are used once.

### Why is it fast?
Counting tells you at once if it is possible. Then each road is walked once and written down once. So it is O(roads).

### Where does it struggle?
- **"Visit every place once" is a different problem.** It sounds almost the same, but nobody knows a fast method for it.
- **Two separate groups of roads.** The counts can be right, although you cannot get from one group to the other.

=== digitdp
### What is it?
"How many numbers from 0 to 999,999 have the digit sum 10?" You could test a million numbers. Digit DP does something else: it **writes the number digit by digit** and counts how many ways there are to continue.

### See the idea
@ 4 2 [] [] .→ .sum~6 | 1 5 [] [] .→ .sum~6 | 6 0 [] [] .→ .sum~6 :: Three different beginnings with the same sum. All of them need 4 more from the last two digits. So the number of ways to finish is **the same** for all. Count it once and write it down.
@ .need~4: +04 +13 +22 +31 +40 :: There are 5 ways to get 4 with two digits. This answer is used for 42.., for 15.., for 60.. and for all others with the sum 6.

### The limit
What if the numbers go only up to 325? Then the digits are not always free.

@ .limit 3 2 5 | .so~far !1 [] [] .→ +free :: The first digit is 1, which is smaller than 3. So the number is already smaller than 325, whatever comes. The next digits can be 0 to 9.
@ .limit 3 2 5 | .so~far *3 [] [] .→ *careful :: The first digit is 3, equal to the limit. Now the next digit may only be 0, 1 or 2. This is called *tight*.

So for each beginning, remember only three things: how many digits are left, how much is still needed, and if it is tight.

### Why is it fast?
There are billions of numbers, but only a few different situations. For numbers with 18 digits and any digit sum, there are about 6,000 situations with 10 choices each.

### Where does it struggle?
- **Zeros at the beginning.** Is 007 a number with zeros? For the digit sum it does not matter. For "contains a zero" it does.
- **Properties that are not about digits,** such as "is a prime number". A few facts about the beginning are then not enough.

=== geometry
### What is it?
Many questions about points and shapes can be answered with one small question: **do I turn left or right?** You walk from a to b, and then on to c. One short calculation gives the answer, without any angle.

### See it with real numbers
Walk from (0,0) to (4,0), so to the right. Then turn to a third point.

@ .to~(4,3) .→ .4~x~3~-~0~x~4 .= +12 .→ +left :: The result is above 0: a left turn.
@ .to~(4,-2) .→ .4~x~-2~-~0~x~4 .= *-8 .→ *right :: The result is below 0: a right turn.
@ .to~(9,0) .→ .4~x~0~-~0~x~9 .= !0 .→ !straight :: The result is 0: the three points are on one line.

The formula is (width to b) x (height to c) - (height to b) x (width to c), all measured from a. It is called the *cross product*.

### Use it: a rubber band around nails
Nails are in a board. You put a rubber band around all of them. Which nails does it touch?

@ +left .→ .keep~it | *right .→ .remove~the~last :: Go around the outside against the clock. On the border you only turn left. If you must turn right, the last nail was too far inside: remove it, and check again.

This border is called the *convex hull*.

### Why is it good?
Two multiplications and a few subtractions, with whole numbers. The result is exact and fast. Angles would need slow functions, and would have rounding errors.

### Where does it struggle?
- **Decimal numbers.** Three points on one line can look like a tiny turn. Use whole numbers if possible.
- **Special cases.** Two equal points, three points on one line, a point exactly on the border. Test these first.
