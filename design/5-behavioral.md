=== chain
title: Chain of responsibility: pass it on
short: Chain of responsibility
kind: Pattern
aka: handler chain, middleware
summary: A request goes from one handler to the next until somebody takes care of it.
use: Several handlers could be responsible, and the sender does not know which; Checks that run one after the other, and each may stop; The order must be configurable
avoid: You know exactly who is responsible: call directly; Every request must be handled, but nobody guarantees it
remember: Each handler: do it, or pass it on; Always think about the end of the chain; Order is part of the behavior
words: Handler = One link of the chain; Middleware = Handlers around a web request; Fallthrough = A request reaches the end and nobody took it
like: You call a **help line**. The first person can solve simple questions: a new password. If they cannot help, they connect you to a technician. If the technician cannot help either, the call goes to an engineer. You do not need to know who is responsible. You call **one number**. And each person knows only two things: what they can do themselves, and who is next. If the engineer cannot help, somebody must at least say so. A call that rings for ever is the worst answer.
real: **Every web server works this way.** A request passes through a list of small parts: is it too large? Is the user logged in? Too many requests per minute? Only then does it reach your function. Each part may stop the request with an answer such as "401, please log in". In a browser it is similar: a click on a button first goes to the button, then to the box around it, then to the page, until somebody handles it. This is called *bubbling*.
## What is it?
You have a request and several parts that could handle it. Instead of a long `if` chain, you put the parts **in a row**. Each part looks at the request and decides: "I do it", or "next, please".

### See a request for money
@ .60~euros .→ +team~leader :: Up to 100, the team leader decides. The request ends here.
@ .900~euros .→ *team~leader .→ +manager :: Too much for the leader. They pass it on. The manager may decide up to 1,000.
@ .90,000~euros .→ *team~leader .→ *manager .→ *director .→ .nobody? :: And at the end of the chain? Without a last handler, the request disappears without a sound. So always add an end: "refused".

### Two kinds of chains
- **One handles it:** the first responsible one takes it, then it stops. Example: the help line.
- **All may look:** each one does something and passes it on, or stops it. Example: checks for a web request.
## Flow
You, Leader, Manager, Director
You > Leader: approve(900) :: You always ask the first link.
Leader > Leader: 900 > 100 :: The leader may decide only up to 100.
Leader > Manager: approve(900) :: So the request goes to the next one. The leader knows only this one neighbor.
Manager > Manager: 900 <= 1000 :: This is within the limit.
Manager -> You: "yes, manager" :: The director was never asked.
You > Leader: approve(90000) :: A much larger request.
Leader > Manager: approve(90000) :: Passed on.
Manager > Director: approve(90000) :: Passed on again.
Director -> You: "refused" :: The last link always gives an answer.
## Concept
### Two ways to build it
| Way | How | Good for |
|---|---|---|
| Linked | Each handler knows the next one | Handlers that work before *and* after the rest |
| List | A loop asks one after the other | Simple, easy to see and to test |

In Python, a list of functions is often enough. The first one that does not return `None` wins.

### Before and after
In web middleware, each part calls the next one itself: `answer = next(request)`. So it can also do something with the *answer*, for example measure the time. This is very close to the decorator.
## Under the hood
### The order decides about security and cost
Cheap checks first: a check of the size costs nothing, a check in the database costs 2 ms. In an attack with 100,000 requests, this is the difference between "fine" and "down". But a check that protects data must stand *before* everything that gives out data.

### Finding errors
"Who swallowed my request?" is the typical question. Write into the log which handler took it. A request that nobody takes must be an error, and not silence.
## Problem
```python
def approve(amount):
    if amount <= 100: ...
    elif amount <= 1000: ...
    elif amount <= 50000: ...
```

In another country there are other limits and one more level. The function grows, and the order is baked in.
## Why
**Decorator** normally passes on *always*, and adds something. **Chain** may *stop*. **Strategy** chooses one way *before* the call, a chain finds out *during* the call. **Command** describes the request itself, and often travels through a chain.
## Pros and cons
+ The sender does not know who handles it
+ Handlers can be added, removed and sorted
+ Each handler is small and testable
- A request can fall through the end
- It is hard to see who handled it
- A long chain costs time for each request
## Worked example
A comment on a website passes three checks: "too long?" (no cost), "forbidden words?" (1 ms), "spam?" (asks a service, 80 ms). In this order, a comment with 50,000 letters is refused at once. In the opposite order, each one costs 80 ms first. If 30 percent of comments fail in the first two checks, you save 30 percent of the calls to the service, and also their price.
## Code
```python
class Approver:
    def __init__(self, name, limit, next_one=None):
        self.name, self.limit, self.next_one = name, limit, next_one

    def approve(self, amount):
        if amount <= self.limit:
            return f"yes, {self.name}"
        if self.next_one is None:           # the end of the chain gives an answer too
            return "refused"
        return self.next_one.approve(amount)


chain = Approver("leader", 100, Approver("manager", 1000, Approver("director", 50_000)))
print(chain.approve(60))                    # yes, leader
print(chain.approve(900))                   # yes, manager
print(chain.approve(90_000))                # refused


def too_long(text):
    return "too long" if len(text) > 20 else None


def bad_word(text):
    return "bad word" if "spam" in text else None


def check(text, checks=(too_long, bad_word)):   # the same idea with a list
    return next((r for c in checks if (r := c(text))), "ok")


print(check("hello"), "/", check("buy spam"))  # ok / bad word
```
## Questions
? What is the chain of responsibility?
A request goes along a chain of handlers. Each one handles it or passes it on. The sender knows only the beginning, and the chain can be put together freely.
? Where do you meet it in practice?
In the middleware of web frameworks, in the handling of events in a browser, in log systems with levels, and in approval processes.
## Critical thinking
? A login check stands behind the cache in your chain. What can happen?
A page of user A is stored, and user B gets it from the cache before anybody checks B. Checks of rights must come first, or the stored answer must include the user in its key.
? When would you use a table instead of a chain?
When a key says directly who is responsible, for example the type of a message. A table finds it in one step, and a chain asks everybody.
## FAQ
? May several handlers work on one request?
In the strict pattern, one handles it. In practice, the second version, in which all may look, is even more common.
? Is `try/except` such a chain?
Yes, in spirit. An error goes up through the calls until somebody catches it. If nobody does, the program ends.
## Quiz
? What must the end of every chain do?
* Give a clear answer, also if nobody was responsible
- Start again at the beginning
- Nothing
- Delete the request
= Otherwise requests disappear without a trace.
? Which check comes first against a flood of requests?
* The cheapest one that refuses many
- The most expensive one
- The one from the database
- The order does not matter
= Then most bad requests cost almost nothing.

=== command
title: Command: an action as an object
short: Command
kind: Pattern
aka: action, transaction
summary: Put an action with everything that it needs into an object. Then you can store it, send it, repeat it and undo it.
use: Undo and redo; Actions wait in a queue or run later; You must record who did what; The same action from a button, a menu and a key
avoid: A simple call is enough; In languages with functions as values, when neither undo nor storage is needed
remember: A call becomes a thing; Undo needs the old value or the opposite action; Store commands in a list, and you get history for free
words: Receiver = The object that does the real work; Invoker = Who starts the command, such as a button; Undo = Take the last action back; Macro = A command made of several commands
like: In a restaurant, you do not call into the kitchen. The waiter writes your wish on a **piece of paper**: "table 4, one soup, no salt". This paper is more than a word. It can hang in a row with others and wait. It can be given to any cook. At the end of the evening, one can count the papers. And if you change your mind, the waiter takes the paper **away** before the soup is cooked. A spoken word can do none of this.
real: **Ctrl+Z in every editor.** Each action, such as "delete the word at position 120", is stored as an object in a list. Undo takes the last one and does the opposite. Work queues are the same idea across computers: "send an e-mail to Ana" is written as a message and stored in a queue, and another machine does it later, or again if the first try failed. Databases first write each change into a log, so that they can repeat it after a power failure.
## What is it?
Normally, an action is a **call**: it happens, and then it is gone. A command turns it into an **object**. The object contains *what* is to be done, *with what*, and often *how to take it back*.

### See what you can do with an object
@ .call .→ delete(120,~5) .→ *gone :: A call happens and leaves nothing behind.
@ .object .→ !Delete | .keeps 120 5 "hello" :: The object remembers the position, the length and also the deleted text.
@ .history !Insert !Bold +Delete | .undo .→ +Delete | .puts~back "hello" :: All objects are in a list, a stack. Undo takes the top one and asks it to take itself back.

### Undo and redo are two stacks
Undo: take the last one from the "done" stack, take it back, and put it on the "undone" stack. Redo: the other way round. If the user does something **new**, the "undone" stack is emptied: this future no longer exists.
## Flow
User, Editor, Insert, Text
User > Editor: type "abc" :: The user types something.
Editor > Insert: Insert(0, "abc") :: The editor makes an object of this action.
Editor > Insert: do() :: It starts the action.
Insert > Text: insert(0, "abc") :: The command knows what must be done with the text.
Editor > Editor: put on the stack :: Now the action is remembered.
User > Editor: Ctrl+Z :: The user wants to go back.
Editor > Insert: undo() :: The editor takes the last command and asks it to take itself back.
Insert > Text: remove(0, 3) :: Only the command knows how to do this.
## Concept
### The roles
| Role | Here | Knows |
|---|---|---|
| Command | `Insert` | What, with what, and how back |
| Receiver | Text | How the work is done |
| Invoker | Editor, button | Only `do()` and `undo()` |

### Two ways to go back
- **Opposite action:** insert and remove. Needs little memory, but each action must have an opposite.
- **Old state:** store what was there before (see "Memento"). Works always, but needs more memory.

"Delete" shows that you need both: to take it back, you must remember the deleted text.
## Under the hood
### Commands that travel
If a command goes into a queue or to another computer, new questions arise. It must be turned into **data**: a name and values, not a function. It can arrive **twice**. So give it an ID, and let the receiver remember which IDs are done. This is called *idempotent*. And it can be read by a program that is **older or newer** than the sender.

### The log as the truth
If you store all commands or events, you can calculate every earlier state again. This is the idea of *event sourcing*. It gives a complete history, but it needs much more care, for example when the format changes after three years.
## Problem
```python
button.on_click = lambda: text.delete(120, 5)      # how do you take this back?
```

