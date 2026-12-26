=== factorymethod
title: Factory method: let somebody else create it
short: Factory method
kind: Pattern
aka: virtual constructor
summary: Code that needs an object asks a method for it, and does not name the exact class.
use: The exact class depends on a setting, a file or the user; A framework must create objects that you define; Creating an object needs several steps that you do not want to repeat
avoid: There is one class, and creating it is one simple call; A dictionary from name to class is already enough
remember: Calling a class directly ties you to it; The creator fixes the steps, the child chooses the object; Simple factory: one function. Factory method: children decide
words: Product = The object that is created; Creator = The class that has the factory method; Concrete class = A finished class that you can create objects from
like: A **delivery company** has fixed rules: take the package, choose a vehicle, drive, get a signature. The office in the mountains uses a jeep, and the office on the islands uses a boat. The rules are the same everywhere. Only the step "**get a vehicle**" is left open, and each office fills it in. The head office never writes "jeep" or "boat" in its rules. It writes "a vehicle that can deliver".
real: **Web frameworks and test tools use it everywhere.** In Java, `Collection.iterator()` is a factory method: a list creates a list iterator, a tree creates a tree iterator, and the loop that uses them does not know the class. In Django, a view class has the method `get_queryset()`. The framework does the whole work of showing a page, and your class decides only which data object is created for it.
## What is it?
Somewhere in your code stands `Jeep()`. From now on, this code can *only* use jeeps. A factory method moves this one line into a method of its own. Other classes can replace this method, and everything around it stays the same.

### See the fixed steps and the open one
@ .deliver~: take~package .→ !get~vehicle .→ drive .→ signature :: Four steps. Three are always the same. One is open.
@ .mountain .→ get~vehicle .→ +Jeep :: The mountain office fills in the open step.
@ .island .→ get~vehicle .→ +Boat :: The island office fills in another one. The other three steps are not written again.

### The simple version comes first
Often you do not need classes for this. One function is enough: `make_vehicle("island")` returns a boat. This is called a *simple factory*. It is not one of the 23 classic patterns, but it is the most used one. Take the factory method when the creator also has **steps around** the created object, or when others must add their own.
## Flow
Office, Island, Boat
Office > Office: take the package :: The common steps begin. They are written once.
Office > Island: get_vehicle() :: The open step. The office calls its own method, and the child class answers.
Island > Boat: create() :: Only the island office knows the class Boat.
Island -> Office: a vehicle :: It returns something that can deliver.
Office > Boat: drive("village") :: The common code uses it without knowing the kind.
Boat -> Office: "by boat" :: A new office with a drone needs one small class.
## Concept
### The roles
| Role | Here | Task |
|---|---|---|
| Product | Vehicle | What all created objects can do |
| Concrete product | Jeep, Boat | The real classes |
| Creator | Office | Contains the steps and calls the factory method |
| Concrete creator | Island | Decides which class is created |

### Three things with similar names
- **Simple factory:** a function with an `if` or a table. One place decides.
- **Factory method:** a method that child classes replace.
- **Abstract factory:** an object with *several* factory methods for things that fit together.
## Under the hood
### Named constructors
In Python, `date.fromisoformat("2026-01-31")` and `dict.fromkeys(...)` are factory methods too. They have a clear name, can return an object from a cache, and can return a child class. A normal constructor can do none of these well.

### Where does the `if` go?
A factory does not remove the decision. It moves it to **one** place. If the decision comes from outside, such as the ending of a file name, use a table: `{".csv": CsvReader, ".json": JsonReader}`. New kinds register themselves (see "Open/closed").
## Problem
```python
def deliver(place, package):
    vehicle = Jeep() if place == "mountain" else Boat()     # repeated in tracking, in billing ...
    vehicle.drive(package)
```

