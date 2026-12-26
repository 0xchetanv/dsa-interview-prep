=== trees
### What is it?
A binary tree is made of nodes. Each node has a value and at most two *children*, one on the left and one on the right. In a binary **search** tree there is one more rule: everything on the left of a node is smaller, and everything on the right is larger.

### See it work
@ _ _ *50 _ _ | _ 25 _ 75 _ | 10 _ 30 _ 90 :: Look at 50. All numbers on the left (10, 25, 30) are smaller. All on the right (75, 90) are larger. The same is true for 25 and for 75.
@ .find~30 .→ *50 .→ *25 .→ +30 :: 30 is smaller than 50: go left. 30 is larger than 25: go right. Found after 3 comparisons. We never looked at 75 or 90.
@ .add~60 .→ *50 .→ *75 .→ +60 :: 60 is larger than 50, and smaller than 75. The left place of 75 is empty, so 60 goes there. No other node moves.

A sorted array finds values equally fast, but adding 60 would move other items. A linked list adds easily, but cannot search. The tree does both.

### Why is it fast?
Each comparison removes one side. If both sides have about the same size, a million values need only about 20 comparisons.

### Reading it in order
Visit the left side, then the node, then the right side, and do the same inside each side. The values come out sorted: 10, 25, 30, 50, 75, 90. So a tree also answers "what comes next after 30?" and "everything from 20 to 60".

### Where does it struggle?
@ 10 .→ 25 .→ 30 .→ 50 .→ 75 .→ 90 :: Insert the same values in sorted order. Each one is larger than all before, so each goes to the right. The tree is now a list, and a search looks at every node: O(n).

A plain tree gives no protection against this. *Balanced* trees do, and libraries always use those.

=== balanced
### What is it?
A balanced tree is a binary search tree that **repairs its own shape** after each insert and delete. No side can become much longer than the other. So a search is fast in every case, not only when you are lucky.

### See the problem and the repair
@ 10 .→ 20 .→ *30 :: Insert 10, 20 and 30 in this order. Each goes to the right of the one before. Three levels for three values.
@ _ +20 _ | 10 _ 30 :: **Rotate.** 20 moves up, and 10 moves down to its left. Two levels. Is it still a search tree? 10 is smaller than 20 and stands on its left. 30 is larger and stands on its right. Yes.

A rotation changes only a few links, whatever the size of the tree. The order from left to right is the same before and after: 10, 20, 30.

### When does it repair?
There are two well-known rules.

- **AVL tree:** each node knows the height of its two sides. If they differ by 2, rotate.
- **Red-black tree:** each node has a colour, red or black, with rules about them. The longest way down can then be at most twice as long as the shortest. This is less strict, so it needs fewer repairs.

### Why is it fast?
With 1 million values, an AVL tree has at most 28 levels, and usually about 20. An insert walks down, adds the value, and walks back up to check the heights. All of this is O(log n), **guaranteed**. In our test, 10,000 values in sorted order gave an AVL tree with 14 levels. The plain tree had 10,000.

### Where does it struggle?
- The code is long, and deleting is the hardest part. In real work, use the library: `TreeMap` in Java, `std::map` in C++.
- Each step goes to another place in memory. For large data, a B-tree with many values in one node is faster.
- If you never need the order, a hash table is faster.

=== skiplist
### What is it?
A skip list is a sorted linked list with **extra levels on top**. The bottom level has all items. Each higher level has only some of them, and so it lets you jump over many items at once.

### See a search
Find 17.

@ .level~2 !head _ _ *9 _ _ _ .end | .level~1 head _ _ 9 _ 17 _ .end | .level~0 head 3 6 9 12 17 19 .end :: Start at the top. The next item is 9, which is smaller than 17. Go there. This jumped over 3 and 6.
@ .level~2 head _ _ !9 _ _ _ *end | .level~1 head _ _ !9 _ 17 _ .end | .level~0 head 3 6 9 12 17 19 .end :: On level 2 the list ends now. Go **down** one level and stay at 9.
@ .level~1 head _ _ !9 _ *17 _ .end | .level~0 head 3 6 !9 !12 +17 19 .end :: On level 1 the next item is 17. It is not *smaller* than 17, so go down again. On level 0, move to 12. The next one is 17. Found.

### How does an item get its height?
By chance. A new item is always on level 0. Then throw a coin: with heads it goes one level higher, and you throw again. So about half of the items reach level 1, a quarter level 2, and so on. Nobody plans the levels, and nothing must be repaired later.