The function has run. Nobody knows any more what was at position 120.
## Why
**Strategy** also puts behavior into an object, but it says *how* something is done. A command says *what* is to be done, and can wait. **Memento** stores a state, a command stores an action. If you need only "call this later", a normal function is enough.
## Pros and cons
+ Undo, redo, repeat and record
+ Actions can wait, be sorted and be sent
+ A button does not need to know what it starts
- One small class for each action
- Every new action needs a correct undo
- Stored commands become old when the program changes
## Worked example
The text is "cat". Command 1: insert "s" at 3, which gives "cats". Command 2: delete 1 letter at 0. It remembers "c", and the text is "ats". Undo: command 2 puts "c" back at 0, "cats". Undo: command 1 removes 1 letter at 3, "cat". Redo: command 1 again, "cats". Now the user types "!": the stack for redo is emptied, because command 2 no longer fits this new text.
## Code
```python
class Insert:
    def __init__(self, at, text):
        self.at, self.text = at, text

    def do(self, s):
        return s[:self.at] + self.text + s[self.at:]

    def undo(self, s):
        return s[:self.at] + s[self.at + len(self.text):]


class Delete:
    def __init__(self, at, length):
        self.at, self.length, self.old = at, length, ""

    def do(self, s):
        self.old = s[self.at:self.at + self.length]     # remember it for undo
        return s[:self.at] + s[self.at + self.length:]

    def undo(self, s):
        return s[:self.at] + self.old + s[self.at:]


class Editor:
    def __init__(self, text=""):
        self.text, self.done, self.undone = text, [], []

    def run(self, command):
        self.text = command.do(self.text)
        self.done.append(command)
        self.undone.clear()                 # a new action ends the old future

    def undo(self):
        if self.done:
            command = self.done.pop()
            self.text = command.undo(self.text)
            self.undone.append(command)

    def redo(self):
        if self.undone:
            command = self.undone.pop()
            self.text = command.do(self.text)
            self.done.append(command)


e = Editor("cat")
e.run(Insert(3, "s"))
e.run(Delete(0, 1))
print(e.text)                               # ats
e.undo()
e.undo()
print(e.text)                               # cat
e.redo()
print(e.text)                               # cats
```
## Questions
? How do you implement undo and redo?
Each action is a command with `do` and `undo`. Done commands lie on one stack. Undo moves the top one to a second stack, and redo moves it back. A new action empties the second stack.
? What does the command pattern give you besides undo?
Actions can be stored, sent to another computer, delayed, repeated after an error, recorded for a check, and joined into one larger action.
## Critical thinking
? "Send e-mail" is a command. What does undo mean?
You cannot take back a sent e-mail. Either delay the sending by some seconds, as Gmail does, or send a correction. Some actions have no opposite, only a compensation.
? A worker takes "charge 50 euros" from the queue and crashes after charging. What now?
The queue gives the command to another worker, and the customer pays twice. The command needs an ID, and the payment service must refuse the same ID a second time.
## FAQ
? Is a function in a variable a command?
Yes, the simplest one. As soon as you need undo, a name for the log or storage, make a class or a data record of it.
? How long should the undo list be?
Limit it by number or by memory. Old entries fall out at the bottom, so a double-ended queue fits well.
## Quiz
? You undo two actions and then type something new. What happens to redo?
* It is emptied
- It stays as it is
- It is carried out
- It is added to undo
= The undone actions belong to a text that no longer exists.
? What must a delete command remember?
* The deleted text and its position
- Only the position
- The whole program
- Nothing
= Without the text, it cannot be put back.
## Practice
### Undo and redo | Medium | Two stacks
Write a class `Counter()` with `add(n)`, `undo()`, `redo()` and `value`. `undo()` takes back the last `add`, and `redo()` does it again. A new `add` empties the list for redo. If there is nothing to undo or redo, nothing happens.
@hint What must you remember to take `add(5)` back? Only the 5.
@approach Keep two lists of numbers. `undo` moves a number from the first to the second and subtracts it. `redo` does the opposite.
@cost O(1) per action, O(number of actions) memory.
```python
class Counter:
    def __init__(self):
        self.value, self.done, self.undone = 0, [], []

    def add(self, n):
        self.value += n
        self.done.append(n)
        self.undone = []

    def undo(self):
        if self.done:
            n = self.done.pop()
            self.value -= n
            self.undone.append(n)

    def redo(self):
        if self.undone:
            n = self.undone.pop()
            self.value += n
            self.done.append(n)
```
@followup Add `multiply(n)`. Why is dividing not always a safe undo, for example for `multiply(0)`?
@checks
> c = Counter()
> c.add(5); c.add(3); c.undo()
c.value == 5
> c.redo()
c.value == 8
> c.undo(); c.add(1); c.redo()
c.value == 6
> c.undo(); c.undo(); c.undo()
c.value == 0

=== interpreter
title: Interpreter: a small language of your own
short: Interpreter
kind: Pattern
aka: rule engine, expression tree
summary: Each rule of a small language becomes a class, and a sentence becomes a tree that can be evaluated.
use: Users write their own rules, filters or formulas; The language is small and stable; The same expression is evaluated for many inputs
avoid: The language grows: take a parser tool or an existing language; Ever running text from users with eval
remember: A sentence is a tree; Each node answers evaluate, and asks its children first; Never use eval on foreign text
words: Expression = A piece that has a value, such as age > 18; Syntax tree = The expression as a tree; Terminal = A leaf, such as a number or a name; Parser = Turns text into the tree
like: A **pocket calculator for sentences**. Take "2 + 3 x 4". You do not read it from left to right. You first see the small part "3 x 4", which is 12, and then "2 + 12". So in your head there is a tree: at the top is the plus, on its left the 2, on its right the small task "3 x 4". Each small task is solved by the same rule: **first the parts, then the whole**. The interpreter pattern builds exactly this tree.
real: **Filters, formulas and search boxes.** A cell in a spreadsheet with `=A1*2+B1` becomes a tree and is evaluated again whenever A1 changes. SQL conditions, regular expressions and templates work in the same way. In a shop, marketing writes rules such as "country is Italy AND total > 100", and the program checks them for each order, without a new release.
## What is it?
You need a small language: for filters, prices or rules. The pattern says: write **one class for each kind of building block**. A sentence is then a tree of such objects. Each one can say what its value is.

### See the tree
@ .age~>~18~AND~member :: This is the rule as text.
@ .AND .→ !age>18 !member :: As a tree: at the top is AND. Under it are two smaller questions.
@ .Ana~age~30~member~yes .→ !age>18~yes !member~yes .→ .AND +yes :: The leaves answer first. Then the AND joins the answers.
@ .Ben~age~12~member~yes .→ *age>18~no !member~yes .→ .AND *no :: The same tree, with other data. The rule did not have to be read again.

### Who builds the tree?
The pattern describes only the tree and its evaluation. Turning text into the tree is the task of a *parser*. Often you do not need one: the user clicks the rule together, or it is stored as JSON.
## Flow
Shop, And, Greater, Member
Shop > And: evaluate(ana) :: The shop asks the top of the tree and passes the data.
And > Greater: evaluate(ana) :: AND cannot answer alone. It asks its left child.
Greater -> And: 30 > 18: True :: A leaf looks into the data and answers.
And > Member: evaluate(ana) :: Then it asks the right child.
Member -> And: True :: This leaf answers as well.
And -> Shop: True :: Both are true, so AND is true.
## Concept
### The roles
| Role | Example |
|---|---|
| Expression | The common call `evaluate(data)` |
| Terminal | A number, a field, a comparison |
| Non-terminal | `And`, `Or`, `Not`, `Plus`: they have children |
| Context | The data: the values of the fields |

This is a composite with the question "what is your value?".

### When is it too much?
For five kinds of blocks, it is wonderful. When users ask for variables, loops and functions, you are building a programming language. Then take a finished one that can be limited safely.
## Under the hood
### From text to tree
"2 + 3 x 4" needs rules about which sign binds more strongly. The usual methods are *recursive descent*, with one function for each level, or two stacks, one for numbers and one for signs (see the page "Stacks").

### Never eval
`eval(text)` in Python runs *any* code. A "formula" can delete files or read passwords. Removing dangerous words does not help: there is always another way. With your own tree, only what you wrote a class for is possible. Limit the depth and size as well, so that nobody sends a tree with a million levels.

