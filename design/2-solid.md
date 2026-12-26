=== solid
title: SOLID: five principles in one picture
short: SOLID overview
kind: Principle
aka: S, O, L, I, D
summary: Five questions that show where a design will hurt when it must change.
use: You review a class; An interviewer asks about SOLID; A small change breaks many things
avoid: Small scripts and prototypes; Following the letters without a real problem
remember: S: one reason to change. O: add, do not edit; L: every child can stand in. I: small interfaces. D: depend on a promise, not on a product; They are tools against the cost of change, not goals
words: Principle = A rule of thumb that helps you decide; Pattern = A proven solution for one kind of problem; Refactoring = Changing the structure of code without changing what it does
like: Think of a **good restaurant kitchen**. *S:* each cook has one station, so a problem with the sauce goes to one person. *O:* a new dish is a new recipe card, and the old cards are not rewritten. *L:* when a cook is sick, any replacement cook can do the job, without the waiters noticing. *I:* the waiter gets the menu, and not also the shopping list and the salary table. *D:* the kitchen has a normal power socket, and any mixer with a normal plug fits. None of these rules makes the food taste better today. They make it possible to change something tomorrow without closing the kitchen.
real: **The five letters come from articles by Robert C. Martin around the year 2000.** The word SOLID was suggested later by Michael Feathers. Some of the ideas are older: the "O" comes from Bertrand Meyer (1988), and the "L" from Barbara Liskov (1987). You find them in modern tools: payment libraries that accept new providers without a change, test frameworks that replace a database by a fake, and plugins in editors.
## What is it?
SOLID is a group of five principles. They all answer one question: **how do I write code that I can change later without fear?**

@ +S .Single~responsibility :: One class, one reason to change.
@ +O .Open/closed :: Add new behavior by adding code, not by editing old code.
@ +L .Liskov~substitution :: A child class can stand in for its parent, and nobody notices.
@ +I .Interface~segregation :: Several small interfaces are better than one large one.
@ +D .Dependency~inversion :: Important code depends on a promise, not on a product.

### See all five in one example
A shop sends messages to customers. In the first version, one class does everything: it writes the text, decides between e-mail and SMS, and opens the mail server.

- **S:** separate the text from the sending. Marketing changes the text, and operations changes the server.
- **O:** each way of sending is its own class. "Chat" is a new class, and not a new `elif`.
- **L:** each class must really send, or say clearly that it failed. A class that silently does nothing breaks the promise.
- **I:** the shop needs only `send`. It should not see `connect`, `retry` and `statistics`.
- **D:** the shop gets "something that can send". It does not create a mail server itself.

### Do I always need all five?
No. Each one adds a class or an interface. Use a letter when you *feel* its problem: a file that everybody changes, a long `if` chain, a test that needs a real server.
## Flow
Main, Shop, Sender, Email
Main > Email: create() :: Only the start of the program knows the concrete class.
Main > Shop: Shop(sender) :: The shop receives something that can send. This is D.
Shop > Shop: write the text :: The text is the shop's topic, sending is not. This is S.
Shop > Sender: send(text) :: The shop knows only this one call. This is I.
Sender > Email: send(text) :: Behind the promise there is an e-mail today, and a chat tomorrow. This is O.
Email -> Shop: True :: Every sender keeps the same promise about the answer. This is L.
## Concept
### Symptom, letter, remedy
| What you notice | Letter | First step |
|---|---|---|
| Two teams always change the same file | S | Split by who asks for the change |
| Every new kind needs a new `elif` in many places | O | Move each kind into its own class |
| `if isinstance(x, Special)` | L | The child breaks the promise. Repair the promise |
| Methods that only raise "not supported" | I | Cut the interface into smaller ones |
| A test needs a real database | D | Pass the database in from outside |

### How the letters help each other
O is the goal. L makes it safe, D makes it possible, and S and I keep the pieces small. Without L, the caller needs an `if` for the strange child, and O is lost.
## Under the hood
### The other side
Each interface is one more jump when you read the code. A program with 200 classes of ten lines can be as hard to understand as one class with 2,000 lines. Principal engineers are asked for *this* balance: which change is likely, and what is it worth to prepare for it?

### Not only for classes
- **S** for services: one team, one topic.
- **O** for APIs: add fields, but never change the meaning of old ones.
- **L** for API versions: new servers must accept what old clients send.
- **I** for permissions: each caller gets only what it needs.
- **D** for infrastructure: the business code does not know which cloud it runs on.
## Problem
```python
class Shop:
    def order(self, item, way):
        text = f"You bought {item}"
        if way == "email":
            server = MailServer("10.0.0.5")     # fixed address, cannot be tested
            server.send(text)
        elif way == "sms":
            PhoneCompany().text(text[:160])
        # the next way of sending is added here, and in four other files
```

