=== adapter
title: Adapter: make it fit
short: Adapter
kind: Pattern
aka: wrapper
summary: A small object in the middle translates between what you need and what you have.
use: A library has other names, units or formats than your code expects; Old and new code must work together; You want one interface for several providers
avoid: You can simply change one of the two sides; The two sides mean different things, not only different words
remember: It changes the interface, not the behavior; Your code sets the interface, the adapter follows; Translate names, units and errors
words: Target = The interface that your code expects; Adaptee = The existing thing that does not fit; Wrapper = An object that holds another one and passes calls on
like: You travel from Germany to England with a **hair dryer**. The electricity is there, and the dryer works. Only the plug does not fit. You do not rebuild the house, and you do not cut the cable. You buy a small **travel adapter**. On one side it looks like an English plug, on the other side like a German socket. It produces no electricity and dries no hair. It only makes two things that already work fit together.
real: **Payment providers.** One provider wants the amount in cents and calls the action `charge`. Another one wants euros as text and calls it `create_payment`. One reports a rejected card with an error, the other one with a status in the answer. A shop writes *its own* interface, `pay(amount) -> bool`, and one adapter for each provider. Changing the provider is then a new adapter, and not a search through the whole shop.
## What is it?
You have code that expects one thing, and a class that offers another. Both work. They just do not fit. An adapter stands in the middle: from the front it looks like what you need, and inside it calls what you have.

### See the translation
@ .your~code .→ pay(12.50) .→ !adapter .→ charge(1250,~"EUR") .→ .library :: The adapter translates the name of the call and the unit: euros become cents.
@ .library .→ status~=~"ok" .→ !adapter .→ +True .→ .your~code :: On the way back, it translates the answer too.

### What must be translated?
- **names:** `pay` becomes `charge`
- **units and formats:** euros and cents, meters and feet, text and date
- **errors:** the error of the library becomes one that your code knows

The third one is often forgotten. Then the name of the library is suddenly found all over your code, in `except` lines.
## Flow
Shop, Adapter, Library
Shop > Adapter: pay(12.50) :: The shop uses its own interface, with euros.
Adapter > Adapter: 12.50 -> 1250 :: The adapter translates euros into cents.
Adapter > Library: charge(1250, "EUR") :: It calls the library in the way that the library wants.
Library -> Adapter: {"status": "ok"} :: The library answers in its own format.
Adapter -> Shop: True :: The adapter translates the answer. The shop never saw a cent or a status.
## Concept
### Two ways to build it
| Way | How | Comment |
|---|---|---|
| Object adapter | *Holds* the library object | The normal way. Works with child classes too |
| Class adapter | *Inherits* from both sides | Needs multiple inheritance. Rare |

### How thick may it be?
Thin is good: translate, call, translate back. If business rules appear inside, such as "customers from Italy pay later", they are in the wrong place.
## Under the hood
### When meanings differ
Names are easy. Hard are differences in *meaning*. Your interface promises "after `pay`, the money is there". The new provider only says "I have received your request, the answer comes later". An adapter cannot hide this. You must change your own interface to "requested" and "confirmed".

### A protective layer
In large systems, a whole layer of adapters stands between your model and an old or foreign system. Eric Evans calls it an *anti-corruption layer*: the strange terms of the other system do not get into your code.
## Problem
```python
if provider == "A":
    result = lib_a.charge(int(amount * 100), "EUR")
    ok = result["status"] == "ok"
else:
    try:
        lib_b.create_payment(f"{amount:.2f}"); ok = True
    except lib_b.Rejected:
        ok = False
```

This block is copied to payment, to refunds and to the monthly bill.
## Why
**Adapter** changes the interface. **Decorator** keeps the interface and adds behavior. **Proxy** keeps the interface and controls access. **Facade** makes a *new, simpler* interface for many classes. All four are wrappers. The difference is the purpose.
## Pros and cons
+ Your code stays free of foreign names
+ A provider can be replaced in one place
+ Easy to test with a fake
- One more class for each provider
- Cannot hide real differences in meaning
- Special functions of the library are not reachable
## Worked example
Your program expects `temperature()` in Celsius. The new sensor has `read_f()` in Fahrenheit, and returns -999 if it is broken. The adapter: call `read_f()`. If it is -999, raise your own `SensorError`. If not, calculate (F - 32) x 5 / 9. For 212 you get 100. Three translations: name, unit and error.
## Code
```python
class LibraryA:                             # you cannot change this
    def charge(self, cents, currency):
        return {"status": "ok" if cents < 100_000 else "declined"}


class LibraryB:                             # nor this
    def create_payment(self, text):
        if float(text) >= 1000:
            raise RuntimeError("rejected")


class AdapterA:
    def __init__(self, library):
        self.library = library

    def pay(self, euros):
        return self.library.charge(round(euros * 100), "EUR")["status"] == "ok"


class AdapterB:
    def __init__(self, library):
        self.library = library

    def pay(self, euros):
        try:
            self.library.create_payment(f"{euros:.2f}")
            return True
        except RuntimeError:                # the foreign error ends here
            return False


for payment in (AdapterA(LibraryA()), AdapterB(LibraryB())):   # the shop sees no difference
    print(payment.pay(12.5), payment.pay(2000))  # True False / True False
```
## Questions
? What does the adapter pattern do?
It turns the interface of an existing class into the one that your code expects. The behavior stays the same, and only names, formats and errors are translated.
? What is the difference between adapter and facade?
An adapter makes *one* thing fit an interface that already exists. A facade invents a new, simple interface for a *group* of classes.
## Critical thinking
? Two providers have very different features. Do you use one interface for both?
For what they share, yes. For special features, offer a second small interface that only one adapter fulfills. A common interface with everything leads to "not supported" (see "Interface segregation").
? Should you also write an adapter for the standard library?
Normally not: it is stable. Exceptions are time, random numbers and files, because tests want to control them.
## FAQ
? Is an adapter slow?
It costs one more call. This is nothing compared to a network request.
? Is a data mapper an adapter?
Similar: it translates between rows of a database and your objects. The idea of translation at the border is the same.
## Quiz
? What does a pure adapter change?
* Only the interface
- The behavior
- The speed
- The number of objects
= It translates, but it adds no new behavior.
? Which translation is forgotten most often?
* Errors
- Names
- Numbers
- Colors
= Then foreign error classes spread through your code.

