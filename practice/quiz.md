=== matrix
? A matrix has 5 columns and is stored row by row. At which position is row 2, column 3? (Both start at 0.)
* 13
- 11
- 17
- 6
= Jump over 2 full rows (2 x 5 = 10), then go 3 further.
? You add up all cells of a very large matrix. Which loop is usually faster?
* Row by row, because the cells of a row are neighbours in memory
- Column by column, because columns are shorter
- Both are always equal, because the number of steps is the same
- The order that visits the largest numbers first
= The number of steps is equal, but neighbours in memory arrive together in the cache.

=== text
? You build a text of 100,000 letters with `text += letter` in a loop. What can go wrong?
* Each step may copy the whole text: O(n^2)
- The text becomes too long for the language
- Letters can change their order
- Nothing: this is O(1) for each letter in every language
= Strings cannot be changed, so each step may create a new one. Collect the parts in a list and join once.
? Why does "é" need more bytes than "e" in UTF-8?
* UTF-8 uses 1 byte for the basic English letters and 2 to 4 for others
- Because accents are stored in a second file
- It does not: every letter has 1 byte
- Because it is a capital letter
= So the number of bytes and the number of letters are different things.

=== dlist
? You hold a node in the middle of a doubly linked list. What does it cost to remove it?
* O(1): connect its two neighbours
- O(n): you must find the node before it
- O(log n)
- O(1), but only for the first node
= The node knows both neighbours. In a singly linked list you would have to search for the one before.
? What are the two empty nodes at the ends good for?
* Every real node has two neighbours, so there are no special cases
- They make searching faster
- They save memory
- They store the length of the list
= Most bugs in linked lists happen at the ends.

=== bitset
? How much memory does a simple bitset need for ids from 0 to 80 million?
* 10 MB, however many ids are in it
- 80 MB
- 10 MB only if all ids are in it
- 640 MB
= One bit for each possible id: 80 million / 8 = 10 million bytes.
? When is a simple bitset a bad choice?
* For a few ids with huge gaps between them
- For combining many filters
- For small whole numbers
- When most ids are in the set
= You pay for every possible number, also for all that are not there.

=== hashset
? You add the same item twice. What happens?
* The set does not change the second time
- The item is stored twice
- The set throws an error
- The older one is replaced by a counter
= Each item appears at most once. In many languages `add` tells you if it was new.
? Which question can a hash set not answer quickly?
* Which item is the next larger one?
- Is 17 in the set?
- Which items are in both sets?
- How many items are there?
= A hash destroys the order. Use a sorted set for "next" and "between".

=== lru
? Why does an LRU cache need a hash map *and* a linked list?
* The map finds the item, the list keeps the order of use
- The list is a backup of the map
- The map stores the values and the list the keys
- Two structures use less memory than one
= Neither can do both jobs in O(1).
? The cache is full with a (oldest), b, c. You read a, then add d. Which one leaves?
* b
- a
- c
- d
= Reading a makes it the newest. Now b is the one that was not used for the longest time.

=== stacks
? You push 1, 2, 3 and pop once. What do you get?
* 3
- 1
- 2
- All three
= The last one in is the first one out.
? Which problem fits a stack?
* Checking that brackets are closed in the right order
- Serving customers in the order in which they came
- Finding the smallest of many numbers again and again
- Looking up a phone number by name
= The bracket opened last must be closed first.

=== deque
? What can a deque do that a queue cannot?
* Add and remove at both ends
- Find the smallest item in O(1)
- Insert in the middle in O(1)
- Store more items
= The middle is still slow. Only the two ends are open.
? In a ring with 6 places, the front is at place 0. Where does a new item at the front go?
* Place 5
- Place 1
- Place 0, after moving all others
- It is not possible
= Go one place back, and round to the other end.

=== balanced
? Why do libraries use balanced trees and not plain search trees?
* Sorted input turns a plain tree into a long chain
- Balanced trees need no comparisons
- Plain trees cannot store duplicates
- Balanced trees use less memory
= With balance, the height stays O(log n) for every order of input.
? What does a rotation change?
* The shape of the tree, but not the sorted order
- The order of the keys
- The values of two nodes
- The number of nodes
= That is why it can repair the balance without breaking the search.

=== treemap
? The keys are 10, 20, 30. What is floor(25)?
* 20
- 30
- 25
- Not found
= Floor is the largest key that is not above 25.
? You only ever ask for exact keys. Which one do you choose?
* A hash map, because it is faster for exact keys
- A sorted map, because it is always safer
- A sorted list with a linear search
- A stack
= Pay for order only if you use it.

