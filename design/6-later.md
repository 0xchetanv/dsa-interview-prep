=== di
title: Dependency injection: get it, do not fetch it
short: Dependency injection
kind: Pattern
aka: DI, inversion of control
summary: An object receives the things that it needs from outside, and does not create or search for them itself.
use: A class needs a database, a clock or a mail service; Tests must replace the slow or dangerous parts; The same class works in several environments
avoid: Simple values and helpers without outside effects; A large container for a small program
remember: Ask for it in the constructor; One place puts everything together; You can do it by hand, without a framework
words: Dependency = Something that an object needs for its work; Inject = Pass in from outside; Composition root = The one place where everything is put together; Container = A tool that puts the objects together automatically
like: A **surgeon** does not run to the store room during an operation to look for a knife. The tools are **handed** to them. So the surgeon can concentrate on the operation. Before it begins, somebody else has prepared everything that is on the list. And in training, the surgeon gets practice tools and works in exactly the same way. If the surgeon fetched the knife from the store themselves, one could never practice without a real one.
real: **Almost every large framework is built on it.** Spring for Java, Angular for web pages, FastAPI for Python: you write in your constructor or function *what* you need, and the framework passes it in. The clearest use is testing. A class that gets its clock passed in can be tested in a millisecond for "what happens on February 29?". A class that asks the system clock itself can be tested for this only once every four years.
## What is it?
A class needs help from other objects. There are three ways to get them. It can **create** them itself, it can **look for** them somewhere, or it can **receive** them. The third way is dependency injection. In code, it is often just one parameter in the constructor.

### See the three ways
@ .Report .→ *creates~Database() :: It is tied to this class. In a test, a real database is needed.
@ .Report .→ *Registry.get("db") :: It searches in a global place. From outside, you cannot see what it needs.
@ .main .→ +db .→ Report(db) :: It receives what it needs. The constructor says it openly.

### And who creates the objects?
**One** place at the start of the program, often `main`. There, everything is created and put together. The rest of the program contains only classes that receive their parts.
## Flow
Main, Database, Report, Test, FakeDb
Main > Database: Database(url) :: The start of the program creates the real parts.
Main > Report: Report(database) :: It passes them in. This is the injection.
Main > Report: total() :: Now the work begins.
Report > Database: read() :: The report uses what it has received.
Test > FakeDb: FakeDb([3, 4]) :: In a test, somebody else puts things together.
Test > Report: Report(fake) :: The same class receives another part.
Report > FakeDb: read() :: The same line of code. No database is running.
Report -> Test: 7 :: The result can be checked in a millisecond.
## Concept
### Three ways to pass something in
| Way | Example | When |
|---|---|---|
| Constructor | `Report(db)` | Normal case: the object is complete from the start |
| Parameter of a method | `report.total(clock)` | Needed only for this one call |
| Setting a field later | `report.db = db` | Rarely: the object can be used too early |

### Three terms that are often mixed up
- **Dependency inversion** is a *principle*: depend on interfaces.
- **Dependency injection** is a *technique*: pass the parts in.
- **Inversion of control** is the *general idea*: somebody else decides when something happens. Martin Fowler's article from 2004 separated these terms.
## Under the hood
### What a container does
It reads the constructors: `Report` needs `Database`, and `Database` needs `Settings`. This is a graph. The container creates the parts in the right order, so it is a **topological sort**. If A needs B and B needs A, there is a circle and an error.

### How long does a part live?
One for the whole program, one for each request, or a new one each time? A typical error: an object that lives for the whole program receives one that was made for a single request. It keeps this one for ever, and user B sees the data of user A.

