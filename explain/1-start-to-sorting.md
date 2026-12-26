=== method
### What is it?
It is a fixed order of steps for a coding interview. Most people fail for one reason: they start to write code too early. They solve the wrong problem, or they get stuck and go silent. A fixed order prevents both.

### See it on a real question
The interviewer says: "Find two numbers in a list that add up to a target."

@ .Ask .→ !sorted? !duplicates? !how~long? :: **First, ask.** Is the list sorted? Can one number be used twice? How long is it? If it can have a million items, trying every pair is already too slow. You learned this before writing any code.
@ 2 *7 11 *2 .target~9 :: **Then make an example.** For the list 2, 7, 11, 2 and the target 9, the answer is 2 and 7. This list also has a second 2, so you must ask: is one pair enough?
@ -every~pair .→ -n~x~n~steps :: **Say the simple solution.** "I can check every pair. That is O(n^2)." You now have a correct answer, and something to improve.
@ .at~7 .→ .need~2 .→ +seen~before? :: **Look for repeated work.** For each number we search the whole list again for its partner. A hash table remembers the numbers we saw, so this search takes one step. The cost falls to O(n).
@ !agree .→ !code .→ !test .→ !trade-offs :: **Only now write code.** First the interviewer agrees with the plan. Then you code, run your example by hand, and speak about the costs.

### Why does it work?
The interviewer cannot see your thoughts. They can only judge what you say and write. Each step shows a different skill: understanding, analysis, design, coding, testing. If time runs out during the code, they have already seen the first three.

### Where do people go wrong?
They treat it as a script and rush through it. The questions must be real: each answer should be able to change your solution. At principal level you also ask *why* the problem exists and who will use the result.

=== complexity
### What is it?
Big-O describes how the work grows when the input grows. It does not tell you the time in seconds. It answers a different question: **if I get 10 times more data, how much more work is it?**

### See it on a small task
A list has n names. Task: find out if any name appears twice.

@ *Ana Ben Cho Dev | .compare~with !Ben !Cho !Dev :: **Way 1: compare every pair.** Ana is compared with 3 names, Ben with 2, Cho with 1. For 4 names that is 6 comparisons.
@ .n=4 .→ .6 | .n=100 .→ .4,950 | .n=10,000 .→ *49,995,000 :: **Now let the list grow.** The number of comparisons is n x (n - 1) / 2. For 100 times more names, the work is about 10,000 times larger. We write this as O(n^2).
@ .Ana .→ !seen~set | .n=10,000 .→ +10,000~checks :: **Way 2: remember names in a set.** Each name needs one check. For 100 times more names, the work is 100 times larger. This is O(n).

### Why do we drop the small parts?
The exact count was n^2 / 2 - n / 2. For n = 10,000 the first part is 50,000,000 and the second is 5,000. The second part does not matter. The "divided by 2" does not change how the work *grows*: double the input, and the work is still 4 times larger. So we keep only n^2.

### What are the common sizes?
For one million items, at about 100 million simple steps per second:

| Cost | Steps | Time |
|---|---|---|
| O(log n) | 20 | far below 1 ms |
| O(n) | 1 million | about 10 ms |
| O(n log n) | 20 million | about 0.2 seconds |
| O(n^2) | 1 million x 1 million | almost 3 hours |

### Where does it mislead?
Big-O hides the constant. Two O(n) programs can differ by 50 times, because one reads memory in order and the other jumps around. For small inputs, an O(n^2) method is often the fastest. Use Big-O to reject bad plans, then measure to choose between good ones.

=== arrays
### What is it?
An array stores items of the same size **directly next to each other in one block of memory**. Memory is like one very long street, and every byte has a house number, called its *address*. The array remembers only one thing: the address where the block starts. Everything else is calculated.

### How does it find an item so fast?
Take five numbers. Each number uses 4 bytes, and the block starts at address 1000.

@ .position 0 1 2 3 4 | .value 12 7 31 *5 20 | .address .1000 .1004 .1008 .1012 .1016 :: You want the item at position 3. The computer does not walk past items 0, 1 and 2. It calculates: 1000 + 3 x 4 = **1012**, and reads that address.

The calculation is one multiplication and one addition. It is the same for position 3 and for position 3,000,000. That is why reading by position is O(1). It is also why positions start at 0: the first item is 0 steps away from the start.