This class has three reasons to change, must be edited for every new way, and cannot be tested without a mail server.
## Why
**Principles** tell you what is wrong. **Patterns** tell you a known way to repair it. For O you often use Strategy or Decorator, for D dependency injection, for I an Adapter. Learn the principles first: they explain why the patterns look as they do.
## Pros and cons
+ Changes stay small and local
+ Parts can be tested alone
+ A common language for code reviews
- More classes, and more jumps when reading
- Easy to overdo: an interface with only one implementation is often useless
- The rules are vague, so people argue about them
## Worked example
Start from the class above and apply only what hurts. The tests need a server: **D**, pass the sender in. Now `if way ==` can move into two classes: **O**. The SMS class cuts texts at 160 signs, and tests for e-mail do not expect this. Write into the promise "the text may be shortened", or split the message: **L**. The class is now 6 lines long. **S** and **I** came for free. Then stop.
## Code
```python
class Email:
    def __init__(self):
        self.sent = []

    def send(self, text):
        self.sent.append(text)
        return True


class Sms:
    def __init__(self):
        self.sent = []

    def send(self, text):
        for i in range(0, len(text), 160):      # keeps the promise: nothing is lost
            self.sent.append(text[i:i + 160])
        return True


class Shop:
    def __init__(self, sender):                 # any object with send(text)
        self.sender = sender

    def order(self, item):
        return self.sender.send(f"You bought {item}")


mail, sms = Email(), Sms()
print(Shop(mail).order("a lamp"), mail.sent)    # True ['You bought a lamp']
Shop(sms).order("x" * 200)
print([len(part) for part in sms.sent])         # [160, 51]
```
## Questions
? Explain SOLID in one minute.
Single responsibility: one reason to change. Open/closed: add new behavior without editing old code. Liskov: each child can replace its parent. Interface segregation: small interfaces for each kind of caller. Dependency inversion: important code depends on abstractions. Together they lower the cost of change.
? Which SOLID principle matters most to you?
Give a reason from your own work. A good answer: "Dependency inversion, because it made our tests fast: we replaced the database by a list in memory." There is no correct letter.
## Critical thinking
? A colleague creates an interface for every class, "because of SOLID". What do you say?
An interface is useful with at least two implementations, or at a border that you must fake in tests. Otherwise it is one more file to keep equal. It can be added later in minutes.
? Can code follow all five letters and still be bad?
Yes. It can solve the wrong problem, be slow, or be cut into so many pieces that nobody sees the whole. SOLID says nothing about being correct or fast.
## FAQ
? Is SOLID only for object-oriented languages?
The words come from there, but the ideas are general. In functional code, you pass a function instead of an object, and that is already D and O.
? Do interviewers really ask about it?
Yes, mostly as part of an object design interview. They rarely want definitions. They want to see that your design survives the next requirement.
## Quiz
? Every new payment method needs a new `elif` in five files. Which letter?
* O: open/closed
- L: Liskov substitution
- I: interface segregation
- None: this is normal
= New behavior should be a new class, and not an edit in many places.
? What is SOLID for?
* To make later changes cheap and safe
- To make programs faster
- To use fewer classes
- To avoid tests
= All five letters are about the cost of change.

=== srp
title: Single responsibility: one reason to change
short: S: single responsibility
kind: Principle
aka: SRP
summary: A class should have only one group of people that can ask for a change in it.
use: Two teams change the same file for different reasons; You need the word "and" to say what a class does; A change in the layout breaks a calculation
avoid: Cutting until each class has one method; Splitting things that always change together
remember: Ask "who would ask for this change?"; "Does one thing" is too vague; Too many tiny classes are also a problem
words: Responsibility = A reason to change, coming from one group of people; God class = A class that knows and does nearly everything
like: In a small company, **one person** writes the invoices, repairs the computers and cooks lunch. It works, until the tax rules change *and* the oven breaks *and* the network fails on the same day. And when this person is ill, all three things stop. When the company grows, it gives each task to somebody else. Not because one person cannot do three things, but because the three tasks **change at different times and for different bosses**.
real: **An example from Robert C. Martin, who named the principle.** A class `Employee` has the methods "calculate pay", "report hours" and "save". The finance department wants the first, the personnel department the second, and the database team the third. The first two share a small function that counts working hours. Finance asks for a change in it. It is tested and released, and now the reports of the personnel department are silently wrong.
## What is it?
People often say "a class should do only one thing". That is too vague: what is *one* thing? The better sentence is: **a class should have only one reason to change.** And reasons are *people*: who asks for the change?

### See it with a report
@ .Report .→ *calculate *layout *save :: This class has three topics.
@ .finance .→ calculate | .design .→ layout | .operations .→ save :: Three groups of people ask for changes. If the design team changes a color, the calculation must be tested again.
@ +Numbers .→ calculate | +Page .→ layout | +Store .→ save :: Three classes with one boss each. A change of color cannot break a number.

### The "and" test
Describe your class in one sentence. "It checks the password **and** sends the e-mail **and** writes the log." Each "and" is a hint for a cut.

### How far should you cut?
Until each part has one reason to change, and **not further**. If two classes are always changed together, they are really one.
## Flow
Job, Numbers, Page, Store
Job > Numbers: totals(sales) :: The numbers part only calculates. Finance is its only boss.
Numbers -> Job: {"lamp": 50} :: The result is plain data.
Job > Page: render(totals) :: The page part only cares how it looks. It cannot change a number.
Page -> Job: "lamp: 50" :: It returns text.
Job > Store: save(text) :: The store only knows where files go.
Store -> Job: "report-1" :: The job itself only sets the order of the steps.
## Concept
### The same idea at every size
| Size | One reason to change means |
|---|---|
| Function | One level of detail: either steps or details, not both |
| Class | One group of people asks for changes |
| Module | One topic of the business |
| Service | One team can release it alone |

### Somebody must still join the parts
After the cut, a small part remains that calls the others in the right order. This is fine. Its only responsibility is the *order*. It should contain no rules of its own.
## Under the hood
### Finding the cut in old code
1. Look at which methods use which fields. Groups that share no fields are separate classes already.
2. Look at the history: which methods changed together, and who asked?
3. Cut out one group first. Let the old class call the new one, so that no caller must change.

### Shared helpers are the trap
In the `Employee` story, the error came from a *shared* helper. Two rules were equal by accident. Before you share a function between two responsibilities, ask who may change it.
## Problem
```python
class Report:
    def run(self, sales):
        total = sum(sales)                       # finance
        text = f"<b>Total: {total}</b>"          # design
        open("report.html", "w").write(text)     # operations
```