### Too many parameters are a signal
If a constructor needs nine parts, dependency injection is not the problem. It only makes visible that the class does too much.
## Problem
```python
class Report:
    def total(self):
        db = Database("prod.example")             # tied to the real one
        today = date.today()                       # cannot be tested for another day
        return sum(db.read(today))
```
## Why
**Singleton** is a global object that everybody fetches, and here one object is handed out. A **service locator** is a registry in which classes search: better than creating, but it hides what a class needs. **Strategy** is a special case: the part that is passed in is a way to do something.
## Pros and cons
+ The constructor shows honestly what a class needs
+ Simple tests without a network or a database
+ Parts can be exchanged in one place
- More parameters
- Containers hide the way, and errors appear only at the start
- Interfaces for things that will never be exchanged are a waste
## Worked example
A class sends a birthday mail. It uses `date.today()`, a database and a mail server. Make these three things parameters. Test 1: the clock says March 3, the list has Ana (March 3) and Ben (May 1), and the mail service is a list. Expected: one mail to Ana. Test 2: February 28 in a normal year, with somebody born on February 29. What should happen? This question was never asked before, because it could not be tested.
## Code
```python
from datetime import date


class Birthdays:
    def __init__(self, people, mail, today):    # everything is handed in
        self.people, self.mail, self.today = people, mail, today

    def run(self):
        now = self.today()
        for name, born in self.people:
            if (born.month, born.day) == (now.month, now.day):
                self.mail(name, f"Happy birthday, {now.year - born.year}!")


def main():                                     # the composition root: the real parts
    Birthdays([], print, date.today).run()


# a test: the same class with other parts
sent = []
people = [("Ana", date(1990, 3, 3)), ("Ben", date(1985, 5, 1))]
Birthdays(people, lambda to, text: sent.append((to, text)), lambda: date(2025, 3, 3)).run()
print(sent)                                     # [('Ana', 'Happy birthday, 35!')]
```
## Questions
? What is dependency injection, and what is it good for?
An object receives the objects that it needs from outside, mostly in the constructor. So they can be exchanged, for example in tests, and one can see at once what a class needs.
? Do you need a framework for it?
No. Passing something to a constructor is enough. A container helps only when there are hundreds of classes.
## Critical thinking
? Should you pass everything in, also a list or a function for rounding?
No. Pass in what touches the outside world, is slow, is random, or really varies. Everything else can be used directly.
? A part that lives for the whole program receives the current user. What happens?
It keeps the first user for ever. Pass the user as a parameter of the method, and not in the constructor.
## FAQ
? Is a default value allowed, such as `today=date.today`?
Yes, this is practical in Python: normal use is short, and a test can pass something else. Do not call it (`date.today()`), or the day of the program start stays for ever.
? Why is a service locator worse?
Because the needs are hidden in the code. You notice that something is missing only when the line runs.
## Quiz
? Where should the real objects be created?
* In one place at the start of the program
- In each class that needs them
- In the tests
- In a global variable of each file
= This place is called the composition root.
? What does a constructor with nine parameters tell you?
* The class probably does too much
- Dependency injection is wrong
- A global variable is missing
- The language is too old
= The technique only shows what was hidden before.
## Practice
### Greet by the time of day | Easy | Pass in the clock
Write a class `Greeter(hour)`. `hour` is a function that returns the current hour (0 to 23). `greet(name)` returns `"Good morning, Ana"` before 12, `"Good afternoon, Ana"` before 18, and otherwise `"Good evening, Ana"`.
@hint When must the function be called: when the greeter is created, or for each greeting?
@approach Store the function. Call it in `greet`, so that each greeting uses the time of now.
@cost O(1).
```python
class Greeter:
    def __init__(self, hour):
        self.hour = hour

    def greet(self, name):
        h = self.hour()
        part = "morning" if h < 12 else "afternoon" if h < 18 else "evening"
        return f"Good {part}, {name}"
```
@followup Users live in different time zones. What do you pass in now?
@checks
Greeter(lambda: 8).greet("Ana") == "Good morning, Ana"
Greeter(lambda: 12).greet("Ben") == "Good afternoon, Ben"
Greeter(lambda: 23).greet("Cho") == "Good evening, Cho"
> hours = [11, 18]
> g = Greeter(lambda: hours.pop(0))
[g.greet("A"), g.greet("A")] == ["Good morning, A", "Good evening, A"]

=== repository
title: Repository: a collection in front of the database
short: Repository
kind: Pattern
aka: data access object (similar)
summary: The business code works with a simple collection of objects and does not know how they are stored.
use: Business rules should be testable without a database; The same queries appear in many places; Storage may change, or data comes from several sources
avoid: Simple programs that only show and store tables; A thin copy of a tool that already does it
remember: It speaks the language of the business: overdue_invoices(); In: objects. Out: objects. Never SQL; One repository for each main object, not for each table
words: Entity = An object with an identity, such as order 17; Aggregate = Objects that are loaded and stored together; Unit of work = All changes of one task, stored together or not at all; ORM = A tool that maps rows to objects
like: In a **library**, you say at the desk: "All books by Agatha Christie, please." You do not go into the storeroom. You do not know whether the books are sorted by number, stand in another building or come from a partner library tomorrow. The librarian understands *your* words: author, title, borrowed. And if the storeroom is rebuilt one day, you go to **the same desk with the same question**.
real: **The online shop with one question in eleven places.** "Which invoices are overdue?" sounds simple: unpaid and older than 14 days. In many programs, this condition stands as SQL in the reminder job, in the report, in the customer page and in the app. Then the rule changes: "Not on holidays." Ten places are changed, and one is forgotten. With `invoices.overdue(today)` there is one place. In the tests, a simple list in memory answers.
## What is it?
Your business rules want to work with *objects*: orders, customers. The database knows only *rows*. A repository stands in between and looks like a **simple collection**: add, get, find. How it stores things is its secret.

### See the border
@ .rule .→ orders.get(17) .→ !repository .→ SELECT~... .→ .database :: On the left are the words of the business, on the right the words of the database. Only the repository knows both.
@ .rule .→ orders.get(17) .→ !repository .→ +a~dictionary :: In a test, another repository answers. The rule does not notice.

### What does it look like?
Good names come from the business: `overdue(today)`, `of_customer(5)`. Bad names come from the database: `find_by_status_and_date_less_than(...)`. And one thing never comes out of it: a half finished query to which others add their own conditions.
## Flow
Service, Orders, Database
Service > Orders: get(17) :: The business code asks for an order by its number.
Orders > Database: SELECT ... id = 17 :: The repository translates the question into SQL.
Database -> Orders: rows :: One row for the order and three for its items.
Orders -> Service: Order with 3 items :: It builds one complete object out of them.
Service > Service: order.cancel() :: The rule works on the object. There is no SQL here.
Service > Orders: save(order) :: The changed object goes back into the collection.
Orders > Database: UPDATE ... :: Only the repository knows which rows must change.
## Concept
### What belongs in it, and what does not?
| Belongs in it | Does not |
|---|---|
| Load and store | Business rules such as "may be canceled?" |
| Named questions | Sending mails |
| Turning rows into objects | Texts for the user |