The decision is written in every function that needs a vehicle. For the drone, you must find all of them.
## Why
**Strategy** changes *how something is done*, and factory method changes *what is created*. **Builder** is for one complex object with many options. **Dependency injection** goes further: the class does not ask for the object at all, it receives it.
## Pros and cons
+ The class name stands in one place
+ New kinds without a change in the old code
+ The common steps are written once
- One more class for each kind of creator
- Too much for simple objects
- When reading, you must search which class is really created
## Worked example
A program exports data as a file. The steps are: open, write a header, write the rows, close. For CSV and for JSON, only the writer differs. Step 1: `Export.run()` contains the four steps and calls `self.make_writer()`. Step 2: `CsvExport.make_writer()` returns a CSV writer. Step 3: when Excel is needed, write `ExcelExport` with this one method. `run()` is not touched.
## Code
```python
class Jeep:
    def drive(self, place):
        return f"to {place} by jeep"


class Boat:
    def drive(self, place):
        return f"to {place} by boat"


class Office:                              # the creator: fixed steps, one open step
    def get_vehicle(self):
        raise NotImplementedError

    def deliver(self, package, place):
        vehicle = self.get_vehicle()       # does not know the class
        return f"{package} {vehicle.drive(place)}, signed"


class Mountain(Office):
    def get_vehicle(self):
        return Jeep()


class Island(Office):
    def get_vehicle(self):
        return Boat()


print(Mountain().deliver("box", "the hut"))   # box to the hut by jeep, signed
print(Island().deliver("box", "the beach"))   # box to the beach by boat, signed
```
## Questions
? What problem does a factory method solve?
A class needs an object, but should not decide which exact class it is. It calls a method for it, and child classes or a setting decide. So new kinds do not change the code that uses them.
? What is the difference between a simple factory and a factory method?
A simple factory is one function that chooses the class. A factory method belongs to a class with other steps, and child classes replace it.
## Critical thinking
? When does a factory make code worse?
When it only wraps one constructor. `UserFactory.create(name)` that calls `User(name)` adds a name and a jump, and no freedom.
? The factory reads the class name from a configuration file. What can go wrong?
A spelling mistake is found only when the program runs, perhaps at night. Check all names at the start. And never create any class that a user names: this can be a security hole. Use a fixed list of allowed names.
## FAQ
? Is every function that returns an object a factory?
In daily language, yes. The classic pattern means a method that child classes replace.
? Which one do interviewers mean?
Usually the simple factory. Say in one sentence that you know the difference.
## Quiz
? Which step does a factory method leave open?
* Which object is created
- In which order the steps run
- How the object is stored
- When the object is deleted
= The steps around it are fixed, and the child decides about the object.
? You have three kinds and no steps around the creation. What is enough?
* A function or a table from name to class
- An abstract class with three children
- A singleton
- A builder
= Take the simplest solution that works.
## Practice
### Choose a reader by file name | Easy | Table instead of ifs
Write `reader_for(name)`. It returns a new `CsvReader` for names that end in `.csv` and a new `JsonReader` for `.json`. For all others, raise `ValueError`.
@hint Which part of the name decides?
@approach Take the text after the last dot. Look it up in a table from ending to class, and create the object.
@cost O(length of the name).
```python
class CsvReader:
    kind = "csv"

class JsonReader:
    kind = "json"

READERS = {"csv": CsvReader, "json": JsonReader}

def reader_for(name):
    ending = name.rpartition(".")[2]
    if ending not in READERS:
        raise ValueError(f"cannot read {name}")
    return READERS[ending]()
```
@followup How can another team add a reader without changing this file?
@checks
reader_for("a.csv").kind == "csv"
reader_for("my.data.json").kind == "json"
> def fails(name):
>     try: reader_for(name)
>     except ValueError: return True
>     return False
fails("photo.png") == True

=== abstractfactory
title: Abstract factory: a family that fits together
short: Abstract factory
kind: Pattern
aka: kit
summary: One object creates several things that must match each other.
use: Things come in families: dark and light theme, test and real, provider A and B; Mixing two families would be an error; The family is chosen once, at the start
avoid: You create only one kind of thing: a factory method is enough; New kinds of things are added often
remember: One factory is one family; Choose the factory once, and everything fits; New family: easy. New kind of product: hard
words: Family = Products that are made to work together; Kit = Another name for a factory with several create methods
like: You buy furniture in the style "**country house**". You get a chair, a table and a lamp from the same collection. They fit together. If you chose each piece in another shop, you could end up with a steel chair at an oak table. In the shop you decide only once: "country house" or "modern". After that you say only "a chair, please" and "a table, please", and it is **impossible to get the wrong style**.
real: **Programs that must run with two cloud providers.** Storage, queue and secrets come from the same provider, because the access rights work only within one. At the start, the program chooses `AwsServices` or `LocalServices`. After that, the code asks `services.queue()` and `services.storage()`. On a developer's computer, the whole family is replaced by simple versions in memory, and nobody can mix a real queue with fake storage by accident.
## What is it?
Sometimes you need not one object, but several that **belong together**. An abstract factory is an object with one create method for each of them. Each concrete factory makes one complete family.