=== bridge
title: Bridge: two things that vary separately
short: Bridge
kind: Pattern
aka: handle and body
summary: Split one large family into two small ones that are connected, so that both can grow freely.
use: Names such as WindowsRedButton: two properties in one class name; Two teams extend two sides at the same time; The lower part must be exchangeable while the program runs
avoid: Only one side varies: use Strategy or a simple interface
remember: Multiply becomes add: 3 x 4 = 12 classes, 3 + 4 = 7; What on one side, how on the other side; Planned from the start, while an adapter repairs later
words: Abstraction = The side that the user sees: what is done; Implementation = The side below: how it is done; Dimension = One property that can vary independently
like: **Remote controls and devices.** There are simple remotes and comfortable ones with favorite buttons. And there are televisions, radios and lamps. If each pair were its own product, a shop would need "simple TV remote", "comfortable TV remote", "simple radio remote" and so on. Instead, there is an agreed signal in between: on, off, louder. **Any remote works with any device.** One company improves remotes, another one builds devices, and they need to talk only about the signal.
real: **Database access in Java, JDBC.** On one side is your program with connections, queries and results. On the other side is a *driver* for PostgreSQL, Oracle or MySQL. The makers of databases write drivers, and other companies build convenient tools on the upper side. Neither must wait for the other. Printer drivers and graphics drivers follow the same idea: many programs above, many devices below, and one narrow bridge in between.
## What is it?
A class varies in **two independent ways**. With inheritance, you need a class for each combination. The bridge cuts the family in two: one side says *what* is done, and the other side *how*. The first side **holds** an object of the second.

### See the classes multiply
@ . .TV .Radio .Lamp | .Simple *1 *2 *3 | .Comfort *4 *5 *6 | .Voice *7 *8 *9 :: Three kinds of remote controls and three devices: nine classes. A fourth device adds three more.
@ .Simple .Comfort .Voice .→ !signal .→ .TV .Radio .Lamp :: With a bridge: 3 + 3 = 6 classes. A fourth device is one more.

### How do you find the two sides?
Look at the names of your classes. `PdfInvoice`, `HtmlInvoice`, `PdfReminder`, `HtmlReminder`: here are two topics in each name, the *document* and the *format*. That is the place to cut.
## Flow
User, Comfort, Radio, TV
User > Comfort: favorite() :: The user presses a button on the comfortable remote.
Comfort > Radio: on() :: The remote knows only simple signals.
Comfort > Radio: channel(5) :: "Favorite" is made of two simple signals. The radio knows nothing about favorites.
Radio -> User: music :: The device does its part.
User > Comfort: device = TV :: The same remote is now connected to another device.
User > Comfort: favorite() :: The same button.
Comfort > TV: on() :: The same two signals go to the television.
Comfort > TV: channel(5) :: No class "comfortable TV remote" was needed.
## Concept
### The roles
| Side | Contains | Grows when |
|---|---|---|
| Upper side ("abstraction") | Comfortable actions, made of simple ones | Users want more |
| Lower side ("implementation") | A few simple actions | New devices or systems appear |

The words are confusing: "abstraction" here does not mean an abstract class. It means the side that the user talks to.

### Keep the bridge narrow
The lower interface should have only a few basic actions. Everything that can be built from them belongs to the upper side. If the lower side has `favorite()`, each device must write it again.
## Under the hood
### The common part of all devices
What if only some devices can do something? A lamp has no channel. Then the bridge is too wide or the sides are cut wrongly. You can ask the device what it can do, but this brings `if`s back. Better: a smaller interface for lamps.

### Exchange while running
Because the upper side *holds* the lower one, you can replace it: from a real printer to a PDF file, or from one server to its copy when the first one fails.
## Problem
```python
class PdfInvoice: ...
class HtmlInvoice: ...
class PdfReminder: ...
class HtmlReminder: ...      # and now "Word" comes: two more. And "offer": three more
```
## Why
**Strategy** looks the same in code: an object holds another one. The difference is the size of the idea: a strategy exchanges *one step*, and a bridge separates *two families*. **Adapter** comes afterwards, when two finished things do not fit. A bridge is planned.
## Pros and cons
+ Far fewer classes
+ Both sides can be developed separately
+ The lower side can be exchanged
- Harder to understand at first sight
- Useless if only one side varies
- A bad cut is expensive to move
## Worked example
Messages have a kind (alarm, news) and a way (mail, SMS, chat). As a tree: 2 x 3 = 6 classes. Cut: `Message` with the children `Alarm` and `News`, and `Channel` with `Mail`, `Sms` and `Chat`. `Alarm.send()` calls `channel.deliver(text)` three times, until somebody confirms. `News.send()` calls it once. The rule "three times" is written once, and works for all ways, also for the ones that do not exist yet.
## Code
```python
class Radio:                                # the lower side: few, simple actions
    name = "radio"

    def tune(self, channel):
        return f"{self.name} on channel {channel}"


class TV(Radio):
    name = "tv"


class Remote:                               # the upper side
    def __init__(self, device):
        self.device = device                # this field is the bridge

    def press(self, channel):
        return self.device.tune(channel)


class ComfortRemote(Remote):                # grows without knowing the devices
    favorite = 5

    def press_favorite(self):
        return self.press(self.favorite)


print(Remote(TV()).press(3))                # tv on channel 3
print(ComfortRemote(Radio()).press_favorite())  # radio on channel 5
print(ComfortRemote(TV()).press_favorite())     # tv on channel 5
```
## Questions
? What problem does the bridge pattern solve?
A family of classes varies in two independent ways, so the number of classes multiplies. The bridge splits it into two families that are connected by a reference. Then the numbers only add up.
? How is it different from an adapter?
An adapter connects two existing things that do not fit. A bridge is planned from the start, so that two sides can develop separately.
## Critical thinking
? How do you explain the difference between bridge and strategy in one sentence?
In code they are nearly equal: a strategy exchanges how *one step* is done, and a bridge keeps *two growing families* apart.
? Is it worth it with 2 x 2 classes?
Usually only if you know that one side will grow. Four small classes can be easier to read than a bridge. Decide when the third one comes.
## FAQ
? Is a driver always a bridge?
The driver is the lower side. Together with a program side that is built on the driver interface, it forms a bridge.
? Which pattern is asked more often in interviews?
Strategy and adapter. Bridge comes as a follow-up question: "Your classes are multiplying. What now?"
## Quiz
? 4 kinds of messages and 5 ways to send them. How many classes with a bridge?
* 9
- 20
- 5
- 45
= 4 + 5 instead of 4 x 5.
? Where does the action "favorite channel" belong?
* To the remote control, because it is made of simple signals
- To every device
- To both sides
- To the bridge itself
= Otherwise each device must write it again.