This works only because of two rules: the items have the same size, and there are no gaps. **Every strength and every weakness of arrays comes from these two rules.**

### Why is it slow to insert in the middle?
Put 99 at position 1. There may be no gaps, so there is no free place. You must make one.

@ 12 *7 *31 *5 *20 [] :: The four items after position 0 are in the way.
@ 12 [] !7 !31 !5 !20 :: Move each of them one place to the right. Start with the last one, or you would overwrite values.
@ 12 +99 7 31 5 20 :: Now write 99. One new item cost four moves.

With a million items, an insert at the front moves a million items. So it is O(n). Deleting is the same in the other direction: everything after the deleted item moves left to close the gap. At the **end** nothing is in the way, so adding or removing there is cheap.

### What if the block is full?
You cannot simply make the block longer, because the memory behind it may belong to something else. A *dynamic array* (`list` in Python, `ArrayList` in Java, `vector` in C++) solves this for you.

@ 12 7 31 5 .full! :: The block has 4 places and all are used. You add 20.
@ -12 -7 -31 -5 _ _ _ _ | !12 !7 !31 !5 +20 [] [] [] :: It gets a new block with **8** places, copies the 4 items, and adds 20. The next three adds need no copying.

Once in a while, an add is slow, because it copies everything. But the block doubles each time, so this happens less and less often. For a million adds, all copies together are fewer than two million. Shared over all adds, that is less than 2 copies each. We call this *amortized* O(1).

### How do you find a value?
This is a different question. "What is at position 3?" is one step. "Where is the value 31?" means looking at the items one by one: O(n). If the array is **sorted**, binary search needs only about 20 looks for a million items. If you ask this often, use a hash table.

### What does it cost?

| You want to | Steps | Why |
|---|---|---|
| Read or change position i | O(1) | The address is calculated |
| Add or remove at the end | O(1), amortized for adding | Nothing has to move |
| Insert or delete at the front or in the middle | O(n) | Everything behind it moves |
| Find a value, not sorted | O(n) | You must look at each item |
| Find a value, sorted | O(log n) | Half of the items drop out with each look |

### Why is it the first choice so often?
Reading memory is slow for a CPU, so it never fetches one number. It fetches 64 bytes at once: 16 of our numbers. When you read an array in order, 15 of 16 reads are already there. A structure with the items spread over memory does not get this help. This is why a plain array often beats "smarter" structures for small and medium sizes.

=== prefix
### What is it?
A prefix sum array stores **running totals**. Place i holds the sum of all items before position i. You calculate it once. After that, the sum of any range is one subtraction.

### See it with real numbers
A shop sold 3, 1, 4, 2 and 5 items on five days.

@ .sold 3 1 4 2 5 | .total !0 !3 !4 !8 !10 !15 :: Start with 0: before the first day nothing was sold. Then add one day each time: 0 + 3 = 3, 3 + 1 = 4, 4 + 4 = 8, and so on.
@ .sold 3 *1 *4 *2 5 | .total 0 *3 4 8 *10 15 :: Question: how many were sold on the three days with 1, 4 and 2? The total after them is 10. The total before them is 3.
@ .10 .− .3 .= +7 :: 10 - 3 = 7. Check: 1 + 4 + 2 = 7.

### Why does the subtraction work?
The total 10 contains *everything* from the start to the end of the range. That is the range itself, plus the days before it. The total 3 is exactly those days before it. Take them away, and only the range is left.

### Why is it fast?
Adding up the range each time costs one step per day. For 100,000 questions over a million days, that can be 100 billion steps. With totals you pay one million steps once, and then two reads per question.

### The same trick backwards
Now you want to *add* 5 to every day from 1 to 3, and do this for many ranges. Do not touch every day. Write only the change: +5 where the range starts, and -5 just after it ends. At the end, one running total turns these marks into the final values. This is a **difference array**.

@ .marks 0 !+5 0 0 !−5 | .running~total 0 +5 +5 +5 0 :: Two writes for a range of any length.

### Where does it struggle?
If one day changes, all totals after it are wrong and must be calculated again: O(n). If the data changes often, use a Fenwick tree or a segment tree. It also needs an operation that can be undone. You can subtract a sum, but you cannot "subtract" a maximum.

