=== oop
title: Objects: the four ideas
short: Object basics
kind: Principle
aka: classes, encapsulation, polymorphism
summary: An object keeps data together with the actions that may change it.
use: Data and its rules belong together; Several kinds of things answer the same call; A design interview, which starts with objects
avoid: A small script that only transforms data: functions are enough; Building deep family trees of classes
remember: Encapsulation: only the object changes its own data; Polymorphism: same call, different behavior; Inheritance is the strongest link between two classes, so use it rarely
words: Class = The plan for objects of one kind; Object = One thing built from this plan; Interface = A list of calls that an object promises to answer; Polymorphism = Different objects answer the same call in their own way
like: Think of a **coffee machine**. You press a button, and coffee comes out. The water, the heat and the pressure are inside, and you cannot reach them: that is *encapsulation*. The button "espresso" hides ten steps: that is *abstraction*. The machine at work and the machine at home are built differently, but both understand "espresso": that is *polymorphism*. And the "model B" is the model A plus a milk tank: that is *inheritance*. If model A gets a new water tank, model B changes too, whether it wants to or not.
real: **Files, network connections and memory look the same to your program.** In Python, a file on the disk, an `io.StringIO` in memory and a connection turned into a file with `makefile()` all answer `read()`. A function that counts lines works with all of them, and its author never had to know which kind it gets. That is polymorphism, and most patterns on this site are built from it.
## What is it?
A program has data and actions. In object-oriented design, you put the data and the actions that belong to it in **one object**. Other code does not touch the data. It asks the object to do something.

### See it with a bank account
@ .account | .balance !100 | .actions deposit withdraw :: The balance and the two actions live together in one object.
@ .outside .→ withdraw(30) .→ .balance +70 :: Other code calls the action. The object checks the rule "never below 0" and then changes its own data.
@ .outside .→ *balance~=~-500 .→ *not~allowed :: Nobody changes the balance from outside. So the rule can never be skipped.

### The four ideas
- **Encapsulation:** data is changed only by its own object. The rule lives in one place.
- **Abstraction:** the outside sees *what* an object can do, and not *how*.
- **Polymorphism:** different objects answer the same call. The caller does not need an `if` for each kind.
- **Inheritance:** a class takes over the code of another class and changes a part.

### Which one matters most?
Polymorphism. Almost every pattern in the following pages is a clever use of it. Inheritance is the most famous one, but it causes the most trouble.
## Flow
Report, Circle, Square
Report > Circle: area() :: The report asks the first shape for its area. It does not know that it is a circle.
Circle -> Report: 12.57 :: The circle uses its own formula.
Report > Square: area() :: The same call goes to the next shape.
Square -> Report: 9 :: The square uses a different formula. The report has no `if` for the kinds of shapes.
Report > Report: 12.57 + 9 :: The report adds the areas. A new shape will need no change here.
## Concept
### What encapsulation really protects
It is not about hiding fields with `private` and then writing a getter and a setter for each. If everybody can call `set_balance(-500)`, nothing is protected. Offer *actions* such as `withdraw`, and keep the rule inside.

### Interface and implementation
| Term | Question that it answers |
|---|---|
| Interface | What can I ask this object? |
| Abstract class | What is common to all kinds, and what must each kind add? |
| Concrete class | How is it done? |

Python does not need a declared interface: an object fits if it has the right methods. This is called *duck typing*. `typing.Protocol` lets a tool check it before the program runs.
## Under the hood
### How does the right method get called?
In C++ and Java, each class has a table with the addresses of its methods. The object points to the table of its class. A call reads the table and jumps. This is *dynamic dispatch*: one or two extra reads in memory. In Python, the method is searched by name in the class and then in its parents.

### The fragile base class
A parent class is changed, and a child breaks, although nobody touched the child. The child depended on *how* the parent worked, for example on the fact that `add_all` calls `add`. That is why inheritance is a stronger link than a call.
## Problem
Without objects, the rule "the balance is never below 0" must be repeated in every place that changes a balance. In a large program these are fifty places, and one of them forgets it.