You cannot test the total without a file. You cannot use the total for an e-mail. And two people who change this class at the same time get in each other's way.
## Why
**Cohesion** is the general idea, and this is its version for classes. **Interface segregation** looks similar, but it is about what a *caller sees*, and not about what a class *does*. A class can have one responsibility and still need two interfaces.
## Pros and cons
+ A change touches one small file
+ Each part can be tested alone
+ Names become clear
- More files, and somebody must join the parts
- Where to cut is a matter of experience
- Cut too far, and a simple flow is spread over ten classes
## Worked example
The class `UserManager` has 900 lines. Group its methods by who asks: 6 methods about passwords (security), 4 about pictures (product), 5 about invoices (finance). The passwords use the fields `hash` and `salt`, which nobody else uses. So `Passwords` is the first class to cut out. `UserManager.login` stays, but it calls `self.passwords.check(...)`. No caller changes. Next week, take the pictures.
## Code
```python
class Numbers:                              # changes when finance asks
    def totals(self, sales):
        out = {}
        for item, price in sales:
            out[item] = out.get(item, 0) + price
        return out


class Page:                                 # changes when design asks
    def render(self, totals):
        return "\n".join(f"{item}: {price}" for item, price in sorted(totals.items()))


class Store:                                # changes when operations asks
    def __init__(self):
        self.files = {}

    def save(self, text):
        name = f"report-{len(self.files) + 1}"
        self.files[name] = text
        return name


def monthly_report(sales, numbers, page, store):   # only the order of the steps
    return store.save(page.render(numbers.totals(sales)))


store = Store()
print(monthly_report([("lamp", 20), ("cup", 5), ("lamp", 30)], Numbers(), Page(), store))  # report-1
print(store.files["report-1"].split("\n"))         # ['cup: 5', 'lamp: 50']
```
## Questions
? What does "single responsibility" mean?
A class has one reason to change. In practice: only one group of people asks for changes in it. It does not mean that a class has only one method.
? How do you recognize a class with too many responsibilities?
Its description needs "and". Different teams change it. Groups of methods use different fields. Tests need things that have nothing to do with the tested rule.
## Critical thinking
? Is a class that validates and stores an order against this principle?
Probably yes: the rules come from the business, and the storage from the technical team. But if it is a small internal tool with one developer, both reasons come from the same person, and one class is fine.
? Your team split everything, and now each feature changes seven classes. What went wrong?
The cut follows technical steps, and not reasons to change. Things that change together were separated. Join them again. High cohesion is the goal, and not small classes.
## FAQ
? How many lines may a class have?
There is no number. 300 lines about one topic are fine, and 40 lines about three topics are not.
? Does it also hold for functions?
Yes, in a similar form: a function should either organize steps or do one step, but not mix both.
## Quiz
? What is the best test for a single responsibility?
* Who would ask for a change in this class?
- Does it have fewer than 100 lines?
- Does it have only one method?
- Does it use only one library?
= The principle is about reasons to change, and these come from people.
? Two classes are changed together in every commit. What does this suggest?
* They may be one responsibility that was cut in two
- They should be cut further
- One of them is not needed
- They need a common parent class
= Things that always change together belong together.

=== ocp
title: Open/closed: add, do not edit
short: O: open/closed
kind: Principle
aka: OCP, open for extension, closed for modification
summary: New behavior should come as new code, while the old, tested code stays as it is.
use: New kinds arrive again and again: payment methods, file formats, discounts; The same if-chain appears in several places; Other teams must add things without changing your code
avoid: There are only two cases, and a third is unlikely; The parts that change are still unknown
remember: Find what varies, and put it behind one call; Closed only against the changes that you expect; The first if is fine, the third one in another file is not
words: Extension = Adding new behavior; Modification = Changing existing code; Registry = A table from a name to the class or function that handles it
like: A **power strip**. You want to add a lamp. You plug it in. You do not open the strip, cut a cable and solder the lamp to it. The strip is *closed*: nobody changes its inside, and so it stays safe for the devices that are already connected. And it is *open*: any device with a normal plug fits, also one that was not yet invented when the strip was built. The secret is the **socket**: somebody decided in advance *where* new things may be connected.
real: **Browsers and editors live from it.** Thousands of people write extensions for VS Code or Chrome, and none of them edits the editor itself. The makers defined fixed places: "here you can add a command, here a language". A program without such places can grow only through its own team. A compiler such as LLVM does the same: a new programming language needs a new front part, and the optimizer behind it stays unchanged.
## What is it?
Code should be **open** for new behavior, but **closed** for changes. This sounds impossible: how can you add something without a change? With a fixed place where new parts can be plugged in.

### See the problem first
@ .price *if~gold *elif~student | *elif~senior *elif~? :: Each new discount changes this function. The old lines are touched again, and must be tested again.
@ .print *gold *student *senior | .check *gold *student *senior :: And the same chain exists in other functions. Forget one, and there is an error.

### Now with a socket
@ .price .→ !discount.apply() :: The function makes one call. It does not know which kinds exist.
@ .plugs: +Gold +Student | +Senior +New :: Each kind is a class of its own. "New" is a new file. No old line changes.

