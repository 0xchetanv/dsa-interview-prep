=== hashset
### What is it?
A hash set is a collection in which **each item appears at most once**. Its main job is to answer one question very quickly: "Is this item in there?" It stores only the items, and no value next to them.

### See it with real numbers
The set has 4 places, called *buckets*. A hash function turns each item into a number, and the remainder after division by 4 gives the bucket.

@ .add~Ana .→ .hash~22 .→ .22~%~4 .= !2 :: 22 divided by 4 leaves 2. So Ana belongs in bucket 2, and nowhere else.
@ 0 1 2 3 | [] Ben +Ana [] .→ .new :: Bucket 2 did not contain Ana, so she is stored. `add` answers "true: this is new". Ben is already in bucket 1.
@ 0 1 2 3 | [] Ben *Ana [] .→ .already~there :: Add Ana **again**. The hash is the same, so we look in bucket 2 and find her. Nothing is stored, and `add` answers "false". This is how duplicates disappear.
@ .Cho? .→ .hash~12 .→ .12~%~4 .= *0 .→ .no :: Is Cho in the set? Bucket 0 is empty, so the answer is no, after looking at one place. We never compared Cho with Ana or Ben.

### Why is it fast?
The item itself tells you where to look. With more items the set makes its table larger, so each bucket keeps about one item. So a check takes about one comparison, for 100 items or for 100 million.

### Comparing two groups
@ .Monday !Ana !Ben !Cho | .Tuesday !Ben !Cho !Dev | .both +Ben +Cho | .only~Monday *Ana :: Who came on both days? Take each name of one set and ask the other set. Three names, three checks. With two lists you would compare each name with each name.

### Set or map?
If you only need yes or no, use a set. If you need something *about* the item, such as a count or a position, use a hash map. Inside, both are the same structure. A set is a map without values.

### Where does it struggle?
- **It has no order.** You cannot ask for the smallest item, and the order in a loop can look random.
- **It needs memory:** often 5 to 10 times more than the items in a plain array.
- **Items must not change** while they are in the set. A changed item has a new hash, so you would look in the wrong bucket.

=== matrix
### What is it?
A matrix is an array with **two numbers for each position**: the row and the column. It looks like a table. But memory has only one direction, so the rows are stored one after the other in a single line.

### See how a cell is found
The matrix has 3 rows and 4 columns. Find the cell in row 1, column 2. Rows and columns start at 0.

@ . .c0 .c1 .c2 .c3 | .row~0 5 8 1 4 | .row~1 7 3 *9 6 | .row~2 2 0 5 1 :: This is how we draw it.
@ 5 8 1 4 !7 !3 *9 !6 2 0 5 1 :: This is how it is stored. Row 1 begins after one full row, so after 4 cells.
@ .1~x~4~+~2 .= +6 :: Jump over 1 full row (4 cells), then go 2 further. The position is 6. The formula is **row x columns + column**. One small calculation, so reading any cell is O(1).

### The direction matters
@ .along~a~row !7 !3 !9 !6 :: The cells of a row are neighbours in memory. The processor loads all four at once.
@ .down~a~column *8 _ _ _ *3 _ _ _ *0 :: The cells of a column are far from each other. In a large matrix each needs its own slow load. Both loops do the same number of steps, but the second one can be 10 times slower.

### A favourite in interviews: rotate it
Turn a 3 x 3 matrix by 90 degrees to the right, without a second matrix.

@ 1 2 3 | 4 5 6 | 7 8 9 :: The start.
@ 1 *4 *7 | *2 5 *8 | *3 *6 9 :: **Swap over the diagonal** from the top left to the bottom right. Rows become columns.
@ +7 +4 +1 | +8 +5 +2 | +9 +6 +3 :: **Reverse each row.** Finished. The 1 was at the top left and is now at the top right.

### See a grid as a graph
Many questions about grids are questions about graphs. Each cell is a node, and it is connected with the cells above, below, left and right. "How many islands are there?" and "What is the shortest way out?" are then solved with DFS and BFS.

### Where does it struggle?
- **Empty cells cost memory too.** With 1 million users and 100,000 films, almost all cells are empty. Store only the filled ones.
- **A new row or column in the middle** moves a large part of the data.
- **Borders:** forgetting to check them is the most common bug. Check them in one place.

=== text
### What is it?
A string is an **array of characters**. In most languages it has one special rule: once it is created, it can never be changed. Each "change" creates a new string.

### See why this matters
Build the word "code" by adding one letter at a time.

