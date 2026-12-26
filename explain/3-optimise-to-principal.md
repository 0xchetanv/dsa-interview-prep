=== greedy
### What is it?
A greedy algorithm builds the answer step by step. At each step it takes the choice that looks best **now**, and it never goes back. This is very fast, but it is right only for some problems. So you need a reason why the rule works.

### See it with real numbers
Watch as many films as possible. The films run from 1 to 4, 3 to 5, 0 to 6, 5 to 7 and 8 to 9.

@ *1-4 3-5 0-6 5-7 8-9 :: Sort by the time when they **end**. Take the first: 1 to 4.
@ +1-4 -3-5 -0-6 *5-7 8-9 :: The films 3-5 and 0-6 begin before 4, so you cannot see them. The next possible one is 5 to 7.
@ +1-4 -3-5 -0-6 +5-7 +8-9 :: 8 to 9 fits too. Three films, and more is not possible.

### Why is this rule right?
Suppose somebody has a best plan that starts with another film. Replace their first film with ours. Ours ends at the same time or *earlier*, so all their later films still fit. The number of films is the same. So there is always a best plan that begins with our choice. Repeat the argument for the rest of the day.

This is called an **exchange argument**. It is the proof an interviewer wants to hear.

### Other rules sound just as good
- "Take the film that starts first": this takes 0-6, and then only 8-9 fits. Two films.
- "Take the shortest film": a short film from 4 to 6 can block two long ones, 1-5 and 5-9.

### Why is it fast?
Sort once, then walk through the list once: O(n log n). Trying all sets of films would be 2^n.

### Where does it struggle?
When an early choice changes what is possible later in a way that you cannot see yet. With coins of 1, 3 and 4, the amount 6 needs two coins (3 + 3), but greedy takes three (4 + 1 + 1). If you find such an example, use dynamic programming. So always search for a small counterexample *before* you write code.

=== huffman
### What is it?
Huffman coding makes data smaller. It gives **short codes to common letters** and long codes to rare ones. Nothing is lost: you get back exactly the same text.

### See it with real numbers
A text has 9 letters: a appears 5 times, b 2 times, c once, d once.

@ a~5 b~2 *c~1 *d~1 :: Take the two **rarest**: c and d. Join them. Together they appear 2 times.
@ a~5 *b~2 *(cd)~2 :: Again take the two rarest: b and the pair (cd). Together 4.
@ *a~5 *(b(cd))~4 :: Join the last two. Now everything hangs on one tree with the total 9.
@ .a .= +0 | .b .= +1 +0 | .c .= +1 +1 +0 | .d .= +1 +1 +1 :: Walk down from the top: one side is 0, the other is 1. The common a needs one step, the rare d needs three.

### Count the result
a: 5 x 1 bit, b: 2 x 2 bits, c: 3 bits, d: 3 bits. Together **15 bits**. With the same length for each letter you need 2 bits x 9 = 18. In a normal text file it would be 8 x 9 = 72.

### How can it be read without spaces?
@ 0 !1 !0 0 *1 *1 *1 .→ +a +b +a +d :: Read bit by bit. 0 is a. 1 is not a letter, but 10 is b. Then 0 is a, and 111 is d. **No code is the beginning of another**, because letters stand only at the ends of the tree. So there is never a doubt.

### Why is it the best?
The two rarest letters should have the longest codes. If a more common letter were deeper in the tree, you could swap the two and save bits. So joining the two rarest is always safe, and then the same reason holds for the smaller problem.

### Where does it struggle?
- Each letter needs at least one whole bit, even if it is 99% of the text. *Arithmetic coding* can use less.
- It looks at single letters and does not see that "the" comes often. So ZIP first replaces repeated pieces, and then uses Huffman.
- The reader needs the code table too. For very short texts, this costs more than it saves.

=== dp1
### What is it?
Dynamic programming (DP) solves a large problem by solving **smaller versions of the same problem** first, and by writing down each answer. When the same small question comes again, you read the answer and do not calculate it again.

### See it with real numbers
Coins of 1, 3 and 4. What is the smallest number of coins for the amount 6?

@ .amount 0 1 2 3 4 5 6 | .coins +0 ? ? ? ? ? ? :: Start with what you know: the amount 0 needs 0 coins.
@ .amount 0 1 2 3 4 5 6 | .coins 0 +1 +2 ? ? ? ? :: For 1 and 2, only the coin 1 fits. So one more coin than the amount before it.
@ .amount 0 1 2 3 4 5 6 | .coins *0 1 *2 +1 ? ? ? :: For 3 there are two choices for the **last coin**. With coin 1, the amount 2 is left: 2 + 1 = 3 coins. With coin 3, nothing is left: 0 + 1 = 1 coin. Write 1.
@ .amount 0 1 2 3 4 5 6 | .coins 0 1 *2 *1 1 *2 +2 :: Continue. For 6 the last coin is 1 (amount 5 is left: 2 + 1 = 3), or 3 (amount 3 is left: 1 + 1 = **2**), or 4 (amount 2 is left: 2 + 1 = 3). The best is 2 coins: 3 + 3.

### How do you find such a solution?
Answer four questions, in this order.

- **What does one cell mean?** "The fewest coins for exactly this amount." If you cannot say it in one sentence, stop and think again.
- **What was the last step?** The last coin was 1, 3 or 4. This gives the formula.
- **What do you know without calculating?** The amount 0.
- **In which order?** Small amounts first, because larger ones need them.

### Why is it fast?
Each amount is calculated once, with one look per coin: 6 x 3 steps here. Trying all sequences of coins would grow exponentially, because the amount 2 would be solved again and again.

### Where does it struggle?
- It works only if the best answer is made of best answers of smaller parts, and if a cell contains *everything* that matters for the future.
- The number of cells must be reasonable. An amount of 10 billion needs 10 billion cells.