### Why is it fast?
With a million items there are about 20 levels. On each level you usually move only one or two steps. So a search needs a few dozen steps and not half a million. A new item changes only a few links next to it.

### Where does it struggle?
- It is fast *on average*. A very unlucky series of coins could make it slow, but with many items this practically never happens.
- Like all linked structures, it jumps around in memory.
- Its strength is simplicity. It is easier to write than a balanced tree, and many threads can use it at the same time more easily.

=== heaps
### What is it?
A heap always knows its **smallest** item (or its largest, if you build it that way). You can add items at any time, and take out the smallest at any time. It does not keep everything sorted. It does only the work that is needed for this one question.

### The rule
@ _ _ _ *2 _ _ _ | _ 4 _ _ _ 3 _ | 7 _ 9 _ 5 _ _ :: A tree in which every parent is not larger than its children. So the smallest must be at the top. But 4 and 3 are next to each other in no special order. That is allowed.
@ 2 4 3 7 9 5 :: The same tree in an array, level by level. No links are needed. The children of position i are at 2i + 1 and 2i + 2. For position 1 (value 4), these are positions 3 and 4: values 7 and 9.

### Add an item
@ 2 4 3 7 9 5 *1 :: Add 1 at the end. Its parent is 3 (position 2). 1 is smaller, so swap them.
@ 2 4 *1 7 9 5 3 | +1 4 2 7 9 5 3 :: Its new parent is 2. Swap again. Now 1 is at the top.

### Take out the smallest
Take the top item away. Move the **last** item to the top, so there is no gap. Then let it sink: swap it with its *smaller* child until both children are not smaller.

### Why is it fast?
An item moves only up or down one path, and never across the tree. A heap with a million items has 20 levels, so an add or a take needs at most about 20 to 40 comparisons: O(log n). *Looking* at the smallest is one step.

### Where does it struggle?
- **Finding any other item** means looking at everything. A heap knows only its top.
- **It is not sorted.** If you print the array, the order looks random after the first item.
- A classic surprise: to keep the 10 **largest** items, use a heap with the **smallest** on top. The top is the weakest of your ten, and it is the one a new item must beat.

=== tries
### What is it?
A trie (say "try") stores words as **paths of letters**. Words that begin with the same letters share the beginning of the path. The word itself is not stored in one place. It is the way from the top to a node.

### See it grow
Add the words car, card and cat.

@ .top .→ c .→ a .→ +r :: Add "car": three new nodes. The node r gets a mark: **a word ends here**.
@ .top .→ c .→ a .→ +r .→ +d :: Add "card": c, a and r exist already. Only d is new.
@ .top .→ c .→ a .→ +r .→ +d | _ _ _ _ _ .→ +t _ _ :: Add "cat": c and a exist. t is a second way out of a.

### Ask questions
- **Is "ca" a word?** Follow c, a. The node exists but has no mark. So: no, it is only a beginning.
- **Is "cow" a word?** Follow c. There is no o. Stop after two letters.
- **Which words start with "car"?** Follow c, a, r. Everything below this node is an answer: car, card.

### Why is it fast?
The number of steps is the number of letters you ask for. It does not matter if the trie has 100 words or 10 million. A hash table also finds a complete word quickly. But it cannot answer the third question without looking at all words, because "car" and "card" are stored in unrelated places.

### Where does it struggle?
**Memory.** If each node has an array for 26 possible letters, most places are empty, and one letter can cost 200 bytes. Real systems join chains with only one child into one node (a *radix tree*). For a list that never changes, a sorted array with binary search is often enough: words with the same beginning stand next to each other there too.

=== btrees
### What is it?
A B-tree is a search tree in which each node holds **many keys**, often hundreds. So the tree is very wide and only 3 or 4 levels high. It is made for data on a disk, and it is the structure behind almost every database index.

### Why many keys in one node?
A disk never gives you one number. It always gives a whole block, called a *page*, of 4 to 16 KB. Fetching the page is slow. Reading what is inside is almost free. So fill the page with as many keys as possible, and each slow step then removes much more than half.

### See a search
@ _ *100 *200 *300 _ | .<100 .100-199 .200-299 .300+ :: One page with the keys 100, 200 and 300. They divide the world into **four** parts. Find 230: it is between 200 and 300, so go to the third part.
@ _ *220 *260 _ | .200-219 !220-259 .260-299 :: The next page divides 200 to 299 again. 230 is between 220 and 260.
@ 220 225 +230 241 255 :: The last level, a *leaf*. Here is 230, with the address of the row. Three pages were read.

With 500 keys per page, three levels reach 125 million keys.