```python
account = {"balance": 100}
account["balance"] -= 500      # nobody stops this
```
## Why
**Functions and plain data** are better when data only flows through: read, change, write. **Objects** are better when data lives for a long time and has rules. Good programs use both.
## Pros and cons
+ Each rule lives in exactly one place
+ New kinds can be added without touching the callers
+ Parts can be replaced in tests
- More files and names than a simple function
- Deep inheritance is hard to understand and to change
- Objects that change are risky when many threads share them
## Worked example
A shop has three kinds of discounts. First, there is an `if` for each kind. Each new kind changes this function, and also the function that prints the discount, and the one that checks it. With objects, each kind is a class with the methods `apply` and `text`. The shop calls `discount.apply(price)`. A fourth kind is one new class, and no old line changes.
## Code
```python
import math


class Account:
    def __init__(self, balance=0):
        self._balance = balance            # the underscore says: only for this class

    def withdraw(self, amount):
        if amount > self._balance:
            raise ValueError("not enough money")
        self._balance -= amount
        return self._balance


class Circle:
    def __init__(self, r):
        self.r = r

    def area(self):
        return math.pi * self.r ** 2


class Square:
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2


def total_area(shapes):                    # knows no kinds, only the call area()
    return sum(shape.area() for shape in shapes)


print(Account(100).withdraw(30))                   # 70
print(round(total_area([Circle(2), Square(3)]), 2))  # 21.57
```
## Questions
? What are the four ideas of object-oriented programming?
Encapsulation: data is changed only through its object. Abstraction: show what, hide how. Polymorphism: the same call works with different kinds. Inheritance: a class takes over code from another one. Give one small example for each, not only the word.
? What is the difference between an interface and an abstract class?
An interface says only which calls exist. An abstract class can also bring finished code and data. A class can promise many interfaces, but in Java and C# it can have only one parent class.
## Critical thinking
? A class has 12 fields, and a getter and setter for each. Is it encapsulated?
No. All code can still set anything. It is a dictionary with more typing. Ask what callers *do* with the data, and move this action into the class.
? When would you not use objects in a new service?
When it mostly takes in a message, changes it and passes it on. Then functions with unchangeable data are simpler, easier to test and safe with many threads.
## FAQ
? Is Python really object-oriented if everything is public?
Yes. The underscore is an agreement, not a lock. Encapsulation is about where the rules live, and not about a keyword.
? Must I use inheritance?
No. Most good designs use interfaces and put objects together. See "Composition over inheritance".
## Quiz
? A function calls `shape.area()` and does not know the kind of shape. What is this?
* Polymorphism
- Inheritance
- Encapsulation
- Recursion
= The same call has different behavior, depending on the object.
? What protects the rule "never below 0" best?
* An action `withdraw` that checks it, with no way to set the balance
- A comment beside the field
- A setter without a check
- A public field with a long name
= The rule lives in the only place that can change the data.

=== coupling
title: Coupling and cohesion
short: Coupling, cohesion
kind: Principle
aka: separation of concerns
summary: Things that change together stay together. Everything else knows as little as possible about each other.
use: You decide where to cut a program into parts; You judge a design in a review or an interview; One small change always touches many files
avoid: Splitting a small program into many parts that always change together
remember: High cohesion: one part, one topic; Low coupling: parts know little about each other; Test: how many files does a typical change touch?
words: Coupling = How much one part must know about another; Cohesion = How well the things inside one part belong together; Module = A part with a clear border: a class, a file or a service
like: Look into a **well-organized kitchen**. Pots are near the stove, and plates near the table: things that are used together are together. That is *cohesion*. The fridge is connected to the rest of the kitchen only by a power plug. You can buy a new fridge, and the stove does not notice. That is *low coupling*. Now imagine a fridge whose door is screwed to the stove. Each time you replace the stove, you need a new fridge as well.
real: **It decides whether microservices work.** Teams split a program into ten services, but each new feature still changes six of them, and all six must go online at the same time. The parts are now on different machines, but they are still coupled. This is called a *distributed monolith*: it has the costs of both worlds. The cut was made in the wrong place, by technical layer and not by topic.
## What is it?
Two questions tell you most about the quality of a design:

- **Cohesion:** do the things *inside* one part belong together? More is better.
- **Coupling:** how much must one part know about *other* parts? Less is better.

### See it with a change
The task is: "The invoice needs a new field."

@ .bad *orders *mail *invoice *report *login :: The logic for invoices is spread over five files. You must find and change all five. If you miss one, there is an error.
@ .good orders mail +invoice report login :: All knowledge about invoices is in one part. You change one file, and the others do not notice.