=== knapsack
### What is it?
You have a limited budget (weight, money, time) and things with a cost and a value. Each can be taken **once or not at all**. Which selection has the highest value? The knapsack method answers this for every smaller budget too.

### See it with real numbers
The bag holds 5 kg. A weighs 1 kg (value 1), B weighs 3 kg (value 4), C weighs 4 kg (value 5).

@ .kg 0 1 2 3 4 5 | .only~A 0 +1 1 1 1 1 :: One row per thing, one column per weight limit. With only A, the value is 1 as soon as 1 kg is allowed.
@ .kg 0 1 2 3 4 5 | .only~A 0 *1 1 1 1 1 | .A,~B 0 1 1 +4 +5 +5 :: Now B is allowed too. For 4 kg: **without** B the value is 1. **With** B it is 4, and 1 kg is left. The row above says that 1 kg is worth 1. So 4 + 1 = 5. Take the larger number.
@ .kg 0 1 2 3 4 5 | .A,~B 0 *1 1 4 5 *5 | .A,~B,~C 0 1 1 4 5 +6 :: Now C. For 5 kg: without C it is 5. With C it is 5, and 1 kg is left, worth 1. So 5 + 1 = **6**. The answer is C and A.

"Best value per kilo first" would take B (1.33 per kg), and then only A fits: value 5. Not the best.

### Why is it right?
For each thing there are only two cases, with it or without it. In both cases the rest is a smaller problem that is solved already, in the row above.

### Why is it fast?
The number of cells is things x budget. 100 things and a budget of 10,000 are one million cells, each with one comparison. Trying all selections would be 2^100.

### Where does it struggle?
- **The budget must be a small whole number.** With grams in place of kilos, the table is 1,000 times larger. This is called *pseudo-polynomial*.
- **The direction of the loop matters** when you use only one row. Go from large budgets to small ones. In the other direction, the same thing can be taken twice. (This is wanted in the version where each thing is available without limit.)
- If you may take *parts* of things, "best value per kilo first" is right, and much simpler.

=== lis
### What is it?
Find the longest group of numbers that gets **larger from left to right**. The numbers need not stand next to each other, but you must keep their order. It is called the longest increasing subsequence.

### See it with real numbers
The list is 4, 2, 6, 3, 5, 7. For each length, remember **the smallest possible last number**.

@ .read~4 .→ !4 :: There is a sequence of length 1 that ends with 4.
@ .read~2 .→ *2 :: 2 is smaller than 4. A sequence of length 1 that ends with 2 is better, because more numbers can follow it. Replace 4.
@ .read~6 .→ 2 +6 :: 6 is larger than 2. It makes the sequence longer: length 2 is possible, and it ends with 6.
@ .read~3 .→ 2 *3 :: 3 cannot make it longer than 6 did. But a sequence of length 2 can now end with 3 and not with 6. Replace 6.
@ .read~5 .→ 2 3 +5 .→ .read~7 .→ 2 3 5 +7 :: 5 and 7 each make it longer. Four places are used, so the answer is **4**: 2, 3, 5, 7.

### Why is replacing right?
A small last number is never worse than a large one: everything that can follow 6 can also follow 3. We do not shorten anything. We only keep the better ending for the same length.

### Why is it fast?
The remembered numbers are always sorted. So binary search finds the right place in O(log n), and the total is O(n log n). The simple method compares each number with all before it: O(n^2). For 100,000 numbers that is about 1.7 million steps against 5 billion.

### Where does it struggle?
- **The remembered list is not always the answer itself.** Only its *length* is right. If a 1 comes after the 7, the list becomes 1, 3, 5, 7. But 1 comes last in the data, so this is no real sequence. To get the sequence, store for each number which one came before it.
- **Are equal numbers allowed?** Then you need a different binary search. Ask before you code.

=== dp2
### What is it?
Many questions compare **two texts or lists**: how similar are they, what do they have in common, how do I turn one into the other? The method uses a table. One text runs down the side, the other along the top. Each cell answers the question for the *beginnings* of both texts.

### See it with real numbers
How many changes turn "sea" into "eat"? A change adds, deletes or replaces one letter.

@ . .– .e .a .t | .– 0 1 2 3 | .s 1 ? ? ? | .e 2 ? ? ? | .a 3 ? ? ? :: The edges are easy. From nothing to "eat" you add 3 letters. From "sea" to nothing you delete 3.
@ . .– .e .a .t | .– *0 *1 2 3 | .s *1 +1 ? ? | .e 2 ? ? ? | .a 3 ? ? ? :: "s" to "e": the letters are different. Look at the three yellow neighbours, take the smallest (0) and add 1. Result: 1, which means "replace s by e".
@ . .– .e .a .t | .– 0 1 2 3 | .s *1 1 2 3 | .e 2 +1 ? ? | .a 3 ? ? ? :: "se" to "e": the last letters are **equal**. No change is needed for them. Copy the number from the diagonal: 1.
@ . .– .e .a .t | .– 0 1 2 3 | .s 1 1 2 3 | .e 2 1 2 3 | .a 3 2 1 +2 :: Fill in the rest. The last cell is the answer: **2**. Delete the s, and add a t.

### What do the three neighbours mean?
- **From above:** delete a letter from the first text.
- **From the left:** add a letter of the second text.
- **From the diagonal:** replace a letter, or keep it for free if both are equal.

One of these three was the last step, so the smallest of them is right.

### Why is it fast?
The table has length 1 x length 2 cells, each with three looks. For two texts with 1,000 letters that is a million cells. The number of ways to change one into the other is larger than any computer can try.

### Where does it struggle?
- **Memory.** You need only the row above, so two rows are enough. But then you know only the number, and not *which* changes. For those you need the table or a cleverer method (Hirschberg).
- **Long inputs.** Two texts with a million letters each make 1,000 billion cells. Real tools use the fact that the texts are nearly equal and look only near the diagonal.