### What if a page is full?
@ 10 20 30 40 *50 .too~full :: Suppose a page holds 4 keys, and 50 must go in.
@ _ +30 _ | 10 20 _ 40 50 :: **Split it in two.** The middle key 30 moves up to the parent. If the parent is full too, it is split in the same way. If the top page splits, the tree gets one level higher. This is why all leaves are always at the same depth.

### Where does it struggle?
- **Writes in random order.** Each new key may belong to a different page. So one small key makes the database read and write a whole page. If you have mostly writes, an LSM tree may be better.
- **Pages are not completely full.** With random inserts they are about 69% full.

=== lsm
### What is it?
An LSM tree is a way to store data on disk that makes **writing very fast**. It never changes old files. New data is collected in memory, and from time to time written to disk as a new, sorted file.

### See it work
The memory has room for 2 entries.

@ .memory !a=1 !b=1 :: Two writes. They are only in memory (and in a small log, so that a crash loses nothing). The disk was not searched.
@ .memory [] [] | .file~1 +a=1 +b=1 :: The memory is full. Write it as one sorted file, from start to end. This is the fastest way to use a disk.
@ .memory !a=2 !c=1 | .file~1 -a=1 b=1 :: Now a gets the new value 2. The old value in file 1 is **not touched**. There are now two versions of a.
@ .memory [] [] | .file~2 +a=2 +c=1 | .file~1 -a=1 b=1 :: The memory is full again, and is written as file 2.

### How do you read?
Look in memory first, then in the newest file, then in the older ones. **The first hit is the right one**, because it is the newest. For a, file 2 says 2, and you stop. The old 1 is never seen.

### Clean up
@ .file~2 a=2 c=1 | .file~1 -a=1 b=1 .→ +a=2 +b=1 +c=1 :: In the background, files are merged into one. Only the newest version of each key stays. This is called *compaction*.

Deleting is also a write: a mark that says "this key is gone". It must stay until all older files with this key are merged.

### Why is it fast, and what is the price?
Writes only add at the end, in large pieces. But a read may have to look in several files. Small filters in memory (Bloom filters) help to skip most of them. And each entry is written again in every merge, often 10 times or more in total. If the merging is too slow for the new data, the number of files grows and everything becomes slow.

=== ranges
### What is it?
A segment tree answers questions about a **range**, such as "what is the sum from position 2 to 6?", while the numbers **keep changing**. It stores the answers for blocks of different sizes, and combines a few of them for each question.

### See it with real numbers
@ .numbers 5 3 7 1 4 2 6 8 | .pairs !8 _ !8 _ !6 _ !14 | .fours !16 _ _ _ !20 | .all !36 :: Each number in a higher row is the sum of two below it: 5 + 3 = 8, 7 + 1 = 8, 8 + 8 = 16, and so on.
@ .numbers 5 *3 7 1 4 2 *6 8 | .pairs 8 _ *8 _ *6 _ 14 | .fours 16 _ _ _ 20 | .all 36 :: **Question: the sum from position 1 to 6.** Do not add six numbers. Take 3, the pair 8, the pair 6, and the number 6: 3 + 8 + 6 + 6 = **23**. Four blocks were enough.
@ .numbers 5 3 *9 1 4 2 6 8 | .pairs 8 _ *10 _ 6 _ 14 | .fours *18 _ _ _ 20 | .all *38 :: **A change: the 7 becomes 9.** Only the blocks that contain this position must change: 10, 18 and 38. All others stay right.

### Why is it fast?
The block sizes double from row to row. So with a million numbers there are only about 20 rows. A change touches one block per row: 20 steps. A question needs at most two blocks per row: about 40. A plain array changes a number in one step, but needs up to a million steps for a question. Prefix sums are the opposite. The segment tree is good at both.

### What else can it do?
The same tree works for minimum, maximum, and any operation where you may group as you like. It can also change a whole range at once: it leaves a note at the large block ("add 5 to everything here") and passes the note on only when someone looks inside. This is called *lazy propagation*.

### Where does it struggle?
It is more code than the alternatives. If the data never changes, use prefix sums. If you need only sums, a Fenwick tree is much shorter.

=== fenwick
### What is it?
A Fenwick tree keeps **running totals that you can change quickly**. It does the same as a segment tree for sums, but with one single array and about ten lines of code.

### Which numbers does each cell hold?
@ .number 3 2 5 1 4 6 2 7 | .position 1 2 3 4 5 6 7 8 | .cell !3 !5 !5 !11 !4 !10 !2 !30 | .covers .1 .1-2 .3 .1-4 .5 .5-6 .7 .1-8 :: Each cell holds the sum of a block that **ends at its own position**. Cell 4 holds positions 1 to 4: 3 + 2 + 5 + 1 = 11. Cell 6 holds positions 5 and 6: 4 + 6 = 10. Cell 7 holds only itself.