### See the table
@ . .button .menu .window | .Dark +dark +dark +dark | .Light !light !light !light :: Each row is a family. Each column is a kind of thing. A factory is one **row**.
@ .program .→ Dark~factory .→ +button +menu +window :: The program gets one factory. Everything that it creates has the same style.
@ .mix +dark !light :: Without the factory, somebody creates a light button in the dark window. The code runs, but it looks wrong.

### Which direction is easy?
A new **row** (a family "high contrast") is one new class. A new **column** (every family also needs a "slider") changes *all* factories. So use the pattern when families grow, and the kinds of things stay the same.
## Flow
Main, App, DarkKit, Button, Menu
Main > DarkKit: create() :: The family is chosen once, at the start.
Main > App: App(kit) :: The app receives the kit and does not know which one it is.
App > DarkKit: button("Save") :: The app asks for a button.
DarkKit > Button: create("dark") :: The kit creates the one that fits.
App > DarkKit: menu("File") :: It asks for a menu.
DarkKit > Menu: create("dark") :: It fits again. The app never says "dark".
## Concept
### The roles
| Role | Here |
|---|---|
| Abstract factory | The promise: `button()` and `menu()` |
| Concrete factory | `DarkKit`, `LightKit` |
| Products | Button, Menu |
| Client | App, which uses only the promise |

### Inside, it is made of simpler patterns
Each create method is a factory method. Often one factory object is enough for the whole program. If the families differ only in *values*, such as colors, you need no classes at all: one factory with a table of colors does the job.
## Under the hood
### The hidden contract
The value of the pattern is the promise "these things work together". Nothing in the language checks it. Write a test that runs with each factory: create all products, and use them together.

### In a test
The best known family today is not a style, but *real* against *fake*. A `TestServices` factory gives a fake clock, a fake mail service and a store in memory. One line in the test changes the whole world of the program.
## Problem
```python
button = DarkButton("Save") if theme == "dark" else LightButton("Save")
# 40 files later
menu = LightMenu("File")          # forgot the check: a light menu in a dark window
```
## Why
**Factory method** creates one thing. **Abstract factory** creates a family. **Builder** creates one large thing step by step. **Dependency injection** with a container can do the same job: one configuration per family.
## Pros and cons
+ Products of one family always fit
+ The family is changed in one line
+ The program does not know any concrete class
- A new kind of product changes all factories
- Many small classes
- Too much if there is only one family
## Worked example
A game has a winter level and a desert level. Each has a ground, an enemy and music. Step 1: write the promise `World` with `ground()`, `enemy()` and `music()`. Step 2: `Winter` returns snow, a wolf and bells. `Desert` returns sand, a snake and drums. Step 3: the game loop gets a `World`. A jungle level is one new class. But if each level also needs weather, you must change all three.
## Code
```python
class Button:
    def __init__(self, text, style):
        self.text, self.style = text, style


class Menu:
    def __init__(self, text, style):
        self.text, self.style = text, style


class DarkKit:                              # one family
    def button(self, text):
        return Button(text, "dark")

    def menu(self, text):
        return Menu(text, "dark")


class LightKit:                             # another family, the same calls
    def button(self, text):
        return Button(text, "light")

    def menu(self, text):
        return Menu(text, "light")


def build_window(kit):                      # knows no style
    return [kit.menu("File"), kit.button("Save")]


for kit in (DarkKit(), LightKit()):
    print([part.style for part in build_window(kit)])  # ['dark', 'dark'] / ['light', 'light']
```
## Questions
? What is the difference between factory method and abstract factory?
A factory method creates one product, and child classes choose the kind. An abstract factory is an object with several create methods, and its products belong together.
? When is it hard to extend?
When a new kind of product is needed. Then the promise and every concrete factory must change.
## Critical thinking
? How would you add "slider" to 12 factories without breaking them all at once?
Give the promise a default version that all families can use, such as a plain slider. Then replace it family by family.
? Is a set of functions in a dictionary also an abstract factory?
Yes, in spirit: `{"button": dark_button, "menu": dark_menu}` is a family. In Python, a module with these functions is often enough.
## FAQ
? Do I need it for a dark mode on a website?
No. There, the families differ only in colors, and variables in CSS are enough.
? Is the factory a singleton?
Often one is enough, but do not force it. Create it at the start and pass it on.
## Quiz
? What does an abstract factory guarantee?
* The created things belong to the same family
- Only one object exists
- Objects are created faster
- Objects cannot be changed
= Matching products are its only reason to exist.
? What is expensive with this pattern?
* Adding a new kind of product to all families
- Adding a new family
- Choosing the family
- Creating a button
= Every concrete factory needs the new method.