=== intervaldp
### What is it?
Some problems are about a **row of things, where the order of the steps changes the cost**: cutting a log, multiplying matrices, joining neighbours. The method solves all short pieces first and then builds longer pieces from them.

### See it with real numbers
A log of 10 metres must be cut at 2, 4 and 7. Each cut costs the length of the piece that is cut.

@ 0 *2 *4 *7 10 | .cost~of~the~first~cut !10 :: The first cut always costs 10. But *which* one should be first? This decides the length of the pieces that are left.
@ .0-4~→ +4 | .2-7~→ +5 | .4-10~→ +6 :: **Pieces with one cut inside.** There is no choice: the cost is the length.
@ .0-7~→ .7~+~min(5,~4) .= +11 | .2-10~→ .8~+~min(6,~5) .= +13 :: **Pieces with two cuts inside.** For 0 to 7: cut at 2 first, and 2-7 remains (5). Or cut at 4 first, and 0-4 remains (4). Take the better one: 7 + 4 = 11.
@ .cut~2~first .10~+~13 .= 23 | .cut~4~first .10~+~4~+~6 .= +20 | .cut~7~first .10~+~11 .= 21 :: **The whole log.** Try each first cut and read the costs of both parts from above. The best is 20: cut at 4 first.

Cutting simply from left to right would cost 10 + 8 + 6 = 24.

### Why does it work?
After the first cut, the left and the right part have nothing to do with each other any more. So each part can be solved alone, and the two costs are added. Every part is again a piece between two marks, and there are not many of these.

### What does it cost?
With n marks there are about n^2 / 2 pieces, and for each piece you try up to n first cuts: O(n^3). For 200 marks that is about a million steps. Trying all orders would be 200 x 199 x 198 x ..., which is impossible.

### Where does it struggle?
- **The order of the calculation:** go by *length*, short pieces first. With two simple loops over start and end, you may read cells that are not ready.
- For some problems the right question is not "what do I do first?" but "**what do I do last?**" (bursting balloons is the famous example). Otherwise the two sides still depend on each other.
- For thousands of marks, n^3 is too slow.

=== bitdp
### What is it?
For problems where you must remember **which things are already done**, but not in which order. The set of finished things is written as one number: each bit is a tick on the list. This number becomes the position in the table.

### The set as a number
@ .D .C .B .A | 0 1 0 1 | . . .= +5 :: Four things, four bits. The bits for A and C are 1, so A and C are done. As a number this is 4 + 1 = 5.

### See it with real numbers
A driver starts at A, visits B, C and D, and returns. Distances: AB 1, AC 4, AD 3, BC 2, BD 5, CD 1.

@ .A~→~B +1 | .A~→~C +4 | .A~→~D +3 :: One stop done. Three states: "done {B}, now at B" costs 1, and so on.
@ .A~→~B~→~C .1~+~2 .= +3 | .A~→~C~→~B .4~+~2 .= +6 :: Two stops done. Both have the set {B, C}, but the driver is at a *different place*, so both states are kept.
@ .A~→~B~→~C~→~D .3~+~1 .= +4 | .A~→~C~→~B~→~D .6~+~5 .= -11 :: Now both routes have the same set {B, C, D} **and** the same place D. From here, the future is the same for both. So keep only the cheaper one, 4, and forget 11 for ever.
@ .back~to~A .4~+~3 .= +7 :: Go home from D: 4 + 3 = 7. The other possible last stops give 7 (B) and 11 (C). The best tour costs 7.

### Why is it faster?
You forget the order and keep the set. For 15 stops there are 1,307 billion orders. But there are only 32,768 sets x 15 places = about 490,000 states, each with at most 15 next steps.

### Where does it struggle?
- **It is still exponential.** Each additional stop doubles the table. About 20 is the limit. This limit is also a *hint*: when a problem says "n is at most 15 or 20", think of this method.
- The memory runs out before the time does: 20 stops with 4 bytes per state need about 84 MB.

=== treedp
### What is it?
The data is a tree (a company, folders, a family), and each node needs an answer that depends on **the answers of its children**. Each node tells its parent only a few numbers, and that is enough.

### See it with real numbers
A party without direct bosses and their own people together. The boss has the fun value 10. Under the boss are Ana (9) and Ben (5). Ana leads two people with 3 and 4. Ben leads one with 6.

@ _ _ _ .boss~10 _ _ | _ .Ana~9 _ _ _ .Ben~5 | *3 _ *4 _ _ *6 :: Start at the bottom. A person without a team gives: "with me 3, without me 0".
@ _ *Ana~9 _ | 3 _ 4 | .with .→ +9 | .without .→ +7 :: **Ana.** If she comes, her people stay at home: 9. If she stays at home, each of her people may come: 3 + 4 = 7.
@ _ *Ben~5 _ | _ 6 _ | .with .→ +5 | .without .→ +6 :: **Ben.** With him: 5. Without him: 6.
@ .with .10~+~7~+~6 .= +23 | .without .9~+~6 .= 15 :: **The boss.** If the boss comes, Ana and Ben must stay at home: 10 + 7 + 6 = 23. If not, take the *better* number of each: max(9, 7) + max(5, 6) = 15. The answer is **23**.

### Why are two numbers enough?
The boss is connected only with Ana and Ben, and not with the people below them. The only thing that matters upwards is whether Ana comes or not. So for each of these two cases, one best value is enough. This is the art of the method: find the *smallest* report that a child must give.

### Why is it fast?
Each person is looked at once, after all of their people: O(n). For 100,000 people that is 100,000 small steps. Trying all guest lists would be 2^100,000.

### Where does it struggle?
- **The result for the parent and the best answer can be different.** For "the longest path in a tree", a node *reports* only its longest arm, but the best path may use two arms and end there. Store this value separately.
- Very deep trees overflow the call stack. Use a list of nodes in reverse BFS order.
- If there are cross connections, it is no longer a tree, and the parts are not independent.