### One for each main object
An order has items. Do not write a repository for items. They are loaded and stored **together** with their order, because the rule "an order has at least one item" concerns both. In domain-driven design, such a group is called an *aggregate*.
## Under the hood
### Who ends the transaction?
If each `save` finishes by itself, an order can be stored and the payment not. So the repository does not decide this. The task does, from the outside: begin, change several things, then store all or nothing. This is the *unit of work*.

### Two people change the same order
Both load version 5. Ana stores, and it becomes version 6. Ben stores his version 5 and overwrites Ana's change. The remedy: `UPDATE ... SET version = 6 WHERE id = 17 AND version = 5`. If no row is changed, tell Ben that the order has changed. This is called *optimistic locking*.

### Reports do not belong here
"Sales by month and country" needs no order objects. Loading 2 million of them to add them up would be absurd. Write a direct query for reports. Separating reading and writing in this way is the core of CQRS.
## Problem
```python
def cancel(order_id):
    row = db.execute("SELECT status, paid FROM orders WHERE id = ?", order_id)
    if row.status == "sent": raise ...
    db.execute("UPDATE orders SET status = 'canceled' WHERE id = ?", order_id)
    if row.paid: db.execute("INSERT INTO refunds ...")
```

The rule "sent orders cannot be canceled" is hidden between lines of SQL, and can be tested only with a database.
## Why
A repository is an **adapter** between business and storage, and a **facade** for queries. A *data access object* (DAO) is closer to the table: one method for each SQL command. An ORM such as Django's or Hibernate does the translation, and a repository gives it names from the business.
## Pros and cons
+ Rules can be tested without a database
+ Each question has one name and one place
+ Storage can be improved without touching the rules
- One more layer
- Hides which query is expensive
- With a good ORM, it is often only repetition
## Worked example
The rule: "remind each customer once whose invoice is older than 14 days". The service calls `invoices.overdue(today)`, sends a mail for each and calls `mark_reminded` and `save`. In the test, the repository is a dictionary with three invoices: 20 days old and unpaid, 20 days and paid, 3 days and unpaid. Expected: one mail. In production, the same class works with a repository that asks one SQL query with an index. Both repositories should pass **the same tests**, so that the simple one does not lie.
## Code
```python
import sqlite3
from dataclasses import dataclass


@dataclass
class Invoice:
    id: int
    days_old: int
    paid: bool


class InMemory:                             # for tests
    def __init__(self):
        self.rows = {}

    def save(self, invoice):
        self.rows[invoice.id] = invoice

    def overdue(self):
        return sorted((x for x in self.rows.values() if not x.paid and x.days_old > 14),
                      key=lambda x: x.id)


class InDatabase:                           # the same calls, only here is SQL
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE invoice (id INTEGER PRIMARY KEY, days INT, paid INT)")

    def save(self, x):
        self.db.execute("REPLACE INTO invoice VALUES (?, ?, ?)", (x.id, x.days_old, x.paid))

    def overdue(self):
        sql = "SELECT * FROM invoice WHERE paid = 0 AND days > 14 ORDER BY id"
        return [Invoice(i, d, bool(p)) for i, d, p in self.db.execute(sql)]


def remind(invoices):                       # the business rule: knows no storage
    return [f"please pay {x.id}" for x in invoices.overdue()]


for store in (InMemory(), InDatabase()):    # the same test for both
    store.save(Invoice(1, 20, False))
    store.save(Invoice(2, 20, True))
    store.save(Invoice(3, 3, False))
    print(remind(store))                    # ['please pay 1'] / ['please pay 1']
```
## Questions
? What is a repository?
An object that looks like a collection of business objects and hides how they are stored. The rules call `get`, `save` and named questions, and never see SQL.
? What is the advantage in tests?
The rules run with a simple version in memory: fast and without preparation. The real repository is tested separately with a real database.
## Critical thinking
? The team already uses an ORM. Is a repository still useful?
If the rules are simple: no, the ORM is enough. If queries are repeated or rules are hard to test: yes, as a place for *named* questions, but not as a copy of all methods of the ORM.
? "With a repository we can change the database at any time." Is that true?
Only on paper. Transactions, locks and speed differ, and few teams ever change. The real advantages are clear rules and good tests.
## FAQ
? May a repository call another one?
Better not. The service puts both together. Otherwise hidden chains of queries appear.
? Where does paging go?
Into the question: `orders.newest(after=id, limit=20)`.
## Quiz
? Which method name fits a repository best?
* `overdue(today)`
- `run_sql(text)`
- `select_where(a, b, c)`
- `send_reminder()`
= It is a question from the business, and it hides how it is answered.
? Who decides when the transaction ends?
* The task that uses the repositories
- Each `save` for itself
- The database alone
- The user interface
= Only the task knows which changes belong together.