=== hashing
### What is it?
A hash table stores pairs of a **key** and a **value**, such as a name and a phone number, and finds the value for a key in about one step. It is `dict` in Python, `HashMap` in Java and `Map` in JavaScript.

### Where does the idea come from?
An array is very fast if you know the position. But your key is a name, not a position. A hash table calculates a position **from the key itself**.

### See it with real numbers
The table has 5 places, called *buckets*. A *hash function* turns any key into a number, and the same key always gives the same number. Suppose it gives these results:

@ .Ana .→ .hash~27 .→ .27~%~5 .= !2 :: 27 divided by 5 leaves the remainder 2. So Ana goes in bucket 2. The remainder is always from 0 to 4, so it always fits.
@ 0 1 2 3 4 | [] Ben *Ana [] [] :: Ben has hash 41, and 41 % 5 = 1. Later you ask for Ana. The table calculates 2 again, looks in bucket 2, and finds her. It never looked at Ben.
@ 0 1 2 3 4 | [] Ben !Ana [] [] | [] [] *Cho [] [] :: Cho has hash 32, and 32 % 5 = 2. Bucket 2 is used already. This is a **collision**. It is normal, and here the bucket simply keeps a small list.
@ .find~Cho .→ -Ana .→ +Cho :: To find Cho, go to bucket 2 and compare the *real keys*: Ana is not Cho, the next one is. That is why the table must store the key and not only the value.

### Why is it fast?
If there are about as many buckets as keys, and the hash function spreads the keys well, each bucket holds only about one key. So you compare one or two keys, for a hundred keys or for a hundred million. When the table gets too full, it moves everything to a table twice as large. That is slow once, but rare, so the average stays O(1).

### Where does it struggle?
- **Order is lost.** Ana and Anb land in unrelated places. You cannot ask for "all names from A to C" or for the smallest key.
- **The worst case is O(n).** If all keys land in one bucket, you search a long list. Attackers can cause this on purpose, so real tables use a secret random start value for the hash.
- **A key must not change** while it is in the table. Its position was calculated from the old value, so you would never find it again.

=== twoptr
### What is it?
You use **two positions** in the data and move them by a clear rule. Each move makes it certain that some answers can never be right, so you skip them without checking.

### See it with real numbers
The list is sorted. Find two numbers that add up to 14.

@ *1 3 4 6 8 *11 | .left _ _ _ _ .right :: Start at both ends: 1 + 11 = 12. This is too small.
@ -1 *3 4 6 8 *11 :: Which one should move? The 1 was already added to the **largest** number. With any other number the sum is even smaller. So 1 can never be part of the answer. Drop it. Now 3 + 11 = 14.
@ -1 +3 4 6 8 +11 :: Found, after 2 checks. There are 15 possible pairs.

If the sum had been too *large*, the same thought works from the other side. The right number was added to the smallest number that is left. With any other it gets even larger. So drop the right one.

### Why is it fast?
Each step removes one number for good. With n numbers there are fewer than n steps: O(n). Checking all pairs takes about n^2 / 2 steps. For 100,000 numbers that is 100,000 against 5 billion.

### Other forms of the same idea
- **One pointer in each of two sorted lists.** Take the smaller front item and move that pointer. This is how two lists are merged.
- **A reader and a writer in one list.** The reader looks at every item. The writer marks the place for the next item that you keep. This removes items without a second list.

### Where does it struggle?
It needs a reason why a move is safe. In a list that is *not* sorted, "the sum is too small" tells you nothing about which side to move, and you would skip right answers. Sort first (O(n log n)), or use a hash table. If you cannot say aloud *why* the dropped item is useless, the method is probably wrong for the problem.

=== windows
### What is it?
A window is a **continuous part** of a list or text: everything between a left and a right position. You slide it over the data. When it moves, you change only what entered and what left. You never count the whole part again.

### See it with a real example
Find the longest part of `abcab` in which no letter appears twice.

@ !a !b !c a b :: The right side moves over a, b and c. All are different. The window has length 3.
@ *a !b !c *a b :: Next is another a. Now a is in the window twice, so the rule is broken.
@ -a !b !c !a b :: Move the **left** side until the rule is true again. One step is enough: the first a leaves. The window is `bca`, length 3.
@ -a -b !c !a !b :: The next letter is b, and b is already inside. The left side moves past the old b. The window is `cab`, length 3. The text ends. The answer is 3.