=== bits
### What is it?
A computer stores each number as a row of **bits**, zeros and ones. Bit manipulation works directly with this row. One operation changes or checks up to 64 bits at once, and it is among the fastest things a processor can do.

### Read a number as bits
@ .worth .8 .4 .2 .1 | .13~= !1 !1 0 !1 :: Each place is worth twice as much as the one to its right. 8 + 4 + 1 = 13.

### The four tools
@ .1100 .AND .1010 .= +1000 | .1100 .OR .1010 .= +1110 | .1100 .XOR .1010 .= +0110 | .1 .<< .3 .= +1000 :: **AND**: 1 where both are 1. Use it to *check* a bit. **OR**: 1 where at least one is 1. Use it to *switch on* a bit. **XOR**: 1 where they are different. Use it to *change* a bit. **Shift** moves the row to the left, to build the number with a 1 at place 3.

### See a famous trick
In the list 4, 1, 2, 1, 2 every number appears twice, except one. Which one?

@ .0 .→ 4 .→ 5 .→ 7 .→ 6 .→ +4 :: Combine all numbers with XOR, one after the other: 0 ^ 4 = 4, 4 ^ 1 = 5, 5 ^ 2 = 7, 7 ^ 1 = 6, 6 ^ 2 = 4. The answer is **4**.

Why? A number XOR itself is 0, because no bit is different. And the order does not matter. So each pair cancels itself, and only the single number is left. A hash set would find it too, but needs memory for many numbers. This needs one.

### One more: count the ones
@ .12~= 1 *1 0 0 | .11~= 1 0 1 1 | .AND~= +1 +0 +0 +0 :: `x & (x - 1)` removes the lowest 1. Count how often you can do this until 0 is left. It also shows if a number is a power of two: then only one 1 exists, and the result is 0 at once.

### Where does it struggle?
- **It is hard to read.** Give the operation a name, or write a comment. Readable code is worth more than one saved nanosecond.
- **Negative numbers and size.** In Java and C, an `int` has 32 bits, and `1 << 32` is not what you expect. Python numbers have no limit, so some tricks need an extra mask.
- `&` has a lower priority than `==` in C and Java. Use brackets.

=== numbers
### What is it?
A few old ideas about whole numbers appear again and again in interviews: the greatest common divisor, prime numbers, and remainders. Each of them replaces a very long calculation by a very short one.

### Greatest common divisor (Euclid)
Which is the largest number that divides both 48 and 18?

@ *48 *18 .→ .48~=~2~x~18~+ +12 :: Divide the larger by the smaller. The remainder is 12. A number that divides 48 and 18 must also divide this remainder. So go on with 18 and 12.
@ *18 *12 .→ .rest +6 :: 18 = 1 x 12 + 6.
@ *12 *6 .→ .rest +0 :: 12 = 2 x 6 + 0. The remainder is 0, so the answer is **6**.

After two steps the numbers are at least halved. So even numbers with 18 digits need fewer than 90 steps.

### Fast powers
Calculate 3^13. Multiplying step by step needs 12 multiplications.

@ .13~= !8 .+ !4 .+ !1 | .3^1 +3 | .3^2 9 | .3^4 +81 | .3^8 +6561 :: Square again and again: 3, 9, 81, 6561. Then multiply only the powers that you need: 3^8 x 3^4 x 3^1 = 6561 x 81 x 3 = **1,594,323**. That is 5 multiplications.

For a power with a billion, this is about 30 squarings and not a billion multiplications. In real tasks you keep only the *remainder* after each step, so the numbers stay small.

### Prime numbers (the sieve)
@ +2 +3 -4 +5 -6 +7 -8 -9 -10 +11 -12 +13 :: Do not test each number. Take 2 and cross out all its multiples. Take 3 and do the same. The next number that is not crossed out is always prime. You can stop at the square root of the limit, because every larger number that is not prime has a small factor and is crossed out already.

### Where does it struggle?
- **Overflow.** In languages with fixed sizes, `a * b` can be too large before you take the remainder.
- **Dividing with remainders is special.** You cannot simply divide. You need the *modular inverse*, and it does not always exist.
- **Negative numbers:** -7 % 3 is 2 in Python, but -1 in Java and C.

=== strings
### What is it?
Find a short text (the *pattern*) in a long one. KMP is a method that **never goes back in the long text**. When a letter does not fit, it uses what it already knows about the letters before it.

### First look at the pattern alone
@ .pattern a b a b c | .table 0 0 !1 !2 0 :: For each place: how many letters at the **end** of this part are also its **beginning**? For "abab" the answer is 2, because "ab" is at the end and at the beginning. For "ababc" it is 0.

### Now search
Search "ababc" in "abababc".

@ .text !a !b !a !b *a b c | .pattern !a !b !a !b *c :: Four letters fit. The fifth does not: the text has a, the pattern wants c.
@ .text a b !a !b *a b c | .pattern _ _ !a !b *a b c :: The simple method would move the pattern by one and compare everything again. KMP reads the table for the 4 letters that did fit: **2**. This means: the last two letters, "ab", are already the beginning of the pattern. So keep them and continue with the *same* letter a.
@ .text a b +a +b +a +b +c | .pattern _ _ +a +b +a +b +c :: a fits, b fits, c fits. Found at position 2. Every letter of the text was read only once, from left to right.

### Why is no match lost?
Moving the pattern by one place would compare "bab" with "aba". This cannot fit, and the table knows it, because it knows how the pattern repeats itself. It jumps to the *nearest* place that can still fit.

### Why is it fast?
The number of matched letters goes up by at most 1 per text letter. Each jump back makes it smaller. It can only fall as often as it rose. So the total is at most about 2 steps per letter: O(text + pattern). The simple method can need text x pattern, for example for "aaaaab" in "aaaaaaaa...".

