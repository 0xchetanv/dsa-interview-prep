# The interview method
id: method
summary: A repeatable way to go from an unknown question to tested code in 45 minutes.
---
## The problem it solves
Most people who fail a coding interview know enough algorithms. They fail because they start coding too early, solve the wrong problem, go silent, or run out of time with broken code.

A fixed method removes those risks. You always know what to do next, even when you have never seen the question.

## How it works
1. **Clarify (3-5 min).** Repeat the problem in your own words. Ask about input size, value range, duplicates, empty input, sorted or not, and what to return when there is no answer.
2. **Make examples (2 min).** Write one normal case and one strange case. Work out the answers by hand. These become your tests.
3. **State the brute force (2 min).** Say the simple solution and its cost. This proves you understand the problem and gives you something to improve.
4. **Find the waste (5-10 min).** Ask: what work does the brute force repeat? A good data structure is a way to stop repeating that work.
5. **Agree on the plan (1 min).** Say the approach, time and space. Ask "Does this sound right before I code?"
6. **Code (15 min).** Use clear names and small helper functions. Say what each block is for, not what each character does.
7. **Test (5 min).** Walk through your example line by line using real values. Then try empty, one item, all equal, and largest size.
8. **Discuss (rest).** Trade-offs, what changes at 1000x the data, how you would run it in production.

## Finding the right tool
Use the input size as a hint. A typical judge or service handles very roughly 10^8 simple steps per second in a compiled language, and about 10 to 100 times fewer in plain Python.

| Largest n | Cost that usually fits | Typical tools |
|---|---|---|
| 10-12 | O(n!) | All permutations |
| 20-25 | O(2^n) | Subsets, bitmask DP |
| 500 | O(n^3) | Interval DP, Floyd-Warshall |
| 5,000 | O(n^2) | 2D DP, all pairs |
| 10^6 | O(n log n) or O(n) | Sort, heap, two pointers, hash map |
| 10^9 or more | O(log n) or O(1) | Binary search, math |

## What is different at principal level
Interviewers usually expect the same correct code from everyone. The difference is in the judgement around it. Companies vary, but these signals are widely valued:

- **You shape the problem.** You ask which constraint matters most: speed, memory, simplicity, or cost of change.
- **You compare options.** You give two real choices, say when each wins, and pick one with a reason.
- **You know the real machine.** You talk about cache misses, memory use, garbage collection, disk and network, not only Big-O.
- **You see failure.** Hostile input, overflow, skewed data, races, and what happens when data no longer fits in memory.
- **You keep it simple.** You can say "n is 200, so I would ship the simple loop" and defend it.

## Pros and cons
+ Works on questions you have never seen
+ Makes your thinking visible, so you earn credit even without a perfect solution
+ Finds misunderstandings before they cost you 20 minutes
- Feels slow at first, and needs practice out loud
- Can sound scripted if you list steps instead of thinking
- Some interviewers want to move faster, so read their signals and shorten the early steps

## Traps
- **Silence.** If you need to think, say "Give me one minute to think about how to avoid the inner loop."
- **Ignoring hints.** A hint is help. Stop, repeat it back, and use it.
- **Jumping to a known trick.** If you have seen the problem before, tell the interviewer. Then still explain why the approach works.
- **Claiming it works without a test.** Trace it. Finding your own bug is a good signal.

## Q&A
? What do you do when you are completely stuck?
Solve a smaller or easier version. Remove one constraint, sort the input, or assume it fits in a hash map. Then ask what breaks when the constraint returns. Say this aloud, because the interviewer can then guide you.
? The interviewer says "can you do better?" What do you check first?
Compare your cost with the lower bound. If you must read all the input, you cannot beat O(n) time. If you are already there, the question is probably about space, constant factors, or doing it in one pass.
? How do you talk about a trade-off well?
Name two options, name the thing that decides between them, then choose. For example: "A hash map gives O(1) average lookup. A sorted array uses less memory and supports ranges. We need ranges, so I choose the sorted array."
? When is the brute force the right final answer?
When n is small and bounded, the code runs rarely, or clear code matters more than speed. State the limit at which you would change it, and how you would notice you had reached it.
? How would you answer "how do you know it is correct?"
Give the invariant: a statement that is true before and after each step of the loop. Show it is true at the start, that each step keeps it true, and that it gives the right answer at the end. Then show the loop always stops.

## Quiz
? n can be 20. Which cost is a strong hint for the expected solution?
* O(2^n)
- O(n) only
- O(n!)
- O(log n)
= 2^20 is about one million, which is fine. 20! is about 2.4 x 10^18, which is not.
? What is the best thing to do right after you understand the question?
* Give examples and state the brute force with its cost
- Start coding the optimal solution
- Ask the interviewer for the pattern
- Discuss how to deploy it
= The brute force is a baseline. The optimisation comes from seeing what it wastes.