How long is the block? Write the position in binary and look at the **lowest 1**. 6 is 110: the lowest 1 stands for 2, so the block has length 2. 4 is 100: length 4. 7 is 111: length 1.

### Read a total
@ .total~of~the~first~7 .→ *2 .→ *10 .→ *11 .= +23 :: Start at cell 7: 2. This covers position 7. Remove the lowest 1 from 7 (111): 6 (110). Cell 6 has 10 and covers 5 to 6. Remove again: 4 (100). Cell 4 has 11 and covers 1 to 4. Remove again: 0, finished. 2 + 10 + 11 = 23.

### Change a number
@ .add~10~at~3 .→ *15 .→ *21 .→ *40 :: Now go the other way: **add** the lowest 1. Position 3 (011): cell 3 becomes 15. 3 + 1 = 4: cell 4 becomes 21. 4 + 4 = 8: cell 8 becomes 40. Then 16 is past the end. Only cells that contain position 3 were changed.

### Why is it fast?
Each step removes or moves one binary digit. A million positions have 20 digits. So reading and changing need at most 20 steps.

### Where does it struggle?
It gives the total *from the beginning*. For a range in the middle, subtract two totals. This works for sums, but not for a minimum, because you cannot subtract a minimum. Positions must start at 1: position 0 has no 1 in binary, and the loop would never end.

=== sparse
### What is it?
A sparse table answers "what is the **minimum** (or maximum) of this range?" with only **two reads**. You prepare it once. After that the data may not change.

### Prepare the table
@ .size~1 5 2 8 1 9 3 7 4 :: The numbers themselves.
@ .size~2 !2 !2 !1 !1 !3 !3 !4 :: The smallest of each two neighbours: min(5, 2) = 2, min(2, 8) = 2, min(8, 1) = 1, and so on.
@ .size~4 !1 !1 !1 !1 !3 :: The smallest of four neighbours. You do not look at four numbers: take two blocks of size 2. For the first: min(2, 1) = 1.

The sizes double: 1, 2, 4, 8. For a million numbers there are only 20 rows.

### Ask a question
What is the minimum from position 1 to 6? These are 6 numbers.

@ 5 *2 *8 *1 *9 3 7 4 .→ *1 :: The largest block that fits has size 4. Take the one that **starts** at position 1. Its minimum is 1.
@ 5 2 8 !1 !9 !3 !7 4 .→ !1 :: Take the one that **ends** at position 6. It starts at 3. Its minimum is 1.
@ .min(1,~1) .= +1 :: The two blocks cover the whole range. Positions 3 and 4 were counted twice. For a minimum this does not matter.

### Why is it fast?
Two blocks always cover the range, for 6 numbers and for 6 million. A segment tree would need about 40 steps for a million numbers.

### Where does it struggle?
- **One change can break thousands of blocks.** If the data changes, use a segment tree.
- **It does not work for sums in this way**, because the overlap would be counted twice.
- It needs about 20 times the memory of a million numbers.

=== graphs
### What is it?
A graph is a set of things and the **connections** between them. The things are called *nodes*, the connections *edges*. Cities and roads, people and friendships, web pages and links, tasks and "must come first" are all graphs.

### Two ways to store it
There are four people: A, B, C, D. A knows B and C. B knows C. C knows D.

@ .A~→ !B !C | .B~→ !A !C | .C~→ !A !B !D | .D~→ !C :: **Adjacency list.** For each person, a list of the people they know. Each friendship appears twice, once on each side. Memory is used only for friendships that exist.
@ . .A .B .C .D | .A 0 !1 !1 0 | .B !1 0 !1 0 | .C !1 !1 0 !1 | .D 0 0 !1 0 :: **Adjacency matrix.** One cell for each possible pair: 1 means "they know each other". Half of the cells here are 0. In a large network, almost all are.

### Which one is better?

| Question | List | Matrix |
|---|---|---|
| Who does C know? | Read 3 entries | Read a whole row |
| Do A and D know each other? | Search in a short list | One look |
| Memory for a million people with 100 friends each | 100 million entries | 1,000 billion cells |

Real networks are nearly always *sparse*: few connections compared with all possible ones. So the list is the normal choice.