### Faster
For one million rows, the many small calls are slow. Databases therefore translate the tree into machine code or evaluate whole columns at once.
## Problem
```python
if customer.country == "IT" and order.total > 100: price *= 0.9
if customer.age < 26 or customer.is_student: price *= 0.85
# marketing wants a new rule each week, and each one needs a release
```
## Why
**Composite** gives the structure, **interpreter** gives it a meaning. **Visitor** fits if you want to do *several* things with the same tree: evaluate, print, simplify. **Strategy** is enough if there are only a few fixed rules.
## Pros and cons
+ Rules change without a new release
+ New building blocks are small classes
+ Only what you allow is possible
- Many small classes
- Slow for large data
- Languages always grow, and good error messages are a lot of work
## Worked example
The rule (total > 100 AND country = IT) OR vip for an order with total 80, country IT, vip yes. The leaves: 80 > 100 is no, IT = IT is yes, vip is yes. AND: no and yes is no. OR: no or yes is **yes**. The order gets the discount. If you store with each node what it answered, you can even show the customer service *why*.
## Code
```python
class Field:
    def __init__(self, name):
        self.name = name

    def evaluate(self, data):
        return data[self.name]


class Greater:
    def __init__(self, field, limit):
        self.field, self.limit = field, limit

    def evaluate(self, data):
        return self.field.evaluate(data) > self.limit


class And:
    def __init__(self, left, right):
        self.left, self.right = left, right

    def evaluate(self, data):               # first the parts, then the whole
        return self.left.evaluate(data) and self.right.evaluate(data)


class Not:
    def __init__(self, inner):
        self.inner = inner

    def evaluate(self, data):
        return not self.inner.evaluate(data)


rule = And(Greater(Field("age"), 18), Not(Field("blocked")))
print(rule.evaluate({"age": 30, "blocked": False}))  # True
print(rule.evaluate({"age": 30, "blocked": True}))   # False
print(rule.evaluate({"age": 12, "blocked": False}))  # False
```
## Questions
? What is the interpreter pattern?
Each building block of a small language is a class with a method `evaluate`. A sentence is a tree of these objects. A node first evaluates its children and then joins their results.
? Why not simply use `eval`?
Because it runs any code that a user writes. Your own tree can do only what you allow.
## Critical thinking
? Marketing wants rules without programmers. What do you ask before you build a language?
How many kinds of rules are there really? Often three forms with two numbers each cover 95 percent, and a simple input form is safer and faster than any language.
? The rule must be checked for 50 million customers. What do you change?
Do not load all of them. Translate the tree into a condition for the database, so that it can use an index. This is another way to walk through the same tree.
## FAQ
? Is Python itself an interpreter in this sense?
Partly. Python also builds a tree from your text, but then turns it into simple instructions (bytecode) and runs those.
? Is this pattern asked in interviews?
Rarely by name. But "write a calculator" and "design a filter" are common, and this is the solution.
## Quiz
? Which part of "2 + 3 x 4" is at the top of the tree?
* The plus
- The times
- The 2
- The 4
= The last calculation is at the top. The product is one of its children.
? Why does your own tree protect you?
* Only the building blocks that you wrote can run
- It is encrypted
- It is faster than eval
- Users cannot see it
= A class for "delete file" does not exist, so nobody can use it.
## Practice
### Evaluate a small rule tree | Medium | First the parts, then the whole
A rule is a tuple. `("num", 5)` has the value 5. `("add", a, b)` and `("mul", a, b)` calculate with two rules. `("if", c, a, b)` has the value of `a` if `c` is not 0, otherwise of `b`. Write `evaluate(rule)`.
@hint What is the answer for `("num", 5)`? And what do you need before you can answer `("add", a, b)`?
@approach Look at the first part. For a number, return it. Otherwise evaluate the children first. For "if", evaluate only the branch that is needed.
@cost O(number of nodes).
```python
def evaluate(rule):
    kind = rule[0]
    if kind == "num":
        return rule[1]
    if kind == "add":
        return evaluate(rule[1]) + evaluate(rule[2])
    if kind == "mul":
        return evaluate(rule[1]) * evaluate(rule[2])
    if kind == "if":
        return evaluate(rule[2]) if evaluate(rule[1]) else evaluate(rule[3])
    raise ValueError(kind)
```
@followup Add `("var", "x")` for values from outside. Which argument does the function need now?
@checks
evaluate(("add", ("num", 2), ("mul", ("num", 3), ("num", 4)))) == 14
evaluate(("if", ("num", 0), ("num", 1), ("num", 7))) == 7
evaluate(("num", 9)) == 9

=== iterator
title: Iterator: one after the other
short: Iterator
kind: Pattern
aka: cursor, generator
summary: Walk through a collection without knowing how it is stored inside.
use: The same loop for lists, trees, files and results from a network; The data is too large to load at once; Several walks at the same time
avoid: You need random access, such as item number 500; Changing the collection during the walk
remember: Two calls are enough: is there another one, and give it to me; The bookmark belongs to the walk, not to the book; In Python, yield writes it for you
words: Iterable = Something that you can walk through; Iterator = The bookmark of one walk; Generator = A function with yield that returns values one by one; Lazy = A value is calculated only when it is needed
like: A **bookmark in a book**. The book does not know where you are. The bookmark knows. You and your sister can read the same book with **two bookmarks**, and you do not disturb each other. You also do not need to know how the pages are bound. You need only "next page" and "is there another one?". And you do not have to carry the whole library home: you read page by page.
real: **Reading a log file with 50 GB on a laptop with 16 GB.** `for line in file:` works without a problem. The file object gives you one line at a time and forgets the last one. Results from a database work in the same way, and so do web services that give their data page by page: the program asks for the next page only when the loop needs it.
## What is it?
A list, a tree, a file: inside, they are completely different. But often you want only one thing: **each item once**. An iterator is a small object that remembers how far you are, and gives you the next item.

### See the bookmark
@ .list 4 7 9 | .walk~1 _ *here _ | .walk~2 _ _ *here :: Two walks through the same list. Each has its own position.
@ .next? .→ +7 .→ .next? .→ +9 .→ .next? .→ *end :: The caller always makes the same call, until there is nothing more.

### See it for a tree
@ .4 .→ 2 6 | .2 .→ 1 3 :: A tree. In which order do you visit it, and how do you remember the way back?
@ .next .→ +1 +2 +3 +4 +6 :: The iterator does this for you. The loop looks exactly as with a list.

### Python's gift: `yield`
In many languages, you write a class with a position. In Python, a function with `yield` is enough. At each `yield`, it gives out a value and **pauses**. At the next call, it continues from there, with all its variables.
## Flow
Loop, Tree, Walk
Loop > Tree: iter() :: The loop asks the tree for a new walk.
Tree > Walk: create, at the start :: The tree creates a bookmark. It does not keep the position itself.
Loop > Walk: next() :: Give me the next one.
Walk -> Loop: 1 :: The walk knows the way through the tree.
Loop > Walk: next() :: Again the same call.
Walk -> Loop: 2 :: The loop does not know that this is a tree.
Loop > Walk: next() :: At some time, nothing is left.
Walk -> Loop: end :: In Python this is the signal StopIteration, and the loop ends.
## Concept
### Who decides about the speed?
| Kind | Who decides? | Example |
|---|---|---|
| External iterator | The caller asks for the next one | `for`, `next()` |
| Internal iterator | The collection calls your function for each item | `forEach` in JavaScript |

With the external one, you can stop at any time, and walk through two collections at once.

### Iterable or iterator?
A **list** is iterable: each `for` starts a new walk. A **generator** is itself the walk: after one time, it is empty. This is a common mistake: the second loop over a generator does nothing, and there is no error.
## Under the hood
### Changing while walking
If you remove items from a list while a loop walks through it, items are skipped, because the positions move. Java throws a `ConcurrentModificationException` where it notices, Python does so for dictionaries. Walk over a copy, or collect the changes and make them afterwards.

### Pages from a database
"Give me rows 100,001 to 100,020" (`OFFSET`) makes the database read and throw away 100,000 rows. And if somebody inserts a row, you see one twice. Better is a **cursor**: "give me 20 rows after ID 58213". With an index, this is always fast, and stable. It is the same idea: the bookmark is part of the question.
## Problem
```python
i = 0
while i < len(items.data): x = items.data[i]; i += 1       # for the list
node = items.head
while node: x = node.value; node = node.next               # for the chain
```

Each user of the collection knows its inside. If the inside changes, all loops break.
## Why
**Visitor** brings an *action* to the items, an iterator brings the *items* to you. For a **composite**, an iterator can make a flat list out of the tree. If you must jump to any place, you need an index, and not an iterator.
## Pros and cons
+ The same loop for all collections
+ Works with endless or huge data
+ Several walks at the same time
- Only forwards, and normally only once
- Dangerous if the collection changes
- A little slower than direct access
## Worked example
You want the first 3 errors in a file with 100 million lines. Version 1: read all, filter, take 3. It needs gigabytes and minutes. Version 2: three generators in a row: `lines` gives one line, `errors` lets only errors through, `first(3)` stops after three. If the third error is in line 5,000, exactly 5,000 lines are read. Each part asks the part before it only when it needs something.
## Code
```python
class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

    def __iter__(self):                     # a new walk for each loop
        if self.left:
            yield from self.left
        yield self.value
        if self.right:
            yield from self.right


class Countdown:                            # the same by hand, without yield
    def __init__(self, n):
        self.n = n

    def __iter__(self):
        return self

    def __next__(self):
        if self.n == 0:
            raise StopIteration
        self.n -= 1
        return self.n + 1


def endless():
    n = 0
    while True:                             # no problem: it pauses at each yield
        yield n * n
        n += 1


tree = Node(4, Node(2, Node(1), Node(3)), Node(6))
print(list(tree), list(tree))               # [1, 2, 3, 4, 6] [1, 2, 3, 4, 6]
print(list(Countdown(3)))                   # [3, 2, 1]
print([x for x, _ in zip(endless(), range(5))])  # [0, 1, 4, 9, 16]
```
## Questions
? What is the difference between an iterable and an iterator in Python?
An iterable can start a walk: it has `__iter__`. An iterator is one walk: it has `__next__` and remembers its position. A list is iterable but not an iterator. A generator is both, and can be used only once.
? What are the advantages of a generator?
It calculates one value at a time. So it needs almost no memory, can be endless, and stops as soon as the caller has enough.
## Critical thinking
? An API gives pages with `offset` and `limit`. What goes wrong with page 5,000?
The database reads all earlier rows and throws them away. And new rows move the pages, so that items appear twice or are missed. Use a cursor: "after this ID".
? Two threads use the same iterator. What happens?
Both move the same bookmark. Each item reaches only one of them, or the position is damaged. That can be useful to share work, but then you need a lock or a queue.
## FAQ
? Do I ever write this pattern by hand?
Rarely in Python, because of `yield`. In Java or C++ more often. In interviews it is a popular task: "write an iterator for a tree".
? Why is my generator empty the second time?
Because it *is* the walk, and the walk is over. Create a new one, or store the values in a list.
## Quiz
? `g = (x for x in [1, 2])`. What does `list(g)` give the second time?
* `[]`
- `[1, 2]`
- An error
- `[2, 1]`
= A generator can be walked through only once.
? Where should the position of a walk be stored?
* In the iterator
- In the collection
- In a global variable
- Nowhere
= Then several walks can run at the same time.
## Practice
### Iterator for a tree | Medium | A stack as bookmark
Write a class `TreeIterator(root)` for a binary search tree with `has_next()` and `next()`. It returns the values in sorted order. It may use only O(height) memory. Nodes have `val`, `left` and `right`.
@hint Which nodes are you "in the middle of" when you stand at the smallest value?
@approach Keep a stack of nodes whose left side is done. At the start, push the whole left edge. `next` takes the top node, and then pushes the left edge of its right child.
@cost `next` is O(1) on average, memory O(height).
```python
class TreeIterator:
    def __init__(self, root):
        self.stack = []
        self._push_left(root)

    def _push_left(self, node):
        while node:
            self.stack.append(node)
            node = node.left

    def has_next(self):
        return bool(self.stack)

    def next(self):
        node = self.stack.pop()
        self._push_left(node.right)
        return node.val
```
@followup How do you walk backwards, from large to small?
@checks
> it = TreeIterator(TreeNode(4, TreeNode(2, TreeNode(1), TreeNode(3)), TreeNode(6)))
> out = []
> while it.has_next(): out.append(it.next())
out == [1, 2, 3, 4, 6]
TreeIterator(None).has_next() == False