=== composite
title: Composite: a group behaves like a single thing
short: Composite
kind: Pattern
aka: part-whole tree
summary: Single things and groups of things answer the same calls, so you can treat a whole tree like one object.
use: Things contain things of the same kind: folders, menus, teams, drawings; The same question goes to one item or to a group
avoid: The structure is flat, a list is enough; Items and groups have almost nothing in common
remember: Leaf and group share one interface; A group asks its children and joins the answers; The caller never asks "are you a group?"
words: Leaf = A single thing without children; Composite = A group that contains leaves and other groups; Recursion = A group asks its children, and they ask theirs
like: You ask: "How heavy is this **moving box**?" In the box are a lamp and a smaller box. In the smaller box are three books. You do not need a special rule for boxes in boxes. Each thing answers the same question. The lamp says "2 kilos". A box says: "I ask everything in me, add it up, and add my own cardboard". The small box does the same. **You asked one question once**, and the answer went through the whole tree.
real: **Folders, web pages and organizations.** The size of a folder is the sum of its files and folders. A web page is a tree of elements: if you hide a section, everything in it is hidden too. In a drawing program you select ten shapes, group them, and move the group like a single shape. And you can put this group into another group, as deep as you like.
## What is it?
You have single things and groups. Groups can contain other groups. Normally the code asks each time: "Is it a single thing or a group?" The composite pattern gives both the **same call**.

### See how the answer is formed
@ .big~box .→ lamp~2 small~box | .small~box .→ book~1 book~1 book~1 :: A tree: a box with a lamp and another box.
@ .small~box .weight? .→ 1 1 1 .→ +3 :: The small box asks its three books and adds up.
@ .big~box .weight? .→ 2 !3 .→ +5 :: The big box asks the lamp (2) and the small box (3). It does not know that the 3 came from a box.

### The trick
The big box has **no** special case for boxes. For it, everything in it is just "something with a weight". That is why the depth does not matter.
## Flow
You, BigBox, Lamp, SmallBox, Book
You > BigBox: weight() :: One question to the outermost thing.
BigBox > Lamp: weight() :: The box asks its first content.
Lamp -> BigBox: 2 :: A single thing answers directly.
BigBox > SmallBox: weight() :: The next content gets exactly the same question.
SmallBox > Book: weight() :: The small box asks its own content. It does this three times.
Book -> SmallBox: 1 :: Each book weighs 1.
SmallBox -> BigBox: 3 :: The sum goes up.
BigBox -> You: 5 :: You never had to know that there is a box in the box.
## Concept
### The roles
| Role | Here | Task |
|---|---|---|
| Component | Thing | The common call: `weight()` |
| Leaf | Lamp, Book | Answers itself |
| Composite | Box | Asks its children and joins the answers |

### Where does `add` belong?
A box can add things, and a lamp cannot. If `add` is in the common interface, the lamp must refuse it, which breaks Liskov. If it is only in the box, the caller must sometimes know that it has a box. Most programs choose the second way: building the tree is rare, and asking it is frequent.
## Under the hood
### This is depth-first search
`weight()` on a group is a walk through a tree. Everything that you know about trees holds here too. The cost is O(number of all things). Very deep trees can exceed the limit for recursion. In Python this is about 1,000 levels.

### Do not calculate again each time
If you ask often, store the sum in each group. When something is added, the group must tell its parent that the stored value is old. For this, each thing needs a link to its parent.

### Protect against circles
A box that contains itself never finishes. Check at `add` that the new thing does not contain the group already.
## Problem
```python
def weight(thing):
    if isinstance(thing, Box):
        total = 0
        for x in thing.content:
            if isinstance(x, Box): ...        # and boxes in boxes in boxes?
```