### Where does it struggle?
- For normal text, the simple method is often just as fast, because most attempts fail at the first letter. Libraries use methods that skip letters.
- The table is easy to get wrong. Test it with "aabaaab" (0 1 0 1 2 2 3).
- For many patterns at once, use Aho-Corasick.

=== rabinkarp
### What is it?
To find a piece of text, turn it into **one number** (a hash). Then slide over the long text and compare numbers and not letters. The trick is to calculate the next number from the last one in a few steps.

### See it with real numbers
Search 415 in the digits 3 1 4 1 5 9. As a hash, take the remainder after division by 13. For 415 it is **12**.

@ !3 !1 !4 1 5 9 .→ .314 .→ 2 :: The first three digits: 314 % 13 = 2. This is not 12, so it cannot be 415.
@ *3 !1 !4 !1 5 9 .→ .(314~−~300)~x~10~+~1 .= .141 .→ 11 :: Move by one. **Do not read all three digits again.** Remove the 3 (that is 300), multiply by 10, add the new 1. The result is 141, and 141 % 13 = 11. No.
@ 3 *1 !4 !1 !5 9 .→ .(141~−~100)~x~10~+~5 .= .415 .→ +12 :: Move again: 415, hash 12. The same number!
@ 3 1 +4 +1 +5 9 .→ .compare~4~1~5 .→ +found :: Now compare the real digits. They are equal, so it is found at position 2.

With letters it works in the same way: each letter is a number, and you use a base such as 256 in place of 10. The program keeps only the remainder at each step, so the numbers stay small.

### Why compare again at the end?
Different texts can have the same hash. 402 % 13 is also 12. This is a *false hit*. With 13 possible values it happens often. With a prime number near 2^61 it almost never does.

### Why is it fast?
Each move costs the same few steps, for a pattern of 3 letters or of 3,000. Usually only the real places are compared letter by letter: about O(text + pattern).

### Where is it better than KMP?
When you search **many patterns of the same length**: put all their hashes in a set, and one walk checks them all. And for finding *repeated* pieces, where you do not know what you are looking for.

### Where does it struggle?
- If many hashes are equal, it becomes as slow as the simple method. With a fixed base and modulus, somebody can produce such inputs on purpose. Choose the base at random.
- Without the final check, the answer is only very probably right.

=== ahocorasick
### What is it?
Find **many words at the same time** in one walk over the text. The words are put in a trie, and each node gets one extra arrow that says where to continue when the next letter does not fit.

### Build it
The words are he, she and hers.

@ .top .→ h .→ +e .→ r .→ +s | .top .→ s .→ h .→ +e :: The trie. Green marks the end of a word: "he", "hers", "she".
@ s .→ h .→ *e .→ .arrow~to .→ .h !e :: Now the extra arrows. You are at "she". The **longest ending** of "she" that is also the beginning of a word is "he". So the arrow goes from "she" to "he". And because "he" is a word, reaching "she" means that *two* words are found.

### See the search
The text is "ushers".

@ *u s h e r s .→ .top :: No word begins with u. Stay at the top.
@ u !s !h *e r s .→ +she +he :: s, h, e lead to "she". Found: "she", and through the arrow also "he".
@ u s !h !e *r s .→ .h .e .r :: The next letter is r. After "she" nothing follows with r. **Follow the arrow** to "he". From there r is possible: "her".
@ u s +h +e +r +s .→ +hers :: s leads to "hers". Found. The text was read once, letter by letter, and never backwards.

### Why is it fast?
Each letter moves you at most one step deeper. Each arrow moves you up. You cannot go up more often than you went down. So the work is O(all word letters + text + number of hits). With 10,000 words it takes about as long as with 10. Searching each word alone would read the text 10,000 times.

### Where does it struggle?
- **Memory:** every letter of every word can become a node with many possible ways out.
- **New words** mean that the arrows must be built again.
- The number of hits can be very large, if words are contained in each other (a, aa, aaa). If you only need "is there any hit?", stop at the first one.

=== suffix
### What is it?
A suffix array is an index for **one fixed text**, in which you can then find any piece quickly. It is a list of all positions in the text, sorted by the text that begins there.

### See it with "banana"
@ .0 .banana | .1 .anana | .2 .nana | .3 .ana | .4 .na | .5 .a :: Write down the text from each position to the end. These are the *suffixes*.
@ !5 .a | !3 .ana | !1 .anana | !0 .banana | !4 .na | !2 .nana :: **Sort them alphabetically.** The suffix array is only the list of blue numbers: 5, 3, 1, 0, 4, 2. The texts are not stored, because position 3 is enough to read "ana".

### Search in it
Where is "ana"?

@ -5 .a | +3 .ana | +1 .anana | -0 .banana | -4 .na | -2 .nana :: Every place where "ana" occurs is the **beginning of a suffix**. All suffixes that begin with "ana" stand next to each other in the sorted list. So two binary searches find the first and the last one. The answer is positions 3 and 1.

### Why is it fast?
For a text with 1 billion letters, a binary search takes about 30 steps, each with a short comparison. Reading the whole text would take 1 billion.

### More answers from neighbours
Count how many first letters each suffix has in common with the one before it: 1, 3, 0, 0, 2. This is the *LCP array*. The largest value is 3, so the longest piece that appears twice in "banana" has 3 letters: "ana".

### Where does it struggle?
- **Building it takes time.** Sorting the suffixes simply can be very slow, because long texts must be compared. Good methods need O(n log n) or even O(n).
- **Memory:** one number per letter. For 1 GB of text that is 4 to 8 GB. Compressed relatives (the FM-index) need much less.
- **The text may not change.** One new letter in the middle moves everything.
- To search only once, it is not worth it. Use a normal search.