=== mediator
title: Mediator: everybody talks to the middle
short: Mediator
kind: Pattern
aka: controller, hub
summary: Objects do not talk to each other directly, but to one object in the middle that knows the rules.
use: Many objects influence each other, as in a form or a chat; Reusing an object fails because it knows five others
avoid: Only two objects talk to each other; The middle grows into a class that does everything
remember: n x (n - 1) / 2 connections become n; The rules of working together live in one place; Watch the size of the middle
words: Colleague = An object that knows only the mediator; Hub = The middle of a star; Star = A shape in which all lines lead to the middle
like: **Planes and the control tower.** Twenty planes want to land. If each pilot had to agree with all the others, there would be 190 conversations at the same time, and nobody would keep the overview. Instead, each pilot talks only to the tower. "May I land?" "Wait, one is on the runway." The planes do not know each other at all. The rules, who comes first and how much distance is needed, are in **one** place. But if the tower fails, everybody has a problem.
real: **A form with many fields.** You choose a country, and then the list of cities must change, the field for the tax number appears, and the button "Order" is locked until all is filled in. If each field knows the others, nobody can use the city field in another form. In good forms, each field reports only "I have changed" to the form, and the form decides what follows. A chat server is also a mediator: you send to the room, and not to each person.
## What is it?
If many objects talk to each other directly, a net of connections appears. A mediator stands in the **middle**. Each object knows only this one. The middle knows who must react.

### See the connections
@ .objects 5 20 | .connections *10 *190 :: Everybody knows everybody. Each new object must be connected with all the others.
@ .objects 5 20 | .connections +5 +20 :: Everybody knows only the middle.

### Where did the difficulty go?
It did not disappear. The rules, "if the country changes, then ...", are now in the mediator. That is good, because you can **read them in one place**. It is bad if the mediator contains 3,000 lines in the end.
## Flow
Country, Form, City, Button
Country > Form: changed("Italy") :: The country field reports only that it has changed. It knows no other field.
Form > City: options(Rome, Milan) :: The form knows the rule: a new country needs new cities.
Form > Button: disable() :: And without a city, nobody may order.
City > Form: changed("Rome") :: The user chooses a city. The field reports to the middle.
Form > Form: all filled in? :: The form checks its rule.
Form > Button: enable() :: Now the button can be pressed. The city field knows nothing about it.
## Concept
### The roles
| Role | Here | Knows |
|---|---|---|
| Mediator | Form, tower, chat room | All objects and the rules between them |
| Colleague | Field, plane, person | Only the mediator |

### Two ways to report
- **Direct:** `form.changed(self)`. Simple and easy to follow.
- **By events:** the field sends an event, and the form listens (see "Observer"). Then the field does not even know that there is a form.
## Under the hood
### Two mediators in large systems
If an order needs payment, stock and delivery, there are two ways. An **orchestrator** in the middle calls each service and knows the state: a mediator. Or each service reacts to the events of the others: a **choreography**, without a middle. The first one is easier to understand and to repair. The second one has no central point, but nobody can say where an order is stuck.

### The middle as a bottleneck
All traffic goes through one place. In a chat with 100,000 people in one room, each message must be sent 100,000 times. Then the middle must be divided over many machines, by room.
## Problem
```python
class CountryField:
    def on_change(self):
        self.city.reload(self.value)
        self.tax_field.visible = self.value == "IT"
        self.button.enabled = False          # the country field knows the whole form
```
## Why
**Observer** spreads news, and the sender does not know what happens next. **Mediator** decides what happens next. They are often used together. **Facade** simplifies in one direction, and the parts behind it do not know it. Here, all know the middle.
## Pros and cons
+ Few connections, and objects that can be used again
+ The rules between objects are in one place
+ New objects need only one connection
- The middle can become too large
- One central point that can fail or be slow
- One more jump when reading
## Worked example
A smart home: a window opens, and the heating should go down. It is dark and somebody comes, and the light should go on. At first, the window sensor knows the heating. Then the alarm system comes and also wants to know about the window. Now build a `Home`: each sensor reports `home.report("window", "open")`. The rule "window open and winter: heating off" is one line in `Home`. The alarm system is one more line. The sensor has not changed, and works in any other house.
## Code
```python
class Room:                                 # the mediator
    def __init__(self):
        self.people = {}

    def join(self, person):
        self.people[person.name] = person
        person.room = self

    def send(self, sender, text):           # the rule lives here: not to yourself
        for name, person in self.people.items():
            if name != sender and sender not in person.blocked:
                person.receive(f"{sender}: {text}")


class Person:                               # knows only the room
    def __init__(self, name):
        self.name, self.room, self.inbox, self.blocked = name, None, [], set()

    def say(self, text):
        self.room.send(self.name, text)

    def receive(self, message):
        self.inbox.append(message)


room, ana, ben, cho = Room(), Person("Ana"), Person("Ben"), Person("Cho")
for person in (ana, ben, cho):
    room.join(person)
cho.blocked.add("Ana")
ana.say("hello")
ben.say("hi")
print(ana.inbox)                            # ['Ben: hi']
print(ben.inbox)                            # ['Ana: hello']
print(cho.inbox)                            # ['Ben: hi']
```
## Questions
? What does a mediator do?
It stands between objects that influence each other. They report to it, and it decides who must react. So the objects do not need to know each other, and the rules are in one place.
? What is the difference between mediator and observer?
An observer only distributes: "this has happened". A mediator contains the rules: "because this has happened, do that".
## Critical thinking
? Your mediator has 2,000 lines. How do you cut it?
By groups that have nothing to do with each other: address, payment, delivery. Each gets its own small mediator, and a larger one connects only these three.
? Would you coordinate an order over five services with a central orchestrator or with events?
If the order of steps matters and money is involved: an orchestrator that stores its state, because you must know where each order stands. For things that only want to be informed, such as statistics: events.
## FAQ
? Is the controller in MVC a mediator?
Yes, in many cases: it stands between the view and the model.
? Does the mediator need to know the concrete classes?
Better not. Small interfaces are enough: "something that can be locked", "something that has a list".
## Quiz
? 20 objects all talk to each other directly. How many connections are possible?
* 190
- 20
- 400
- 40
= 20 x 19 / 2 = 190. With a mediator there are 20.
? Where are the rules with this pattern?
* In the mediator
- In each object
- In the database
- They are no longer needed
= That is the advantage, and also the danger: it can grow too large.

=== memento
title: Memento: a photo of the state
short: Memento
kind: Pattern
aka: snapshot, saved game
summary: Store the state of an object, so that you can return to it, without showing its inside to others.
use: Undo when there is no simple opposite action; Saved games, drafts and restore points; Try something and go back if it fails
avoid: The state is very large and is saved often; There is a simple opposite action: use commands
remember: The object makes and reads the photo itself; Others keep it, but do not look inside; Save copies, not arrows to living data
words: Snapshot = The state at one moment; Originator = The object whose state is saved; Caretaker = Who keeps the snapshots; Restore = Go back to a snapshot
like: Before you repair a **complicated machine**, you take a photo. If you no longer know where the blue cable belongs, you look at it and put everything back as it was. The photo shows *everything* at one moment. The person who stores the photo does not need to understand the machine: it lies in an envelope. And one thing is important: it must be a **photo and not a mirror**. A mirror always shows the machine of *now*, which is of no help.
real: **Saved games and virtual machines.** Before the last fight, the game stores your position, your things and your health. If you lose, all of it is restored. Virtual machines do the same with a whole computer: take a snapshot, install an update, and go back if something breaks. In databases, a `SAVEPOINT` marks a place inside a transaction, and `ROLLBACK TO` brings you back to it.
## What is it?
You want to be able to go back. The simplest idea: store the whole state **before** the change. The question is only: *who* does it? If the outside reads all fields, it knows the inside of the object, and encapsulation is broken. So the object makes the photo **itself**, and gives it away in a closed envelope.

### See it with a game
@ .game .level !3 .life !80 .→ .save .→ +photo~A :: The game packs its state into an object.
@ .game .level !3 .life *0 :: You lost.
@ .restore~photo~A .→ .game .level +3 .life +80 :: The game opens the envelope and takes the values back.

### See the trap: the mirror
@ .photo .→ *things .← .game :: If the photo only points to the list of things, it is a mirror. When the game changes the list, the photo changes too.
@ .photo .→ +own~copy | .game .→ things :: The photo needs its own copy. Or the state is unchangeable from the start.
## Flow
Player, Game, Saves
Player > Game: save() :: The player wants to save before the fight.
Game > Game: copy level, life, things :: Only the game knows what belongs to its state.
Game -> Player: snapshot :: It gives out a closed envelope.
Player > Saves: push(snapshot) :: Somebody keeps it. They do not look inside.
Player > Game: fight() :: The state of the game changes.
Player > Saves: pop() :: That went wrong. Take the last photo.
Saves -> Player: snapshot :: The envelope comes back, unopened.
Player > Game: restore(snapshot) :: Only the game can read it, and it is as before.
## Concept
### The three roles
| Role | Here | May |
|---|---|---|
| Originator | Game | Create and read the snapshot |
| Memento | Snapshot | Hold the state, unchangeable |
| Caretaker | List of saves | Keep it, but not open it |

### How often?
Memory = size of the state x number of snapshots. A document with 10 MB and 100 steps back needs 1 GB. There are three remedies: store only the **difference**, share the unchanged parts, or save only every 20th state and repeat the commands in between.
## Under the hood
### Share instead of copy
If the state consists of unchangeable parts, a new version can use the old parts again and store only what is new. A tree with one million nodes then needs only about 20 new nodes per change: the path from the root to the changed place. This is called a *persistent data structure*. Git stores its versions in this way: unchanged files are not stored again.

### Snapshots in databases
Many databases show each transaction a consistent state from one moment, while others go on writing. They do not copy anything: they keep old versions of rows until nobody needs them any more. This is called MVCC.