And the functions for price, volume and printing need the same checks again.
## Why
**Decorator** also contains something of its own kind, but exactly one, and it adds behavior. **Composite** contains many and joins answers. **Iterator** walks through such a tree, and **visitor** adds new questions to it without changing the classes.
## Pros and cons
+ The caller treats one thing and a thousand things in the same way
+ Works for any depth
+ New kinds of things fit in easily
- Hard to forbid something, such as "no box in this box"
- The common interface can become too general
- Very large trees need stored results
## Worked example
A company: the boss earns 10. Under them are Ana (6) and a team. The team has a leader (7), Ben (5) and Cho (5). The question is `cost()`. The team: 7 + 5 + 5 = 17. The company: 10 + 6 + 17 = 33. Now a new team is added under the first one. No code changes. The question "how many people?" works in the same way, with 1 instead of the salary.
## Code
```python
class Item:                                 # a leaf
    def __init__(self, name, weight):
        self.name, self._weight = name, weight

    def weight(self):
        return self._weight

    def lines(self, depth=0):
        return ["  " * depth + self.name]


class Box:                                  # a group: the same two calls
    def __init__(self, name, *content):
        self.name, self.content = name, list(content)

    def weight(self):
        return sum(x.weight() for x in self.content)

    def lines(self, depth=0):
        out = ["  " * depth + self.name]
        for x in self.content:
            out += x.lines(depth + 1)       # does not ask: are you a box?
        return out


books = Box("books", Item("atlas", 3), Item("novel", 1))
moving = Box("moving", Item("lamp", 2), books)
print(moving.weight(), books.weight(), books.content[0].weight())  # 6 4 3
print(moving.lines())  # ['moving', '  lamp', '  books', '    atlas', '    novel']
```
## Questions
? What is the composite pattern?
Single objects and groups have the same interface. A group passes the call to its children and joins the results. So a caller can treat a whole tree like one object.
? Give an example of its use.
A file system: `size()` of a file is its length, and `size()` of a folder is the sum of its content. The caller does not need to know which one it has.
## Critical thinking
? Folders have 10 million files, and the size is asked every second. What do you change?
Store the size in each folder. When a file changes, add the difference to all folders above it. This costs O(depth) per change and O(1) per question.
? Design a file search with filters such as "larger than 5 MB AND (pdf OR doc)". Which pattern helps?
Composite for the *filters*: `And`, `Or` and `Not` are groups, `Size` and `Type` are leaves, and all of them have `matches(file)`. This is a well known design question.
## FAQ
? Must a leaf have an empty list of children?
No. It is clearer if it simply has none.
? Is a JSON document a composite?
Its structure is: objects and lists contain values, objects and lists. It becomes the pattern when all kinds answer the same call.
## Quiz
? What does a group do when it is asked for its weight?
* It asks its children and adds up the answers
- It returns 0
- It checks which children are groups
- It asks the caller
= It treats all children equally, also other groups.
? Which part must a composite not contain?
* Itself, directly or through its children
- Another group
- A single thing
- Nothing
= Otherwise the question goes round in a circle for ever.
## Practice
### Size of a folder | Easy | The same call for both
Write the classes `File(name, size)` and `Folder(name)`. Both have `size()`. A folder also has `add(thing)`, where a thing is a file or a folder.
@hint What does a folder do with a folder in it? The same as with a file.
@approach A file returns its size. A folder adds up `size()` of everything in it, without checking the kind.
@cost O(number of all things in the tree).
```python
class File:
    def __init__(self, name, size):
        self.name, self._size = name, size

    def size(self):
        return self._size


class Folder:
    def __init__(self, name):
        self.name, self.things = name, []

    def add(self, thing):
        self.things.append(thing)

    def size(self):
        return sum(x.size() for x in self.things)
```
@followup Add `find(ending)` that returns all files with a certain ending.
@checks
> a, b = Folder("a"), Folder("b")
> a.add(File("x", 5)); a.add(b)
> b.add(File("y", 7)); b.add(File("z", 1))
a.size() == 13
b.size() == 8
Folder("empty").size() == 0

=== decorator
title: Decorator: add something around it
short: Decorator
kind: Pattern
aka: wrapper with the same interface
summary: Wrap an object in another one with the same calls, and add behavior before or after.
use: Extra abilities that can be combined freely: log, cache, repeat, compress; You cannot or do not want to change the class
avoid: The addition is always needed: put it into the class; The order of ten layers is no longer understandable
remember: Same interface outside, one more step inside; Layers can be combined, and their order matters; Python's @ sign is the same idea for functions
words: Layer = One wrapper with one extra ability; Transparent = The caller does not notice the wrapper; Stack = Several layers around each other
like: You go out in **winter**. You put a sweater over the shirt, a jacket over the sweater, and a raincoat over the jacket. Under all of it, you are still the same person, and people greet you as before. Each layer adds *one* thing: warmth, wind protection, rain protection. You can combine them as you need, and take one off again. And the **order matters**: a sweater over the raincoat gets wet.
real: **Java reads files in this way.** `new BufferedReader(new InputStreamReader(new GZIPInputStream(file)))`: the innermost part reads bytes, the next one decompresses, the next one turns bytes into letters, and the outer one reads in large pieces. Web frameworks do the same with *middleware*: login check, logging and compression are layers around your page. And in Python, `@lru_cache` puts a memory around a function without changing one line in it.
## What is it?
You want to add an ability to an object, but not to its class. So you put another object **around** it. The wrapper has the same calls. It passes the call on, and does something before or after.

### See the layers
@ .you .→ !Log .→ !Cache .→ +Page :: The page is in the middle. Around it are two layers. All three have the same call `get(url)`.
@ .you .→ *Log~writes .→ *Cache~asks:~known? .→ +Page~loads :: A call goes from the outside to the inside. Each layer does its small part.
@ .you .← Log .← *Cache~remembers .← +Page :: The answer goes back through the same layers.

### Why not child classes?
Log, cache, repeat: three abilities give 8 combinations, so 8 classes. As layers, there are **three**, and you put together what you need.

### Does the order matter?
Yes. *Log around cache* writes down every question. *Cache around log* writes down only the questions that the cache could not answer.
## Flow
You, Log, Cache, Page
You > Log: get("news") :: You talk to the outer layer. It looks exactly like a page.
Log > Log: write "news" :: Its small extra step.
Log > Cache: get("news") :: Then it passes the same call on.
Cache > Page: get("news") :: The cache does not know the answer yet, so it asks the page.
Page -> Cache: text :: The page loads the text. This is slow.
Cache > Cache: remember it :: The extra step of the cache.
Cache -> You: text :: The answer goes back to you.
You > Log: get("news") :: The same question again.
Log > Cache: get("news") :: The log writes and passes on.
Cache -> You: text :: This time the page is not asked at all.
## Concept
### The rules for a good layer
1. It has the **same interface** as the thing inside.
2. It adds **one** ability.
3. It works around *anything* with this interface, also around another layer.

### Functions instead of objects
In Python, a function can take a function and return a new one. The line `@log` above a function means: `f = log(f)`. That is the same pattern. `functools.wraps` keeps the name and the description of the original function.
## Under the hood
### Identity is lost
The wrapper is *another object*. `page == wrapped` is false, and `isinstance(wrapped, Page)` too, unless you take care of it. Code that compares objects or checks classes can break.

### Order in real systems
A typical order from outside to inside: measure time, check login, limit the number of requests, cache, repeat on error, call. If the cache is outside the login check, a visitor can see a page that was stored for somebody else. This is a real security error, and not only a question of taste.

### The calls inside
If the object calls *its own* method, the call does not go through the wrapper. In Java Spring, this surprises many people: `@Transactional` has no effect on such an inner call.
## Problem
```python
def get(url):
    print("get", url)                     # logging
    if url in cache: return cache[url]    # caching
    for _ in range(3):                    # repeating
        ...                               # and somewhere in here: the real work
```