### How do you find the right cut?
Do not ask "what does this do technically?". Ask: **"What would change for the same reason?"** The layout of the invoice, its number and its tax belong together. The password rules do not.

### Can coupling be zero?
No. Parts that know nothing about each other do nothing together. The aim is that they know only *what is stable*: a small, clear interface.
## Flow
Order, Invoice, Tax
Order > Invoice: create(items) :: The order knows only one call of the invoice part.
Invoice > Tax: rate("DE") :: The invoice asks for the tax rate. The order knows nothing about taxes.
Tax -> Invoice: 0.19 :: Only this small answer crosses the border.
Invoice > Invoice: number, total :: Everything about invoices happens in here.
Invoice -> Order: "INV-1, 119.00" :: If the layout or the number changes, the order does not notice.
## Concept
### Kinds of coupling, from strong to weak
| Kind | Example | How bad? |
|---|---|---|
| Content | A class changes the private data of another | Very strong |
| Common | Two parts share a global variable or a database table | Strong |
| Control | `save(data, mode=3)`: the caller steers the inside | Medium |
| Data | `rate(country)`: only the needed values | Weak |
| Message | An event is sent, and the sender does not know who listens | Very weak |

### Kinds of cohesion
A part named `utils` or `helpers` has the weakest cohesion: the things are together by accident. The strongest is a part in which everything works on *one* task.
## Under the hood
### Coupling that you cannot see in the code
- **Time:** A must run before B, but nothing says so.
- **Data format:** two services read the same table. Rename a column, and both break.
- **Speed:** A waits for B. If B is slow, A is slow.
- **Order of release:** A and B must go online together.

Your version history shows the truth: files that are often changed in the same commit are coupled, whatever the diagram says.
## Problem
In a program without borders, everything knows everything. With 10 parts, there are 45 possible pairs. With 100 parts, there are 4,950. If a change can break any of them, nobody dares to change anything.
## Why
Almost every other rule is a special case of this one. **Single responsibility** is cohesion for classes. **Dependency inversion** and **Demeter** reduce coupling. If you forget all names, ask only: "What must change together, and what must know what?"
## Pros and cons
+ A change stays in one place
+ Parts can be tested and understood alone
+ Teams can work at the same time
- Each border costs something: an interface, a mapping, a call
- A wrong border is worse than none, because it is hard to move later
- Avoiding all coupling often means copying things
## Worked example
A function `register(user)` checks the password, writes to the database, sends an e-mail and writes a log. Who asks for changes? The security team (password), the marketing team (e-mail) and the operations team (log). These are three reasons. So cut it: `PasswordRules`, `UserStore`, `Welcome`. The function `register` stays, but it only calls them in the right order.
## Code
The invoice part offers one function. The order knows neither the tax nor the number.
```python
import itertools

_numbers = itertools.count(1)
_RATES = {"DE": 0.19, "FR": 0.20}


def _tax(country, amount):                 # private to the invoice part
    return amount * _RATES[country]


def create_invoice(items, country):        # the only function that others use
    net = sum(price for _, price in items)
    return {"number": f"INV-{next(_numbers)}", "total": round(net + _tax(country, net), 2)}


def place_order(items, country):           # another part: knows one call
    invoice = create_invoice(items, country)
    return f"Thank you. Please pay {invoice['total']:.2f}."


print(place_order([("book", 60), ("pen", 40)], "DE"))  # Thank you. Please pay 119.00.
print(create_invoice([("cup", 10)], "FR"))             # {'number': 'INV-2', 'total': 12.0}
```
## Questions
? What is the difference between coupling and cohesion?
Cohesion looks *inside* one part: do its things belong together? Coupling looks *between* parts: how much do they know about each other? You want high cohesion and low coupling.
? How do you measure coupling in an old code base?
Look at the version history: which files change together? Count how many files a normal feature touches. Also count who uses whom, and look for shared tables and global variables.
## Critical thinking
? Two services contain the same 30 lines for checking an address. Do you share them?
Not automatically. A shared library couples both services: each change must fit both. If the rules change for different reasons, two copies are cheaper. If it must always be the same rule, for example a law, share it.
? Would you cut a new product into services on day one?
Normally not. You do not yet know what changes together, so you will cut in the wrong place. Start with clear modules in one program, and split when the borders have proved themselves.
## FAQ
? Is this the same as "separation of concerns"?
It is the same idea with a different name. A concern is one topic, and each topic should have its own place.
? Is a file with 2,000 lines always bad?
No, but it is a hint. If all lines serve one topic, splitting only hides the connection.
## Quiz
? Each new feature changes six services at the same time. What is the problem?
* High coupling: the borders are in the wrong place
- High cohesion
- Too few services
- The network is too slow
= Things that change together were cut apart.
? Which name promises the weakest cohesion?
* `helpers`
- `InvoiceNumber`
- `PasswordRules`
- `TaxRate`
= Nothing says what belongs in there, so everything ends up in it.