### Old envelopes
A saved game from last year has no field for "magic", which is new. Store a version number, and know how to read old versions.
## Problem
```python
backup = game.__dict__                 # a mirror: the same dictionary
game.life = 0
game.__dict__ = backup                 # life is still 0
```
## Why
**Command** stores *what was done*, and goes back with the opposite action. **Memento** stores *how it was*. Commands need little memory, but every action needs an undo. Mementos always work, but need more memory. Many editors use both. **Prototype** also copies, but in order to have a second object.
## Pros and cons
+ Works for any change, however complicated
+ The inside of the object stays hidden
+ Simple to understand and to test
- Needs much memory for large states
- Forgotten copies become mirrors
- Files, connections and sent mails cannot be restored
## Worked example
A form with 12 fields has a "Cancel" button. When the window opens, take a snapshot. The user changes 5 fields. *Cancel*: restore the snapshot. *Save*: throw it away. With commands, you would have to note each single change and take it back. Here, one snapshot of a few hundred bytes is clearly simpler.
## Code
```python
from dataclasses import dataclass


@dataclass(frozen=True)                     # the envelope: nobody can change it
class Snapshot:
    level: int
    life: int
    things: tuple


class Game:
    def __init__(self):
        self.level, self.life, self.things = 1, 100, []

    def save(self):
        return Snapshot(self.level, self.life, tuple(self.things))   # a copy, not a mirror

    def restore(self, s):
        self.level, self.life, self.things = s.level, s.life, list(s.things)


game, saves = Game(), []
game.level, game.things = 3, ["sword"]
saves.append(game.save())
game.life = 0
game.things.append("curse")
print(game.life, game.things)               # 0 ['sword', 'curse']
game.restore(saves.pop())
print(game.life, game.things, game.level)   # 100 ['sword'] 3
```
## Questions
? What is the memento pattern?
An object stores its state in a snapshot that others can keep but not read or change. Later, the object can restore itself from it.
? Command or memento for undo: how do you decide?
Commands if each action has a simple opposite and the state is large. Mementos if actions are complicated and the state is small. Often a mixture: a full snapshot from time to time, and commands in between.
## Critical thinking
? A drawing with 200 MB must have 100 steps of undo. What do you do?
No full copies. Divide the picture into tiles, and store only the tiles that a step has changed. A brush stroke touches perhaps 10 of 3,000 tiles.
? After a restore, the customer's order is back in its old state. But the mail was already sent. What now?
Snapshots can restore only your own data. For effects outside, you need a compensation, such as a second mail, or you send only when everything is final.
## FAQ
? Is a backup a memento?
The same idea on a larger scale. And the same rule holds: a backup that you never tried to restore is only a hope.
? Can I store the snapshot as JSON?
Yes, if it must survive the end of the program. But then others can read it, and you need a version number.
## Quiz
? A snapshot stores a reference to the list instead of a copy. What happens?
* It changes together with the game
- It needs more memory
- It is safer
- Nothing, both are the same
= It is a mirror and not a photo.
? Who may read the inside of the snapshot?
* Only the object that made it
- Everybody
- The caretaker
- The user interface
= Otherwise others would depend on the inside of the object.

=== observer
title: Observer: tell me when something happens
short: Observer
kind: Pattern
aka: publish and subscribe, listener, event
summary: Objects sign up for news. When something happens, everybody on the list is informed.
use: Several parts must react to one event, and the list can change; The sender should not know who reacts; User interfaces, notifications and live data
avoid: The order of the reactions matters; The sender needs an answer
remember: Do not ask again and again, let yourself be called; Always sign off, or memory leaks; Never let one bad listener stop the others
words: Subject = The object that others watch; Observer = Who wants to be informed; Subscribe = Sign up for news; Polling = Asking again and again if there is something new
like: You are waiting for a **new season of a series**. You could look at the website every hour. Or you subscribe **once**, and get a message when it is there. The channel does not need to know you: it has only a list. It does not know if you watch it alone, invite friends or do nothing. If you no longer want it, you sign off. And if you change your address and forget to sign off, the messages go to the old address for years.
real: **Every click in a user interface.** `button.addEventListener("click", ...)`: you sign up, and the browser calls you. Spreadsheets do it with cells: if A1 changes, all cells that use A1 are calculated again. In large systems, a message broker such as Kafka does the same across computers: "order 17 was paid" is published once, and the warehouse, the bookkeeping and the statistics each read it, without the shop knowing any of them.
## What is it?
Something happens in one object, and others want to react. The bad way: they ask again and again. The other bad way: the object knows all of them and calls each one by name. With an observer, it keeps **a list**. Whoever is interested signs up.

### See the list at work
@ .weather .list +phone +display :: Two have signed up.
@ .weather *21~degrees .→ phone .→ display :: The value changes. The weather station walks through its list and calls everybody.
@ .weather .list +phone +display +heating :: The heating is new. **No line changed** in the weather station.

### Why not simply ask?
You ask every second if there is something new. The value changes once an hour: 3,599 of 3,600 questions are useless. And you still learn the news up to one second late.
## Flow
Station, Phone, Heating
Phone > Station: subscribe(phone) :: The phone signs up. From now on it is on the list.
Heating > Station: subscribe(heating) :: The heating as well.
Station > Station: temperature = 15 :: Something changes.
Station > Phone: update(15) :: The station walks through its list. It knows only the call `update`.
Station > Heating: update(15) :: Everybody hears the news. What they do with it is their own business.
Phone > Station: unsubscribe(phone) :: The phone has had enough.
Station > Station: temperature = 18 :: The next change.
Station > Heating: update(18) :: Only the heating is still on the list.
## Concept
### Push or pull?
| Kind | The message contains | Good for |
|---|---|---|
| Push | The new value | Small data that everybody needs |
| Pull | Only "something has changed" | Large data. Each one fetches what it needs |

### Observer or publish-subscribe?
In the classic pattern, the object has the list itself. With publish-subscribe, there is a **broker** in between: sender and receiver do not even know that the other one exists, and can run on different computers and at different times.
## Under the hood
### Four problems that everybody meets
1. **Memory leak:** the list holds an arrow to the observer. As long as it is on the list, it is never cleaned up. Sign off, or use weak references.
2. **An error in one observer:** if the second one fails, the third is never called. Catch errors for each one.
3. **Changes during the walk:** an observer signs off while the list is being walked through. Walk through a copy.
4. **Circles:** A changes B, B informs A, A changes B again.

### Direct or later?
Normally, the calls happen at once, one after the other. A slow observer makes the sender slow. With a queue in between, the sender is free, but the news arrives later, perhaps **twice** and perhaps in another order. So each message needs an ID, and the receiver must cope with repetitions.
## Problem
```python
class Order:
    def pay(self):
        self.paid = True
        mail.send(self)            # the order knows the mail,
        warehouse.pack(self)       # the warehouse,
        statistics.count(self)     # the statistics, and next week the bonus points
```

If the statistics fail, the customer cannot pay.
## Why
**Mediator** decides what happens next, an observer only informs. **Chain of responsibility** asks *until one* takes it, an observer informs *all*. If you need an answer or a fixed order, make a normal call.
## Pros and cons
+ New reactions without a change in the sender
+ No useless asking
+ Sign up and off while the program runs
- You cannot see in the code what happens after an event
- Forgotten sign-offs lead to memory leaks
- The order of the calls is not guaranteed
## Worked example
"Order paid" has three listeners: mail (200 ms), warehouse (50 ms), statistics (10 ms). Called directly, the customer waits 260 ms, and if the mail server is down, there is an error, although the money was taken. With a queue, the order stores "paid" and the message, and the customer sees "thank you" after 5 ms. The mail is sent later, and tried again if it fails. But both must be stored *together*, in the same transaction. Otherwise a crash in between loses the message.
## Code
```python
class Station:
    def __init__(self):
        self._observers = []

    def subscribe(self, f):
        self._observers.append(f)
        return lambda: self._observers.remove(f)    # call this to sign off

    def set_temperature(self, value):
        errors = 0
        for f in list(self._observers):             # a copy: the list may change
            try:
                f(value)
            except Exception:                       # one bad listener stops nobody
                errors += 1
        return errors


station, phone, log = Station(), [], []
leave = station.subscribe(phone.append)
station.subscribe(lambda v: 1 / 0)                  # a listener with an error
station.subscribe(lambda v: log.append("heat" if v < 16 else "off"))
print(station.set_temperature(15))                  # 1
leave()
station.set_temperature(18)
print(phone, log)                                   # [15] ['heat', 'off']
```
## Questions
? What is the observer pattern?
A subject keeps a list of observers. When its state changes, it calls each of them. It knows only their common interface. So reactions can be added and removed without changing the subject.
? How can it lead to a memory leak?
The list of the subject points to the observer. If it is not signed off, it stays in memory, although nobody else needs it, and it is also called again and again.
## Critical thinking
? The payment works, but the "paid" message is lost because the program crashes in between. How do you prevent this?
Write the message into a table in the *same* transaction as the payment. A second program reads this table and sends the messages. This is called a transactional outbox.
? Somebody asks: "What happens when an order is paid?" Nobody knows, because 14 parts listen. What do you do?
Keep a list of events with sender and listeners, and give each event a tracing ID. And ask for each listener whether it is a real reaction or a step of the main process. Main steps belong into visible code.
## FAQ
? Is a callback the same?
A callback is an observer list with one place.
? What do React, Vue or signals have to do with it?
They are built on this idea: a value knows who uses it, and informs them when it changes.
## Quiz
? What does the subject know about its observers?
* Only that they can be called
- Their class
- What they do
- Their order of importance
= So new ones can come without any change.
? Why walk through a copy of the list?
* An observer could sign off during the walk
- A copy is faster
- To save memory
- Lists cannot be read twice
= If the list changes during the walk, observers are skipped.
## Practice
### Sign up and off | Easy | A list of functions
Write a class `Event()` with `subscribe(f)`, `unsubscribe(f)` and `fire(value)`. `fire` calls each function with the value, in the order in which they signed up. A function may sign off during `fire`, and nobody may be skipped. Signing off twice does nothing.
@hint What happens to a loop if the list becomes shorter during the walk?
@approach Keep a list. `fire` walks through a copy of it. `unsubscribe` checks first if the function is on the list.
@cost `fire` is O(number of functions).
```python
class Event:
    def __init__(self):
        self.functions = []

    def subscribe(self, f):
        self.functions.append(f)

    def unsubscribe(self, f):
        if f in self.functions:
            self.functions.remove(f)

    def fire(self, value):
        for f in list(self.functions):
            f(value)
```
@followup Add `once(f)`: the function is called at most one time.
@checks
> out = []
> e = Event()
> def first(v): out.append(("first", v)); e.unsubscribe(first)
> def second(v): out.append(("second", v))
> e.subscribe(first); e.subscribe(second)
> e.fire(1); e.fire(2); e.unsubscribe(first)
out == [("first", 1), ("second", 1), ("second", 2)]