### Why may the left side never go back?
Suppose the window that starts at the first a broke the rule. Then every *longer* window from this start is broken too, because it still contains both a's. So this start is finished for good.

### Why is it fast?
There is a loop inside a loop, but count the moves. The right side moves n times. The left side also moves at most n times in the *whole* run. Together that is at most 2n steps: O(n). Checking every part of a text with 100,000 letters would mean 5 billion parts.

### Where does it struggle?
It needs this promise: **if a window breaks the rule, making it longer cannot repair it**. "No repeated letter" has this property. "The sum is at most 10" has it only if no number is negative. With negative numbers, the next item could make a bad window good again, and you would have thrown away the right start. Use prefix sums with a hash table there.

=== lists
### What is it?
A linked list is a chain of small objects called **nodes**. Each node holds one value and the address of the next node. The nodes can be anywhere in memory. Only the addresses hold them together. The program remembers the first node, called the *head*.

### See it change
@ A .→ B .→ C .→ .None :: Three nodes. C points to nothing (`None`), and this marks the end.
@ A .→ *X .→ B .→ C .→ .None :: **Insert X after A.** Set X's next to B. Then set A's next to X. Two changes, and no other node moved. In an array, B and C would both have to move.
@ A .→ -X _ _ B .→ C .→ .None | A .→ +B .→ C .→ .None :: **Remove X.** Point A directly to B. Nothing points to X any more, so it is out of the list.

The order of the two changes matters. If you first point A to X, you lose the only way to B and C. That is the classic mistake: **save the next address before you change it**.

### Why is it fast, and when?
Inserting and removing takes the same few steps in a list of 10 or 10 million nodes, but only if you **already hold the node** at that place. For removing you also need the node *before* it. In a *doubly* linked list each node knows the one before it too, so any node that you hold can remove itself.

### Where does it struggle?
- **No jumping.** To reach the 500th item you must follow 499 links. There is nothing to calculate, because the addresses follow no pattern.
- **Slow reading.** In an array the next item is usually already in the CPU cache. Here each step can go to a new place in memory, which may take 100 times longer.
- **More memory.** Each value needs one or two extra addresses.

### So when is it right?
When another structure already gives you the node. In an LRU cache, a hash table finds the node, and the list only keeps the order. Alone, a list seldom beats an array.

=== fastslow
### What is it?
Two pointers walk along the same linked list. The slow one moves 1 step at a time, the fast one 2 steps. The difference in speed answers questions that normally need extra memory, such as: **does this list run in a circle?**

### See it work
The nodes are 0, 1, 2, 3, 4, 5, and node 5 points back to node 2. So the list never ends.

@ *0 1 2 3 4 5 .→~2 | .both~start~here :: If you simply follow the links, you walk for ever. You need a way to notice the circle.
@ 0 !1 *2 3 4 5 .→~2 :: After one move: slow is at 1, fast is at 2.
@ 0 1 !2 3 *4 5 .→~2 :: After two moves: slow is at 2, fast is at 4.
@ 0 1 *2 !3 4 5 .→~2 :: After three moves: slow is at 3. Fast goes from 4 to 5, and then back to 2. It is now *behind* slow, inside the circle.
@ 0 1 2 3 +4 5 .→~2 :: After four moves: slow goes to 4. Fast goes from 2 to 4. They are at the same node, so there is a circle.

### Why must they meet?
Inside the circle, look at the distance from fast forward to slow. In each move fast gains exactly 1 step. So the distance goes ..., 3, 2, 1, 0. It cannot jump over 0, because it always changes by 1. If there is no circle, fast simply reaches the end.

### What else can it do?
- **The middle of a list:** when fast reaches the end, slow has walked half as far. It is in the middle, after one pass.
- **The start of the circle:** after they meet, put one pointer back at the beginning. Move both 1 step at a time. They meet again exactly where the circle begins. Here: 0 and 4, then 1 and 5, then 2 and 2.

### Why not just remember the visited nodes?
That works, and it is easier to understand. But it needs memory for every node. Two pointers need memory for two addresses, for any length.

=== lru
### What is it?
A **cache** is a small and fast store in front of something slow, such as a database. It cannot hold everything. When it is full, something must leave. LRU means *least recently used*: **remove the item that nobody has used for the longest time**. The hope is that what you used a moment ago will be needed again soon.