=== palindrome
### What is it?
A palindrome reads the same forwards and backwards: "level", "abba". A common question is to find the **longest palindrome inside a text**.

### The simple good idea: grow from the middle
@ a b a *c a b a d :: Take c as the middle. The neighbours are a and a: equal.
@ a !b !a *c !a !b a d :: Next pair: b and b, equal.
@ +a +b +a +c +a +b +a d :: Next pair: a and a, equal. Then the text ends on the left side. The palindrome has 7 letters.

Do this for every middle. For palindromes with an even length, such as "abba", the middle is *between* two letters. There are 2n - 1 middles, and each may grow up to n / 2 steps: O(n^2). For most interviews this is the right answer.

### The fast idea: use the mirror (Manacher)
We know now that the first 7 letters are symmetric around c.

@ a b !a c *a b a d :: What about the a at position 4? Its **mirror** is the a at position 2. There the neighbours were b and c: different, so it cannot grow. The right side is a mirror picture. So position 4 cannot grow either. **No comparison is needed.**
@ !a !b !a c *a *b *a d :: The b at position 5 has the mirror b at position 1, and there "aba" was found. So "aba" is here too. But it touches the *edge* of the known part. Behind the edge nothing is known, so compare on from there: c and d are different. Finished.

### Why is this O(n)?
A comparison that is successful always moves the right edge of the known part further. The edge can move at most n times. Everything inside is copied and not compared.

### Where does it struggle?
- Manacher's algorithm is easy to get wrong. Mention it, but write the simple version if n^2 is good enough.
- **"Substring" or "subsequence"?** If letters may be skipped, it is a different problem, solved with a table (DP).
- Ask about capital letters, spaces and accents before you compare.

=== prob
### What is it?
A Bloom filter answers "have I seen this before?" with very little memory. It has two answers: **"surely not"** or **"probably yes"**. It does not store the things themselves, only a row of bits.

### See it with real numbers
The filter has 10 bits, all 0. Three hash functions choose three places for each word.

@ .bit 0 1 2 3 4 5 6 7 8 9 | .cat 0 !1 0 0 !1 0 0 !1 0 0 :: "cat" gives the places 1, 4 and 7. Set these bits to 1.
@ .bit 0 1 2 3 4 5 6 7 8 9 | .dog 0 1 0 0 !1 0 !1 1 0 !1 :: "dog" gives 4, 6 and 9. Place 4 is 1 already, and it stays 1.
@ .bit 0 1 2 3 4 5 6 7 8 9 | .cow? 0 *1 0 0 1 0 *1 1 *0 1 :: Have we seen "cow"? Its places are 1, 6 and 8. **Place 8 is 0.** If "cow" had been added, this bit would be 1. So the answer is surely no.
@ .bit 0 1 2 3 4 5 6 7 8 9 | .pig? 0 *1 0 0 1 0 *1 1 0 *1 :: Have we seen "pig"? Its places are 1, 6 and 9, and all are 1. The filter says "probably yes". But this is **wrong**: the bits come from "cat" and "dog".

### Why can it never say a wrong "no"?
Bits are only switched on, and never off. So everything that was added still has all its bits. A wrong "yes" is possible. A wrong "no" is not.

### How much memory does it need?
About 10 bits per key give about 1% wrong "yes" answers, whatever the length of the keys. For 1 billion web addresses that is 1.25 GB. The addresses themselves would need perhaps 80 GB.

### What is it good for?
It stands **in front of something slow**. If it says "no", you save the slow request. If it says "yes", you make the request and find out. An error costs only a little time, and never a wrong result.

### Where does it struggle?
- **You cannot delete.** Switching off a bit could remove other keys as well.
- **It must be planned.** If you add many more keys than planned, almost all bits are 1, and it says "yes" to everything.
- It cannot list what is inside.

=== hll
### What is it?
HyperLogLog tells you **about how many different things** you have seen, for example different visitors, in only a few kilobytes. It is not exact, but the error is about 1%.

### The basic observation
Give each visitor a hash. The hash looks like a row of random bits. How often does it begin with several zeros?

@ .begins~with~1 .1~of~2 | .begins~with~01 .1~of~4 | .begins~with~001 .1~of~8 | .begins~with~0001 .1~of~16 :: Three zeros and then a 1 appear only once in 16 hashes. So if you have **seen** such a hash, you have probably seen about 16 different visitors. Remember only one number: at which place the first 1 stood, at most.

If the same visitor comes 100 times, the hash is the same each time. The largest number does not change. So only *different* visitors count.

### Reduce the luck
One lucky hash could destroy the result. So use many boxes. The first bits of the hash choose the box, and the rest is counted.

@ .hash !0 !1 *0 *0 *1 0 | .box !1 | .first~1~at~place *3 :: The first two bits, 01, mean box 1. In the rest, 001..., the first 1 is at place 3.
@ .box 0 1 2 3 | .largest !3 !4 !2 !3 :: After many visitors, each box has its largest number. Now combine them with a special average (the *harmonic mean*), so that one lucky box has little influence. Multiply by the number of boxes and by a fixed correction factor.

### Why is it so small?
Each box holds a number up to about 50, so 6 bits are enough. Redis uses 16,384 boxes. Together that is **12 KB**, for a thousand visitors or for a billion. The typical error is 1.04 / √16,384 = 0.81%.

### The second strength: merging
Two servers count separately. To join them, take the **larger number for each box**. The result is exactly the same as if one server had seen everything. People who visited both are counted once. With normal totals this is impossible.

### Where does it struggle?
- You cannot ask "was Ana here?", and you cannot remove anybody.
- The overlap of two groups is unreliable, if it is small compared with the groups.
- For small numbers, a simple set is exact and cheap enough. For money, never use an estimate.

=== cms
### What is it?
A Count-Min sketch estimates **how often** each thing has appeared, without a counter for each thing. The memory is fixed. The estimate is never too low, but it can be too high.