@ !c .→ -c !o .→ -c -o !d .→ -c -o -d !e :: Each step creates a new string and copies all the old letters. The faded ones are copies: 0 + 1 + 2 + 3 = 6 copies for 4 letters.
@ .n=4 .→ 6 | .n=1,000 .→ 499,500 | .n=100,000 .→ *5~billion :: With 100,000 letters, this harmless loop copies 5 billion letters. It is the most common hidden O(n^2) in real programs.
@ .list +c +o +d +e [] [] [] [] .→ .join .→ +code :: **The solution:** collect the parts in a list, which has free places at the end. Join them once. Each letter is copied only a few times: O(n).

### Why can't strings be changed?
It sounds like a disadvantage, but it makes them safe. A name that is a key in a hash map cannot change behind the map's back. Several threads can read the same string without a lock. And equal strings can share one place in memory.

### What is one character?
@ .a .= !1 | .é .= !2 !2 | .中 .= !3 !3 !3 | .bytes .1 .2 .3 :: A computer stores bytes, and not letters. In UTF-8, the usual encoding, "a" needs 1 byte, "é" needs 2 and "中" needs 3. An emoji needs 4 or more. So "at most 20 characters" and "at most 20 bytes" are different rules.

### How do most questions about strings work?
- **Count the letters:** are two words made of the same letters?
- **Two pointers from both ends:** is it a palindrome?
- **A sliding window:** what is the longest part without a repeated letter?

### Where does it struggle?
- **Many small changes.** Turn the string into a list of characters first, change that, and join at the end.
- **As a key, it is not free.** To hash or to compare a string, the program must read all its letters.
- **Very long texts with changes in the middle.** Text editors use special structures, such as a rope or a piece table.

=== dlist
### What is it?
A doubly linked list is a chain of nodes in which each node knows **two** others: the one after it and the one before it. This second link has one great advantage: a node can leave the chain without help from anyone.

### Compare it with the single chain
@ A .→ B .→ *C .→ D :: **Singly linked.** You hold C and want to remove it. B must now point to D. But C does not know B. You must walk from A to find it: O(n).
@ A .⇄ B .⇄ *C .⇄ D :: **Doubly linked.** C knows B and D. It connects them with each other, and is out: O(1).

### See the removal
@ A .⇄ !B .→ .→ !D | . . . *C :: First: B's "next" jumps over C, directly to D.
@ A .⇄ !B .⇄ .⇄ !D | . . . -C :: Second: D's "previous" jumps back to B. Now nobody points to C. Two links changed, in a list of any length.

### The trick with two empty nodes
@ .start .⇄ A .⇄ B .⇄ .end :: The first and the last node are special, because they have only one neighbour. This causes many `if` lines and many bugs. Put an empty node at the start and at the end. These two never leave. Now **every** real node has two neighbours, and no special case is left.
@ .start .⇄ .end :: Even the empty list looks normal.

### What is it good for?
For an order that changes all the time, when **another structure gives you the node**. In an LRU cache, a hash map finds the node of a key. The node then leaves its place and goes to the front. That is six link changes, for 100 items or for 100 million.

### Where does it struggle?
- **Searching is O(n).** You cannot jump to item 500.
- **Memory:** two links for each item, often more than the item itself.
- **It is slow to walk through,** because the nodes lie anywhere in memory. For simply adding and removing at both ends, a deque on an array is faster.

=== deque
### What is it?
A deque (say "deck") is a row of items that is **open at both ends**. You can add and remove at the front and at the back, and each of these four operations takes O(1). If you use only one end, it is a stack. If you add at one end and remove at the other, it is a queue.

### See the four operations
@ B C :: The deque holds B and C.
@ +A B C .add~at~front | B C +D .add~at~back :: You can add on both sides. Nothing in the middle moves.
@ *A B C D .remove~at~front | A B C *D .remove~at~back :: You can also remove on both sides.

### How can the front be fast in an array?
In a normal array, adding at the front moves everything. A deque uses a **ring**: the end of the block is connected with its beginning.

@ .place 0 1 2 3 4 5 | . !B !C [] [] [] [] :: B is at place 0, so the front is 0. Now add A at the front. There is no place before 0.
@ .place 0 1 2 3 4 5 | . B C [] [] [] +A :: Go round to the other end: A gets place 5, and the front is now 5. Read from there and go round: A, B, C. The order is right, and nothing was moved.

### A task that needs both ends
Find the largest value in each window of 3 numbers in 4, 2, 1, 5.