### The most important skill: seeing the graph
Many problems do not look like a graph. "What is the fewest number of moves to solve this puzzle?" Each **position of the puzzle** is a node, and each legal move is an edge. Now the question is "what is the shortest path?", and known algorithms solve it. Always say these two sentences first: "A node is ..." and "There is an edge when ...".

### Where do people go wrong?
They forget that a graph can have **circles**. Without a mark "already visited", a program walks in circles for ever. And the state is sometimes more than the place: with "at most 2 stops", a node is the city *together with* the number of stops used.

=== bfs
### What is it?
Breadth-first search visits everything that can be reached from a start, **the nearest things first**. First all things that are 1 step away, then all that are 2 steps away, and so on. So it finds the way with the *fewest steps*.

### See it work
A is connected to B and C. B is connected to D. C is connected to D and E. E is connected to F.

@ .queue *A | .distance A~0 :: Put the start in a *queue* (a line where the first one in is the first one out). Its distance is 0.
@ .queue !B !C | .distance A~0 +B~1 +C~1 :: Take A out. Its neighbours B and C are new: distance 1. Put them in the queue.
@ .queue !C !D | .distance A~0 B~1 C~1 +D~2 :: Take B out. D is new: distance 2. A is known already, so skip it.
@ .queue !D !E | .distance A~0 B~1 C~1 D~2 +E~2 :: Take C out. D is known already. E is new: distance 2.
@ .queue !F | .distance A~0 B~1 C~1 D~2 E~2 +F~3 :: Take D out: nothing new. Take E out: F has distance 3.

### Why is the first way always the shortest?
The queue keeps the order. Everything with distance 1 comes out before anything with distance 2. So when a node is seen for the first time, no shorter way can exist. If there were one, the node would have been found from an *earlier* node.

### Why is it fast?
Each node goes into the queue once, and each edge is looked at once from each side. So the work is O(nodes + edges).

### Where does it struggle?
- **Different costs.** "Fewest steps" is not "cheapest". If the steps have different costs, use Dijkstra.
- **Memory.** The queue can hold a whole ring of nodes. In a large social network that can be millions after 3 steps.
- A common mistake: mark a node when you **put it in** the queue, not when you take it out. If not, the same node goes in many times.

=== dfs
### What is it?
Depth-first search goes **as deep as it can** along one path. When it cannot continue, it goes back to the last place with an open way and tries that. It visits everything that can be reached, but not in the order of distance.

### See it work
A is connected to B and C. B is connected to D. C is connected to E.

@ *A .→ !B .→ !D :: From A go to B, from B to D. We do **not** look at C yet, although it is next to A.
@ *A .→ !B .→ -D :: D has nothing new. Go back to B. B has nothing new. Go back to A.
@ *A .→ !C .→ !E :: A still has C. Go there, and then to E.
@ -A -B -C -D -E :: Go back all the way. Everything was visited once, in the order A, B, D, C, E.

"Going back" needs a memory of the path. A recursive function has it for free: each call remembers where it was.

### What is it good for?
DFS has two special moments for each node: when it **enters**, and when it **leaves** after everything below is finished. Many algorithms use the second one.

- **Is there a circle?** If you meet a node that is still on your current path, you walked in a circle.
- **In which order must tasks be done?** Write down each task when you leave it, and turn the list around.
- **How large is this folder?** Add up all subfolders first, then return the total to the parent.

### Why is it fast?
Each node is entered once and each edge is looked at once from each side: O(nodes + edges), like BFS. The memory is the length of the current path.

### Where does it struggle?
- **It does not find the shortest way.** It takes the first way it finds, which can be very long.
- **Deep recursion can crash.** A path with 100,000 nodes means 100,000 calls inside each other. Python stops at about 1,000. Use your own stack for large inputs.

=== topo
### What is it?
Topological sort puts tasks in an order in which **everything comes after the things it needs**. The input is a list of rules such as "A before C".

### See it work
Rules: A before C, B before C, C before D, B before E.

@ .task A B C D E | .waits~for +0 +0 *2 1 1 :: Count for each task how many others it waits for. C waits for A and B: 2.
@ .ready !A !B | .order _ :: Tasks with 0 are ready. There may be more than one.
@ .task -A B C D E | .waits~for -0 0 *1 1 1 | .order +A :: Do A. C waited for A, so its number falls from 2 to 1.
@ .task -A -B C D E | .waits~for -0 -0 *0 1 *0 | .order +A +B :: Do B. C falls to 0 and E falls to 0. Both are ready now.
@ .order +A +B +C +E +D :: Do C: D falls to 0. Do E. Do D. Every rule is respected.

A, B, E, C, D would also be right. There is often more than one good order.