=== state
title: State: behave differently in each phase
short: State
kind: Pattern
aka: state machine
summary: Each phase of an object is a class of its own, which knows what is allowed now and what comes next.
use: The same call means something different in each phase; The code is full of if status == ...; Forbidden steps must be impossible
avoid: Two states and one simple rule; A table of allowed changes is already enough
remember: Draw the states and arrows first; Each state answers every call, also with "not now"; Strategy is chosen from outside, a state changes itself
words: State = The phase in which an object is; Transition = The change from one state to the next; State machine = All states and the allowed changes; Guard = A condition for a change
like: **A traffic light and a person.** The same question, "may I go?", has different answers, depending on the phase. The light does not ask each time: "Am I red, and was I yellow before, and how long?" It *is* red, and red knows two things: what is allowed now (nothing), and what comes next (green). In the evening, you are the same person as in the morning, but "sleep" is a good idea only in one of the two phases.
real: **Orders, tickets and payments.** An order is new, paid, sent, delivered or returned. "Cancel" is easy at "new", costs money back at "paid", and is impossible at "sent". Many expensive errors come from missing rules here: an order is sent although it was canceled. Network connections work in the same way: the description of TCP contains a famous picture with 11 states and the allowed changes between them.
## What is it?
An object goes through phases, and in each phase it reacts differently. The simple way is a field `status` and many `if`s. The state pattern gives **each phase its own class**. The object holds the current one and passes every call on to it.

### See a ticket machine
@ .waiting .→ coin .→ +paid .→ push .→ +waiting :: The normal way: put in a coin, push through the gate, and it waits again.
@ .waiting .→ push .→ *locked :: The same action "push" does nothing in this phase.
@ .paid .→ coin .→ *coin~back :: A second coin is not needed and is returned.

### See it as a table
@ . .coin .push | .waiting +paid *- | .paid *- +waiting :: Each row is a state, each column an action. **Every field needs an answer.** Drawing this table finds forgotten cases before the first line of code.
## Flow
You, Gate, Waiting, Paid
You > Gate: push() :: You push without a coin.
Gate > Waiting: push() :: The gate passes the call to its current state.
Waiting -> You: "locked" :: In this phase, the answer is no.
You > Gate: coin() :: Now you pay.
Gate > Waiting: coin() :: The same state gets the call.
Waiting > Gate: state = Paid :: The state itself says what comes next.
You > Gate: push() :: The same action as at the beginning.
Gate > Paid: push() :: But now another object answers.
Paid > Gate: state = Waiting :: One person goes through, and then it is locked again.
Paid -> You: "open" :: The gate itself contains no `if` at all.
## Concept
### Three ways to write it
| Way | Good for |
|---|---|
| `if status == ...` | 2 states, few actions |
| A table `(state, action) -> next state` | Many states, little behavior |
| A class for each state | Much behavior in each state |

### Who decides about the next state?
Either the states themselves (short, but they know each other), or the surrounding object (all changes in one place). For an order with 8 states, a table in one place is easier to check.
## Under the hood
### Two people at the same time
Customer service clicks "cancel", and at the same moment the warehouse clicks "send". Both read "paid", both find their step allowed, and both write. The solution is one single step in the database that checks and writes: `UPDATE orders SET status = 'sent' WHERE id = 7 AND status = 'paid'`. If 0 rows were changed, somebody else was faster.

### States that nobody planned
With three yes-or-no fields (`paid`, `sent`, `canceled`) there are 8 combinations, but only 4 make sense. "Sent and canceled" will appear one day. **One** field with four values makes the wrong ones impossible. "Make illegal states unrepresentable" is a good rule for every design.

### Keep the history
Store each change with time and reason. Then you can answer "why was this order canceled?" after months.
## Problem
```python
def cancel(self):
    if self.status == "new": ...
    elif self.status == "paid": ...
    elif self.status == "sent": ...
# the same ifs again in send(), pay(), refund(), text(), color() ...
```

The new state "waiting for stock" must be added in nine functions. In one of them, it is forgotten.
## Why
**Strategy** has the same structure. But there, the *outside* chooses one way, and the ways do not know each other. States *change by themselves* and know what comes next. **Command** describes the action, state the phase.
## Pros and cons
+ Everything about one phase is in one place
+ A new state is one new class
+ Forbidden steps have a clear answer
- Many classes for small machines
- The whole picture is spread out, so also draw it
- Stored objects need a name for each state
## Worked example
A document: draft, in review, published. Actions: submit, approve, reject. Fill in the table: draft + submit = in review. Draft + approve = **forbidden**. In review + approve = published. In review + reject = draft. Published + submit = ? Nobody has thought about this. Ask before you write code: must a published document be changeable? The answer brings a new action, "new version". The table has found the gap in five minutes.
## Code
```python
class Waiting:
    def coin(self, gate):
        gate.state = Paid()
        return "thank you"

    def push(self, gate):
        return "locked"


class Paid:
    def coin(self, gate):
        return "coin returned"

    def push(self, gate):
        gate.state = Waiting()
        return "open"


class Gate:                                 # no if at all
    def __init__(self):
        self.state = Waiting()

    def coin(self):
        return self.state.coin(self)

    def push(self):
        return self.state.push(self)


gate = Gate()
print(gate.push(), "/", gate.coin(), "/", gate.coin())  # locked / thank you / coin returned
print(gate.push(), "/", gate.push())        # open / locked

NEXT = {("draft", "submit"): "review",      # the same idea as a table
        ("review", "approve"): "published",
        ("review", "reject"): "draft"}
print(NEXT.get(("review", "approve")), NEXT.get(("draft", "approve")))  # published None
```
## Questions
? What is the difference between state and strategy?
The structure is equal: an object passes work to a part. A strategy is chosen from outside and usually stays. A state changes itself, depends on what has happened, and knows the next states.
? How do you design a state machine?
List the states and the actions, and fill in the table completely, including forbidden cases. Then decide on code: a table for simple changes, classes if each state has much behavior.
## Critical thinking
? An order has the fields `is_paid`, `is_sent` and `is_canceled`. What do you criticize?
Eight combinations, but only a few make sense. Nothing prevents "sent and canceled". One field `status` and a list of allowed changes prevents it.
? Two servers change the same order at the same time. How do you keep the machine correct?
Check and write in one step in the database, with the old state as a condition. Whoever changes no row reads again and decides anew.
## FAQ
? Do I need a library for state machines?
Only for large ones with nested states or timers. A dictionary covers most cases.
? Is a new object needed for each change?
No. States without their own data can exist once and be shared.
## Quiz
? What do you draw first?
* A table of all states and actions
- The database
- The user interface
- The classes
= Empty fields show forgotten cases.
? Who changes the state in this pattern?
* The current state or the object itself, as a result of an action
- Always the user, directly
- A timer
- Nobody
= Direct changes from outside would skip the rules.
## Practice
### Allowed steps of an order | Easy | Table of transitions
Write a class `Order()` with the field `status`, which starts as `"new"`, and `do(action)`. Allowed: new + pay = paid, new + cancel = canceled, paid + send = sent, paid + cancel = refunded. `do` returns `True` if the step was allowed. Otherwise nothing changes, and it returns `False`.
@hint Which two things together decide about the next state?
@approach Store the rules in a dictionary with the key `(status, action)`. If the key is missing, the step is forbidden.
@cost O(1) per action.
```python
class Order:
    NEXT = {("new", "pay"): "paid", ("new", "cancel"): "canceled",
            ("paid", "send"): "sent", ("paid", "cancel"): "refunded"}

    def __init__(self):
        self.status = "new"

    def do(self, action):
        key = (self.status, action)
        if key not in self.NEXT:
            return False
        self.status = self.NEXT[key]
        return True
```
@followup Now each change must be stored with its time. Which single place do you change?
@checks
> o = Order()
[o.do("send"), o.do("pay"), o.do("pay"), o.do("send"), o.do("cancel")] == [False, True, False, True, False]
o.status == "sent"
> p = Order()
> p.do("pay"); p.do("cancel")
p.status == "refunded"

=== strategy
title: Strategy: exchange the method
short: Strategy
kind: Pattern
aka: policy
summary: Put each way of doing something into its own object, and choose one from outside.
use: Several ways lead to the same kind of result; The choice depends on the user, a setting or the data; You want to test one way alone
avoid: There is only one way; The ways share almost all of their code
remember: The same question, different ways to answer; In Python, often a simple function; Chosen from outside, and the ways do not know each other
words: Context = The object that uses a strategy; Policy = Another name for a strategy; Key function = A function passed to sort that says what to sort by
like: You want to go to the **airport**: by bike, by bus or by taxi. The aim is the same, and so is the question: "How do I get there, and what does it cost?" You decide today for the bus, tomorrow for the taxi, depending on time, money and luggage. Your suitcase and your flight do not change for that. And the bus does not know that taxis exist. You exchange **only the way**, and not the journey.
real: **Every `sort` with a key.** `sorted(people, key=lambda p: p.age)`: the sorting is always the same, and *you* bring the rule for the comparison. Map apps calculate a route for cars, bikes or pedestrians. Shops calculate delivery by weight, by distance or for free. Load balancers offer "one after the other", "the least busy one" or "by address of the user" as a setting. In each case, the frame is fixed, and one step can be exchanged.
## What is it?
There is a task, and there are several ways to do it. Without the pattern, all ways are in one function, separated by `if`s. With the pattern, each way is **its own object with the same call**. The main object holds one of them and uses it.