### Is an `if` forbidden?
No. Somewhere, one place must decide *which* discount is used. That is fine, as long as it is **one** place.
## Flow
Checkout, Registry, Student, Holiday
Checkout > Registry: get("student") :: The checkout asks for the rule by its name.
Registry -> Checkout: Student :: The table returns the matching object.
Checkout > Student: apply(100) :: The checkout makes the call that all rules understand.
Student -> Checkout: 80 :: The rule for students answers.
Holiday > Registry: register("holiday") :: Months later, a new rule plugs itself in. It is a new file.
Checkout > Registry: get("holiday") :: The code of the checkout is the same as before.
Registry -> Checkout: Holiday :: And yet it can do something new.
Checkout > Holiday: apply(100) :: No old line was changed, so no old line can break.
Holiday -> Checkout: 90 :: The new rule gives 10 percent.
## Concept
### Ways to build a socket
| Way | How it works | Good for |
|---|---|---|
| Pass a function | `sort(key=...)` | One small decision |
| Strategy | An object with one method | Decisions with their own data |
| Decorator | Wraps something and adds a step | Extra steps before and after |
| Observer | Others subscribe to an event | Reactions that you do not know yet |
| Registry | A table from name to handler | Plugins |

### Closed against what?
No code is closed against *every* change. The power strip accepts any device, but not a different voltage. You choose the direction. Choose the one in which change has **already happened** once or twice.
## Under the hood
### The expression problem
Classes make it easy to add a new *kind* (one new class), but hard to add a new *action* (every class needs a new method). An `if` chain or `match` is the opposite: a new action is one function, but a new kind changes all of them. So look at what grows. For shapes in a drawing program, the kinds grow. For the nodes of a fixed language, the actions grow, and there the Visitor pattern fits.

### Plugins from outside
If other people write the extensions, your socket becomes a public promise. You cannot change it any more without breaking them. Keep it as small as possible, and give it a version.
## Problem
```python
def price(kind, amount):
    if kind == "student":
        return amount * 0.8
    elif kind == "senior":
        return amount * 0.7
    # two teams add a line here in the same week, and one breaks the other
```
## Why
**Single responsibility** cuts by reason. **Open/closed** decides where the cut must have a socket. **Liskov** guarantees that everything that fits the socket also works. Without Liskov, you get `if isinstance(...)`, and the function is open to edits again.
## Pros and cons
+ Old, tested code is not touched
+ Teams can add things at the same time
+ Other people can write extensions
- One more level that you must understand
- A socket in the wrong place is useless weight
- It is harder to see all kinds at once
## Worked example
Requirement 1: students pay 20 percent less. Write a simple `if`. Requirement 2: seniors pay 30 percent less. Still an `if`, but now you see a direction. Requirement 3: holiday discount, only in July. The third time is the signal: make a `Discount` with `apply(amount)`, move the two old rules into it, and run the old tests. Only then add the holiday rule, as a new class.
## Code
```python
RULES = {}


def rule(name):                             # the socket: a rule plugs itself in
    def add(f):
        RULES[name] = f
        return f
    return add


def price(kind, amount):                    # never changes again
    return RULES[kind](amount)


@rule("student")
def _(amount):
    return amount * 80 // 100


@rule("holiday")                            # added months later, in a new file
def _(amount):
    return amount * 90 // 100


print(price("student", 100))                # 80
print(price("holiday", 100))                # 90
```
## Questions
? What does "open for extension, closed for modification" mean?
You can add new behavior without editing code that already works. You do this by finding the part that varies and putting it behind a fixed call, so that new kinds are new classes or functions.
? Does it mean that I may never change old code?
No. Errors must be repaired, and requirements can change. The principle is about *new kinds* of something that you already have.
## Critical thinking
? How do you know in advance where the socket must be?
You do not. Wait for the second or third case of the same kind. It shows the direction. Changing the code then is a small refactoring, if there are tests.
? A `match` with 5 cases exists in one place. Do you replace it with 5 classes?
Probably not. One place, all cases visible, and the tool can warn if one is missing. Replace it when the same cases appear in a second place, or when others must add cases.
## FAQ
? Who invented it?
Bertrand Meyer described it in 1988, with inheritance as the tool. Today, people mostly use interfaces for it.
? Is configuration also an extension?
Yes. A new row in a table is even better than a new class, if the behavior can be described by data.
## Quiz
? What makes a power strip "closed"?
* You add devices without changing its inside
- No device can be added
- It is switched off
- It fits only one kind of device
= Closed against changes inside, but open for new devices.
? The same `if kind == ...` chain exists in four files. What is the first step?
* Put what varies behind one call, with one class or function for each kind
- Add a comment to each file
- Join the four files
- Use shorter names
= Then a new kind is one new class, instead of four edits.
## Practice
### Prices without if-chains | Medium | Registry
Write a class `Prices` with `add_rule(name, function)` and `price(name, amount)`. An unknown name returns the amount unchanged. The class must never need a change for a new rule.
@hint Functions are values in Python. Where can you store them?
@approach Keep a dictionary from name to function. `price` looks up the function and calls it. For an unknown name, use a function that changes nothing.
@cost O(1) per call.
```python
class Prices:
    def __init__(self):
        self._rules = {}

    def add_rule(self, name, function):
        self._rules[name] = function

    def price(self, name, amount):
        return self._rules.get(name, lambda x: x)(amount)
```
@followup Now two rules must work together, first "student" and then "holiday". How do you change the interface?
@checks
> p = Prices()
> p.add_rule("half", lambda x: x / 2)
> p.add_rule("minus5", lambda x: x - 5)
p.price("half", 80) == 40
p.price("minus5", 80) == 75
p.price("nothing", 80) == 80