### See it with real numbers
There are 3 rows with 5 counters each. Each row has its own hash function. A came 4 times, B 2 times, C once.

@ .row~1 !4 0 0 0 0 | .row~2 0 0 !4 0 0 | .row~3 0 !4 0 0 0 :: Count A. In each row, A has one place, and this counter goes up each time.
@ .row~1 4 0 0 !2 0 | .row~2 0 0 *6 0 0 | .row~3 0 4 0 0 !2 :: Count B twice. In row 2, B has the **same place** as A. Now this counter shows 6 for both together.
@ .row~1 *5 0 0 2 0 | .row~2 0 0 6 0 !1 | .row~3 0 4 0 !1 2 :: Count C once. In row 1 it shares the place with A: 5.

### Ask
@ .A? .→ 5 6 +4 .→ .smallest +4 | .C? .→ 5 +1 +1 .→ .smallest +1 :: Read one counter in each row, and take the **smallest**. For A: 5, 6 and 4. The answer 4 is exactly right.

### Why the smallest?
Each counter contains all visits of A, and perhaps some of others. So each is too high or exactly right, and never too low. The smallest one has the least "dirt" from others. With more rows, the chance grows that at least one of them is clean.

### When is it wrong?
@ .D? .→ 2 6 4 .→ .smallest *2 :: D was never here. But all its places are used by others, and the answer is 2. With more counters in each row this becomes rare.

The error depends on the *total* number of events, for example "at most 0.1% of all events too high, in 99% of the cases". This needs about 2,718 counters x 5 rows: roughly 54 KB.

### What is it good for?
For finding the **heavy hitters**: the few things that appear very often. For them, a small error does not matter.

### Where does it struggle?
- For rare things, the error can be larger than the number itself.
- It cannot list the things. To find the top 10, keep a small heap next to it.

=== reservoir
### What is it?
Choose k things at random from a stream, so that **each has the same chance**. You do not know how long the stream is, and you can keep only k things.

### See it work
Choose 2 from the stream A, B, C, D.

@ .keep !A !B :: The first 2 go in without a question.
@ .C~arrives .→ .chance~2~of~3 .→ !A *C :: C is the third. It gets in with a chance of 2 in 3. If it does, it replaces one of the two **at random**. Here B has to go.
@ .D~arrives .→ .chance~2~of~4 .→ !A !C :: D is the fourth: chance 2 in 4. This time it does not get in. Nothing changes.

### Is this really fair?
At the end, each should have the chance 2 in 4 = 1/2.

- **D:** gets in with 2/4 = 1/2. Right.
- **A:** was in from the start. When C came, A was thrown out with a chance of 2/3 x 1/2 = 1/3, so A stayed with 2/3. When D came, A was thrown out with 2/4 x 1/2 = 1/4, so it stayed with 3/4. Together: 2/3 x 3/4 = **1/2**. Right again.

@ .A .2/3~x~3/4 .= +1/2 | .C .2/3~x~3/4 .= +1/2 | .D .2/4 .= +1/2 :: This is true after *every* step. So you can stop at any time, and the sample is fair.

### How is it written?
For the item number i (starting at 1), choose a random whole number from 1 to i. If it is at most k, put the new item in this place. One line of code does both: the chance k / i, and the random place.

### Why not simpler?
"Take each item with a chance of 1%" gives a sample of unknown size. "Store everything and choose later" needs memory for everything. This method always has exactly k things, and needs memory only for k.

### Where does it struggle?
- **Several machines:** each has its own sample, but the streams have different lengths. When you join them, you must respect how many items each one saw.
- **Newer things should count more?** Then you need a version with weights.
- Bad random numbers make an unfair sample, and nobody notices.

=== ring
### What is it?
Consistent hashing decides **which server stores which key**, so that a new or a broken server moves only a few keys. Every client can calculate the answer alone.

### First, the problem
@ .key 10 11 12 13 14 15 | .%~3 1 2 0 1 2 0 | .%~4 *2 *3 0 1 2 *3 :: The simple rule is `key % number of servers`. With 3 servers this is fine. Now a fourth one arrives, and yellow keys get another server. Over many keys, **75%** move. A cache would be almost empty from one second to the next.

### The solution: a ring
Imagine the numbers 0 to 99 in a circle. Servers *and* keys get a place by their hash. A key belongs to the **next server** in clockwise direction.

@ .server !S1~20 !S2~55 !S3~80 _ | .key 10 40 60 90 :: Key 10 goes to S1 (20). Key 40 goes to S2 (55). Key 60 goes to S3 (80). After key 90 there is no server, so go round to the start: S1.
@ .server S1~20 +S4~50 S2~55 S3~80 _ | .key 10 *40 _ 60 90 :: A new server S4 gets place 50. Only the keys **between 20 and 50** change, from S2 to S4. Key 40 moves. 10, 60 and 90 stay where they are.

If S4 breaks, its keys go to S2 again. All others notice nothing.

### Make it fair
With one place per server, the pieces are very different: here S1 has 40 of 100 numbers, and S3 has only 25. So give each server **many places**, for example 100. The many small pieces add up to nearly the same size. And when a server breaks, its load is divided among *all* others, and not given to one neighbour.

### Why is it fast?
All places are in a sorted list. Binary search finds the next one: with 100 servers x 100 places that is about 14 steps.

### Where does it struggle?
- **One very popular key** is still on one server. A ring divides keys, not requests.
- All clients must know the same list of servers. If not, they search in different places.
- If the number of servers rarely changes, simpler ways are enough: a fixed number of parts, for example 1,024, and a table that says where each part is.

=== ratelimit
### What is it?
A rate limiter decides for each request: allow it or refuse it. It protects a service from too many requests, and it is fair to all users. The most used method is the **token bucket**.

### See it with real numbers
The bucket holds at most 4 tokens. Each second, 1 new token comes. Each request takes 1.