=== mvc
title: MVC: data, picture and control
short: MVC and relatives
kind: Pattern
aka: model view controller, MVVM, MVP
summary: Separate what the program knows, what the user sees, and what happens after an input.
use: Every program with a user interface; The same data in several forms: page, app, export; Rules must be testable without a screen
avoid: A small script without an interface; Everything lands in the controller
remember: The model knows nothing about the screen; The view shows and does not decide; Thin controllers, rich model
words: Model = Data and rules; View = What the user sees; Controller = Takes input and decides who is asked; Binding = View and data are kept equal automatically
like: In a **restaurant**, the kitchen cooks, the waiter takes orders, and the plate shows the result. The kitchen (model) knows the recipes, and does not care at which table you sit. The waiter (controller) takes your wish, brings it to the kitchen, and chooses the plate. The waiter does not cook. The plate (view) looks nice, but it does not decide how much salt is used. So the restaurant can also offer **delivery**: another kind of waiter and another package, but the same kitchen.
real: **Most websites are built in this way.** In Rails, Django or Spring, a request for `/orders/17` goes to a controller. It asks the model for the order and gives it to a template, which creates the page. For the phone app, the same controller gives the same order as JSON. The idea is old: Trygve Reenskaug described it in 1979 at Xerox PARC, where windows and the mouse were being developed.
## What is it?
In a program with a screen, three questions get mixed up easily: *What is true?* *What does it look like?* *What happens after a click?* MVC gives each of them its own place.

### See the three places
@ .Model .rules~and~data .→ +total~=~50 :: The model knows that the cart costs 50 euros. It does not know that there is a screen.
@ .View .→ "50.00~€" .or *red~number :: The view decides about color, place and format.
@ .Controller .click~on~"+" .→ !cart.add() .→ .show~again :: The controller translates an input into a call to the model.

### A test for the separation
Can you add a second interface, such as a command line, **without changing the model**? Can you calculate a price in a test without opening a window? If yes, the cut is right.
## Flow
User, Controller, Model, View
User > Controller: click "+" on tea :: The input comes to the controller. It knows what a click means.
Controller > Model: cart.add("tea") :: It calls the model in the language of the business, not of the mouse.
Model > Model: total = 50 :: All rules are here: price, discount, stock.
Controller > View: show(cart) :: The controller chooses which view is shown.
View > Model: total? :: The view reads what it needs.
Model -> View: 50 :: It gets a plain number.
View -> User: "50.00 €" :: Only the view decides about the format.
## Concept
### The relatives
| Name | Who keeps view and data equal? | Known from |
|---|---|---|
| MVC | The controller chooses the view for each request | Rails, Django, Spring |
| MVP | A presenter tells a simple view every detail | Older Android and Windows apps |
| MVVM | A "view model" is bound to the view | Vue, Angular, SwiftUI |
| One-way flow | Input changes the state, the state creates the view | React with Redux, Elm |

All follow the same rule: **the business does not know the screen**.

### The same idea, larger
In "hexagonal" or "clean" architecture, the business is in the middle. Around it are adapters for the web, the database and messages. All arrows of dependency point to the inside.
## Under the hood
### The fat controller
In practice, the most common error is a controller with 800 lines: it checks, calculates, stores and sends mails. A rule in it cannot be used from anywhere else, and a test needs a web request. A good controller has three steps: **read the input, call the model, choose the answer**.

### Why one-way flow became popular
In the original version, views listen to the model (see "Observer"). With 50 views and 50 models that change each other, nobody knows any more why something changed. With one-way flow there is one state, and each change goes the same way: input, new state, new picture. This is easier to understand and to repeat.
## Problem
```python
def on_click():
    price = float(label.text.replace("€", ""))     # the truth lives in a label
    if checkbox.checked: price *= 0.9
    label.text = f"{price:.2f} €"
    db.execute("UPDATE cart SET total = ?", price)
```

The second click gives the discount twice. And for the phone app, everything must be written again.
## Why
MVC consists of smaller patterns: **observer** (the view listens), **strategy** (the controller can be exchanged), **composite** (views contain views). With a **repository**, the model also stays free of storage.
## Pros and cons
+ Rules can be tested without a screen
+ Several interfaces for the same rules
+ Designers and programmers can work separately
- More files for small programs
- The border between the parts is often argued about
- Controllers grow if nobody takes care
## Worked example
A task list. Model: `Tasks` with `add`, `finish` and `open_count`. The rule "an empty text is not allowed" is here. View 1: lines of text. View 2: HTML. Controller: reads "add milk" and calls `tasks.add("milk")`. Now a phone app comes: a new view and a new controller, 0 changes in the model. And if somebody forgets the check in the phone app, it does not matter: the model refuses the empty text anyway.
## Code
```python
class Tasks:                                # model: rules and data, no screen
    def __init__(self):
        self.items = []

    def add(self, text):
        if not text.strip():
            raise ValueError("empty task")
        self.items.append([text.strip(), False])

    def finish(self, number):
        self.items[number - 1][1] = True


def as_text(tasks):                         # view 1
    return " | ".join(("x " if done else "o ") + text for text, done in tasks.items)


def as_html(tasks):                         # view 2: the same data
    return "".join(f"<li>{text}</li>" for text, done in tasks.items if not done)


def handle(tasks, line, view):              # controller: input -> model -> view
    action, _, rest = line.partition(" ")
    try:
        if action == "add":
            tasks.add(rest)
        elif action == "finish":
            tasks.finish(int(rest))
    except ValueError as error:
        return f"error: {error}"
    return view(tasks)


tasks = Tasks()
handle(tasks, "add milk", as_text)
handle(tasks, "add bread", as_text)
print(handle(tasks, "finish 1", as_text))   # x milk | o bread
print(handle(tasks, "show", as_html))       # <li>bread</li>
print(handle(tasks, "add  ", as_text))      # error: empty task
```
## Questions
? Explain MVC with an example.
The model contains data and rules, the view shows them, and the controller turns input into calls. In a shop: the cart calculates the total, the page shows it, and the controller handles the click on "add".
? Where do business rules belong?
In the model. If they are in the controller or the view, a second interface needs a copy of them.
## Critical thinking
? Is it a mistake if a form also checks for an empty field?
No. The check in the view is there for *comfort*: a quick answer. The check in the model is there for *correctness*. You need the second one in any case, because requests can also come without your form.
? The model must know if a text is shown in red. Is that allowed?
Not as a color. The model may say "overdue". That this is shown in red is a decision of the view.
## FAQ
? Is React a view or a complete MVC?
React itself is only for the view. State and rules can be kept outside, and in larger programs they should be.
? What does Django call these parts?
Model, template and view. Django's "view" is what others call the controller.
## Quiz
? Where does the rule "10 percent off from 100 euros" belong?
* In the model
- In the view
- In the controller
- In the database only
= Then every interface uses the same rule.
? What should a controller do?
* Read input, call the model, choose the answer
- Calculate prices
- Set colors
- Write SQL
= Everything more makes it fat and hard to test.