### See it work
The cache has 3 places. The newest item is on the right.

@ A B +C .full :: A, B and C were requested one after the other. A is the oldest.
@ B C +A .A~is~used~again :: Someone asks for A. It is here, so this is fast. A moves to the newest end. B is now the oldest.
@ *B C A .→ .D~arrives :: Someone asks for D. It is not here, and there is no room. B leaves, because it was used longest ago.
@ C A +D :: D is loaded from the slow store and goes to the newest end.

Without the second step, A would have been removed in place of B. That is the difference between "oldest *added*" and "oldest *used*".

### Why does it need two structures?
Every request asks two questions, and both must be answered in O(1).

- **Is the key here, and where?** A hash table answers this at once. But it knows nothing about order.
- **Which one is oldest, and how do I move one to the end?** A doubly linked list does this with a few address changes. But it cannot find a key.

So we use both. The hash table stores, for each key, the **node** in the list. It finds the node, and the list moves it.

### Where does it struggle?
- **One large scan destroys it.** A job that reads a million rows once fills the cache with items nobody needs again, and all useful ones leave.
- **A loop that is one item too long.** With 3 places and the requests A B C D A B C D, every single request misses.
- **Every read changes the order.** Many threads then wait for the same lock. This is why real systems often use cheaper approximations.

=== stacks
### What is it?
A stack is a list where you add and remove **only at one end**, called the top. The item you added last is the first to leave. The operations are *push* (add on top), *pop* (take the top) and *peek* (look at the top).

### See it solve a problem
Are the brackets in `{[()]}` closed in the right order?