=== compose
title: Composition over inheritance
short: Composition
kind: Principle
aka: has-a instead of is-a
summary: Build an object from small parts that you can exchange, instead of a tall family tree.
use: Things differ in several independent ways; Behavior must change while the program runs; You inherit only to reuse some code
avoid: There is a true "is a" relation that never changes, and the parent is made for it
remember: Is a: inheritance. Has a: composition; Two independent differences multiply in a family tree, but only add up as parts; Inherit from a class only if you control it or it was made for this
words: Composition = An object holds other objects and gives them work; Delegation = Passing a call on to a part; Class explosion = Every combination needs its own class
like: Compare a **toy car made of one piece** with a car made of building bricks. If you want the one-piece car with big wheels, you must buy another car. If you also want it in red, and with a ladder, you need a model for every combination. With bricks you take off the wheels and put on others. The car *has* wheels, it is not "a big-wheels car". You can even change them during the game.
real: **Game engines work this way.** In early games, there was a tree: thing, moving thing, enemy, flying enemy. Then a designer wanted a door that attacks. Where does it belong? Modern engines such as Unity give each game object a list of components: position, picture, health, attack. A door that attacks is a door with the part "attack", and no class is needed.
## What is it?
You want to reuse behavior. There are two ways. With **inheritance**, a class *is* a special kind of another class. With **composition**, an object *has* another object and gives it the work.

### See why a tree explodes
A robot can walk or fly. It can speak or be silent. It can be weak or strong.

@ *WalkSpeakWeak *WalkSpeakStrong *WalkSilentWeak *... :: With inheritance, each combination is a class: 2 x 2 x 2 = 8 classes. With a third kind of moving, it is 12.
@ +walk +fly | +speak +silent | +weak +strong :: With parts, there are 2 + 2 + 2 = 6 small parts. A third kind of moving is one more: 7.
@ .robot .= !fly !silent !strong :: A robot is put together from one part of each row. It can get another part later, while the program runs.

### The question to ask
Say it aloud: "A car **is an** engine"? Wrong. "A car **has an** engine"? Right. So use composition. "A savings account **is an** account"? Perhaps, but only if it can do *everything* that an account can.

### Why is inheritance risky?
The child sees the inside of the parent. If the parent changes, the child can break. A part that you only *call* can change its inside freely.
## Flow
Player, Robot, Wings, Legs
Player > Robot: move() :: The player gives a command to the robot.
Robot > Wings: move() :: The robot passes the work to its part. This is delegation.
Wings -> Robot: "flies" :: The part knows how it is done.
Player > Robot: replace(Legs) :: The wings are broken. The robot gets another part, while the program runs.
Player > Robot: move() :: The same command again.
Robot > Legs: move() :: Now the work goes to the new part.
Legs -> Robot: "walks" :: The robot itself did not change at all.
## Concept
### Four signs that you should not inherit
1. You want only *some* methods of the parent.
2. You must switch methods off, for example with "not supported".
3. The name of the class is a list of properties: `RedRoundButton`.
4. The parent comes from a library that was not made for it.

### When is inheritance right?
When a framework asks for it, such as a test class. When all children can truly stand in for the parent (see "Liskov substitution"). And for small, closed families, such as the kinds of nodes in a syntax tree.
## Under the hood
### A famous mistake
A class `CountingSet` inherits from a set, and counts how many items were added. It changes `add` (+1) and `add_all` (+n). After `add_all` with 3 items, the counter shows 6, because the parent's `add_all` calls `add` for each item. Whether it does this is not written anywhere. With composition, the counter *holds* a set and cannot be surprised.