=== breaker
title: Circuit breaker: stop asking the broken one
short: Circuit breaker
kind: Pattern
aka: fail fast, fuse
summary: If another service fails again and again, stop calling it for a while and answer at once.
use: Calls over the network to services that can fail; Waiting requests could fill up your own service; There is a useful answer without the other service
avoid: Calls inside the same program; Errors that are the caller's own fault, such as wrong input
remember: Three states: closed, open, half-open; Closed means: the calls go through; Together with time limits, retries with waiting, and a replacement answer
words: Timeout = The longest time that you wait; Fallback = A replacement answer; Half-open = One test call is allowed; Cascade = One failure causes the next
like: The **fuse in your house**. If a broken lamp draws too much electricity, the fuse switches off at once. The light is gone in one room, but the house does not burn. Later you switch it on again. If the lamp is still broken, it switches off immediately. If it is repaired, everything works. Notice the strange words: when the circuit is **closed**, electricity flows. When it is **open**, nothing flows.
real: **A slow service can stop a whole shop.** The recommendations take 30 seconds instead of 50 milliseconds. Each page waits for them. After one minute, all 200 workers of the shop are waiting, and nobody can buy anything, although only a side feature is broken. With a circuit breaker, the shop notices after a few errors: "do not ask any more", and shows the page without recommendations. Michael Nygard made the pattern known in 2007 in his book "Release It!", and Netflix made it popular with its library Hystrix.
## What is it?
Your program calls another service. It fails. You try again. It fails again. Each try costs time, and also puts load on a service that is already in trouble. A circuit breaker stands in between and **remembers how it went**. After too many errors, it does not let any more calls through for a while.

### See the three states
@ +closed .→ .calls~go~through .→ .errors: .1 .2 *3 :: Normal case. The breaker counts errors in a row. A success sets the counter back to 0.
@ *open .→ .answer~at~once: *"not~now" .· .30~seconds :: After the third error it opens. Nobody waits any more, and the other service can recover.
@ !half-open .→ .one~test~call .→ +closed .or *open :: After the pause, one call may try. If it works, all is normal again. If not, the pause starts anew.

### Why is a quick "no" better than waiting?
A worker who waits 30 seconds can do nothing else. A worker who hears "no" at once can give a replacement answer: the values from yesterday, an empty list, or an honest message.
## Flow
Shop, Breaker, Service
Shop > Breaker: call() :: The shop never talks to the service directly.
Breaker > Service: request :: The breaker is closed, so the call goes through.
Service -> Breaker: error :: The first error. The counter is 1.
Shop > Breaker: call() :: The next customer.
Breaker > Service: request :: It goes through again.
Service -> Breaker: error :: The counter is 2. The limit is reached, and the breaker opens.
Shop > Breaker: call() :: Another customer.
Breaker -> Shop: "not now", at once :: No request is sent. The shop shows a page without this part.
Breaker > Breaker: 30 seconds later :: The pause is over. The breaker is half-open.
Shop > Breaker: call() :: This one is the test call.
Breaker > Service: request :: One single request goes through.
Service -> Breaker: ok :: It works. The breaker closes, and all is normal.
## Concept
### This is a state machine
| State | Calls | Changes when |
|---|---|---|
| Closed | Go through | Too many errors: open |
| Open | Fail at once | The pause is over: half-open |
| Half-open | One goes through | Success: closed. Error: open |

### The four helpers belong together
1. **Time limit:** without it, a slow call is never counted as an error.
2. **Retry with waiting:** 1 s, 2 s, 4 s, plus a random part, so that not all try at the same moment.
3. **Circuit breaker:** stops trying when there is no hope.
4. **Bulkhead:** each other service may use only a part of your workers, like the closed rooms in a ship.
## Under the hood
### What counts as an error?
Time limits, broken connections and "500": yes. "404 not found" or "400 wrong input": **no**. This is a correct answer to a wrong question. If you count it, a single customer with bad input can open the breaker for everybody.

### Errors in a row, or a share?
"Three in a row" is easy, but with 1,000 calls per second, one success in between always sets the counter back. Large systems count over a time window: open if more than 50 percent of at least 20 calls failed in the last 10 seconds.