=== skiplist
? What keeps a skip list balanced?
* Chance: each item gets a random height
- Rotations after each insert
- A rebuild every night
- The user must insert in sorted order
= About half of the items reach the next level. No repair work is needed.
? What is on the lowest level?
* All items, in sorted order
- Only the most important items
- Half of the items
- The links to other lists
= The higher levels are express lanes over the same items.

=== suffix
? What does a suffix array store?
* The start positions of all endings, sorted by the ending
- All possible parts of the text
- The number of times each letter appears
- The words of the text in sorted order
= Every search pattern in the text is the beginning of some ending. So binary search finds it.
? When is it worth building one?
* For many searches in one long text that does not change
- For one search in a short text
- For a text that changes with every key press
- For sorting numbers
= Building is expensive. You earn it back with many searches.

=== ranges
? You need the sum of a range, and values change all the time. Why not use prefix sums?
* One change can force you to update up to n totals
- Prefix sums cannot add negative numbers
- A question costs O(n) with prefix sums
- They need more memory than a segment tree
= Prefix sums answer in O(1), but a change costs O(n). A segment tree has O(log n) for both.
? How many nodes change when one value changes in a segment tree over 1,000,000 values?
* About 20
- About 1,000
- 1,000,000
- Exactly 1
= Only the nodes on the way from the leaf to the top.

=== sparse
? Why can a sparse table answer "minimum" in O(1), but not "sum"?
* The two blocks may overlap, and that is harmless only for the minimum
- Sums are larger numbers
- The table stores only small values
- A sum needs sorted data
= Counting an item twice changes a sum, but not a minimum.
? What happens if one value changes?
* A large part of the table must be built again
- Nothing: it is updated in O(1)
- Only the top row changes
- The answers stay correct
= Use a sparse table only for data that does not change.

=== itree
? When do the ranges a and b overlap?
* a starts before b ends, and b starts before a ends
- a starts before b starts
- a and b have the same length
- a ends before b starts
= This one condition covers all cases, also when one is inside the other.
? What does each node store in addition to its range?
* The largest end of everything below it
- The number of meetings per day
- The average length
- A copy of all ranges below it
= If this end is before your question starts, the whole part can be skipped.

=== spatial
? Why do you also look into the 8 cells around your own?
* Something near you can be just across the border of your cell
- To have more results
- Because your own cell can be empty of roads
- Because the grid is wrong
= A point at the edge of a cell is closer to the next cell than to its own middle.
? Which structure adapts to crowded cities and empty seas?
* A quadtree
- A grid with equal cells
- A hash set
- A stack
= It divides a square again only where there are many points.

=== cms
? A Count-Min sketch says that an item appeared 50 times. What do you know?
* The real count is 50 or less
- The real count is exactly 50
- The real count is 50 or more
- The item was never seen
= Other items can add to the same counters, but nothing is ever subtracted.
? Why does it take the *smallest* of the counters?
* It is the one with the least noise from other items
- It is the fastest to read
- Small numbers need less memory
- The largest one belongs to another server
= Every counter is too high or right. So the smallest is the best guess.

=== quicksort
? What makes quicksort slow?
* Pivots that always leave almost everything on one side
- Lists with an odd length
- Negative numbers
- Too many processor cores
= Then each step removes only one item: O(n^2). A random pivot makes this very unlikely.
? What is true after one partition step?
* The pivot is at its final place
- The whole list is sorted
- Both sides are sorted
- The smallest item is first
= Everything on its left is not larger, everything on its right is not smaller.

=== quickselect
? Why is quickselect faster than sorting?
* After each partition, it continues on one side only
- It compares only neighbours
- It uses more memory
- It skips the largest items
= The work is n + n/2 + n/4 and so on: about 2n in a good case.
? You need the 10 largest numbers from an endless stream. What do you use?
* A heap with 10 items
- Quickselect on all numbers
- Sorting after each number
- A queue
= Quickselect needs all data at once. A stream never ends.

=== countsort
? When is counting sort a good choice?
* Many items, and a small range of whole numbers
- Few items with very large numbers
- Long texts of different length
- Numbers with many decimal places
= It needs one counter for each possible value.
? How can it be faster than n log n?
* It never compares two items
- It uses a better pivot
- It ignores duplicates
- It works only on sorted lists
= The limit n log n is only for sorting by comparisons.

=== huffman
? Which letters get the shortest codes?
* The most frequent ones
- The first ones in the alphabet
- The vowels
- The rare ones
= Short codes for frequent letters make the whole text shorter.
? Why can you read the codes without a separator?
* No code is the beginning of another code
- All codes have the same length
- Each code ends with 1
- The file stores the length of every letter
= So you know at each bit if a letter is complete.