Four topics are mixed in one function. For the next function, you copy everything.
## Why
**Proxy** looks the same, but it *controls* access and often creates the object itself. **Adapter** changes the interface, a decorator keeps it. **Strategy** changes the *inside* of an object, a decorator its *outside*. **Chain of responsibility** may stop, a decorator normally always passes on.
## Pros and cons
+ Abilities can be combined freely
+ The original class is not touched
+ Each layer can be tested alone
- Many small objects, and long error messages with many levels
- The order can be wrong, and nobody warns you
- Taking a layer out of the middle is hard
## Worked example
Coffee costs 2.00. Milk adds 0.50, caramel adds 0.70. As layers: `Caramel(Milk(Coffee()))`. The call `price()` goes in: caramel asks milk, milk asks coffee. The answer comes out: 2.00, then 2.50, then 3.20. Double milk is simply `Milk(Milk(Coffee()))`: 3.00. With child classes, you would need "coffee with double milk" as its own class.
## Code
```python
class Page:
    loads = 0

    def get(self, url):
        Page.loads += 1                     # the slow work
        return f"text of {url}"


class Log:
    def __init__(self, inner):
        self.inner, self.lines = inner, []

    def get(self, url):
        self.lines.append(url)
        return self.inner.get(url)


class Cache:
    def __init__(self, inner):
        self.inner, self.known = inner, {}

    def get(self, url):
        if url not in self.known:
            self.known[url] = self.inner.get(url)
        return self.known[url]


outside = Log(Cache(Page()))
outside.get("news")
outside.get("news")
print(Page.loads, outside.lines)            # 1 ['news', 'news']

inside = Cache(Log(Page()))                 # the other order
inside.get("news")
inside.get("news")
print(inside.inner.lines)                   # ['news']
```
## Questions
? What is the decorator pattern?
An object is wrapped in another object with the same interface. The wrapper passes calls on and adds behavior before or after. Several wrappers can be combined.
? What is the difference between decorator and inheritance?
Inheritance fixes the abilities when the program is written, and needs a class for each combination. Decorators are put together while the program runs, one class for each ability.
## Critical thinking
? You have a cache, a login check and a time measurement. Which order do you choose, from outside to inside?
Time, login, cache. Time outside, because it should measure everything. Login before the cache, so that nobody sees stored pages without the right to do so.
? When is a decorator that repeats failed calls dangerous?
When the call is not safe to repeat, such as a payment. The first call may have worked, and only the answer was lost. Then the customer pays twice. Use an ID for each payment, so that the server recognizes a repetition.
## FAQ
? Is `@something` in Python the same pattern?
The same idea, applied to functions and classes when they are defined. The classic pattern wraps objects while the program runs.
? How many layers are too many?
When nobody can say the order by heart. Write it down in one place.
## Quiz
? `Cache(Log(Page()))`: the same page is asked twice. How many lines does the log write?
* 1
- 2
- 0
- 3
= The cache is outside and answers the second question itself.
? What must a decorator have in common with the thing inside?
* The same interface
- The same class
- The same data
- The same name
= Otherwise the caller would notice it, and layers could not be combined.
## Practice
### Try again on errors | Medium | A layer around a function
Write `retry(function, times)`. It returns a new function that calls the old one with the same arguments. If it raises an error, try again, up to `times` calls in total. If the last one also fails, raise its error.
@hint The result is a function that remembers another function.
@approach Define an inner function with `*args`. In a loop, call the original and return its result. Catch the error, and raise it only after the last try.
@cost At most `times` calls.
```python
def retry(function, times):
    def wrapped(*args):
        for left in range(times - 1, -1, -1):
            try:
                return function(*args)
            except Exception:
                if left == 0:
                    raise
    return wrapped
```
@followup Real systems wait between the tries, each time longer, plus a random part. Why random?
@checks
> calls = []
> def shaky(x):
>     calls.append(x)
>     if len(calls) < 3: raise OSError("try again")
>     return x * 2
retry(shaky, 5)(21) == 42
len(calls) == 3
> def fails(n):
>     count = []
>     def bad(): count.append(1); raise OSError("no")
>     try: retry(bad, n)()
>     except OSError: return len(count)
fails(4) == 4

=== facade
title: Facade: one simple door
short: Facade
kind: Pattern
aka: simple front
summary: One object offers a few simple calls and hides a complicated group of classes behind it.
use: A common task needs many steps in many classes; You want a clear border around a part of the system; An old, complicated system needs a clean front
avoid: The part is already simple; The facade becomes the place where everything lands
remember: One call for the common task; It hides, but it does not forbid the way inside; It coordinates and contains no business rules
words: Subsystem = The group of classes behind the facade; Entry point = The one place where others come in; Boilerplate = Lines that you must repeat each time
like: You want to go on **holiday** and call a travel agent: "A week in Rome in May, please." Behind this one sentence are a flight, a hotel, a transfer and an insurance, each with its own office, its own language and its own rules. The agent knows the order: first the flight, then the hotel for the same days. You get one envelope. If you want, you can still call the hotel yourself. The agent makes it **simpler, but not impossible**.
real: **`requests.get(url)` in Python.** Behind this one line, somebody looks up the address, opens a connection, checks a certificate, sends lines of text, follows redirects, decompresses the answer and finds out the character set. For almost all cases one line is enough. For special cases you can go deeper and create a session yourself. That is why this library is so popular: not because it can do more, but because it is a good front.
## What is it?
A part of your program consists of many classes. For a normal task, you must call five of them in the right order. A facade is **one** object with **one** call for this task.

### See the difference
@ .screen .→ *amp *lamp *film *sound *curtain :: Without a facade: everybody who wants to show a film must know five devices and their order.
@ .screen .→ +watch(film) .→ amp lamp film sound curtain :: With a facade: one call. The order is written in one place.

### Is the inside now closed?
No. A technician can still use the amplifier directly. The facade is an offer for the 95 percent of simple cases.