=== builder
title: Builder: build a complex object step by step
short: Builder
kind: Pattern
aka: fluent builder
summary: Collect the parts one after the other, check them, and create the finished object at the end.
use: An object has many optional parts; The parts must fit together, and this must be checked; The same steps should give different results
avoid: Two or three values: use a normal constructor; Languages with named arguments, for simple cases
remember: Collect, check, build; The finished object is complete and does not change any more; In Python, named arguments replace half of all builders
words: Fluent = Each step returns the builder, so that calls can be chained; Director = Optional code that knows a fixed order of steps; Immutable = Cannot be changed after it was created
like: You order a **sandwich at the counter**. "Dark bread. Cheese. No onions. Tomatoes. That's all." After each sentence, the person behind the counter only notes it or puts something on the bread. You can take as many steps as you like, in almost any order. When you say "**that's all**", they check: is there bread? Then they close it, wrap it, and give it to you. Before this moment there is no sandwich, and afterwards nobody puts anything else in.
real: **HTTP requests and database queries.** In Java, you write `HttpRequest.newBuilder().uri(...).header(...).timeout(...).build()`. A request has an address, a method, headers, a body and a time limit, and most of them are optional. SQL tools such as SQLAlchemy work in the same way: `select(User).where(...).order_by(...).limit(10)`. Each step adds a part, and the query is sent only at the end.
## What is it?
Some objects have many parts, and most of them are optional. With a constructor you get calls that nobody can read. A builder collects the parts with **named steps**, and creates the object at the end.

### See the unreadable call
@ *Pizza(30,~true, | *false,~true, | *false,~null,~2) :: What does the second "false" mean? If you exchange two of them, there is no error, only a wrong pizza.
@ size(30) .→ cheese() | olives() .→ +build() :: Each step says what it does. You leave out what you do not want.

### What happens at the end?
@ .collected size cheese | .check !size? !max~5? .→ +Pizza :: `build()` checks the whole. A pizza without a size is refused here, and never exists.

This is the real strength: rules about **several** parts ("no more than 5 toppings") have one place, and an object that exists is always correct.
## Flow
Code, Builder, Pizza
Code > Builder: size(30) :: The builder only writes down the size.
Builder -> Code: the builder :: It returns itself, so the next step can follow directly.
Code > Builder: add("cheese") :: The next part.
Code > Builder: add("olives") :: And another one. The order does not matter.
Code > Builder: build() :: Now the object is really wanted.
Builder > Builder: check the rules :: Is there a size? Are there too many toppings?
Builder > Pizza: create(all parts) :: Only now the pizza is created, complete and correct.
Builder -> Code: the pizza :: It will not change any more.
## Concept
### Two versions
| Version | Idea | Where you meet it |
|---|---|---|
| Classic, from the 1994 book | A *director* knows the steps, and different builders give different results: a house or its drawing | Rare |
| Fluent | Chained steps with a `build()` at the end | Everywhere |

### Python, Kotlin and C#
With named arguments, `Pizza(size=30, cheese=True)` is already readable. Use a builder only if the parts come *one after the other*, for example in a loop, or if you collect a list.
## Under the hood
### Change or copy?
A simple builder changes itself. If two parts of the program use the same builder, they disturb each other. Safer builders return a **new** builder at each step. Query tools do this, so that a basic query can be continued in two ways.