### What if there is a circle?
Suppose D must also come before A. Then A waits for D, D waits for C, and C waits for A. Only B can start. After B and E nothing has the number 0, although tasks are left. **If the order contains fewer tasks than there are, a circle exists.** This is how a tool finds "circular dependencies".

### Why is it fast?
Each task is done once, and each rule lowers one number once: O(tasks + rules).

### Where does it struggle?
The rules must have a direction. If only "A and B are connected" is known, there is no before and after. And if you need the *shortest total time* with several workers, the order alone is not enough: that is a planning problem, and it is much harder.

=== scc
### What is it?
In a network with **one-way** connections, a strongly connected component is a group in which you can go from each member to each other member **and back**. The algorithm finds all these groups in one walk.

### See the groups
The arrows are 0→1, 1→2, 2→0, 2→3, 3→4 and 4→3.

@ !0 .→ !1 .→ !2 .→ .back~to~0 :: From 0 you reach 1 and 2, and from 2 you come back to 0. So 0, 1 and 2 can all reach each other: one group.
@ !2 .→ *3 .→ *4 .→ .back~to~3 :: From 2 you can go on to 3. But no arrow leads back from 3 or 4 to the first group. So 3 and 4 are their own group.
@ !{0,1,2} .→ *{3,4} :: Draw each group as one node. What remains has no circle.

### How does the program find them?
It makes a DFS and gives each node a number in the order of visiting. For each node it also remembers: **what is the smallest number that I can get back to?**

- Node 2 can get back to number 0. So 2 belongs to something that started earlier.
- Node 4 can get back only to 3. Node 3 can get back only to itself. So 3 is the *first* node of a group, and everything visited after it that is still open (3 and 4) is the group.

This is Tarjan's algorithm. It visits every node and arrow once: O(nodes + arrows).

### What is it good for?
After grouping, a confusing network becomes a simple one without circles, and tools like topological sort work again. Typical questions: Which services depend on each other in a circle? Which accounts send money around in a ring?

### Where does it struggle?
A group is broken or created by a *single* arrow. If the network changes all the time, you must run it again. And if connections go in both directions anyway, you do not need this: BFS or union-find is enough.

=== paths
### What is it?
Dijkstra's algorithm finds the **cheapest** way from one place to all others, when each road has its own cost. No cost may be negative.

### See it work
Roads: A→B costs 4, A→C costs 1, C→B costs 2, B→D costs 1.

@ .cost *A~0 B~? C~? D~? :: We are at A. It costs 0. Nothing else is known.
@ .cost +A~0 !B~4 !C~1 D~? :: Look at the roads from A: B for 4, C for 1. These are only *offers*. They may get better.
@ .cost +A~0 *B~3 +C~1 D~? :: Take the **cheapest open** place: C with 1. From C, B costs 1 + 2 = 3. That is better than 4, so write 3.
@ .cost +A~0 +B~3 +C~1 *D~4 :: Take the next cheapest: B with 3. From B, D costs 3 + 1 = 4.
@ .cost +A~0 +B~3 +C~1 +D~4 :: Take D. Finished. The direct road to B (4) was not the cheapest way.

### Why is a place final when we take it?
When we took C with cost 1, the only other offer was B with 4. Any other way to C would first have to pass through such an open place, and that already costs 4 or more. The rest of the way cannot make it cheaper. So 1 is final. The same is true every time.

### Why is it fast?
A heap gives the cheapest open place in O(log n). Each road is looked at once. A network with a million roads needs about a second or less in a fast language.

### Where does it struggle?
- **Negative costs.** If a later road could *lower* the total, the reason above is wrong. Dijkstra then gives a wrong answer without any warning. Use Bellman-Ford.
- **One far goal.** It spreads in all directions. With an estimate of the distance, A* looks at fewer places.
- **All costs equal.** Then BFS gives the same answer and is simpler.

=== astar
### What is it?
A* (say "A star") finds the shortest way to **one goal**. It works like Dijkstra, but it also uses an **estimate** of how far the goal still is. So it looks in the right direction first.

### See the difference
S is the start and G the goal. Each step costs 1.

@ 2 1 2 3 _ | 1 *S 1 2 G | 2 1 2 3 _ :: **Dijkstra** looks only at the steps so far. It opens all fields with 1, then all with 2, also those on the left, away from the goal.
@ -7 5 5 5 _ | -5 *S !3 !3 +G | -7 5 5 5 _ :: **A\*** adds the estimate: steps so far + steps that remain at least. The fields towards G have a total of 3. The field on the left has 1 + 4 = 5. A* follows the 3s and never opens the others.