### The danger of retries
If three layers each try 3 times, one click becomes 27 calls. In a crisis, this destroys the weakest service. Retry in **one** layer only, and limit the share of retries, for example to 10 percent of all calls.
## Problem
```python
def page():
    items = requests.get(RECOMMENDATIONS)      # no time limit: waits, and waits
    return render(items)
```
## Why
**Proxy**: a breaker is a proxy that decides if the call goes through. **State**: its three phases are a state machine. **Decorator**: it can be wrapped around any function. A *rate limiter* protects the service **from its callers**. A breaker protects the caller **from the service**.
## Pros and cons
+ A side feature cannot stop the whole system
+ The broken service gets a rest
+ Users get an answer quickly
- You need a sensible replacement answer
- The limits must be chosen and watched
- Hard to test without real failures
## Worked example
The limit is 3 errors, the pause is 30 s, and the time limit is 1 s. There are 10 requests per second. Without the breaker, a dead service means that every request waits 1 s, so 10 workers are always busy. With the breaker: three requests wait 1 s each. After that, 30 s of quick answers, about 300 requests that wait for nothing. Then one test call. For a failure of 10 minutes, about 20 test calls are sent instead of 6,000.
## Code
```python
class Open(Exception):
    pass


class Breaker:
    def __init__(self, function, limit, pause, now):
        self.function, self.limit, self.pause, self.now = function, limit, pause, now
        self.errors, self.opened_at = 0, None

    def call(self, *args):
        if self.opened_at is not None and self.now() - self.opened_at < self.pause:
            raise Open("not now")           # open: answer at once
        try:                                # closed, or the test call after the pause
            result = self.function(*args)
        except Exception:
            self.errors += 1
            if self.errors >= self.limit:
                self.opened_at = self.now()
            raise
        self.errors, self.opened_at = 0, None
        return result


time, healthy, asked = [0], [False], []


def service():
    asked.append(time[0])
    if not healthy[0]:
        raise OSError("down")
    return "ok"


def attempt(breaker):
    try:
        return breaker.call()
    except Exception as error:
        return str(error)


b = Breaker(service, limit=2, pause=30, now=lambda: time[0])
print([attempt(b) for _ in range(4)])       # ['down', 'down', 'not now', 'not now']
time[0] = 30
print(attempt(b), "/", attempt(b))          # down / not now
time[0], healthy[0] = 60, True
print(attempt(b), "/", attempt(b), len(asked))  # ok / ok 5
```
## Questions
? What does a circuit breaker do, and which states does it have?
It stops calls to a service that fails repeatedly. Closed: calls go through. Open: they fail at once. Half-open: after a pause, a test call decides whether it closes again.
? Why is a retry alone not enough?
If the service is overloaded, retries make it worse. The breaker stops them when there is no hope, and gives the service time to recover.
## Critical thinking
? Which replacement answer would you give for recommendations, for a price and for a payment?
Recommendations: leave them out or show bestsellers. Price: the last known one, if it is not too old and the business agrees. Payment: none. Say honestly that it does not work now, or accept the order and charge later. This is a decision for the business.
? You have 50 servers. Does each need its own breaker?
Usually yes. Each one learns by itself after a few errors, and no common store is needed that could also fail. The cost: 50 x 3 failed calls, which is acceptable.
## FAQ
? Must I write this myself?
In real systems, take a library or the function of your service network (for example Envoy or Istio). In interviews, you may have to write it.
? How do I test it?
With a clock that you pass in, as in the code. And in the real system with planned failures, called chaos engineering.
## Quiz
? What does "open" mean?
* No calls go through
- All calls go through
- One call goes through
- The service is healthy
= As with electricity: an open circuit does not conduct.
? Which answer should not count as an error?
* "400 wrong input"
- A time limit that was reached
- "500 internal error"
- A broken connection
= The service works. The question was wrong.
## Practice
### Write a circuit breaker | Medium | Three states
Write a class `CircuitBreaker(limit, pause)` with `allowed(now)` and `report(ok, now)`. After `limit` errors in a row it opens, and `allowed` is `False` until `pause` seconds have passed. Then calls are allowed again: a success closes it, and an error opens it again at once. A success sets the counter to 0.
@hint Which two things must you remember? The number of errors in a row, and when it opened.
@approach Do not set the counter back when the pause is over. Then the next error is above the limit immediately, and it opens again.
@cost O(1) per call.
```python
class CircuitBreaker:
    def __init__(self, limit, pause):
        self.limit, self.pause = limit, pause
        self.errors, self.opened_at = 0, None

    def allowed(self, now):
        return self.opened_at is None or now - self.opened_at >= self.pause

    def report(self, ok, now):
        if ok:
            self.errors, self.opened_at = 0, None
        else:
            self.errors += 1
            if self.errors >= self.limit:
                self.opened_at = now
```
@followup After the pause, all waiting callers are allowed at once. How do you let only one through?
@checks
> b = CircuitBreaker(2, 30)
> b.report(False, 0)
b.allowed(1) == True
> b.report(False, 1)
[b.allowed(2), b.allowed(30), b.allowed(31)] == [False, False, True]
> b.report(False, 31)
[b.allowed(32), b.allowed(61)] == [False, True]
> b.report(True, 61); b.report(False, 62)
b.allowed(63) == True