### Required parts
What if somebody forgets the size? `build()` can refuse it, but only when the program runs. Better: ask for required parts in the constructor of the builder, and use steps only for optional parts.
## Problem
```python
class Pizza:
    def __init__(self, size, cheese=False, olives=False, ham=False, extra=None, slices=8): ...

Pizza(30, True, False, True)            # what is True?
p = Pizza(30); p.cheese = True          # or: half finished, and anybody can change it
```
## Why
**Factory** decides *which class*. **Builder** decides *how one object is put together*. If all parts are known at once, take named arguments. If they come over time, take a builder.
## Pros and cons
+ The call can be read like a sentence
+ All rules are checked in one place
+ The finished object can be unchangeable
- One more class that repeats all fields
- A forgotten `build()` gives the builder instead of the object
- Not needed for small objects
## Worked example
A search has up to nine filters: price, color, size and so on. The user interface knows them one after the other. Step 1: `Search("lamp")` needs the word, because it is required. Step 2: for each filter that the user has set, call `where(...)`. Step 3: `build()` checks that the lowest price is not above the highest one. Step 4: the finished query is an unchangeable text that can also be the key in a cache.
## Code
```python
from dataclasses import dataclass


@dataclass(frozen=True)                     # cannot be changed afterwards
class Pizza:
    size: int
    toppings: tuple


class PizzaBuilder:
    def __init__(self, size):               # required: asked at once
        self._size, self._toppings = size, []

    def add(self, topping):
        self._toppings.append(topping)
        return self                         # so that calls can be chained

    def build(self):
        if len(self._toppings) > 5:         # a rule about the whole
            raise ValueError("at most 5 toppings")
        return Pizza(self._size, tuple(self._toppings))


pizza = PizzaBuilder(30).add("cheese").add("olives").build()
print(pizza)                                # Pizza(size=30, toppings=('cheese', 'olives'))
print(pizza == Pizza(30, ("cheese", "olives")))  # True
```
## Questions
? When do you use a builder instead of a constructor?
When there are many optional parts, when they arrive step by step, or when a rule covers several parts. It makes the call readable, and the finished object is checked and complete.
? Why does each step return `self`?
So that you can write the next step directly behind it. This is called a fluent interface.
## Critical thinking
? Two threads share one builder. What happens?
Their parts are mixed in one object. Give each its own builder, or let each step return a new one.
? Your class has 25 fields. Is a builder the solution?
Perhaps only a plaster. 25 fields often mean that several objects hide in one: an address, a price, a delivery. Cut first, then look again.
## FAQ
? Is a string builder this pattern?
It has the same idea: collect the parts, create the result at the end. The reason is mostly speed.
? Do I need a director?
Rarely. If the same steps are repeated in several places, a normal function that calls the steps is enough.
## Quiz
? When is the best moment to check rules about several parts?
* In `build()`
- In every step
- After the object was used
- Never
= Only at the end are all parts known.
? Python has named arguments. What is still a good reason for a builder?
* The parts arrive one after the other
- Python is slow
- Constructors are forbidden
- Builders need less code
= For parts that are all known at once, named arguments are enough.
## Practice
### Build a query | Medium | Collect and join
Write a class `Query(table)` with `where(text)`, `limit(n)` and `build()`. `where` can be called several times. The result is for example `SELECT * FROM users WHERE age > 18 AND city = 'Rome' LIMIT 10`. Steps can be chained.
@hint What do you know only at the end? The number of conditions.
@approach Collect the conditions in a list. In `build()`, join them with ` AND `, and add the limit only if it was set.
@cost O(length of the text).
```python
class Query:
    def __init__(self, table):
        self.table, self.conditions, self.maximum = table, [], None

    def where(self, text):
        self.conditions.append(text)
        return self

    def limit(self, n):
        self.maximum = n
        return self

    def build(self):
        sql = f"SELECT * FROM {self.table}"
        if self.conditions:
            sql += " WHERE " + " AND ".join(self.conditions)
        if self.maximum is not None:
            sql += f" LIMIT {self.maximum}"
        return sql
```
@followup Text from users must never be put into a query like this. How do you keep the values separate?
@checks
Query("users").build() == "SELECT * FROM users"
Query("users").where("age > 18").where("city = 'Rome'").limit(10).build() == "SELECT * FROM users WHERE age > 18 AND city = 'Rome' LIMIT 10"
Query("t").limit(0).build() == "SELECT * FROM t LIMIT 0"