### What is a good estimate?
On a grid where you move up, down, left and right, use the difference in columns plus the difference in rows. Walls can make the real way longer, but never shorter. This is the rule: **the estimate must never be larger than the real cost**. Then the first way that reaches the goal is the shortest.

### Why does this rule matter?
Suppose the estimate says "at least 10 more" for a field that really needs only 2. A* would put this field at the end of the line, and might reach the goal by a worse way first. With an estimate that is too low, it only does some extra work.

- Estimate always 0: A* is exactly Dijkstra.
- Estimate perfect: it walks straight to the goal.

### Where does it struggle?
- You need one known goal, and a way to estimate. In a network of friendships there is no "direction".
- If a large wall stands in the way, the estimate leads into a dead end, and A* must search almost as much as Dijkstra.
- It remembers all opened places. On huge maps the memory is the limit.

=== bellman
### What is it?
Bellman-Ford finds the cheapest way from one place to all others, **also when some costs are negative**. It is slower than Dijkstra, but it trusts nothing: it checks every road again and again until nothing gets better.

### See it work
Roads: A→B costs 4, A→C costs 5, C→B costs -3, B→D costs 2.

@ .cost *A~0 B~? C~? D~? :: Only the start is known.
@ .cost A~0 !B~4 !C~5 D~? :: Look at the roads one by one. A→B gives B = 4. A→C gives C = 5.
@ .cost A~0 +B~2 C~5 +D~4 :: C→B gives 5 - 3 = 2. This is better than 4! Then B→D gives 2 + 2 = 4. This was round 1.
@ .cost A~0 +B~2 +C~5 +D~4 :: In round 2 we look at all roads again. Nothing gets better, so we can stop.

Dijkstra would have taken B with cost 4 as final, because 4 is smaller than 5. It could not know that a negative road follows.

### How many rounds are needed?
A shortest way never visits a place twice, so with 4 places it has at most 3 roads. After round 1, all best ways with 1 road are right. After round 2, all with 2 roads. So with n places, **n - 1 rounds are always enough**.

### What if it still gets better after that?
Then there is a circle whose total cost is negative. You could go around it for ever and become cheaper each time. There is no answer, and the algorithm tells you so. This is useful: with currency rates, such a circle means free money.

### Where does it struggle?
It looks at every road in every round: n x roads. With 1,000 places and 10,000 roads that is up to 10 million steps, which is fine. With a million places it is too slow. If no cost is negative, use Dijkstra.

=== floyd
### What is it?
Floyd-Warshall calculates the cheapest way **between all pairs** of places. The whole algorithm is three loops and one comparison. The result is a table where each answer is one read.

### See it work
Roads: A→B costs 3, B→C costs 4, A→C costs 10, C→A costs 2.

@ . .A .B .C | .A 0 3 10 | .B ? 0 4 | .C 2 ? 0 :: The table with **direct** roads only. The row is the start, the column is the goal. "?" means: no direct road.
@ . .A .B .C | .A 0 3 10 | .B ? 0 4 | .C 2 +5 0 :: Allow stops at **A**. Now C→B is possible: C→A costs 2 and A→B costs 3, together 5.
@ . .A .B .C | .A 0 3 +7 | .B ? 0 4 | .C 2 5 0 :: Allow stops at **B** too. A→B→C costs 3 + 4 = 7, which is better than 10.
@ . .A .B .C | .A 0 3 7 | .B +6 0 4 | .C 2 5 0 :: Allow stops at **C** too. B→C→A costs 4 + 2 = 6. All stops are allowed now, so the table is final.

### Why is one comparison enough?
When the stop k is new, the best way from i to j has only two possibilities. Either it does not use k: then the old number is right. Or it uses k: then it is the best way from i to k plus the best way from k to j. Both of these are already in the table. Take the smaller one.

### What does it cost?
For each stop, look at each pair: n x n x n. For 100 places that is a million steps. For 500 it is 125 million, which is still fine. For 10,000 it is 1,000 billion: too much.

### Where does it struggle?
- The table needs n x n numbers, although you may need only a few of them.
- **The order of the loops matters.** The stop k must be the *outer* loop. With k inside, the result can be wrong, and it often looks right on small examples.

=== unionfind
### What is it?
Union-find keeps track of **groups that join together**. It does two things, both almost instantly: join two groups, and answer "are these two in the same group?"