=== bfs
? BFS finds the shortest way when
* every step costs the same
- the graph has no circles
- the costs are different but positive
- the graph is a tree only
= It visits places by the number of steps. With different costs you need Dijkstra.
? When do you mark a place as visited?
* When you put it into the queue
- When you take it out of the queue
- At the end
- Never, if the graph is small
= If you wait, the same place can enter the queue many times.

=== dfs
? What does DFS do when it cannot go further?
* It goes back to the last place with an open way
- It starts again from the beginning
- It stops
- It jumps to the nearest unvisited place
= It follows one way to its end before it tries the next.
? Your recursive DFS crashes on a path with 100,000 nodes. Why?
* The call stack is too deep
- The graph has too many edges
- DFS cannot handle paths
- The queue is full
= Use your own stack, and the limit is only your memory.

=== scc
? What is a strongly connected component?
* A largest group in which everyone can reach everyone
- Two nodes with many edges
- A graph without circles
- All nodes that can be reached from the start
= "Largest" is important: you cannot add another node to the group.
? You shrink each component to one node. What can never be left?
* A circle
- An edge
- A node with no edges
- More than one node
= If there were a circle, its components would be one component.

=== astar
? When is A* sure to find the shortest way?
* When its guess is never larger than the real distance left
- When its guess is always larger
- Always
- When there are no walls
= A guess that is too large can make it ignore the best way.
? What is A* with a guess of 0 everywhere?
* Dijkstra
- DFS
- Greedy best-first search
- Binary search
= Without a guess, only the distance from the start counts.

=== floyd
? What is the outer loop of Floyd-Warshall?
* The place in the middle of the way
- The start
- The goal
- The length of the road
= With another order of the loops, some answers are wrong.
? For which size is it a good choice?
* Up to some hundred places, when you need all pairs
- One pair in a map with a million places
- Millions of places
- Only for graphs without weights
= The work is n^3 and the memory n^2.

=== mst
? What does a minimum spanning tree connect?
* All places, with the lowest total cost
- Two places, on the shortest way
- Only the cheapest places
- Each place with its nearest neighbour only
= It is not made for short trips between two places.
? How many edges does it have for n places?
* n - 1
- n
- 2n
- It depends on the costs
= One less would leave a gap, one more would close a circle.

=== maxflow
? The narrowest cut of a network can carry 7. What is the largest flow?
* 7
- More than 7, if you use several ways
- The sum of all pipes
- It cannot be known
= The maximum flow is always equal to the minimum cut.
? What is a reverse edge good for?
* To take back an earlier decision
- To send water in a circle
- To count the flow
- To make the network smaller
= It lets a later way send some flow somewhere else.

=== lis
? What is the length of the longest increasing subsequence of 3, 1, 2, 5, 4?
* 3
- 2
- 4
- 5
= For example 1, 2, 5. The items need not be neighbours.
? In the O(n log n) method, what does place k of the list hold?
* The smallest possible last number of a run with k items
- The k-th smallest number
- The k-th number of the answer
- The length of run k
= A smaller end leaves more chances for later. The list itself is often not a real answer.

=== dp2
? In the table for edit distance, what does one cell mean?
* The fewest changes from the first i letters to the first j letters
- The number of equal letters
- If two letters are equal
- The length of both words
= If you can say this in one sentence, the formula is almost done.
? What is the edit distance between "cat" and "cut"?
* 1
- 0
- 2
- 3
= Replace a by u.

=== bitdp
? Why does the state contain the set of visited places, but not their order?
* For the future, only the set and the last place matter
- The order is always the same
- The order needs less memory
- Because sets are sorted
= This turns n! orders into about n x 2^n states.
? Up to which size is this method realistic?
* About 20 places
- About 1,000 places
- About 5 places
- There is no limit
= Each additional place doubles the number of sets.

=== treedp
? In which order do you calculate the nodes?
* Children before their parent
- Parent before its children
- From left to right on each level
- In any order
= The answer of a node is built from the answers of its children.
? Why does a node often return two values?
* The parent must know what happens if the node is used, and if it is not
- One value is a backup
- One for the left and one for the right child
- To save memory
= For example: the best result with this node, and the best without it.

=== ahocorasick
? What is a failure link?
* It leads to the longest ending of what you read that is also the start of a pattern
- It leads back to the start of the text
- It marks an error in the text
- It leads to the next pattern in the list
= So no letter of the text is read twice.
? How does the search time change with 10 times more patterns?
* Hardly at all, apart from the additional matches
- It is 10 times longer
- It is 100 times longer
- It becomes shorter
= That is the reason to use it.