### The cost
Each delegation is one more call, and you must write small methods that only pass the call on. In Python, `__getattr__` can pass on everything, but then tools cannot check the calls.
## Problem
Somebody writes `class Stack(list)` to save time. Now the stack also has `insert`, `sort` and `reverse`. Any code can put an item in the middle, and it is no longer a stack.

```python
class Stack(list):             # a stack IS NOT a list
    def push(self, x):
        self.append(x)

s = Stack()
s.push(1); s.push(2)
s.insert(0, 99)                # allowed, but wrong for a stack
```
## Why
**Strategy** is composition with one exchangeable part. **Decorator** puts parts around each other. **Bridge** connects two families. All three replace a family tree. **Template method** is the classic pattern that keeps inheritance.
## Pros and cons
+ Parts can be combined freely
+ Parts can be changed while the program runs
+ The inside of a part stays hidden
- More small objects, and somebody must put them together
- You write methods that only pass a call on
- The behavior is spread, so reading it needs more jumps
## Worked example
The class tree is `Report`, `PdfReport`, `HtmlReport`. Now some reports must be sent by e-mail, and others stored. The tree would need `PdfMailReport`, `HtmlMailReport` and so on. Instead, `Report` gets two parts: a `format` and a `target`. Four classes become two plus two parts, and a new target "chat" is one class instead of two.
## Code
```python
class Wings:
    def move(self):
        return "flies"


class Legs:
    def move(self):
        return "walks"


class Robot:
    def __init__(self, name, mover):
        self.name, self.mover = name, mover    # the robot HAS a mover

    def move(self):
        return f"{self.name} {self.mover.move()}"


class Stack:                                   # HAS a list, and shows only what a stack may do
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()


robot = Robot("R2", Wings())
print(robot.move())            # R2 flies
robot.mover = Legs()
print(robot.move())            # R2 walks
print(hasattr(Stack(), "insert"))  # False
```
## Questions
? Why do people say "prefer composition over inheritance"?
Inheritance binds the child to the inside of the parent, is fixed when the program is written, and needs a class for each combination. Parts are joined only by their interface and can be exchanged at any time.
? When would you still use inheritance?
For a true and stable "is a" relation in which each child can replace the parent, or if a framework is built for it.
## Critical thinking
? You inherit a tree with six levels. How do you get rid of it?
Not in one step. Find one difference, such as "how it is stored". Move it into a part, and let the old classes choose this part. Test. Then take the next difference. The tree gets flatter each time.
? Is a class with nine injected parts good composition?
Probably not. It does too much. The parts likely form two or three groups, and each group wants to be its own class.
## FAQ
? What about mixins in Python?
A mixin is inheritance that is used to add one ability. It is fine for small, independent abilities. With many mixins, the order of the classes starts to matter, and it is hard to see where a method comes from.
? Is "has a" always right?
No. "Always use composition" is as wrong as "always inherit". Ask if the parent and the child will always change together.
## Quiz
? Pizzas differ in 3 doughs, 4 sauces and 5 toppings, one of each. How many classes does a tree need, and how many parts are enough?
* 60 classes, but 12 parts
- 12 classes, but 60 parts
- 60 classes and 60 parts
- 12 classes and 3 parts
= 3 x 4 x 5 = 60 combinations, but only 3 + 4 + 5 = 12 parts.
? What is wrong with `class Stack(list)`?
* It also gets all other methods of a list, such as `insert`
- A list is too slow
- Python does not allow it
- A stack needs a linked list
= A stack has a list inside. It is not a list.
## Practice
### Build a safe stack | Easy | Hold a list, do not inherit
Write a class `Stack` with `push(x)`, `pop()` and `size()`. It must **not** offer `insert` or `sort`. `pop()` on an empty stack returns `None`.
@hint What does the stack *have*, and what may others see?
@approach Keep a list in a private field. Write only the three allowed methods, and pass the work on to the list.
@cost Each action is O(1).
```python
class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop() if self._items else None

    def size(self):
        return len(self._items)
```
@followup Which line changes if you store the items in a linked list? None of the callers notice.
@checks
> s = Stack()
> s.push(1)
> s.push(2)
s.pop() == 2
s.size() == 1
hasattr(s, "insert") == False
Stack().pop() == None