### See it work
@ .item 0 1 2 3 4 | .parent 0 1 2 3 4 :: Each item has a *parent*. At the beginning each one is its own parent. So there are 5 groups.
@ .item 0 1 2 3 4 | .parent 0 *0 2 *2 4 :: Join 0 and 1: the parent of 1 is now 0. Join 2 and 3: the parent of 3 is now 2.
@ .item 0 1 2 3 4 | .parent 0 0 *0 2 4 :: Join 1 and 3. First find the **top** of each: 1 → 0, and 3 → 2. The tops are different, so point one at the other: the parent of 2 is now 0. One number was changed, and two groups became one.
@ .same~group? *3 .→ 2 .→ +0 | . *1 .→ +0 :: Are 3 and 1 together? 3 leads to 2 and then to 0. 1 leads to 0. The same top, so yes.

### Why is it so fast?
Two small tricks keep the ways to the top short.

- **Join the smaller group to the larger one.** An item gets one step further from the top only when its group at least doubles. So with a million items, never more than 20 steps.
- **Make a shortcut while you walk.** When 3 found its top 0, let it point closer to 0. The next question is faster.

With both, one operation takes a handful of steps, even for a billion items. In our test with 16,384 items in a chain, the average fell from 8,191 steps to 1.

### Where does it struggle?
- **It cannot split a group.** If a connection is removed, you must start again.
- **It does not know the way** between two items, only that one exists.
- It works for connections in both directions. For one-way connections you need another method.

=== mst
### What is it?
You have places, and possible connections with a price. A minimum spanning tree connects **all places for the lowest total price**. "Tree" means that there is no circle: a circle would contain one connection that you do not need.

### See Kruskal's method
Possible lines: A-B costs 1, B-C costs 2, A-C costs 3, C-D costs 4, B-D costs 5.

@ *AB~1 BC~2 AC~3 CD~4 BD~5 :: Sort by price. Take the cheapest, A-B. A and B were not connected, so it helps.
@ +AB~1 *BC~2 AC~3 CD~4 BD~5 :: Take B-C. C was not connected yet.
@ +AB~1 +BC~2 #AC~3 CD~4 BD~5 :: Next is A-C. But A and C are **already connected** through B. This line would close a circle. Skip it.
@ +AB~1 +BC~2 -AC~3 +CD~4 -BD~5 :: Take C-D. Now all four places are connected. Total: 1 + 2 + 4 = **7**.

How does the program know that A and C are already connected? With union-find, in almost one step.

### Why is it always the best?
Look at the moment when a line joins two groups. The two groups must be connected *somehow*, by one of the lines between them. We look at the lines from cheap to expensive, so this is the cheapest one between them. No other choice can be better. That is why this simple rule never has to be corrected.

**Prim's method** is the other way: start at one place and always add the cheapest line that leads to a new place. The total is the same.

### Where does it struggle?
- **It is not for shortest ways.** The way from A to another place inside the tree can be much longer than the direct line. The tree makes the *total* cheap, not each trip.
- **It breaks easily.** There is exactly one way between two places. If one line fails, the network falls into two parts. Real networks add extra lines for safety.

=== maxflow
### What is it?
A network has pipes, and each has a limit (its *capacity*). Maximum flow finds **how much can pass from a source to a target** at the same time. It also finds the bottleneck.

### See it, with the important trick
Workers A and B, jobs 1 and 2. A can do both jobs. B can do only job 1. Each worker does one job. Draw it as pipes with capacity 1: source → worker → job → target.

@ .source .→ A .→ 1 .→ .target :: Send one unit along the first way we find: **A does job 1**.
@ .source .→ B .→ 1 .full! :: Now B wants job 1, but it is taken. Job 2 is free, but B cannot do it. A simple method stops here, with one job done.
@ .source .→ *B .→ *1 .→ *A .→ *2 .→ .target :: **The trick: you may push back.** B takes job 1. This pushes A away from it. A can go to job 2. This is one new way through the network, and one part of it runs *backwards* over A → 1.
@ +B .→ +1 | +A .→ +2 :: Now both jobs are done. No new way exists, so this is the maximum.

### Why is the trick allowed?
Going backwards over a pipe does not mean that water flows up. It means: *send less through this pipe than before*, and use what is free now for another way. So an early bad choice is never final.

### How do you know that it is the maximum?
At the end, look which nodes can still be reached from the source. The full pipes that leave this area are the bottleneck, called the *minimum cut*. Everything must pass through them, and they are full. So more is impossible. Largest flow = smallest cut, always.

### Where does it struggle?
- It is slower than most graph algorithms. Thousands of nodes are fine. Many millions are hard.
- The difficult part is to see that a problem *is* a flow: who can do what, which seats, which time slots.
- If the connections have costs and not only limits, you need *minimum-cost flow*.