@ .deque !4 !2 !1 .→ .largest +4 :: The deque keeps numbers that can still become the largest. They always fall from front to back, so the front is the answer.
@ .5~arrives .→ -4 -2 -1 +5 .→ .largest +5 :: 5 is larger and newer than all of them. While 5 is in the window, none of them can win. Remove them **at the back**. In other steps, numbers that are too old leave **at the front**.

### Where does it struggle?
- **The middle.** Inserting or deleting there is O(n). In Python even reading there is slow, because its deque is a chain of blocks.
- **The wrong end.** `pop()` and `popleft()` both work, so a mistake gives no error, only a wrong result.
- If the *most urgent* item must leave first, use a heap.

=== treemap
### What is it?
A sorted map stores keys with values, like a hash map. But it keeps the keys **in order**. So it can answer questions that a hash map cannot: What is the next key? What is the last one before this? What lies between these two? A sorted *set* is the same without values. In Java they are called `TreeMap` and `TreeSet`.

### See the questions
Prices are stored with their times.

@ .time 9:00 9:20 9:45 10:10 10:30 | .price 50 52 51 55 54 :: Five keys, in order.
@ .time 9:00 9:20 +9:45 10:10 10:30 | .10:00? _ _ 51 *_ _ :: **What was the price at 10:00?** No key is exactly 10:00. A hash map says "not found". The sorted map gives the largest key that is not later: 9:45, price 51. This is called **floor**.
@ .time 9:00 9:20 9:45 +10:10 10:30 | .10:00? _ _ _ 55 _ :: **When was the next change?** The smallest key that is not earlier is 10:10. This is called **ceiling**.
@ .time 9:00 !9:20 !9:45 !10:10 10:30 :: **Everything from 9:15 to 10:15?** Find the first key and walk on until a key is too large.

### How does it work inside?
The keys are in a balanced search tree. To find the floor of 10:00, walk down from the top.

@ *9:45 .→ *10:10 .→ .nothing .= +9:45 :: 9:45 is not later than 10:00, so it is a candidate. Remember it and go right, to look for something closer. 10:10 is too late: go left. There is nothing. The remembered key is the answer.

One walk from top to bottom is enough. For a million keys that is about 20 steps. Adding a key is the same walk, and the tree repairs its balance after it.

### Which one should you choose?
- **Only exact keys?** Hash map: O(1), and usually 5 to 10 times faster.
- **Next, previous, range, smallest, and the data changes?** Sorted map: O(log n).
- **The same questions, but the data never changes?** A sorted array with binary search: less memory, and faster.

### Where does it struggle?
- Each step goes to another place in memory, so it is slower than its number of steps suggests.
- All keys must be comparable with each other, always in the same way.
- **Python has no sorted map** in its standard library. People use a sorted list with `bisect`, or the package `sortedcontainers`.

=== bitset
### What is it?
A bitset is a set of **small whole numbers**. It is one long row of bits, and each possible number has its own bit. If the bit is 1, the number is in the set. If it is 0, it is not.

### See it with real numbers
Which of the users 0 to 7 were here on Monday?

@ .user 0 1 2 3 4 5 6 7 | .Monday 0 !1 0 !1 !1 0 0 0 :: Users 1, 3 and 4 were here. The number is not stored. Its **position** is the information.
@ .user 0 1 2 3 4 5 6 7 | .Monday 0 1 0 1 *1 0 0 0 :: Was user 4 here? Look at bit 4: yes. There is no hash and no search.

### The great strength: comparing groups
@ .Monday 0 !1 0 !1 !1 0 0 0 | .Tuesday 0 0 0 !1 !1 0 !1 0 | .both 0 0 0 +1 +1 0 0 0 :: Who came on **both** days? The operation AND gives 1 where both bits are 1. A processor does this for 64 users with one instruction.
@ .Monday 0 !1 0 !1 !1 0 0 0 | .Tuesday 0 0 0 !1 !1 0 !1 0 | .any~day 0 +1 0 +1 +1 0 +1 0 :: Who came on **at least one** day? The operation OR.

### How is it stored?
The bits are packed into words of 64. Where is user 200?

@ .200~/~64 .= !3 | .200~%~64 .= !8 :: Word 3, bit 8. Two very cheap operations.

### How much memory does it need?
One bit for each **possible** number. For 100 million users that is 12.5 MB, if 5 of them came or all of them. A hash set with 50 million users would need gigabytes.

### Where does it struggle?
- **Large numbers with big gaps.** For the two numbers 7 and 4 billion, a simple bitset needs 512 MB. Compressed versions (Roaring bitmaps) solve this.
- **Only whole numbers.** For names, give each name a number first, or use a hash set.
- **Several threads:** 64 numbers share one word, so two threads can delete each other's change. Use atomic operations.