### What does it not do?
It contains no rules of its own. It knows **who** must be called **in which order**. If it begins to calculate prices, it is on its way to becoming a class that does everything.
## Flow
You, HomeCinema, Lamp, Sound, Player
You > HomeCinema: watch("Alien") :: One simple wish.
HomeCinema > Lamp: dim(10) :: The facade knows the steps. First the light.
HomeCinema > Sound: on() :: Then the sound.
HomeCinema > Sound: volume(7) :: With a sensible volume.
HomeCinema > Player: play("Alien") :: The film starts last.
HomeCinema -> You: "Enjoy" :: You did not need to know any of the devices.
## Concept
### Facade in different sizes
| Size | Facade |
|---|---|
| Class | `HomeCinema` in front of five devices |
| Module | The few public functions of a package |
| Service | An API gateway in front of 20 services |
| Old system | A clean front, behind which it is replaced step by step |

### It is also a border
If all others use only the facade, you can rebuild everything behind it. This is why it lowers the coupling in the whole system.
## Under the hood
### The strangler
You must replace an old system without stopping it. Put a facade in front. At first it passes everything to the old system. Then you build one function anew, and the facade sends this one to the new code. After months, nothing goes to the old system any more, and you can switch it off. Martin Fowler calls this the *strangler fig*, after a plant that grows around a tree.

### The danger of a gateway
A facade for a whole company is a single point: if it fails, everything fails. If all teams must change it, everybody waits for everybody. So it should only pass on, and not know any business rules.
## Problem
```python
amp.on(); amp.volume(7)
lamp.dim(10)
player.connect(amp); player.play(film)      # wrong order: no sound
```

These lines are in 12 places. In two of them, the order is wrong.
## Why
**Adapter** makes something fit an existing interface. **Facade** invents a simpler one. **Mediator** also stands in the middle, but the objects *know* it and talk through it. The classes behind a facade do not know that it exists.
## Pros and cons
+ The common task is one line
+ The order of steps is in one place
+ The inside can be changed
- Can become a class that does everything
- Hides options that somebody needs one day
- One more layer to maintain
## Worked example
Sending an invoice needs: load the order, calculate the tax, create a PDF, store it, send a mail. The controller for the website contains these five calls, and so does the nightly job. Create `Invoices.send(order_id)`. Both places now have one line. Next month, a sixth step comes: tell the bookkeeping. One place changes. The tax rule itself stays in `TaxRule`. The facade only calls it.
## Code
```python
class Lamp:
    def dim(self, percent):
        return f"lamp {percent}%"


class Sound:
    def on(self, volume):
        return f"sound {volume}"


class Player:
    def play(self, film):
        return f"play {film}"


class HomeCinema:                           # the facade: only the order of the steps
    def __init__(self, lamp, sound, player):
        self.lamp, self.sound, self.player = lamp, sound, player

    def watch(self, film):
        return [self.lamp.dim(10), self.sound.on(7), self.player.play(film)]

    def stop(self):
        return [self.sound.on(0), self.lamp.dim(100)]


cinema = HomeCinema(Lamp(), Sound(), Player())
print(cinema.watch("Alien"))                # ['lamp 10%', 'sound 7', 'play Alien']
print(cinema.stop())                        # ['sound 0', 'lamp 100%']
```
## Questions
? What is a facade?
A class with a small, simple interface in front of a complicated group of classes. It makes the common task easy and hides the order of the steps.
? What is the difference between facade and mediator?
A facade works in one direction: outside calls inside, and the inside does not know it. A mediator connects equal partners that all know it and talk through it.
## Critical thinking
? The facade has 60 methods. What do you do?
It serves several kinds of callers. Cut it into several facades by topic, for example "orders" and "reports". One simple door for each kind of guest.
? Should other teams be allowed to go around the facade?
Within one team, yes, for special cases. Between teams, no: each way around makes the inside impossible to change. If somebody needs more, extend the facade.
## FAQ
? Is every helper function a facade?
If it hides several parts and their order behind one call: yes, a small one.
? Does a facade make things slower?
Hardly. A remote facade can even be faster: one call over the network instead of five.
## Quiz
? What does a facade contain?
* The order in which other classes are called
- The business rules
- All data
- The user interface
= It coordinates, and the work stays in the classes behind it.
? How does a facade help when an old system is replaced?
* It can send single functions to the new system, one by one
- It copies all data
- It makes the old system faster
- It deletes old code
= The callers notice nothing.

=== flyweight
title: Flyweight: share what is equal
short: Flyweight
kind: Pattern
aka: shared objects, interning
summary: Many objects share one copy of their common, unchangeable part to save memory.
use: A very large number of similar objects fills the memory; Most of their data is equal, and never changes
avoid: Some thousand objects: the memory does not matter; The shared part must be changed for one of them
remember: Separate: what is equal for all, and what is special for each; The shared part must be unchangeable; Measure the memory first
words: Intrinsic state = The part that is equal and shared; Extrinsic state = The part that is different for each one; Interning = Keeping only one copy of equal values
like: A **theater** has 500 seats. Each visitor needs to know the plan of the building. Nobody prints it on 500 tickets. It hangs **once** on the wall, and all look at the same one. On the ticket is only what is different: row 7, seat 12. This works because the plan does not change. If a visitor could draw on it, all 500 would see the drawing.
real: **Every letter that you read here.** The shape of the letter "e" in this font is a drawing with many curves. A page contains hundreds of "e"s. The browser stores the drawing once, and for each place only the position. Python does something similar with small numbers: in the usual version, small whole numbers from -5 up to 256 exist once (in the newest versions up to 1,024), and every variable with the value 7 points to the same object. Java does this for `Integer` from -128 to 127.
## What is it?
A game shows a forest with one million trees. Each tree has a picture, a color and a shape: 1 MB. Together, that is 1 TB. No computer has so much memory. But there are only **five kinds** of trees.

### See the cut
@ .tree~1 *oak~1~MB x~10 y~20 | .tree~2 *oak~1~MB x~55 y~18 | .tree~3 *oak~1~MB x~70 y~91 :: Each tree carries its own copy of the same picture.
@ .kinds +OAK~1~MB | .tree~1 .→OAK x~10 y~20 | .tree~2 .→OAK x~55 y~18 | .tree~3 .→OAK x~70 y~91 :: The picture exists once. Each tree has only an arrow and its position: some bytes.

### The question that decides
For each field, ask: **is it equal for all oaks?** The picture: yes, share it. The position: no, keep it in the tree. The *age*? It is different, so it belongs to the tree.