=== lld
title: The object design interview, step by step
short: Object design interview
kind: Principle
aka: low-level design, LLD, OOD interview, parking lot
summary: How to answer "design a parking lot" in 45 minutes: questions, objects, rules, code, extensions.
use: Interviews called low-level design, object-oriented design or machine coding; The first hour of a new feature
avoid: Questions about millions of users: that is system design; Naming patterns before you know what varies
remember: Ask first, then nouns, then verbs; Find what will vary, and make it exchangeable; Small and running beats large and unfinished
words: Requirement = What the program must be able to do; Entity = A thing with an identity, such as a ticket; Use case = One complete task of a user; Extension = The change that the interviewer asks for at the end
like: An **architect** gets the task: "Build a house." A bad architect begins to draw at once. A good one asks: for how many people? Is there a garden? Will grandma move in later? Then come the rooms, then the ways between them, and only at the end the wallpaper. And they plan a wall that can be **moved later**, exactly where the family said "perhaps one more child". Nobody expects a finished house after 45 minutes. But one should see that you can plan one.
real: **Typical tasks:** parking lot, elevator, chess, vending machine, library, a card game, a shared expenses app, a logger, a rate limiter, a movie ticket shop. They sound different, but they test the same things: do you ask the right questions? Do you find sensible objects? Can you explain your choices? Does the code run? And at the end, the interviewer always changes something: "now there are also electric cars". Then it becomes visible whether your cuts were right.
## What is it?
You get one sentence: "Design a parking lot." There is no single right answer. The interviewer wants to see **how you go** from an unclear wish to clear, running code. With fixed steps, you do not lose time.

### See the plan for 45 minutes
@ !ask~5 .→ !objects~5 .→ !rules~5 .→ +code~20 .→ !extend~10 :: The numbers are minutes. Almost half belongs to the code. Ask first, or you will build the wrong thing.

### See how sentences become classes
@ .A~*car* .gets .a~*ticket* .and .a~*spot* :: Nouns are candidates for classes: Car, Ticket, Spot.
@ .*park*~the~car, .*leave*, .*pay* :: Verbs are candidates for methods: park, leave.
@ .the~price .may *change :: Words such as "may", "different" and "later" show what varies. Put an interface there.

### What gets the most points?
Not the number of patterns. It counts that each class has **one** clear task, that the rules are correct at the edges (full? unknown ticket?), and that the later change needs only **one** place.
## Flow
Car, ParkingLot, Spot, Tariff
Car > ParkingLot: park("large") :: The outside talks only to the parking lot. It is the facade.
ParkingLot > ParkingLot: find a free spot :: It looks for the smallest free spot that fits.
ParkingLot > Spot: take :: The spot is now occupied.
ParkingLot -> Car: ticket 1 :: The ticket remembers the spot and the time.
Car > ParkingLot: leave(ticket 1) :: Later, the car wants to go.
ParkingLot > Tariff: price(minutes) :: The price varies, so it is a strategy.
Tariff -> ParkingLot: 9 :: The parking lot does not know how this was calculated.
ParkingLot > Spot: free :: The spot can be used again.
ParkingLot -> Car: 9 euros :: One complete use case, from start to end.
## Concept
### The five steps
| Step | Ask yourself | Say aloud |
|---|---|---|
| 1 Ask | Who uses it? What must it do? What not? | "I leave out payment by card. Is that all right?" |
| 2 Objects | Which nouns? Who knows what? | "The ticket knows the start, the lot knows the spots." |
| 3 Rules | What must never happen? What varies? | "Two cars never get the same spot. The price can change." |
| 4 Code | One use case from start to end | "I begin with park and leave." |
| 5 Extend | What changes, and where? | "Electric cars: a new kind of spot." |

### Which data structure?
Many forget this part, although it shows depth. "Find a free spot" by searching through 5,000 spots is O(n). One list of free spots for each size makes it O(1), and a heap gives you the *nearest* one in O(log n). Here, algorithms and design come together.

### Which pattern for which hint?
| The task says | Think of |
|---|---|
| "different prices, different rules" | Strategy |
| "goes through phases" | State |
| "is informed when" | Observer |
| "undo" | Command or memento |
| "groups in groups" | Composite |
| "various kinds are created" | Factory |
| "extras can be combined" | Decorator |
## Under the hood
### Two cars at the same moment
"What happens with two entrances?" is the most common follow-up question. Finding and taking a spot must be **one** step that cannot be interrupted. In one program: a lock around it. With several servers: the database decides, with `UPDATE spot SET taken = 1 WHERE id = 5 AND taken = 0`. A lock for each size instead of one for all lets more cars in at the same time.

### Do not make classes out of every noun
Do you need `Car`, `Truck` and `Motorcycle` as child classes? Ask: do they *behave* differently? If they need only another size of spot, one field `size` is enough. A family of empty classes is a typical minus point.