@ .read~{ .→ !{ | .read~[ .→ !{ ![ | .read~( .→ !{ ![ !( :: Each opening bracket is pushed. The stack now shows everything that is still open. The most recent one is on top (on the right).
@ .read~) .→ !{ ![ *( :: A closing bracket must match the one that was opened **last**. That is the top. `(` and `)` match, so pop.
@ .read~] .→ !{ *[ :: The new top is `[`. It matches `]`. Pop.
@ .read~} .→ *{ .→ +empty :: `{` matches `}`. Pop. The text is finished and the stack is empty, so every bracket has its partner.

For `([)]` the third letter is `)`, but the top is `[`. They do not match, so the text is wrong. Counting brackets would not find this error: there is one of each kind.

### Why is "last in, first out" so useful?
Because of anything that is **nested**. You start a task, a smaller task starts inside it, and you must finish the smaller one first. Function calls work exactly like this. Your program keeps its own *call stack*, and when a function returns, the computer continues with the function on top. Undo works the same way: the last change is reversed first.

### Why is it fast?
All the work happens at the end of an array, and nothing has to move. Push, pop and peek are O(1).

### Where does it struggle?
You cannot reach an item in the middle without removing everything above it. And always check that the stack is not empty before a pop: a text that begins with `)` has nothing to match. If the *oldest* item must leave first, you need a queue.

=== queue
### What is it?
A queue is a list where you add at the **back** and remove at the **front**. The item that waited longest leaves first. This is what you want when work arrives and should be done in a fair order.

### The problem with a plain array
@ *A B C D .→ -A !B !C !D .→ B C D :: Remove A from the front of an array. Now B, C and D must all move one place. With a million waiting jobs, each removal moves a million items.

### The solution: a ring
Do not move the items. Move the **positions**. Keep a fixed block, and remember where the front is and how many items there are.

@ A B C [] | .front~=~0, .size~=~3 :: A block with 4 places holds three items.
@ -A *B C [] | .front~=~1, .size~=~2 :: Remove A. Nothing moved. Only the front position went from 0 to 1.
@ [] *B C +D | .front~=~1, .size~=~3 :: Add D in the last place. What now, if E arrives?
@ +E *B C D | .front~=~1, .size~=~4 :: Go round to the start, where a place is free. The position is (1 + 3) % 4 = 0. The remainder makes the end of the block join its beginning. That is why it is called a **ring buffer**.

If you read from the front and go round, you get B, C, D, E: the right order, although the block looks mixed.

### Why is it fast?
Adding and removing are each one write and one small calculation: O(1), always. A ring also uses no new memory while it runs.

### Where does it struggle?
- **When it is full**, you must decide: refuse the new item, make the sender wait, or drop the oldest. This is a real design decision. A queue without a limit does not solve the problem. It only hides it until the memory is gone.
- **A queue does not make the work faster.** If 100 jobs arrive per second and you can do only 90, the line grows for ever.

A **deque** ("deck") is the version where you can add and remove at both ends.

=== monostack
### What is it?
It is a normal stack with one extra rule: the values in it stay **in sorted order**. Before you push a new value, you pop every value that breaks the order. The interesting part is the moment of popping: that is when a waiting item gets its answer.

### See it work
For each day, how many days must you wait for a warmer one? The temperatures are 73, 71, 69, 72, 76.

@ .waiting: !73 !71 !69 :: Day 0 has 73, day 1 has 71, day 2 has 69. Each is colder than the one before, so nobody has an answer yet. All three wait.
@ .72~arrives .→ !73 *71 *69 :: Day 3 has 72. It is warmer than 69, so day 2 is answered: 3 - 2 = 1 day. It is also warmer than 71, so day 1 is answered: 3 - 1 = 2 days. It is not warmer than 73, so stop.
@ .waiting: !73 !72 :: Now day 3 waits too.
@ .76~arrives .→ *73 *72 :: Day 4 has 76 and answers both: day 3 waits 1 day, day 0 waits 4 days. The waits are 4, 2, 1, 1, and 0 for the last day.

### Why are the waiting items always sorted?
If a warmer day came after a colder one, the colder one would have its answer and would be gone. So only falling values can wait together. This is also why you may stop at the first value that is not smaller: everything below it is larger still.

### Why is it fast?
One day can answer many others, so there is a loop inside a loop. But each day is pushed once and popped at most once. For n days that is at most 2n operations: O(n). Looking to the right from every day would be O(n^2).

### The same idea for the maximum of a moving window
Use a deque. When a new value arrives, remove all smaller values from the back: they are older *and* smaller, so they can never be the maximum again. The front is always the maximum. Remove it when it is too old.

### Where does it struggle?
It answers only one kind of question: the **nearest** larger or smaller item, or the maximum of a window. The hard part is to notice that a problem is this question.

=== bsearch
### What is it?
Binary search finds something in **sorted** data by looking in the middle and throwing away half. It repeats this until only one place is left.

### See it with real numbers
Where is 14?

@ 2 3 5 8 *11 14 17 20 23 :: Look at the middle: 11. We want 14, which is larger. The list is sorted, so everything to the left of 11 is smaller still. **Five numbers are gone after one look.**
@ -2 -3 -5 -8 -11 14 17 *20 23 :: Four are left. Look at 20. We want something smaller, so 20 and 23 are gone.
@ -2 -3 -5 -8 -11 14 *17 -20 -23 :: Two are left. Look at 17: too large.
@ -2 -3 -5 -8 -11 +14 -17 -20 -23 :: Only 14 is left. Found.

### Why is it fast?
Each look halves what is left. A million items become 500,000, then 250,000, and so on. After 20 looks there is one left. For a *billion* items it is 30 looks. When the data doubles, you need only **one** more look. This is what O(log n) means.

### It is more than searching a list
What you really need is not a sorted list. You need a question with answers that go **no, no, no, yes, yes, yes**. Binary search finds the first yes.

@ .speed 1 2 3 4 5 6 | .in~time? -no -no -no +yes +yes +yes :: "What is the lowest speed that finishes the work in time?" If speed 4 is enough, then 5 and 6 are enough too. So you can halve the possible speeds and test only a few of them.

This form, "search the answer", is one of the most common tricks in interviews.

### Where does it struggle?
- **The data must be sorted**, and it must allow jumps. In a linked list you cannot jump to the middle.
- **Keeping data sorted costs work.** Each insert into a sorted array moves items.
- **It is easy to be wrong by one.** Learn one version of the loop well and always use that one.

=== sorting
### What is it?
Merge sort puts a list in order by using one simple fact: **joining two lists that are already sorted is easy**. So it cuts the list into very small parts, which are sorted already, and joins them step by step.

### First, the easy part: joining
@ .left *2 5 | .right *1 9 | .result [] :: Two sorted lists. The smallest item of all must be at the front of one of them. So compare only the two fronts: 1 is smaller than 2.
@ .left *2 5 | .right *9 | .result +1 :: 1 moves to the result. Compare the fronts again: 2 is smaller than 9.
@ .left _ | .right 9 | .result +1 +2 +5 :: 2 moves, and then 5. The left list is empty, so the rest of the right list can be copied: 1, 2, 5, 9. Each item was moved once.

### Now the whole sort
@ 5 2 9 1 .→ .5 .2 .9 .1 :: Cut until each part has one item. One item is always sorted.
@ !2 !5 _ !1 !9 :: Join neighbours: 5 and 2 become 2 5. And 9 and 1 become 1 9.
@ +1 +2 +5 +9 :: Join these two, as above. Finished.

### Why is it fast?
In each round every item is moved once: n steps. The sorted parts double in each round: 1, 2, 4, 8, and so on. For a million items there are only 20 rounds. So the total is about 20 million steps: O(n log n). Comparing every pair would be 500 billion. And it **never gets worse**: the number of rounds does not depend on the order of the data.

### Two more strengths
- **It is stable.** If two items are equal, take the left one first. Then equal items keep their old order. If you sort by name first and then by city, the names stay in order inside each city.
- **It works on data that does not fit in memory**, because it reads each part only from front to back. Databases sort large tables this way.

### Where does it struggle?
Joining needs a second list of the same size. When memory matters more than the guarantee, quicksort is the usual choice.

=== quicksort
### What is it?
Quicksort chooses one item, the **pivot**, and moves all smaller items to its left and all larger items to its right. The pivot is now in its final place. Then it does the same with the left part and with the right part.

### See it with real numbers
@ 7 2 9 *5 1 8 :: Choose a pivot, for example 5.
@ !2 !1 *5 7 9 8 :: Smaller items go to the left, larger ones to the right. The order inside each side does not matter yet. But look at 5: two items are smaller, so its place in the sorted list is position 2. **It never moves again.**
@ !1 *2 +5 7 *8 9 :: Do the same on both sides. Left: pivot 2. Right: pivot 8.
@ +1 +2 +5 +7 +8 +9 :: Parts with one item are finished. There is no joining step at the end.

### Why is it fast?
A good pivot cuts the list into two similar halves. Then there are about log2 n levels, and each level looks at all n items: O(n log n). The items are swapped inside the same array, so no second array is needed. It also reads memory from front to back, which the CPU likes. In practice it is often faster than merge sort.

### Where does it struggle?
Everything depends on the pivot. Suppose you always choose the **first** item, and the list is already sorted.

@ *1 2 3 4 5 .→ *2 3 4 5 .→ *3 4 5 :: Nothing is smaller than the pivot. Each round removes only one item. That is n rounds with n steps: O(n^2).

For 100,000 items that is 5 billion steps, and sorted input is very common in real life. The solution is to choose the pivot **at random**. Then no special input is bad, and the chance of a very slow run is tiny.

Two more points. Many *equal* items are also dangerous, so good versions make three groups: smaller, equal, larger. And quicksort is not stable: equal items may change their order.

=== quickselect
### What is it?
Quickselect finds **one item by its rank**, such as the median or the 10th smallest, without sorting the list. It uses the partition step of quicksort, but follows only one side.

### See it with real numbers
Find the 3rd smallest item. Positions start at 0, so it belongs at position 2.

@ 7 2 9 *5 1 8 3 :: Choose a pivot, for example 5.
@ !2 !1 !3 *5 -7 -9 -8 :: Smaller to the left, larger to the right. Three items are smaller, so 5 is at position 3. We need position 2. It must be on the **left**. The three items on the right can never be the answer, so we forget them. We do not sort them.
@ !2 *1 !3 .→ *1 !2 !3 :: Only three items are left. Choose the pivot 1. Nothing is smaller, so it is at position 0. We need position 2, on the right.
@ -1 *2 !3 .→ -1 -2 +3 :: Pivot 2 is at position 1. Go right again. One item is left: **3**. In sorted order the list is 1, 2, 3, 5, 7, 8, 9, and the 3rd is 3.

### Why is it faster than sorting?
Quicksort must continue on both sides. Here one side is thrown away each time. If each step halves the list, the work is n + n/2 + n/4 + ..., which is less than 2n. So it is O(n) on average, while sorting is O(n log n). For the median of 20,000 numbers, our own measurement gave about 3.2 n comparisons. Sorting needs about 14 n.

### What do you get for free?
At the end, everything left of the answer is not larger, and everything right of it is not smaller. So "the 100 smallest items, in any order" costs the same as finding the 100th.

### Where does it struggle?
- A bad pivot each time gives O(n^2). A random pivot makes this very unlikely.
- It changes the order of the list and needs all data in memory. For a **stream**, or for a small top 10, a heap is better.
- If you need many different ranks, sort once.

=== countsort
### What is it?
These methods sort **without comparing** two items. Counting sort counts how often each value appears. Radix sort uses this again and again, for one digit at a time.

### Counting sort
Sort these grades from 1 to 5: 3, 1, 3, 5, 1, 3.

@ .grade 1 2 3 4 5 | .count !2 !0 !3 !0 !1 :: Read the list once and count. There are two 1s, no 2, three 3s, no 4 and one 5.
@ +1 +1 +3 +3 +3 +5 :: Write each grade as often as it was counted. Sorted, and no two grades were ever compared.

This needs one counter for each *possible* value. For 5 grades that is perfect. For numbers up to 4 billion it is not.

### Radix sort: use the digits
With large numbers, sort by one digit at a time. There are only 10 different digits, so 10 counters are enough. Start with the **last** digit.

@ .number 170 45 75 90 24 | .last~digit .0 .5 .5 .0 .4 :: Look only at the last digit.
@ .number !170 !90 !24 !45 !75 | .next~digit .7 .9 .2 .4 .7 :: Sorted by the last digit. 170 comes before 90, because it came first before. **Equal digits keep their order.**
@ .number !24 !45 !170 !75 !90 | .hundreds .0 .0 .1 .0 .0 :: Now sorted by the tens digit: 2, 4, 7, 7, 9. Both 170 and 75 have a 7, and they keep their order from the last round.
@ +24 +45 +75 +90 +170 :: Sorted by the hundreds digit (0, 0, 0, 0, 1). Finished.

### Why does it work?
After the round for the tens, the numbers are in order by their last two digits. If two numbers have the same tens digit, their order comes from the round before. That is why each round must be *stable*, which means: it keeps the order of equal digits.

### Why is it fast?
Each round reads every item a fixed number of times. For numbers with d digits it is O(d x n). Sorts that compare items can never be faster than about n log n.

### Where does it struggle?
It needs keys that are made of digits or letters, such as numbers and short codes. It needs extra memory for the output. For small lists or long keys, a normal sort is faster and simpler.

=== backtracking
### What is it?
Backtracking tries all possible solutions **one decision at a time**. When a decision cannot lead to a solution, it goes back, undoes that decision, and tries the next one.

### See it work
List all ways to choose from the items 1, 2 and 3.

@ .path~is~empty .→ +{} :: Choose nothing. This is already one answer.
@ !1 .→ !1 !2 .→ !1 !2 !3 :: Choose 1, then 2, then 3. Each step gives an answer: {1}, {1,2}, {1,2,3}. Now nothing is left to add.
@ !1 !2 -3 .→ !1 -2 .→ !1 *3 :: **Go back.** Undo 3. There is no other choice after 2, so undo 2 as well. Now try 3 in its place: {1,3}.
@ -1 .→ *2 .→ *2 *3 :: Go back to the beginning and start with 2: {2}, {2,3}. At the end, {3}. Together there are 8 answers.

The path is **one** list. We change it before each step forward and change it back afterwards. If you forget the undo, old choices stay in the list and every later answer is wrong.

### Where does the power come from?
Not from trying everything. It comes from **stopping early**, which is called *pruning*. Suppose you want numbers that add up to 10, and your path already has 12. All numbers are positive, so no longer path can help. With one check you skip everything below it, and that may be millions of paths.

### What does it cost?
For n items there are 2^n ways to choose, and n! ways to order them. For 20 items that is about a million choices. For 20 items in order it is more than two million *billion*. So pure backtracking is only for small inputs, usually below 20 or 25.

### Where does it struggle?
- If you need only the **number** of solutions, or the best one, listing them all is a waste. Dynamic programming often does it much faster.
- A weak check does not prune. Put the most limited decision first, for example the Sudoku field with the fewest possible digits.