=== simple
title: DRY, KISS and YAGNI
short: DRY, KISS, YAGNI
kind: Principle
aka: keep it simple
summary: Three short rules against too much code: no double knowledge, no needless tricks, nothing "for later".
use: You review code; You are tempted to add an option that nobody asked for; The same rule is written in three places
avoid: Using DRY as a reason to join things that only look alike
remember: DRY is about knowledge, not about equal lines; KISS: the reader matters more than the writer; YAGNI: build it when somebody needs it
words: DRY = Do not repeat yourself; KISS = Keep it simple; YAGNI = You are not going to need it; Abstraction = One general thing that replaces several special ones
like: Three rules for a **suitcase**. *DRY:* take one charger that fits all devices, not five. *KISS:* a simple suitcase with one zipper, not one with twelve secret pockets that you cannot find. *YAGNI:* leave the ski boots at home when you travel to the beach, even if "maybe there will be snow". Everything that you carry has a weight, every day. And if you really need boots, you can buy them there.
real: **A wrong abstraction costs more than a copy.** Two screens look alike, so a team builds one general function for both. Then screen A needs a small change: a new option. Screen B needs another one. Two years later the function has 14 options, and nobody dares to touch it. The engineer Sandi Metz put it into one sentence: duplication is far cheaper than the wrong abstraction.
## What is it?
Three rules that you will hear in every code review:

- **DRY**, "do not repeat yourself": each piece of *knowledge* has one place.
- **KISS**, "keep it simple": choose the simplest solution that works.
- **YAGNI**, "you are not going to need it": do not build something only because it could be useful one day.

### DRY is about knowledge
@ .cart *19% .· .invoice *19% .· .report *19% :: The tax rate is written in three places. When it changes, somebody will forget one. This is a real repetition.
@ .cart .→ +TAX .← .invoice | .report .→ +TAX :: One place holds the knowledge. The others ask for it.
@ .age~>~18 .| .price~>~18 :: Both lines contain 18, but this is an accident. An age and a price change for different reasons. Do **not** join them.

### The rule of three
The first time, just write it. The second time, copy it and feel a little bad. The **third** time, you know what is really the same and what differs. Now build the general solution.

### What does YAGNI save?
A feature that nobody uses costs four times: you build it, you test it, everybody must read around it, and it stands in the way of the change that you really need.
## Flow
Cart, Invoice, Report, TaxRule
Cart > TaxRule: tax(100) :: The cart asks the only place that knows the tax.
TaxRule -> Cart: 19 :: It gets the answer.
Invoice > TaxRule: tax(100) :: The invoice asks the same place.
TaxRule -> Invoice: 19 :: So the cart and the invoice can never disagree.
Report > TaxRule: tax(100) :: If the law changes, one line changes, and all three are right again.
TaxRule -> Report: 19 :: One piece of knowledge, one place. That is DRY.
## Concept
### Do the rules contradict each other?
Yes, and that is the point. DRY wants a general solution. KISS and YAGNI want to wait. Balance them with one question: **"Do these two things change for the same reason?"**

| Situation | Best rule |
|---|---|
| The same business rule in two places | DRY: join them now |
| Two functions look alike by accident | KISS: leave them |
| "Maybe we need a second database later" | YAGNI: do not prepare it |
| "The second database comes next month" | Prepare it now |

### What is simple?
Simple is not the same as short. A line with four nested conditions is short, but not simple. Simple means that a new colleague understands it at the first reading.
## Under the hood
### YAGNI needs code that is easy to change
You can only wait if a later change is cheap. Tests, small functions and low coupling make it cheap. So YAGNI is not an excuse for messy code.

### Decisions that you cannot take back
Some choices are expensive to change later: a public API, the format of stored data, the key by which data is divided over machines. Here, think ahead. For everything else, choose the simple way today.
## Problem
This function was made "flexible", and now nobody understands a call:

```python
export(data, True, False, None, "x", True)   # what do these mean?
```