=== lsp
title: Liskov substitution: every child keeps the promise
short: L: Liskov substitution
kind: Principle
aka: LSP, behavioral subtyping
summary: If code works with the parent, it must also work with every child, without knowing which one it got.
use: You design a family of classes; A caller asks "which kind are you?" with isinstance; A method is overridden with "not supported"
avoid: Judging by words: a square is a rectangle in mathematics, but not always in code
remember: A child may ask for less and give more, never the opposite; isinstance in a caller is a warning light; Test all children with the same tests
words: Subtype = A class that promises everything its parent promises; Precondition = What must be true before the call; Postcondition = What is promised after the call; Invariant = What is always true for the object
like: You order a **taxi** by app. You get some car with some driver. The promise is: it comes to you, takes you to the address, and costs what the app says. A larger car? Fine, it does *more* than promised. But if the driver says "I only drive on Tuesdays", or "I leave you 2 km before the address", then it is not a taxi, although it is yellow and has a sign on the roof. Looking like a taxi is not enough. It must **keep the promise of a taxi**.
real: **Java's own library breaks it, and programs crash.** `List.of(1, 2)` gives you a `List`. The interface has the method `add`. But calling it throws `UnsupportedOperationException`, because this list cannot be changed. A function that takes a `List` and adds something works in all tests, and fails in production when somebody passes the other kind. The documentation calls `add` an "optional operation". So every caller must know which kind it has, which is exactly what the principle wants to avoid.
## What is it?
You have code that uses a parent class. The principle says: put **any child** in its place, and the code must still work. It is not enough that the child has the same *methods*. It must keep the same *promises*.

### See the famous example
@ .Rectangle .→ .width !4 .height !5 .→ .area !20 :: The promise: you can set width and height separately. The area is width x height.
@ .Square .→ .set~width *4 .→ .height *also~4 :: A square changes both sides at once, to stay a square.
@ .set~width~4,~set~height~5 .→ .expected +20 .→ .got *25 :: Code that was written for a rectangle now calculates the wrong area. The square has all methods, but breaks the promise.

In mathematics, a square *is a* rectangle. In code, "is a" means: **behaves like**.

### What may a child change?
- It may **accept more** than the parent. The parent takes numbers from 1 to 10, the child also takes 11. Fine.
- It may **promise more**. The parent returns results in any order, the child returns them sorted. Fine.
- It may **not** ask for more, promise less, or throw errors that the caller does not expect.
## Flow
Caller, Rectangle, Square
Caller > Rectangle: set(4, 5) :: The caller knows only the promise of a rectangle: both sides are free.
Rectangle -> Caller: area 20 :: 4 x 5 = 20, as expected.
Caller > Square: set(4, 5) :: Now somebody passes a square instead. The caller does not know this.
Square > Square: both sides = 5 :: The square keeps its own rule and gives up the promise of the rectangle.
Square -> Caller: area 25 :: The caller expected 20. No error is shown, only a wrong number.
## Concept
### The rules of the contract
| Part of the promise | A child may | A child may not |
|---|---|---|
| What it accepts | Accept more | Refuse something that was allowed |
| What it returns | Promise more | Return something less exact |
| Errors | Raise fewer | Raise new kinds |
| What stays true | Add rules about its own new fields | Break a rule of the parent |
| Changes over time | Add new changes | Change what the parent called fixed |

### How do you repair a broken family?
1. **Make them brothers.** `Rectangle` and `Square` both become a `Shape` with `area()`.
2. **Make them unchangeable.** Without setters, a square *is* a correct rectangle, because nobody can set one side.
3. **Make the promise smaller.** If some birds cannot fly, then `fly` does not belong to `Bird`.
## Under the hood
### The compiler cannot check it
Compilers check names and types. They cannot check "the list is sorted afterwards" or "this takes less than a second". So write **contract tests**: one set of tests that runs against *every* child. Each new child must pass it.

### Speed is also a promise
A child that opens a network connection in `get()` may be correct and still break the caller, who calls it 10,000 times in a loop. Such things belong in the description of the interface.
## Problem
```python
def feed_all(birds):
    for bird in birds:
        if isinstance(bird, Penguin):     # the first special case
            bird.walk_to(food)
        else:
            bird.fly_to(food)
```

The penguin cannot keep the promise "I can fly". Now every caller needs this `if`. The next bird that cannot fly breaks all of them again.
## Why
**Open/closed** says "add a new child, and do not touch the callers". That works only if the child keeps the promise. **Interface segregation** often repairs a violation: cut the promise smaller, until every child can keep it.
## Pros and cons
+ Callers need no special cases
+ New children are safe to add
+ One set of tests covers the whole family
- The promises must be written down, and nobody likes to do it
- Tools can check only a part
- Existing families are hard to repair
## Worked example
The parent `Store.save(name, data)` promises: "afterwards, `load(name)` returns the data". A new child `CloudStore` saves in the background, so `load` can fail for some seconds. All types are correct. But the function "save, then load and show" breaks sometimes, and only under load. There are two repairs: let `save` wait until the data is readable, or change the promise for *all* stores to "readable within some seconds", and check every caller.
## Code
One contract test for all children:
```python
class Rectangle:
    def __init__(self, w, h):               # no setters: nobody can break it later
        self.w, self.h = w, h

    def area(self):
        return self.w * self.h

    def with_width(self, w):                # returns a NEW shape
        return Rectangle(w, self.h)


class Square(Rectangle):                    # now it is a correct child
    def __init__(self, side):
        super().__init__(side, side)


def keeps_the_promise(shape):               # the contract, for every child
    wider = shape.with_width(10)
    return wider.w == 10 and wider.h == shape.h and wider.area() == 10 * shape.h


print(keeps_the_promise(Rectangle(4, 5)))   # True
print(keeps_the_promise(Square(4)))         # True
print(Square(4).with_width(10).area())      # 40
```
## Questions
? Explain the Liskov substitution principle with an example.
If a function works with the parent, it must work with each child. A square that inherits from a changeable rectangle breaks it: setting the width also changes the height, and the area is wrong for code that expects a rectangle.
? How do you notice a violation?
Callers check the type with `isinstance`. A child raises "not supported" or leaves a method empty. A test for the parent fails with the child. The documentation says "do not call this for ...".
## Critical thinking
? Is a read-only list a child of a list, or the other way round?
Neither, if "list" promises that you can add. Reading is the smaller promise. So "readable" is the parent, and "changeable list" is the child that can do more. But then somebody who holds a "readable" must not think that it never changes.
? A new version of your API returns an additional field. Does that break the principle?
Normally not: you promise more. But a client that refuses unknown fields breaks. So part of a good contract is "ignore fields that you do not know".
## FAQ
? Who is Liskov?
Barbara Liskov, a computer scientist at MIT. She presented the idea in 1987 and wrote a famous article about it with Jeannette Wing in 1994. In 2008 she received the Turing Award.
? Is it only about inheritance?
No. It holds for everything that can stand in for something else: implementations of an interface, a new version of a service, a fake object in a test.
## Quiz
? The parent accepts numbers from 1 to 10. Which child is correct?
* It accepts 1 to 20
- It accepts 1 to 5
- It accepts only even numbers
- It raises an error for 7
= A child may accept more, but never refuse something that was allowed.
? What does `if isinstance(bird, Penguin)` in a caller tell you?
* The penguin does not keep the promise of a bird
- The code is very safe
- Penguins need a faster method
- The caller has too many tests
= If all children kept the promise, the caller would not need to ask.