=== itree
### What is it?
An interval tree stores **ranges**, such as meetings with a start and an end. It quickly finds all ranges that overlap a given one, without looking at every range.

### First: when do two ranges overlap?
@ .A !8 !9 !10 !11 _ _ | .B _ _ *10 *11 *12 *13 :: A goes from 8 to 11, and B from 10 to 13. They share 10 and 11. The rule is: **A starts before B ends, and B starts before A ends.** This one line covers all cases.

### Why is sorting not enough?
Sort meetings by start. "What overlaps 14:00?" You find easily what *starts* around 14:00. But a meeting that started at 8:00 and lasts until 18:00 is far away in the list. You would have to check everything that started earlier.

### The idea: one more number
Build a search tree by start. Each node also stores the **largest end** of everything below it, including itself.

@ _ _ !6-7 _ _ | _ !3-9 _ _ !12-13 | 1-4 _ _ 10-14 _ :: Five ranges, sorted by start from left to right.
@ _ _ *14 _ _ | _ *9 _ _ *14 | *4 _ _ *14 _ :: The largest end below each node. On the left side everything has ended by 9.

### See a search
What overlaps 10 to 11?

@ .top~6-7 .→ .largest~end~14 .→ .look :: 6-7 itself ends too early. But something below ends at 14, so continue on both sides.
@ .left~side .→ .largest~end *9 .→ -skip~all :: On the left side, the latest end is 9. We ask for 10. So **nothing** there can overlap. The whole side is skipped with one look.
@ .right~side .→ -12-13 .→ +10-14 :: 12-13 starts too late, and so would everything to its right. To its left is 10-14, which overlaps. The answer is 10-14.

### Why is it fast?
One number decides about a whole subtree. To find out *if* there is an overlap, one walk from top to bottom is enough: about 20 steps for a million ranges. Each further result costs a few more steps.

### Where does it struggle?
- **Some very long ranges** make the largest end useless, because almost every subtree contains one.
- **You may not need it.** If ranges never overlap each other (one meeting room), a sorted map is enough. If all ranges are known and you need one answer, sort them and walk through once.
- Decide if ranges that only touch, 9-10 and 10-11, count as overlap. This is the most common bug.

=== spatial
### What is it?
A spatial index finds things **near a place** on a map, without checking everything on the map. The basic idea is always the same: cut the map into cells, and look only into the few cells around you.

### Why does normal sorting fail?
You can sort shops by how far *north* they are. But two shops with the same latitude can be in Paris and in Canada. Sorting works in one direction, and a map has two.

### See the grid
Each cell is 1 km wide. The number tells how many taxis are in it. You stand in the yellow cell and look for taxis within 1 km.

@ 3 0 2 1 4 | 1 !2 !0 !3 0 | 5 !1 *2 !1 2 | 0 !4 !1 !0 3 | 2 1 0 6 1 :: Nobody within 1 km can be outside the 3 x 3 blue cells, because every other cell is more than 1 km away. So check only 2 + 0 + 3 + 1 + 2 + 1 + 4 + 1 + 0 = **14 taxis** and not all 45.
@ .14~candidates .→ .measure~the~distance .→ +9~within~1~km :: The cells give *candidates*. A taxi in the corner of a neighbour cell can be 2 km away. So always calculate the real distance at the end.

### What if some places are crowded?
@ .sea !1~cell | .village !4~cells | .city~centre !4~→~16~→~64~cells :: A **quadtree** starts with one large square. When a square holds too many points, it is cut into four. So the sea stays one large square, and the city centre gets many tiny ones.

### How does a normal database do it?
@ .Paris .→ +u09tv | .1~km~east .→ +u09ty | .London .→ *gcpvj :: A **geohash** gives each cell a short text. Cells that are close often have the same beginning, so a normal sorted index can search for "starts with u09t". The trap: just north of this part of Paris, the code is `u09wj`, so even the fourth letter changes, although the two places can be a few metres apart. So always search the neighbour cells too.

### Why is it fast?
The work depends on how many things are near you, and not on how many are on the whole map. With 9,000 taxis in 900 cells, you check about 90 and not 9,000.

### Where does it struggle?
- **Crowded cells.** At a concert, one cell can contain 50,000 phones.
- **The size of the cells.** Too large: many candidates. Too small: many cells to visit. Take about the size of your usual search radius.
- **The earth is round.** A degree of longitude is 111 km at the equator, but only about 73 km in Paris.