Each option was added for one case. With 5 yes-or-no options there are 32 combinations, and only three were ever tested.
## Why
**SOLID** tells you how to make things flexible. **KISS and YAGNI** tell you *when not to*. A pattern that solves no real problem is only decoration. In an interview, say: "I would start without it, and add it when the second case comes."
## Pros and cons
+ Less code means fewer errors
+ A rule changes in one place
+ New colleagues understand it quickly
- "Simple" is a matter of opinion
- DRY that is used too early creates wrong abstractions
- YAGNI is wrong for decisions that you cannot take back
## Worked example
A colleague wants to add a plugin system, because "one day" other teams may add payment methods. Today there is one: credit card. Questions: Who asked? Nobody. How expensive is it to add later? One day of work. So write a function `pay()` now. When the second method comes, make it a Strategy. By then you know what the two have in common.
## Code
```python
TAX = 19                                   # percent. The only place that knows it


def tax(amount):
    return amount * TAX // 100


def cart_line(name, price):
    return f"{name}: {price + tax(price)}"


def invoice_total(prices):
    return sum(p + tax(p) for p in prices)


def is_adult(age):
    return age >= 18                       # not the same knowledge as a price of 18


print(cart_line("lamp", 100))              # lamp: 119
print(invoice_total([100, 200]))           # 357
print(is_adult(18))                        # True
```
## Questions
? What does DRY really mean?
Every piece of knowledge has exactly one place in the system. It is not about equal lines. Two equal lines with different reasons should stay separate, and the same rule in code, database and documentation is a repetition.
? When is duplication acceptable?
When the two places change for different reasons, when you have seen only two cases, or when sharing would couple two teams or services.
## Critical thinking
? A colleague joined two similar functions with an option `is_admin`. What do you say?
Ask which of the two will change next, and why. If the answer is "separately", undo it: two functions with clear names, and one shared helper for the part that is truly the same.
? How do you argue against a feature "for the future" without a fight?
Ask about costs: "What does it cost if we add it later?" If it is about the same, wait. If it is much more, for example in a public API, then plan for it now.
## FAQ
? Where do the names come from?
DRY comes from the book "The Pragmatic Programmer" (1999). YAGNI comes from Extreme Programming, also in the late 1990s. KISS is older and comes from engineering in the US Navy.
? Is a comment that repeats the code against DRY?
Yes. When the code changes, the comment becomes a lie. Write *why*, not *what*.
## Quiz
? `age >= 18` and `price >= 18` appear in two functions. What do you do?
* Leave them: they are different knowledge
- Create a constant EIGHTEEN
- Create a function `at_least_18`
- Delete one of them
= The number is equal by accident. They change for different reasons.
? When is planning ahead worth it?
* When the decision is expensive to change later, such as a public API
- Always
- Never
- When the code would look more professional
= YAGNI works because most changes are cheap. For the others, think first.

=== demeter
title: Law of Demeter: talk to your neighbors
short: Law of Demeter
kind: Principle
aka: tell, do not ask
summary: Call only the objects that you know directly. Do not reach through them to their parts.
use: You see long chains such as a.b().c().d(); A change deep inside breaks code far away; Tests need many prepared objects
avoid: Plain data without behavior, such as a parsed JSON document; Chains that always return the same object, such as a builder
remember: One dot is a question to a friend, three dots are a walk through a stranger's house; Tell an object what you want, do not ask for its parts; Counting dots is not the rule, knowing the structure is
words: Chain = Several calls in a row, each on the result of the last one; Neighbor = An object that you hold, create or receive; Tell, don't ask = Give the order instead of fetching data and deciding yourself
like: You buy a newspaper for 3 euros. You do not give the seller your **trousers** so that they can find the wallet, open it, and take the coins. The seller says: "3 euros, please", and *you* find the money. Perhaps you have a wallet, perhaps coins in your pocket, perhaps you pay by phone. The seller does not need to know. If the seller reached into your pocket, then on the day you change to paying by phone, the shop would stop working.
real: **Test code shows it first.** To test one line such as `order.customer().address().country().tax_rate()`, you must build an order, a customer, an address and a country. If the test needs four fake objects to check one number, the code knows too much. With `order.tax_rate()`, the test needs one. That is why teams that write many tests discover this rule by themselves.
## What is it?
A method should call only objects that are close to it:

1. itself
2. what it got as an argument
3. what it created
4. what it holds in a field

It should **not** take a result and dig deeper into it.

### See the difference
@ .shop .→ customer .→ *wallet .→ *money :: The shop goes through the customer into the wallet. Now it knows how customers store money. If wallets change, the shop breaks.
@ .shop .→ +customer.pay(3) :: The shop tells the customer what it wants. How this is done is the customer's own business.

### Tell, do not ask
*Ask:* "How much is in your wallet? Enough? Then I take 3." The decision is made outside.
*Tell:* "Please pay 3." The object decides itself, and it can say no.