### Time and chance come from outside
Pass the time in as a parameter. Then you can show in the interview that 61 minutes cost two hours, without waiting for an hour.
## Problem
Without a plan, this happens: you write `class ParkingLot` at once, then ten more classes with `get` and `set`. After 30 minutes there are many boxes, but no car can park. Then the interviewer asks about electric cars, and the `if` for the size is in five places.
## Why
The *system design* interview asks about servers, data and load. Here it is about **classes, rules and code**. The *algorithm* interview has one correct answer. Here there are several, and your reasons count. The principles of SOLID are your reasons, and the patterns are your vocabulary.
## Pros and cons
+ The five steps work for every task
+ A running core can always be extended
+ Your questions show experience
- Without practice, 45 minutes are very short
- Too many patterns look like memorized knowledge
- Some companies want much code, others much discussion: ask at the start
## Worked example
"Design a parking lot." **Ask:** several sizes? Yes, small and large. May a small car use a large spot? Yes, if nothing else is free. Price? Per hour, may change. Several floors? Not now. **Objects:** `ParkingLot`, `Ticket`, a tariff. A spot is only a number with a size, so no class is needed yet. **Rules:** a spot has at most one car, and a ticket can be used only once. **Structure:** a heap of free spots for each size, so the lowest number is given first. **Code:** see below. **Extend:** "electric cars": a new size "electric" with its own heap. "First 15 minutes free": a new tariff. In both cases, `park` and `leave` stay as they are.
## Code
```python
import heapq
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    number: int
    size: str                               # the size of the spot
    spot: int
    start: int


class PerHour:                              # the price varies: a strategy
    def __init__(self, euros):
        self.euros = euros

    def price(self, minutes):
        return -(-minutes // 60) * self.euros


class ParkingLot:
    FITS = {"small": ["small", "large"], "large": ["large"]}   # smallest first

    def __init__(self, spots, tariff):      # spots: {"small": [1, 2], "large": [3]}
        self.free = {size: list(numbers) for size, numbers in spots.items()}
        for heap in self.free.values():
            heapq.heapify(heap)
        self.tariff, self.tickets, self.next_number = tariff, {}, 1

    def park(self, car, now):
        for size in self.FITS[car]:
            if self.free[size]:
                spot = heapq.heappop(self.free[size])          # O(log n)
                ticket = Ticket(self.next_number, size, spot, now)
                self.next_number += 1
                self.tickets[ticket.number] = ticket
                return ticket
        return None                         # full: a normal answer, not an error

    def leave(self, number, now):
        ticket = self.tickets.pop(number, None)     # pop: a ticket works only once
        if ticket is None:
            raise ValueError("unknown ticket")
        heapq.heappush(self.free[ticket.size], ticket.spot)
        return self.tariff.price(now - ticket.start)


lot = ParkingLot({"small": [1], "large": [2]}, PerHour(3))
a, b, c = lot.park("small", 0), lot.park("small", 5), lot.park("large", 9)
print(a.spot, b.spot, c)                    # 1 2 None
print(lot.leave(b.number, 66))              # 6
print(lot.park("large", 70).spot)           # 2
```
## Questions
? How do you start when you hear "design an elevator"?
With questions: how many floors and elevators? Only people, or goods too? What is most important, short waiting or little energy? Then I name the main use case: somebody presses a button, an elevator comes. Only then come classes.
? How do you decide what becomes a class?
A noun becomes a class if it has its own data *and* its own rules or an identity. If it is only a value, a field or a small record is enough.
? What do you do if you run out of time?
I make sure that one use case runs from start to end. For the rest, I say what I would do and where it would go. This is worth more than five half finished classes.
## Critical thinking
? "Now there are 200 parking lots in the whole city, and an app shows free spots." What changes?
This is the step to system design. Each lot stays as it is and publishes events: "spot taken", "spot free". A central service only counts them. The number in the app may be some seconds old, but the lot itself decides who gets the spot.
? Your design uses no pattern at all. Is this bad?
No, if the changes that were named are easy. Patterns are an answer to variation. Say: "I see no second kind here yet. If one comes, I would put a strategy in this place."
## FAQ
? Must I draw UML?
Boxes and arrows are enough. Nobody checks the shape of the arrowheads.
? Which language should I use?
The one that you write fastest. The ideas are the same.
? Which tasks should I practice?
Parking lot (strategy), vending machine (state), elevator (state and choice of the next stop), tic-tac-toe (rules), a file search with filters (composite), a logger (chain, singleton), splitting expenses (graph of debts).
## Quiz
? What is the best first step?
* Ask about users, rules and limits
- Write the main class
- Choose three patterns
- Draw the database
= Otherwise you solve the wrong task very well.
? Cars and trucks differ only in the size of the spot. What do you write?
* A field `size`
- Two child classes
- A visitor
- Two parking lots
= Without different behavior, no child classes are needed.
? Where does the current time come from in a testable design?
* It is passed in
- From the system clock in each class
- From the ticket printer
- It is not needed
= Then every case can be tested at once.
## Practice
### Vending machine | Medium | Object design with states
Write a class `Machine(prices, stock)`. Both are dictionaries, for example `{"cola": 3}`. `insert(coin)` adds money. `buy(name)` returns `(name, change)` and sets the money back to 0. If the item is unknown or sold out, or the money is not enough, it returns `None` and changes nothing. `cancel()` returns the money.
@hint Check everything first, and only then change something.
@approach Keep prices, stock and money. In `buy`, check the three reasons for "no" at the beginning. After that, nothing can fail any more.
@cost O(1) per action.
```python
class Machine:
    def __init__(self, prices, stock):
        self.prices, self.stock, self.money = prices, dict(stock), 0

    def insert(self, coin):
        self.money += coin

    def buy(self, name):
        if self.stock.get(name, 0) == 0 or self.money < self.prices[name]:
            return None
        self.stock[name] -= 1
        change, self.money = self.money - self.prices[name], 0
        return name, change

    def cancel(self):
        back, self.money = self.money, 0
        return back
```
@followup The machine has only a few coins for change. Which known algorithm do you need now?
@checks
> m = Machine({"cola": 3, "tea": 2}, {"cola": 1, "tea": 5})
m.buy("cola") == None
> m.insert(2); m.insert(2)
m.buy("cola") == ("cola", 1)
> m.insert(5)
m.buy("cola") == None
m.buy("juice") == None
m.cancel() == 5
m.cancel() == 0