=== prototype
title: Prototype: copy a finished example
short: Prototype
kind: Pattern
aka: clone
summary: Create a new object by copying an existing one, and then change the small difference.
use: Preparing an object is expensive, copying is cheap; Users create their own templates; You want a copy without knowing the exact class
avoid: Objects that hold a connection, a file or a lock; Simple objects that are quickly created
remember: Copy, then change; Flat copy shares the inner parts, deep copy does not; Always ask: what must not be copied?
words: Clone = A copy of an object; Shallow copy = Copies only the outer object, and shares the inner ones; Deep copy = Copies everything inside too
like: A teacher needs 30 **worksheets**. They do not write each one by hand. They write one good sheet, copy it, and write another name on each copy. But be careful: if the sheet has a *sticky note* saying "see poster on the wall", then all 30 copies point to the **same** poster. If somebody draws on the poster, all 30 have changed. This is the difference between a flat and a deep copy.
real: **The keys Ctrl+C and Ctrl+V.** In a drawing program, you copy a group of shapes. The program does not know which classes they have. It asks each shape: "please copy yourself". Games do the same: an enemy with all settings is prepared once, and each new enemy is a copy with another position. In Unity, these templates are called *prefabs*. And JavaScript objects are even built on this idea: an object takes over properties from another object, its *prototype*.
## What is it?
You already have an object that is almost right. Instead of building a new one from zero, you **copy** it and change the difference.

### See the trap: flat and deep
@ .enemy .name !wolf .bag *→ | .copy .name +boss .bag *→ :: The flat copy has its own name. But both arrows lead to the **same** bag.
@ .copy .puts~in *key .→ .enemy~has *key~too :: If the copy puts something into the bag, the original has it as well. That is a famous error.
@ .enemy .bag !A | .copy .bag +B :: A deep copy also copies the bag. Now they are independent.

### Why not simply call the class?
Two reasons. The preparation can be **expensive**: read a file, calculate a table. And sometimes you **do not know the class**: you have "some shape", and want another one like it.
## Flow
Game, Store, Wolf, Copy
Game > Store: get("wolf") :: The game wants an enemy. The store has prepared examples.
Store > Wolf: clone() :: The store asks the example to copy itself.
Wolf > Copy: create with same values :: The wolf knows its own fields, so it can copy them all.
Copy -> Store: the copy :: No picture was loaded and no file was read again.
Store -> Game: the copy :: The game gets its own object.
Game > Copy: position = 40 :: Only the copy is changed. The example stays clean.
## Concept
### In Python
| Call | What is copied |
|---|---|
| `b = a` | Nothing. Two names for one object |
| `copy.copy(a)` | The outer object |
| `copy.deepcopy(a)` | Everything inside |
| `dataclasses.replace(a, x=1)` | A copy with a changed field |

### A store of examples
Often the examples have names: `store["wolf"]`. New kinds are then not new *classes*, but new *examples* with other values. A game designer can create them without a programmer.
## Under the hood
### What should not be copied?
A deep copy follows every arrow. If an enemy points to the world, you copy the whole world. Files, connections and locks cannot be copied at all. An object with an ID needs a **new** ID. So write the copy method by hand for such classes, and decide field by field.

### Objects that point in a circle
A points to B, and B points to A. A simple copy would run for ever. `deepcopy` keeps a table of what it has already copied, and uses it again.

### Unchangeable parts can be shared
Nobody can disturb a value that never changes. So the parts that you never change need no copy. This is how versions of large data are kept cheaply.
## Problem
```python
enemy = Enemy("wolf")
enemy.picture = load_file("wolf.png")     # 50 ms, for each of 200 enemies
enemy.speed, enemy.sound, enemy.color = 7, "howl", "gray"
```