### Is every long chain wrong?
No. `text.strip().lower().split()` is fine: each step gives back a plain value, and you learn nothing about hidden parts. The question is not "how many dots?" but "**whose inside do I know?**".
## Flow
Shop, Customer, Wallet
Shop > Customer: pay(3) :: The shop talks only to its neighbor.
Customer > Wallet: take(3) :: The customer talks to their own wallet.
Wallet -> Customer: 3 :: The wallet checks if there is enough.
Customer -> Shop: 3 :: The shop has the money. It never saw a wallet.
Shop > Customer: pay(500) :: What if there is not enough?
Customer -> Shop: "not enough" :: The customer decides. No rule about wallets lives in the shop.
## Concept
### What does a chain cost?
`order.customer.address.country.tax` connects this line with **four** classes. If one of them changes its structure, the line breaks. Fifty such lines in the program mean fifty places to repair.

### How to repair a chain
Ask what the line *wants*. It wants the tax rate of an order. So give the order a method `tax_rate()`. The order asks the customer, and the customer asks the address. Each one knows only its neighbor.
## Under the hood
### The price: many small methods
If each class passes on every call, it fills up with methods that do nothing themselves. If you write ten such methods, the work is probably in the wrong class. Move the *action* to the data, instead of passing the data to the action.

### Data and objects are different
A parsed JSON document, a row of a table or a configuration has no behavior and hides nothing. `config["db"]["host"]` is not a problem of this rule. But if this path appears in thirty files, a rename is still painful, so read it once at the border.
## Problem
```python
def charge(customer, price):
    if customer.wallet.money >= price:        # knows about wallets
        customer.wallet.money -= price        # and changes them
```

Now customers can also pay by card. This function must change, and so must every other place that opened the wallet.
## Why
It is a practical form of **low coupling**. **Facade** solves the same problem for a whole group of classes: one neighbor instead of ten strangers. **Mediator** does it for objects that would all talk to each other.
## Pros and cons
+ A change of structure stays local
+ Tests need fewer prepared objects
+ Decisions live beside their data
- More small methods that pass a call on
- Followed blindly, it fills classes with things that do not belong there
## Worked example
The code is `if order.customer.membership.level == "gold": price *= 0.9`. What does it want? A price for this customer. Step 1: `customer.discount()` returns 0.1 for gold. Step 2: the order calls `self.customer.discount()`. Now "gold" is known only to the customer. A new level "platinum" changes one class.
## Code
```python
class Wallet:
    def __init__(self, money):
        self._money = money

    def take(self, amount):
        if amount > self._money:
            return 0
        self._money -= amount
        return amount


class Customer:
    def __init__(self, wallet):
        self._wallet = wallet

    def pay(self, amount):                 # the only thing that the shop knows
        return self._wallet.take(amount) == amount


def sell(customer, price):
    return "sold" if customer.pay(price) else "not enough money"


ana = Customer(Wallet(10))
print(sell(ana, 3))                        # sold
print(sell(ana, 8))                        # not enough money
```
## Questions
? What does the Law of Demeter say?
A method should talk only to itself, its arguments, objects that it creates, and its own fields. It should not dig through a result into objects that it does not know.
? Is a stream such as `items.filter(...).map(...)` against the rule?
No. Each step returns the same kind of thing, and the chain shows nothing about a hidden structure.
## Critical thinking
? The user interface must show the customer's city beside the order. Is `order.customer.address.city` wrong here?
For a screen, a better way is a small object made for this screen, with the field `city`. The path is then walked once, at the border. Adding `order.customer_city()` would put display needs into the order.
? When would you break this rule on purpose?
With stable, plain data that I own, or in a small script. The rule reduces the cost of change. If nothing will change, it brings nothing.
## FAQ
? Why this name?
It comes from a research project with the name Demeter at Northeastern University in 1987. Demeter is the Greek goddess of agriculture.
? Is it really a law?
No. It is a good hint. Many people call it the "principle of least knowledge", which says better what it means.
## Quiz
? Which line breaks the rule most clearly?
* `order.customer.wallet.money -= 5`
- `text.strip().lower()`
- `customer.pay(5)`
- `self.items.append(x)`
= It reaches through two objects and changes the inside of a third.
? What is "tell, do not ask"?
* Give an object the order, and let it decide with its own data
- Never write a function that returns something
- Write more comments
- Ask your team before a change
= The decision lives where the data lives.