=== palindrome
? Why are there 2n - 1 centres in a text with n letters?
* A centre can be a letter, or the gap between two letters
- Each letter is used twice
- The first letter does not count
- Palindromes have two halves
= "aba" has a letter in the middle, "abba" has a gap.
? What does Manacher's algorithm use to be fast?
* The mirror position inside a palindrome that is already known
- A hash of every part
- A sorted list of all endings
- Two threads
= What is true on the left side is also true on the right side.

=== numbers
? gcd(48, 18) is
* 6
- 3
- 12
- 2
= 48 % 18 = 12, 18 % 12 = 6, 12 % 6 = 0.
? How many multiplications does fast power need for x^1000?
* Fewer than 20
- 999
- About 500
- Exactly 10
= Square again and again: about 2 x log2(1000) at most.

=== reservoir
? You keep 1 item from a stream. Item number 10 arrives. With which chance does it replace the kept one?
* 1 in 10
- 1 in 2
- 9 in 10
- Always
= Then after n items each one was kept with chance 1/n.
? When do you need this method?
* When you do not know how many items will come
- When the list is in memory and you know its length
- When you need the largest items
- When items must be sorted
= If you know the length, simply choose random positions.

=== ring
? One of 10 servers leaves. How many keys move with consistent hashing?
* About 1 in 10
- Almost all
- None
- Half
= Only the keys of the lost server must find a new home.
? Why does each server get many places on the ring?
* So that the load is even, and a lost server is replaced by many others
- To make the search faster
- To store more keys
- To avoid using a hash function
= With one place each, some servers would get much larger parts.

=== ratelimit
? A token bucket holds 5 tokens and gets 1 per second. It is full. How many requests can pass at once?
* 5
- 1
- 6 per second for ever
- None
= The size of the bucket allows a short burst. The refill decides the long-term speed.
? What is the weakness of one simple counter per minute?
* Twice the limit can pass around the change of the minute
- It needs too much memory
- It blocks the first request
- It cannot count above 60
= One full load at the end of a minute and one at the start of the next.

=== concurrent
? Two threads run `count += 1` at the same time without a lock. What can happen?
* One of the two additions is lost
- The program always crashes
- The count goes up by 3
- Nothing: it is one step
= Both read the same old value, and both write the same new value.
? How do you avoid a deadlock with two locks?
* All threads take the locks in the same order
- Use more threads
- Take each lock twice
- Never release a lock
= Then no two threads can wait for each other in a circle.

=== basics
? `nums = [4, 9, 7]`. What is `nums[1]`?
* 9
- 4
- 7
- 1
= Positions start at 0. So position 1 is the second item.
? What is `17 % 5`?
* 2
- 3
- 3.4
- 12
= 5 fits three times into 17, and 2 are left.
? `x = 3`, then `x = x + 4`, then `x = x * 2`. What is x?
* 14
- 7
- 11
- 3
= 3, then 7, then 14. Each line uses the newest value.

=== sweep
? 1,000 visits last between one minute and one year. How many moments must a sweep look at?
* 2,000: one start and one end for each visit
- All minutes of the year
- 1,000,000: every pair
- 1,000: only the starts exist
= Between two events nothing changes.
? One meeting ends at 10 and another starts at 10. They may share a room. Which event comes first?
* The end
- The start
- It never matters
- Neither: they cancel each other in every problem
= If the start came first, you would count one room too many.

=== euler
? A connected map has exactly two places with an odd number of roads. Can you use every road once?
* Yes, if you start at one of them and end at the other
- Yes, from any start
- No
- Only if the map has no circles
= The start and the end are the only places that may have an odd number.
? Which problem is *not* an Euler path?
* Visit every city exactly once
- Drive through every street exactly once
- Lay all domino stones in one line
- Use every ticket exactly once
= Every *place* once is the Hamilton path. No fast method is known for it.

=== digitdp
? N is 325, and you have written the digits 3 and 1. May the next digit be 9?
* Yes, because 31_ is already smaller than 32_
- No, because 9 is larger than 5
- Only if the sum allows it
- Only at the last place
= Once a digit is smaller than in N, all later digits are free.
? How do you count matching numbers from A to B?
* count(B) - count(A - 1)
- count(B) - count(A)
- count(B - A)
- count(A) + count(B)
= With count(A) you would also remove A itself.

=== geometry
? The cross product of a, b, c is 0. What do you know?
* The three points are on one line
- There is a left turn
- Two points are equal, always
- The angle is 90 degrees
= No area is between them. Equal points are only one possible reason.
? Why not calculate angles?
* They are slower and have rounding errors
- Angles do not exist in programs
- Angles need whole numbers
- They work only for triangles
= The sign of the cross product is exact with whole numbers.