=== isp
title: Interface segregation: small promises
short: I: interface segregation
kind: Principle
aka: ISP
summary: Nobody should have to depend on methods that they do not use.
use: Classes contain empty or "not supported" methods; A fake object in a test needs 20 methods; A change for one caller forces others to change
avoid: One interface per method without a reason; Methods that are always used together
remember: Cut by who calls, not by who implements; An empty method is a warning light; A class may implement many small interfaces
words: Interface = A list of calls that an object promises; Client = The code that makes the calls; Fat interface = One with methods that most clients never use; Role = A small interface named after its use
like: A **remote control with 60 buttons**. You use four: on, off, louder, softer. The other 56 only confuse you, and if you press one by accident, the screen turns blue. For your grandmother, somebody puts tape over the others. A good company offers a small remote for daily use and a big one for technicians. Both control **the same television**. The television did not change. Only what each person *sees* is different.
real: **Go was built around this idea.** Its best known interfaces have one method: `io.Reader` can only read, and `io.Writer` can only write. Files, network connections and compressed data offer both. A function that only reads asks for a `Reader`, and so it works with all of them and cannot write by accident. The same idea protects your phone: an app asks for "camera", and not for "everything".
## What is it?
An interface is a promise. If the promise is large, two things go wrong. Whoever *gives* it must implement methods that make no sense. Whoever *uses* it depends on things that they never call.

### See it with an office machine
@ .Machine .→ print scan fax staple :: One interface with four methods.
@ .big~printer +print +scan +fax +staple | .home~printer +print *? *? *? :: The home printer can only print. What should it do for `fax`? It lies: an empty method, or an error.
@ .Printer .→ +print | .Scanner .→ +scan | .Fax .→ +fax :: Now there are three small promises. The home printer gives only the first one, and it can keep it.

### Who decides where to cut?
The **callers**, not the machines. The program that prints invoices needs only `print`. So `Printer` is an interface. If all callers always scan *and* print, one common interface is fine.
## Flow
Invoices, Printer, HomeDevice, Archive, Scanner
Invoices > Printer: print(page) :: The invoice program asks only for something that can print.
Printer > HomeDevice: print(page) :: The cheap home device is good enough.
HomeDevice -> Invoices: ok :: It never had to pretend that it can scan.
Archive > Scanner: scan() :: Another program needs only a scanner.
Scanner -> Archive: image :: If the print method changes, the archive does not notice.
## Concept
### Roles instead of things
Do not name an interface after the *thing* (`Machine`), but after the *role* that a caller needs (`Printer`, `Scanner`). One thing can play many roles.

| Sign | What it means |
|---|---|
| `raise NotImplementedError` in a finished class | The promise is too large |
| A test fake with ten empty methods | The code under test asks for too much |
| "Admin" methods beside "read" methods | Two kinds of callers, two interfaces |

### In Python
You do not have to declare interfaces. But `typing.Protocol` makes the small promise visible, and tools check it.
## Under the hood
### Why unused methods still hurt
In languages that are compiled, a change of an interface forces *everyone* who uses it to be built again, even if they never call the changed method. Between services it is worse: a new required field in a shared message forces all teams to release.

### Safety
A small interface is also a limit. Who gets a `Reader` cannot delete. In security this is called *least privilege*: each part can do only what it needs. An AI agent or a plugin should also get a narrow list of actions, and not the whole database.
## Problem
```python
class HomePrinter(Machine):
    def print(self, page): ...
    def scan(self):
        raise NotImplementedError       # a promise that is a lie
    def fax(self, page):
        pass                            # worse: does nothing and says nothing
```