### See the exchange
@ .Shop .→ [] .→ .price :: The shop has an empty place: "way to calculate the delivery".
@ .Shop .→ !by~weight .→ 3~kg .→ +6~euros :: Today, "by weight" is in this place.
@ .Shop .→ !free .→ 3~kg .→ +0~euros :: During a campaign, somebody puts in another one. The shop has not changed.

### In Python: just a function
If the way needs no data of its own, you do not need a class. A function is enough: `shop = Shop(by_weight)`. The idea is the same. Take a class if it has its own settings, such as a price per kilo.
## Flow
Main, Shop, ByWeight, Free
Main > Shop: Shop(ByWeight) :: The way is chosen from outside.
Main > Shop: total(3 kg) :: The shop is asked for a price.
Shop > ByWeight: cost(3) :: It does not calculate the delivery itself. It asks its strategy.
ByWeight -> Shop: 6 :: Two euros per kilo.
Main > Shop: delivery = Free :: The campaign begins. Another strategy is put in.
Main > Shop: total(3 kg) :: The same question to the same shop.
Shop > Free: cost(3) :: The call is also the same.
Free -> Shop: 0 :: Only the answer is different.
## Concept
### The roles
| Role | Here | Task |
|---|---|---|
| Context | Shop | Knows *when* a price is needed |
| Strategy | The call `cost(weight)` | The common promise |
| Concrete strategy | ByWeight, Free | Knows *how* it is calculated |

### Who chooses?
Not the context, or the `if` is back. The choice is made at the start, by a setting, by a factory, or by the user. The table `{"weight": ByWeight, "free": Free}` is a good place for it.
## Under the hood
### What do the ways need?
The difficult part is the common call. "By weight" needs the weight, "by distance" needs the address. If you pass everything (`cost(order)`), each strategy depends on the whole order. If you pass only a little, the next one is missing something. A small object made for this purpose, such as `Parcel(weight, place)`, is usually the best way.

### Strategies in production
Because the way can be exchanged, you can test it with real users: 5 percent get the new recommendation, 95 percent the old one. Or you calculate both, show only the old one, and compare. This is called a *shadow test*. If something goes wrong, you change a setting instead of releasing new code.
## Problem
```python
def delivery(kind, weight, km):
    if kind == "weight": return weight * 2
    elif kind == "distance": return km // 10
    elif kind == "free": return 0
```

To test one way, you must know the others. And the same `if` is needed for the text, "2 euros per kilo".
## Why
**State** has the same structure, but changes by itself. **Template method** exchanges *steps* by inheritance, a strategy the *whole way* by composition. **Decorator** puts something around it, a strategy replaces the inside. **Command** says what to do, a strategy says how.
## Pros and cons
+ New ways without a change in the main object
+ Each way can be tested alone
+ Exchange while the program runs
- One more object, and somebody must choose
- The common call must fit all ways
- Too much for two short ways that never change
## Worked example
A parking garage calculates the price: per hour, or a day ticket. Later, a night price comes. The class `Garage` knows the start and the end, and calls `tariff.price(minutes)`. For 150 minutes: `PerHour(3)` rounds up to 3 hours, so 9. `DayTicket(12)` gives 12. The cheapest one is also a strategy: `Cheapest([PerHour(3), DayTicket(12)])` asks both and takes the smaller one: 9. It is a strategy made of strategies, so a composite.
## Code
```python
class PerHour:
    def __init__(self, euros):
        self.euros = euros

    def price(self, minutes):
        return -(-minutes // 60) * self.euros       # rounds up to full hours


class DayTicket:
    def __init__(self, euros):
        self.euros = euros

    def price(self, minutes):
        return self.euros


class Cheapest:                             # a strategy made of strategies
    def __init__(self, tariffs):
        self.tariffs = tariffs

    def price(self, minutes):
        return min(t.price(minutes) for t in self.tariffs)


class Garage:                               # the context: knows no tariff
    def __init__(self, tariff):
        self.tariff = tariff

    def leave(self, start, end):
        return self.tariff.price(end - start)


print(Garage(PerHour(3)).leave(0, 150))     # 9
print(Garage(DayTicket(12)).leave(0, 150))  # 12
print(Garage(Cheapest([PerHour(3), DayTicket(12)])).leave(0, 500))  # 12

words = ["pear", "fig", "kiwis"]
print(sorted(words), sorted(words, key=len))  # ['fig', 'kiwis', 'pear'] ['fig', 'pear', 'kiwis']
```
## Questions
? What is the strategy pattern, and when do you use it?
Several ways to do the same task are separate objects with the same interface. The main object holds one of them. Use it when ways are added often, or are chosen by a setting or by the user.
? How does it fit the open/closed principle?
The main object is closed: it only makes one call. It is open for new ways, because each one is a new class or function.
## Critical thinking
? One strategy needs data that the others do not. What do you do?
Give it the data when it is created, and not at each call: `ByDistance(map_service)`. If it is different at each call, pass a small object that describes the case.
? When is a simple `if` better?
With two short ways that will hardly change and are used in one place. It is easier to read. Change it when the third way comes, or the same `if` appears a second time.
## FAQ
? Is a function that I pass in already a strategy?
Yes. In languages with functions as values, this is the usual form.
? Which pattern is the best answer in a design interview?
Often this one: prices, search, ranking, assignment of a parking space. Name it only after you have said *what* varies.
## Quiz
? What is the difference between strategy and state?
* A strategy is chosen from outside, a state changes itself
- A strategy has more classes
- A state is faster
- There is none
= The structure is equal, but the purpose is different.
? What is `key=len` in `sorted(words, key=len)`?
* A strategy in the form of a function
- A decorator
- A singleton
- A command
= The way to compare is passed in from outside.
## Practice
### Exchange the parking price | Easy | Pass the rule in
Write the functions `per_hour(euros)` and `with_maximum(rule, maximum)`. Both **return a rule**: a function from minutes to a price. `per_hour` rounds up to full hours. `with_maximum` never asks for more than the maximum.
@hint A function can create and return another function.
@approach `per_hour` returns an inner function that knows `euros`. `with_maximum` returns one that calls the other rule and takes the smaller value.
@cost O(1).
```python
def per_hour(euros):
    def rule(minutes):
        return -(-minutes // 60) * euros
    return rule


def with_maximum(rule, maximum):
    def limited(minutes):
        return min(rule(minutes), maximum)
    return limited
```
@followup The first 15 minutes are free. Write `with_free_time(rule, minutes)`.
@checks
per_hour(3)(60) == 3
per_hour(3)(61) == 6
per_hour(3)(0) == 0
with_maximum(per_hour(3), 12)(600) == 12
with_maximum(per_hour(3), 12)(90) == 6

=== template
title: Template method: fixed steps, open details
short: Template method
kind: Pattern
aka: hook methods
summary: A parent class fixes the order of the steps. Child classes fill in single steps.
use: Several processes have the same steps in the same order; A framework calls your code at fixed places; The order must never be changed
avoid: The ways differ in their order; Steps must be exchanged while the program runs: use a strategy
remember: "Do not call us, we will call you"; Fix the order, open single steps; Few hooks, and clear names
words: Template method = The method with the fixed order; Hook = A step that a child may replace, with an empty or simple default; Abstract step = A step that each child must write
like: A **form for a job application**. The order is printed: name, education, experience, signature. You fill in the fields, but you cannot move the signature to the front or leave it out. Some fields are required, and some are optional, such as "hobbies". The office that made the form decides about the **order**. You decide about the **content**. And the office reads it when *it* wants, and not when you want.
real: **Test frameworks.** In Python's `unittest`, you write `setUp`, `test_...` and `tearDown`. You never call them yourself. The framework does it: before each test `setUp`, then the test, and at the end always `tearDown`, even after an error. Web frameworks and Android apps are the same: the system calls `onCreate`, `onPause` and `onDestroy` at the right moments, and you fill in what should happen.
## What is it?
Several processes have **the same frame**, but differ in single steps. The parent class contains the frame: one method that calls the steps in the right order. The child classes write only the steps that are different.

### See the frame
@ .report~: +open .→ !read .→ +check .→ !write .→ +close :: Green steps are written once in the parent. Blue steps are open.
@ .CsvReport~: .read~= *split~at~commas .write~= *lines :: One child fills in its two steps.
@ .JsonReport~: .read~= *read~JSON .write~= *JSON~text :: The other child fills in the same places in another way.

### Who calls whom?
Normally, *your* code calls the library. Here it is the other way round: the frame calls **you**. This is called the Hollywood principle: "Do not call us, we will call you."
## Flow
You, Report, CsvReport
You > Report: run() :: You start the fixed method of the parent.
Report > Report: open() :: The first step is the same for all.
Report > CsvReport: read() :: An open step. The child class answers.
CsvReport -> Report: rows :: It knows how CSV is read.
Report > Report: check(rows) :: Again a common step. The child cannot skip it.
Report > CsvReport: write(rows) :: The second open step.
Report > Report: close() :: The frame always cleans up, also after an error.
## Concept
### Three kinds of steps
| Kind | Must the child write it? | Example |
|---|---|---|
| Fixed step | No, and it should not | `check`, `close` |
| Abstract step | Yes | `read`, `write` |
| Hook | It may | `after_write`, does nothing by default |

### Protect the frame
In Java, the template method is `final`. In Python there is only an agreement, or the decorator `@final`, which tools check. If a child replaces the frame itself, the guarantee is lost.
## Under the hood
### The weakness of inheritance
The child depends on *when* and *how often* the parent calls the steps. If the parent calls `write` for each block instead of once, children break that never changed. So write down in the parent: which step is called when, and what may it assume?

### Must a child call the parent?
"Please call `super().setup()` first" is a rule that everybody forgets. Better: the parent does its part itself, and then calls an empty hook for the child. Then nothing can be forgotten.

### The way to a strategy
If a child replaces three steps, and another one two of them, you soon need combinations. Then make parts out of the steps and pass them in. Many libraries have gone this way.
## Problem
```python
def csv_report(path):
    f = open(path); rows = ...; check(rows); ...; f.close()

def json_report(path):
    f = open(path); rows = ...; ...; f.close()        # forgot check(rows)
```