200 enemies need 10 seconds, and the four values are written in three different files.
## Why
**Factory method** creates from a class. **Prototype** creates from an example. If the kinds differ in *behavior*, use classes. If they differ only in *values*, use examples. **Flyweight** goes further and does not copy the common part at all.
## Pros and cons
+ Saves expensive preparation
+ New kinds without new classes
+ Works without knowing the class
- Deep copies can be slow and copy too much
- Flat copies share parts, which leads to hidden errors
- IDs, files and connections need special care
## Worked example
An invoice template has a logo, an address and a list of lines. Copy it for customer A and add a line. With a flat copy, this line also appears in the template, and in the next invoice for customer B. This is a serious error. With a deep copy, it does not happen. But now each invoice carries its own copy of the logo, 200 KB. The right way: copy the list, share the logo, because nobody changes it.
## Code
```python
import copy


class Enemy:
    def __init__(self, kind, picture, bag):
        self.kind, self.picture, self.bag, self.x = kind, picture, bag, 0

    def clone(self):
        new = copy.copy(self)               # flat: the picture is shared, and that is fine
        new.bag = list(self.bag)            # the bag must be its own
        return new


class Store:
    def __init__(self):
        self.examples = {}

    def make(self, name, x):
        enemy = self.examples[name].clone()
        enemy.x = x
        return enemy


store = Store()
store.examples["wolf"] = Enemy("wolf", bytes(1000), ["bone"])
a, b = store.make("wolf", 10), store.make("wolf", 40)
a.bag.append("key")
print(a.x, b.x)                             # 10 40
print(a.bag, b.bag)                         # ['bone', 'key'] ['bone']
print(a.picture is b.picture)               # True
```
## Questions
? What is the difference between a shallow and a deep copy?
A shallow copy creates a new outer object, but its fields point to the same inner objects. A deep copy also copies the inner objects. After a shallow copy, a change to an inner list is visible in both.
? When is the prototype pattern useful?
When preparing an object is expensive, when kinds differ only in values, or when you must copy an object whose class you do not know.
## Critical thinking
? A deep copy of one order takes 3 seconds. Why, and what do you do?
It probably follows arrows into the whole system: the customer, all their orders, the shop. Write a copy method that copies only what belongs to the order, and keeps the link to the customer.
? Would you copy a user account in this way?
Not without care. The copy would have the same ID, the same e-mail and the same password. Create a new account, and take over only chosen fields.
## FAQ
? Is this the same as the prototype in JavaScript?
Related. There, an object is not copied. It *looks up* missing properties in its prototype.
? Why does Java's `clone()` have a bad name?
It makes a flat copy, does not call a constructor, and has confusing rules. Many Java programmers write a constructor that takes another object instead.
## Quiz
? After a flat copy, you add an item to the copy's list. What happens to the original?
* Its list has the new item too
- Nothing
- Its list becomes empty
- There is an error
= Both point to the same list.
? Which field must a copied order not take over?
* Its ID
- Its currency
- Its color
- Its language
= Two objects with the same ID cannot be told apart.

=== singleton
title: Singleton: only one, for everybody
short: Singleton
kind: Pattern
aka: single instance
summary: A class makes sure that it has only one object, and everybody can reach it.
use: A second object would really be an error; A central thing without changing data, such as a list of settings read once
avoid: It is only a comfortable way to reach something from everywhere; Anything that a test must replace; Data that changes and is shared by threads
remember: Two promises: only one, and reachable from everywhere. The second one is the problem; Better: create one and pass it on; In Python, a module is already a singleton
words: Instance = One object of a class; Global state = Data that any code can read and change; Lazy = Created only when it is first needed
like: A house has **one electricity meter**. Two meters would be nonsense: which one is right? So "only one" is a real rule. But imagine that the meter stood in the living room, and every guest could turn it back. The rule "only one" would still be true, and yet nobody could say who changed the number. That is what goes wrong with most singletons: not that there is one, but that **everybody can touch it at any time**.
real: **It is the best known pattern, and the most criticized one.** Loggers and settings are typical examples, and in both the program mostly writes or mostly reads. A typical failure: tests pass alone, but fail together, because test 3 left something in the singleton that test 7 finds. Erich Gamma, one of the four authors of the classic book, said in an interview in 2009 that he would drop the singleton from the book.
## What is it?
A singleton gives two promises at once:

1. There is **only one** object of this class.
2. It can be reached **from everywhere**.

### See how it works
@ .first~call .→ *empty? .→ .create .→ +S :: Somebody asks for the object. There is none yet, so it is created and remembered.
@ .second~call .→ .exists .→ +S :: The next one gets the **same** object.
@ .third~call .→ .exists .→ +S :: And so does everybody else.

### Why is it criticized?
The first promise is sometimes useful. The second one is a **hidden connection**: a function looks as if it needs nothing, but secretly it uses the singleton. You see this only when you read all its code.