Somebody calls `fax`, gets no error, and believes that the contract was sent.
## Why
**Single responsibility** asks what a class *does*. This principle asks what a caller *sees*. One class can do one job and still show two faces: a cache shows `get` to the program, and `clear` to the operations team. **Liskov** violations often disappear when you cut the interface.
## Pros and cons
+ Classes promise only what they can do
+ Tests need tiny fake objects
+ Callers cannot do things that they should not do
- More names to learn
- Cut too small, and callers need five parameters
- Changing a public interface later is hard
## Worked example
The interface `UserStore` has `find`, `save`, `delete`, `export_all` and `count`. Who calls what? The login page calls `find`. The settings page calls `find` and `save`. The admin tool calls all. So cut `UserReader` (find), `UserWriter` (save) and `UserAdmin` (delete, export_all, count). The class `SqlUserStore` implements all three. The login page now *cannot* delete a user, even if it contains an error.
## Code
```python
from typing import Protocol


class Printer(Protocol):
    def print_page(self, page: str) -> str: ...


class Scanner(Protocol):
    def scan(self) -> str: ...


class HomePrinter:                          # keeps one small promise
    def print_page(self, page):
        return f"printed {page}"


class OfficeMachine:                        # keeps two
    def print_page(self, page):
        return f"printed {page} on both sides"

    def scan(self):
        return "image"


def print_invoice(device: Printer, number: int):    # asks only for what it needs
    return device.print_page(f"invoice {number}")


print(print_invoice(HomePrinter(), 7))      # printed invoice 7
print(print_invoice(OfficeMachine(), 7))    # printed invoice 7 on both sides
```
## Questions
? What is interface segregation?
Clients should not depend on methods that they do not use. So prefer several small interfaces, cut by the needs of the callers, to one large one.
? How does it help in tests?
The code under test asks for a small promise. So the fake object needs one or two methods instead of twenty, and it is clear what the test depends on.
## Critical thinking
? Would you give each method its own interface?
No. `begin` and `commit` make no sense alone. Methods that a caller always needs together form one role.
? A REST API returns 80 fields, and each screen needs 6. Is this the same problem?
Yes, on a larger scale. Solutions are one small endpoint per screen, a parameter that selects fields, or GraphQL. But each one costs something: more endpoints, or harder caching.
## FAQ
? What is the difference to single responsibility?
Single responsibility looks from inside: how many reasons to change does the class have? Interface segregation looks from outside: how much must a caller know?
? Does duck typing make this principle useless?
It removes the declaration, but not the problem. A function that calls eight methods of its argument still demands a fat interface.
## Quiz
? A class must implement `fax()`, but the device has no fax. What is the best solution?
* Cut the interface, so that the class does not promise `fax`
- Leave the method empty
- Return "ok" always
- Buy a device with a fax
= An empty method is a promise that is not kept.
? Who decides how an interface is cut?
* The callers and what they need
- The class with the most methods
- The database
- The alphabet
= Interfaces exist for the code that uses them.

=== dip
title: Dependency inversion: depend on a promise
short: D: dependency inversion
kind: Principle
aka: DIP, ports and adapters
summary: The important rules of your program should not depend on technical details. Both should depend on a promise between them.
use: The business rules import a database or mail library; Tests need a real server; You must be able to replace a provider
avoid: Stable things such as text, lists or the math library; Small programs with one detail that never changes
remember: The rule side owns the interface; Details plug into the rules, never the other way round; Dependency injection is a tool, dependency inversion is the goal
words: High level = The rules that make your program valuable; Low level = Technical details, such as a database; Port = The promise that the rules need; Adapter = A detail that keeps this promise
like: A **lamp and a power plant**. The lamp does not have a cable that goes to one certain power plant. It has a plug. The power plant does not know your lamp. Both follow the same standard: the **socket**. So you can move the lamp to another room, and the city can replace coal by wind, and neither of them notices. Imagine the opposite: a lamp that is soldered to one power plant. For a new power plant, you would need new lamps in all houses.
real: **Fast tests are the daily proof.** A program with business rules that import a database needs a running database for each test: seconds per test, and many tests that fail by accident. With a promise in between, the test passes a simple list in memory, and thousands of tests finish in seconds. Teams that use the "ports and adapters" structure of Alistair Cockburn build whole programs like this: the rules are in the middle, and web, database and queue are plugged in from outside.
## What is it?
Your program has two kinds of code. The **rules** ("an order above 100 has free delivery") make it valuable. The **details** (which database, which mail service) are exchangeable. Normally the rules call the details, and so they depend on them. This principle turns the arrow around.

### See the arrow turn
@ .Order~rules .→ *MySQL :: The rules import the database. A new database means changing the rules. The important depends on the unimportant.
@ .Order~rules .→ !Store .← +MySQL :: Now there is a promise between them: "something that can save an order". The rules use it, and the database fulfills it. **Both arrows point to the promise.**
@ .Order~rules .→ !Store .← +List~in~memory :: In a test, something else fulfills the promise. The rules do not notice.

### What exactly is "inverted"?
The *call* still goes from the rules to the database. But the *knowledge* is reversed: now the database part must know the interface that the rules wrote. The rules know nothing about the database.

### Who owns the promise?
The rules. It is written in their words: `save(order)`, and not `execute_sql(text)`. If the interface looks like a database, you have not inverted anything.
## Flow
Main, OrderRules, Store, MySqlStore
Main > MySqlStore: create() :: Only the start of the program knows the real database.
Main > OrderRules: OrderRules(store) :: It hands the store to the rules. This is called dependency injection.
OrderRules > OrderRules: check the order :: The rules do their own work.
OrderRules > Store: save(order) :: They call the promise that they wrote themselves.
Store > MySqlStore: save(order) :: Behind it, the real database does the work.
MySqlStore > MySqlStore: INSERT INTO ... :: SQL exists only in here.
MySqlStore -> OrderRules: ok :: The rules never saw a line of SQL.
## Concept
### The two sentences
1. High-level code should not depend on low-level code. Both should depend on abstractions.
2. Abstractions should not depend on details. Details should depend on abstractions.