@ .second~0 .bucket !● !● !● !● :: The bucket is full.
@ .5~requests .→ +ok +ok +ok +ok *no :: Five requests arrive at once. Four get a token. The fifth finds an empty bucket and is refused. The client gets the answer 429, "too many requests".
@ .second~2 .bucket !● !● [] [] .→ +ok .→ !● [] [] [] :: Two seconds later there are 2 new tokens. One request takes one, and 1 is left.
@ .second~10 .bucket !● !● !● !● :: 8 seconds later: 1 + 8 = 9, but the bucket holds only 4. The rest is lost. You cannot save for a huge attack.

The two numbers have two different jobs. The **size** (4) says how large a sudden rush may be. The **speed** (1 per second) says how much is allowed in the long run.

### It needs no clock that ticks
Nobody has to add tokens each second. Store two numbers per user: the tokens, and the time of the last request. When a request comes, calculate: `tokens = min(4, tokens + seconds since then x 1)`. So a million sleeping users cost no work.

### The alternatives
- **A counter for each minute:** simple, but at the border between two minutes, twice the limit can pass within a moment.
- **A list of all times:** exact, but needs much memory.
- **Leaky bucket:** lets the requests out at a steady speed, so the service behind never sees a rush.

### Where does it struggle?
- **Several servers.** If each has its own bucket, a user gets the limit several times. If all share one (for example in Redis), each request needs a network trip, and reading and writing must be *one* step.
- **What if the limiter itself is broken?** Allow everything or refuse everything? This is a decision for the business, so ask.
- Clients that are refused often try again at once. Tell them when they may (`Retry-After`).

=== concurrent
### What is it?
Several threads use the same data at the same time. A concurrent data structure makes sure that the result is **right in every case**, and that the threads wait as little as possible.

### See what goes wrong
A counter is 5. Two threads want to add 1. The result should be 7.

@ .thread~1 .read !5 _ .write *6 _ | .thread~2 _ .read !5 _ .write *6 | .counter 5 5 5 5 6 *6 :: "Add 1" is really three steps: read, calculate, write. Both threads read 5, before one of them writes. Both write 6. **One addition is lost.** No error is shown, and in tests it happens perhaps once in a million times.

### Solution 1: a lock
@ .thread~1 !lock !5→6 _ _ _ | .thread~2 _ .waits !lock !6→7 _ | .counter 5 6 6 7 +7 :: Only the thread with the lock may work. The other waits. This is simple and right. But if a thread stops while it has the lock, all others wait too.

### Solution 2: compare and swap (CAS)
@ .thread~1 .5~→~6 +ok | .thread~2 .5~→~6 *no :: The processor has one instruction that cannot be divided: "Write 6, **but only if** the value is still 5. Tell me if it worked." Both threads try it. Thread 1 is successful. For thread 2 the value is no longer 5, so nothing is written.
@ .thread~2 .reads !6 | .thread~2 .6~→~7 +ok :: Thread 2 reads again and tries again, now with 6. The result is 7, and nobody ever had to wait for a lock.

### Which one should you use?
- **Start with a lock.** It is easy to understand, and without a crowd it takes only about 20 to 50 nanoseconds.
- **Many threads, different data?** Use many locks, one for each part of the table. Threads in different parts do not meet.
- **One hot counter?** Give each thread its own counter, and add them only when somebody asks.
- **Lock-free** structures are for experts. Take a tested library.

### Where does it struggle?
- **Two locks in a different order** can block two threads for ever (*deadlock*). Always take locks in the same order.
- **The ABA problem:** a value changes from A to B and back to A. CAS sees A and believes that nothing has happened. A version number helps.
- **Check, then act:** "if the key is missing, add it" is two steps, even with a safe table. Use the one operation that does both.

=== scale
### What is it?
An algorithm for one computer is often only the beginning. When there is too much data or too many requests for one machine, you must **divide** the data, **copy** it, and decide how equal the copies must be.

### Start with a calculation
A service stores 500 million profiles with 1 KB each, and gets 200,000 reads per second.

@ .500~million .x .1~KB .= !500~GB :: One machine has perhaps 128 GB of memory. So for the memory alone you need at least 4 machines.
@ .200,000 .÷ .50,000~per~machine .= !4~machines :: If one machine can answer 50,000 reads per second, the reads need 4 as well. With reserve, plan 8.

Two lines of arithmetic, and the discussion has a base. If the result had been 5 GB, the right answer would be: *one machine, and no distributed system at all*.

### Divide it (sharding)
@ .hash(user)~%~4 .→ .part~0 .part~1 !part~2 .part~3 :: Each profile belongs to one part, and everybody can calculate which. A question about **one user** goes to one machine. A question about **all users** ("who is from Berlin?") must go to all machines, and the slowest one decides how long it takes. So divide by the thing you ask for most often.

### Copy it (replication)
@ .part~2 .→ !copy~1 !copy~2 !copy~3 :: A machine fails some day. With 3 copies nothing is lost, and more machines can answer reads.
@ .write .→ +new +new *old | .read .→ _ +new *old :: But a write does not arrive everywhere at once. Rule: write to 2 of 3, and read from 2 of 3. Because 2 + 2 is **more than 3**, at least one copy that you read is new. The version number tells you which.

This is safe if one machine is down, but each request waits for two machines. If you read only one copy, it is faster, but you may see old data. For a like counter that is fine. For a bank account it is not.

### What does an interviewer want to hear?
- Numbers first, and only then boxes and arrows.
- Which machine or key becomes **hot**, and what you do then.
- What happens when a part fails, when the network is cut, when a message arrives twice.
- What you would *not* build, and why.

### Where do people go wrong?
They distribute too early. A single machine can hold several terabytes on disk and answer a great many requests per second. Every network step adds waiting time and a new way to fail. Say clearly which number forces you to leave one machine.