The frame was copied, and in one copy a step is missing.
## Why
**Strategy** exchanges by *composition*, while the program runs. **Template method** exchanges by *inheritance*, when it is written. If you can choose, take the strategy. Take the template if the order must be protected, or a framework needs it. **Factory method** is often one step in a template.
## Pros and cons
+ The order is written once and is the same for all
+ Common steps cannot be forgotten
+ Children are short
- Strong connection to the parent
- Only one parent is possible in many languages
- Reading jumps up and down between parent and child
## Worked example
A game program for chess, checkers and tic-tac-toe. The frame: prepare, then as long as nobody has won, let the next player move, and at the end show the winner. The steps `prepare`, `move` and `winner` are open. For tic-tac-toe, only 20 lines are left. Then somebody wants "undo a move" for all games: one change in the frame. And then a game comes in which two players move at the same time. It does not fit the frame. Do not add an option: this game needs its own frame.
## Code
```python
class Report:
    def run(self, text):                    # the template method: the fixed order
        log = ["open"]
        try:
            rows = self.read(text)
            if not rows:
                raise ValueError("no rows")
            log.append(self.write(rows))
            self.after(log)
        finally:
            log.append("close")             # always, also after an error
        return log

    def read(self, text):                   # each child must write it
        raise NotImplementedError

    def write(self, rows):
        return f"{len(rows)} rows"

    def after(self, log):                   # a hook: may stay empty
        pass


class CsvReport(Report):
    def read(self, text):
        return [line.split(",") for line in text.splitlines()]


class WordReport(Report):
    def read(self, text):
        return text.split()

    def after(self, log):
        log.append("mail sent")


print(CsvReport().run("a,1\nb,2"))          # ['open', '2 rows', 'close']
print(WordReport().run("one two three"))    # ['open', '3 rows', 'mail sent', 'close']
```
## Questions
? What is a template method?
A method in a parent class that fixes the order of steps. Some steps are finished, others are written by child classes. So the frame is the same for all.
? What is the difference to a strategy?
A template uses inheritance: single steps are replaced, and this is fixed in the class. A strategy uses composition: the whole way is an object, and can be exchanged while the program runs.
## Critical thinking
? The parent has 12 hooks. What does this tell you?
The frame fits nobody any more. Either several different processes are hidden in it, or the hooks should be parts that are passed in.
? You must change the parent, and 30 child classes of other teams depend on it. How do you proceed?
Do not change the meaning of old hooks. Add a new hook with a default that does the same as before. Run the tests of all children. Announce the end of the old hook, and remove it later.
## FAQ
? Is this still modern?
In frameworks, yes. In your own code, people today more often pass functions in.
? What does "inversion of control" mean here?
The frame decides about the time, and not your code. You write only the answers to its calls.
## Quiz
? What may a child class not change?
* The order of the steps
- The abstract steps
- The hooks
- Its own fields
= The order is exactly what the parent protects.
? When is a strategy the better choice?
* When the way must be exchanged while the program runs
- When the order must be protected
- When a framework needs a child class
- When there is only one way
= Inheritance is fixed as soon as the object exists.

=== visitor
title: Visitor: a new question for old classes
short: Visitor
kind: Pattern
aka: double dispatch
summary: Add new actions to a fixed family of classes without changing these classes.
use: The kinds are fixed, but new actions come again and again; Trees with many kinds of nodes: documents, programs, formulas; An action must collect something during the walk
avoid: New kinds are added often; Two or three kinds and one action
remember: New action: one new class. New kind: change all visitors; Double dispatch: the kind of the item and the kind of the visitor decide; In Python, often match or singledispatch
words: Element = One item that can be visited; Visitor = One action, with a method for each kind; Double dispatch = The called method depends on two kinds; Accept = The item lets the visitor in
like: In a large house, there are a kitchen, a bathroom and bedrooms. The rooms do not change. But **experts** come: the electrician looks at the sockets, the painter measures the walls, and the insurance agent notes the value. Each one knows for *every kind of room* what is to be done there. The room only opens the door. If tomorrow a heating engineer comes, **no room has to be rebuilt**. But if the house gets a swimming pool, *all* experts must learn what to do with a pool.
real: **Compilers and code tools.** A program is a tree of perhaps 60 kinds of nodes: number, call, loop. This list changes rarely. But there are always new tools: check types, format, search for errors, translate. Python has `ast.NodeVisitor` for this: you write a class with `visit_Call`, and it walks through the whole program and calls you for each function call. Tools such as linters are collections of such visitors.
## What is it?
You have a fixed family of classes, for example shapes or the parts of a document. Again and again, somebody wants a **new action**: print, count, export, check. If each action is a method in each class, all classes grow and are changed again and again. The visitor turns this around: **an action is a class**, with one method for each kind.

### See the table turned
@ . .area .draw .export | .Circle 1 2 3 | .Square 4 5 6 | .Text 7 8 9 :: Every field needs code. The question is only: do you store it by **rows** or by **columns**?
@ .by~rows .→ +new~kind~easy *new~action~hard :: Normal classes: each kind has all its actions.
@ .by~columns .→ *new~kind~hard +new~action~easy :: Visitor: each action has code for all kinds.

### Why `accept`?
The visitor comes to an item. Which of its methods is the right one: `visit_circle` or `visit_square`? The item knows it best. So the item gets the visitor and calls the right method itself. These are two steps: `item.accept(visitor)`, then `visitor.visit_circle(item)`.
## Flow
You, Page, Text, Image, Counter
You > Page: accept(counter) :: You bring an action to the page: a counter for words.
Page > Text: accept(counter) :: The page passes the visitor on to its parts.
Text > Counter: visit_text(self) :: The part knows its kind and calls the right method.
Counter > Counter: words += 5 :: The visitor does its work and remembers the sum.
Page > Image: accept(counter) :: The next part.
Image > Counter: visit_image(self) :: Another kind, so another method.
Counter > Counter: words += 0 :: An image has no words.
You > Counter: words? :: At the end you ask the visitor for its result.
Counter -> You: 5 :: The classes for text and image know nothing about counting.
## Concept
### Two decisions
Normal calls depend on **one** kind: `shape.area()` depends on the shape. Here, the method depends on **two**: the item *and* the action. Most languages can do only the first. `accept` combines two of these simple calls. This is called *double dispatch*.

### Without the detour
In Python, there are shorter ways: `functools.singledispatch` chooses a function by the kind of the first argument, and `match` can look at the kind directly. In Java, sealed classes with `switch` do the same, and the compiler even warns if a kind is missing.
## Under the hood
### Who walks through the tree?
Either the items (as in the picture above), or the visitor, or a separate iterator. If the *visitor* decides, it can leave out branches or change the order: "first the children, then I". Compilers need this.

### The price of a new kind
If the family has 60 kinds and there are 40 visitors, one new kind means 40 changes. A common base class with a default, "do nothing and visit the children", helps: then only those who care must react. But the default also hides that somebody *should* have reacted.

### Encapsulation
The visitor needs access to the data of the items. So the items must show more of themselves than otherwise. For pure data such as a syntax tree, this is fine.
## Problem
```python
class Text:
    def draw(self): ...
    def count_words(self): ...
    def to_html(self): ...
    def to_pdf(self): ...
    def check_spelling(self): ...      # every team adds a method to every class
```
## Why
**Iterator** gives you the items, but not their kind. **Composite** is the tree, visitor brings actions to it. **Strategy** exchanges one action for *one* kind. If the kinds grow and the actions are fixed, take normal methods, and no visitor.
## Pros and cons
+ New actions without a change in the classes
+ Everything about one action is in one place
+ It can collect results during the walk
- Every new kind changes all visitors
- Hard to understand at first
- The items must show their data
## Worked example
A shopping cart contains books, food and services. Tax: books 7 percent, food 7, services 19. Then the delivery weight, then a customs form. There are three actions with three kinds each. The kinds are stable, and new actions come each month. So write `Tax`, `Weight` and `Customs` as visitors. For a cart with a book for 100 and a service for 100: 7 + 19 = 26 tax. If a fourth kind came every month, this would be the wrong pattern.
## Code
```python
from functools import singledispatch


class Text:
    def __init__(self, words):
        self.words = words

    def accept(self, visitor):
        return visitor.visit_text(self)     # "I am a text"


class Image:
    def __init__(self, name):
        self.name = name

    def accept(self, visitor):
        return visitor.visit_image(self)


class CountWords:                           # one action, all kinds
    def visit_text(self, text):
        return len(text.words.split())

    def visit_image(self, image):
        return 0


class ToHtml:                               # a new action: no old class changes
    def visit_text(self, text):
        return f"<p>{text.words}</p>"

    def visit_image(self, image):
        return f"<img src={image.name}>"


page = [Text("hello dear reader"), Image("cat.png")]
print(sum(part.accept(CountWords()) for part in page))   # 3
print("".join(p.accept(ToHtml()) for p in page))  # <p>hello dear reader</p><img src=cat.png>


@singledispatch                             # the short way in Python
def size(part):
    return 0


@size.register
def _(part: Text):
    return len(part.words)


print([size(part) for part in page])        # [17, 0]
```
## Questions
? What problem does the visitor pattern solve?
New actions for a fixed family of classes, without changing them. Each action is a class with one method for each kind. The item calls the method that fits its kind.
? What is double dispatch?
Which method runs depends on two kinds: that of the item and that of the visitor. It is made of two normal calls: `accept`, and then `visit_...`.
## Critical thinking
? When do you choose normal methods, and when a visitor?
Look at what grows. New kinds, such as new shapes: normal methods. New actions, such as new checks in a compiler: visitor. If both grow, there is no perfect solution. This is known as the expression problem.
? A new kind of node is added, and one visitor silently ignores it. How do you prevent this?
Do not use a silent default for important visitors: raise an error for unknown kinds. Or use a language feature that checks at build time that all kinds are handled.
## FAQ
? Is this pattern used outside of compilers?
Yes, for documents, database queries, configuration files and shopping carts. But it is one of the rarer ones.
? Must I know it for interviews?
Know the table with rows and columns and one example. You will rarely have to write it.
## Quiz
? What is easy with a visitor?
* Adding a new action
- Adding a new kind of item
- Removing a kind
- Hiding the data of the items
= One new class contains the action for all kinds.
? Why does the item call the visitor's method, and not the other way round?
* The item knows its own kind
- The visitor is slower
- Items must not be called
- It saves memory
= So no check with isinstance is needed.