### Three words that are often mixed up
| Word | What it is |
|---|---|
| Dependency **inversion** | The principle: which side knows which |
| Dependency **injection** | A technique: parts are passed in from outside |
| Inversion of **control** | A wider idea: a framework calls your code, and not the other way round |

You can inject a concrete `MySqlStore` into the rules. That is injection without inversion.
## Under the hood
### Leaky promises
An interface can have clean names and still tell the secret. If `save` raises `MySqlError`, all callers must know MySQL. If `find_all` returns an open database cursor, too. Translate errors and results at the border.

### What you lose
Each database has special strengths. If you hide all of them behind `save` and `find`, you cannot use them. For a report over millions of rows, write the special query, and hide it behind a promise with a business name: `top_customers(month)`.

### Where are the objects created?
In one place at the start of the program, called the *composition root*. It is the only code that knows all concrete classes.
## Problem
```python
import mysql                               # the rules know the database

class OrderRules:
    def place(self, order):
        if order.total <= 0:
            raise ValueError("empty order")
        mysql.connect("10.0.0.5").execute("INSERT ...")
```

To test "an empty order is refused", you need a running MySQL server.
## Why
It is the strongest tool against **coupling**. **Adapter** is the pattern that makes a foreign library fit your promise. **Repository** is this principle for stored data. **Dependency injection** brings the parts together.
## Pros and cons
+ Rules can be tested in memory, in milliseconds
+ Providers can be replaced
+ Technical decisions can wait
- One more interface and one more class for each detail
- It is harder to jump from a call to the real code
- Often the "other database" never comes
## Worked example
The rule: "send a warning if the stock is below 5". Version 1 calls the mail library directly. Step 1: write what the rule *wants*, in its own words: `notify(text)`. Step 2: the rule gets an object with this method. Step 3: `MailNotifier` keeps the promise and contains all mail code. Step 4: the test passes an object that only collects the texts. Now the test says: "stock 4: one text, stock 5: none". No mail server is involved.
## Code
```python
class OrderRules:                           # high level: knows no database
    def __init__(self, store):
        self.store = store                  # anything with save(order)

    def place(self, item, amount):
        if amount <= 0:
            return "refused"
        self.store.save({"item": item, "amount": amount})
        return "placed"


class MemoryStore:                          # a detail, good for tests
    def __init__(self):
        self.orders = []

    def save(self, order):
        self.orders.append(order)


class TextFileStore:                        # another detail with the same promise
    def __init__(self, lines):
        self.lines = lines

    def save(self, order):
        self.lines.append(f"{order['item']};{order['amount']}")


memory, lines = MemoryStore(), []
print(OrderRules(memory).place("lamp", 2), len(memory.orders))  # placed 1
print(OrderRules(memory).place("lamp", 0), len(memory.orders))  # refused 1
OrderRules(TextFileStore(lines)).place("cup", 3)
print(lines)                                # ['cup;3']
```
## Questions
? What is the difference between dependency inversion and dependency injection?
Inversion is the principle: rules and details both depend on an interface that belongs to the rules. Injection is a technique: an object receives its parts from outside, instead of creating them. Injection helps, but it does not guarantee inversion.
? Why should the high-level code own the interface?
Because it should describe a *need*, in business words. If the database side writes it, it describes what the database can do, and the rules depend on the database again.
## Critical thinking
? "We need an interface around the database, because we may change it one day." Is this a good reason?
A weak one: few teams ever change it. Better reasons are fast tests, and one place for all queries. If neither matters, for example in a small tool, call the database directly.
? Should you also hide the date library or the list type?
Lists: no, they are stable. The *current time*: yes. A rule that asks for "now" gives another result each day, and cannot be tested. Pass in the time or a clock.
## FAQ
? Do I need a framework for this?
No. Passing an argument to a constructor is enough. Frameworks help when hundreds of parts must be joined.
? Is this the same as "clean architecture"?
It is the central rule of it. Clean, hexagonal and onion architecture all say: dependencies point inward, to the rules.
## Quiz
? The rules define `Store.save(order)`, and `MySqlStore` implements it. Who depends on whom?
* Both depend on the promise `Store`, and the rules do not know MySQL
- The rules depend on MySQL
- MySQL depends on nothing
- Nobody depends on anything
= That is the inversion: the detail must follow the interface of the rules.
? Which interface is really inverted?
* `save(order)`, written by the rules
- `execute_sql(text)`
- `open_mysql_cursor()`
- `get_connection_string()`
= The others describe a database, so the rules would still know one.
## Practice
### Warn when the stock is low | Easy | Pass the detail in
Write a class `Stock(notifier, limit)`. `set_amount(item, amount)` calls `notifier.notify(text)` with the text `"lamp is low: 4"` if the amount is **below** the limit. Do not create the notifier yourself.
@hint What does the class need? Only something that has `notify`.
@approach Store the notifier in a field. Compare the amount with the limit, and call the notifier only if it is smaller.
@cost O(1) per call.
```python
class Stock:
    def __init__(self, notifier, limit):
        self.notifier, self.limit = notifier, limit
        self.amounts = {}

    def set_amount(self, item, amount):
        self.amounts[item] = amount
        if amount < self.limit:
            self.notifier.notify(f"{item} is low: {amount}")
```
@followup A customer gets the same warning 50 times. Which class should prevent this: the stock or the notifier?
@checks
> class Fake:
>     def __init__(self): self.texts = []
>     def notify(self, text): self.texts.append(text)
> f = Fake()
> s = Stock(f, 5)
> s.set_amount("lamp", 4)
> s.set_amount("cup", 5)
f.texts == ["lamp is low: 4"]