### What should you do instead?
Create **one** object at the start of the program, and pass it to those who need it. There is still only one, but now you can see who uses it, and a test can pass another one.
## Flow
Cart, Report, Settings
Cart > Settings: get() :: The cart is the first to ask.
Settings > Settings: create and keep :: There is no object yet, so one is created and remembered.
Settings -> Cart: the object :: The cart gets it.
Report > Settings: get() :: Later, another part asks.
Settings -> Report: the same object :: No second object is created.
Report > Settings: tax = 0 :: The danger: the report changes something.
Cart > Settings: tax? :: The cart, which did nothing, reads the value.
Settings -> Cart: 0 :: And now it calculates wrong prices. Nobody sees why.
## Concept
### Ways to build it in Python
| Way | Comment |
|---|---|
| A module with a variable | The simplest. Python loads a module only once |
| `functools.lru_cache` on a function without arguments | Created at the first call |
| `__new__` that returns the stored object | Surprising: `Settings()` looks like a new object |

### "One" compared to what?
One per *process*. With 8 worker processes there are 8 singletons, and with 20 servers there are 160. A counter in a singleton is therefore wrong on a real website. Something that must be unique in the whole system needs a database or a lock service.
## Under the hood
### Two threads at the first call
Thread A sees "empty" and starts to create. Before it is finished, thread B also sees "empty". Now there are two objects. The remedy is a lock around the check. To avoid the lock later, one checks twice: once without, and once inside the lock. In Java, this is only correct with `volatile`. The simpler way: create it when the program loads, or use an `enum`.

### Why tests suffer
A singleton lives longer than a test. Each test inherits what the one before left behind. Teams add a method `reset_for_tests()`, and this is the proof that something is wrong.
## Problem
Some things really exist once: the connection pool, the table of settings. If each part of the program creates its own pool with 10 connections, 50 parts open 500 connections, and the database refuses new ones.
## Why
**Dependency injection** solves the same problem without a global object: create one, and hand it out. **Flyweight** also shares objects, but many different ones that never change. If you only want one place for a function, write a function, and no class.
## Pros and cons
+ A second object is impossible
+ Easy to reach
+ Created only when needed
- Hidden connections: you do not see who uses it
- Tests influence each other
- With threads, both creating and changing need care
- Unique only within one process
## Worked example
The class `Config.get().tax` is used in 60 files. You want to test a price with another tax. Step 1: give the class `Price` a parameter: `Price(tax)`. Step 2: only the start of the program reads `Config` and passes the number. Step 3: repeat for the next class. After some weeks, only the start still knows `Config`. Now it can be a normal class, and there is still only one object.
## Code
```python
import threading


class Settings:
    _one, _lock = None, threading.Lock()

    def __init__(self):
        self.tax = 19

    @classmethod
    def get(cls):
        if cls._one is None:                # quick check without a lock
            with cls._lock:
                if cls._one is None:        # check again: another thread may have been faster
                    cls._one = cls()
        return cls._one


def price(amount, tax):                     # better: needs no singleton at all
    return amount + amount * tax // 100


print(Settings.get() is Settings.get())     # True
print(price(100, Settings.get().tax))       # 119
print(price(100, 7))                        # 107
```
## Questions
? How do you write a singleton that is safe with threads?
Create the object when the program loads, or protect the first creation with a lock and check again inside the lock. In Java, the simplest safe way is an `enum` with one value.
? Why do many people call the singleton an anti-pattern?
It is a global variable in better clothes. It hides who depends on whom, makes tests influence each other, and is hard to replace.
## Critical thinking
? The interviewer asks for a singleton for the database connection. What do you answer?
Write it correctly, and then say: "I would create one connection *pool* at the start and pass it in. One single connection would make all threads wait for each other."
? You have a rate limiter as a singleton. It allows 100 requests per second. Now the service runs on 10 servers. What happens?
Each server has its own limiter, so 1,000 requests pass. The limit must live in a common place such as Redis, or each server gets a tenth.
## FAQ
? Is a logger a good singleton?
It is one of the better cases: all write to it, nobody reads from it, and the result of the program does not depend on it.
? Is a class with only static methods the same?
Similar, with the same problems. But it cannot be passed as an object, so it is even harder to replace.
## Quiz
? What is the real problem of most singletons?
* Everybody can reach and change them, and you do not see who does
- They need too much memory
- They are too slow
- They cannot have methods
= "Only one" is harmless, but "from everywhere" is not.
? Your website runs in 8 processes. How many singletons exist?
* 8
- 1
- 0
- It depends on the number of users
= Each process has its own memory.