### The one rule
Shared parts must **never change**. If you color the shared oak red, one million oaks turn red.
## Flow
Forest, Kinds, Oak, Tree
Forest > Kinds: get("oak") :: The first oak is needed.
Kinds > Oak: load the picture :: It does not exist yet, so the large object is created once.
Kinds -> Forest: oak :: The table remembers it.
Forest > Tree: Tree(oak, 10, 20) :: The tree holds an arrow and two numbers.
Forest > Kinds: get("oak") :: The second oak is needed.
Kinds -> Forest: the same oak :: No picture is loaded.
Tree > Oak: draw(10, 20) :: For drawing, the tree gives its position to the shared part.
## Concept
### The two parts
| Part | Example | Where is it? |
|---|---|---|
| Equal ("intrinsic") | Picture, shape, name of the kind | Once, in the shared object |
| Different ("extrinsic") | Position, age | In each small object, or in a table |

### The factory with a memory
Nobody may create the shared objects directly. Otherwise there are two oaks again. A table gives them out: "is it there? If not, create it".
## Under the hood
### The numbers
One million trees with 1 MB each are 1 TB. With sharing: 5 kinds x 1 MB, plus one million x about 24 bytes for an arrow and two numbers. That is 5 MB + 24 MB = 29 MB.

### Even the small objects can disappear
One million small objects also cost something. In Python, an object needs far more than 24 bytes. Large systems store the positions in plain arrays: one array for x, one for y and one for the number of the kind. This is much better for the processor's cache.

### Who throws the shared parts away?
The table keeps them for ever. With user names or addresses, it can grow without end. Use weak references (`weakref.WeakValueDictionary`), or a limit.
## Problem
```python
class Tree:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.picture = load("oak.png")     # 1 MB, a million times
```
## Why
**Singleton**: one object of a class. **Flyweight**: one object for each *value*. **Prototype** copies the example, a flyweight shares it. **Object pool** also uses objects again, but one after the other, and they may change.
## Pros and cons
+ Saves enormous amounts of memory
+ Less loading time
+ Equal parts can be compared by address
- The code is harder to read
- The shared part must not change
- Access costs one more jump
## Worked example
A text editor has a document with 100,000 letters. Each letter has a font, a size and a color, about 100 bytes together: 10 MB. But there are only 8 different styles in the document. Store the 8 styles once, and for each letter one byte with the number of its style: 100 KB. When the user makes a word bold, the style is **not** changed. The letters get another number.
## Code
```python
class Kind:                                 # the large, shared part. Never changed
    created = 0

    def __init__(self, name):
        Kind.created += 1
        self.name, self.picture = name, bytes(100_000)


class Kinds:                                # gives out each kind only once
    def __init__(self):
        self._known = {}

    def get(self, name):
        if name not in self._known:
            self._known[name] = Kind(name)
        return self._known[name]


class Tree:
    __slots__ = ("kind", "x", "y")          # small: an arrow and two numbers

    def __init__(self, kind, x, y):
        self.kind, self.x, self.y = kind, x, y


kinds = Kinds()
forest = [Tree(kinds.get("oak" if i % 2 else "pine"), i, i) for i in range(10_000)]
print(len(forest), Kind.created)            # 10000 2
print(forest[1].kind is forest[3].kind)     # True
```
## Questions
? What is the flyweight pattern?
Many objects share their equal, unchangeable part. Each one keeps only what is different. A factory makes sure that each shared part exists only once.
? Why must the shared part be unchangeable?
Because all objects see the same copy. A change for one would be a change for all.
## Critical thinking
? How do you find out if it is worth it?
Measure: how many objects are there, how large are they, and how many *different* values exist? With 10 million objects and 9 million different values, you save almost nothing and pay for the table.
? In Python, two variables with the value 7 are the same object: `a is b` is true. For 7,000,000 it can be false. What do you learn from it?
Small numbers are shared, large ones are not always. This is a detail of the implementation. So compare values with `==`, and never with `is`.
## FAQ
? Is a cache the same?
Similar, but a cache saves *time* and may forget things. A flyweight saves *memory*, and the shared part lives as long as somebody uses it.
? Do databases do this?
Yes. A column with a few different values, such as countries, is often stored as a list of values plus small numbers. This is called dictionary encoding.
## Quiz
? One million trees, five kinds. How many pictures are in memory?
* 5
- 1,000,000
- 1
- 200,000
= One for each kind.
? Which field does not belong into the shared part of a tree?
* Its position
- The picture of the kind
- The name of the kind
- The shape of the leaf
= It is different for each tree.

=== proxy
title: Proxy: somebody stands in for it
short: Proxy
kind: Pattern
aka: stand-in, surrogate
summary: An object with the same interface stands in front of the real one and controls access to it.
use: The real object is expensive and perhaps never needed; Access must be checked; The real object lives on another computer
avoid: You only want to add abilities: that is a decorator; Hiding slow network calls so well that nobody notices them
remember: Same calls, but it decides if and when they arrive; Four kinds: lazy, protecting, remote, remembering; A hidden network call is still a network call
words: Real subject = The object that does the work; Lazy loading = Creating or loading only at the first use; Stub = A local object that sends calls to another computer
like: A **bank card** stands for the money in your account. You can pay with it as with cash. But the card is not the money. It *controls* the way to it: it asks for the PIN, checks the limit, and contacts the bank only when it is needed. For the shop, both are the same: "it was paid". And if somebody steals the card, you block the card, and not the account.
real: **Database tools load only when you look.** You load an order with a tool such as Hibernate or Django. The field `order.customer` looks like a customer, but it is only a stand-in. When you read the name, it quickly sends a query. This is practical, and it is the source of the famous "N + 1 problem": you show 100 orders with their customers, and secretly 101 queries are sent instead of one or two.
## What is it?
A proxy looks from the outside exactly like the real object. But it stands **in front of it**, and it decides: may this call go through? Is it needed at all? Do I already know the answer?

### See the lazy version
@ .you .→ !proxy .· .real~picture *not~loaded :: You have an album with 500 pictures. For each one, there is only a small stand-in.
@ .you .→ size? .→ !proxy .→ +800~x~600 :: It can answer simple questions itself.
@ .you .→ draw! .→ !proxy .→ *load .→ +real~picture :: Only when you really want to see it, the large file is loaded. Pictures that you never look at are never loaded.

### Four reasons for a stand-in
- **Lazy:** create the expensive thing only when it is needed.
- **Protecting:** check first if this caller is allowed.
- **Remote:** the real object is on another computer.
- **Remembering:** give a known answer again.
## Flow
Album, Proxy, File, Picture
Album > Proxy: size() :: The album needs only the size for the layout.
Proxy -> Album: 800 x 600 :: The stand-in knows it. No file is opened.
Album > Proxy: draw() :: The user scrolls to this picture.
Proxy > File: load() :: Now it is needed. The large file is read.
File -> Proxy: 5 MB :: This takes some time.
Proxy > Picture: draw() :: The real picture does the work.
Album > Proxy: draw() :: The user scrolls back.
Proxy > Picture: draw() :: It is already loaded. No file is read.
## Concept
### How is it different from a decorator?
The structure is the same: a wrapper with equal calls. The **purpose** differs.

| Question | Decorator | Proxy |
|---|---|---|
| Why? | Add an ability | Control access |
| Who creates the inner object? | The caller passes it in | Often the proxy itself, perhaps later |
| Can the call be refused? | Normally not | Yes, that is its job |
| Several around each other? | Typical | Rare |

### In large systems
A *reverse proxy* such as nginx stands in front of the web servers: it checks, distributes and remembers. A *sidecar* in a service network does the same for each service. It is the same idea, on the level of computers.
## Under the hood
### The lie of the remote object
A remote proxy makes a call over the network look like a normal call. But a normal call needs nanoseconds and never gets lost. A network call needs milliseconds, can fail, and can be done **twice**. If the interface hides this, somebody will call it in a loop. Make it visible: one call for a hundred items, a time limit, and an error that the caller must handle.

### N + 1
100 orders, and for each one the proxy loads the customer: 1 + 100 queries of 2 ms are 202 ms. With one query for all customers, it is 4 ms. Tools can do this if you say so in advance: `select_related` in Django, `JOIN FETCH` in Hibernate.

### Two threads
A lazy proxy has the same problem as a singleton: two threads can load at the same time. It needs a lock.
## Problem
```python
album = [Picture(name) for name in names]     # loads 500 files x 5 MB = 2.5 GB
album[0].draw()                               # but the user sees only the first one
```
## Why
**Decorator** adds, **proxy** controls, **adapter** translates, **facade** simplifies. If the caller must *not notice* that something is missing, forbidden or far away, it is a proxy.
## Pros and cons
+ Expensive things are created only when needed
+ Rights are checked in one place
+ The caller does not change
- A harmless line can suddenly be slow
- Errors appear in unexpected places
- One more layer when searching for errors
## Worked example
A class `Documents` has `read(name)` and `delete(name)`. Now guests may read, but only admins may delete. Do not write the check into `Documents`: the nightly cleaning job needs no check. Write `GuardedDocuments` with the same two calls and the current user. `read` is passed on. `delete` first checks the role. The website gets the guarded version, and the job gets the real one.
## Code
```python
class Picture:                              # the real, expensive object
    loaded = 0

    def __init__(self, name):
        Picture.loaded += 1                 # stands for reading 5 MB
        self.name = name

    def draw(self):
        return f"drawing {self.name}"


class LazyPicture:                          # the same call, but it waits
    def __init__(self, name):
        self.name, self._real = name, None

    def draw(self):
        if self._real is None:
            self._real = Picture(self.name)
        return self._real.draw()


class Guard:                                # another proxy: checks who is asking
    def __init__(self, real, user):
        self._real, self._user = real, user

    def draw(self):
        return self._real.draw() if self._user == "ana" else "not allowed"


album = [LazyPicture(f"p{i}") for i in range(500)]
print(Picture.loaded)                       # 0
print(album[0].draw(), album[0].draw(), Picture.loaded)  # drawing p0 drawing p0 1
print(Guard(album[1], "ben").draw(), Picture.loaded)     # not allowed 1
```
## Questions
? What is a proxy, and which kinds do you know?
A stand-in with the same interface as the real object, which controls access. Kinds: lazy (creates later), protecting (checks rights), remote (hides the network) and remembering (caches).
? How do proxy and decorator differ?
In purpose. A decorator adds behavior to an object that it receives. A proxy controls access, may refuse the call, and often manages the life of the real object.
## Critical thinking
? A page with 50 products needs 51 queries. What happened, and how do you prevent it?
A lazy proxy loads a detail for each product. Load the details together with the products. And add a test that counts the queries, so that it does not come back.
? Would you hide a remote service behind an interface that looks local?
Behind an interface, yes. But it must show what it is: time limits, errors, calls for many items at once. Otherwise people use it as if it were free.
## FAQ
? Is a VPN or a web proxy the same thing?
The idea is: something stands in the middle and makes requests for you. The pattern is this idea within a program.
? How do frameworks create proxies?
Automatically: they build a class with the same methods while the program runs. Python does it with `__getattr__`, Java with `java.lang.reflect.Proxy`.
## Quiz
? An album shows sizes and never draws. How many pictures does a lazy proxy load?
* None
- All
- One
- Half
= The real object is created only at the first real use.
? 100 orders, and each loads its customer separately. How many queries?
* 101
- 100
- 2
- 1
= One for the orders and one for each customer.
## Practice
### Load only when needed | Easy | Lazy proxy
Write a class `Lazy(create)`. `create` is a function without arguments. `get()` returns its result, but calls `create` only once, and only when `get()` is called for the first time. The result can also be `None`.
@hint How do you distinguish "not loaded yet" from "loaded, and the result is None"?
@approach Keep a flag `loaded`. At the first `get()`, call the function, store the result and set the flag.
@cost One call of `create`, then O(1).
```python
class Lazy:
    def __init__(self, create):
        self._create, self._loaded, self._value = create, False, None

    def get(self):
        if not self._loaded:
            self._value = self._create()
            self._loaded = True
        return self._value
```
@followup What happens if two threads call `get()` at the same time? What if `create` raises an error?
@checks
> calls = []
> def make(): calls.append(1); return None
> x = Lazy(make)
len(calls) == 0
x.get() == None
x.get() == None
len(calls) == 1
