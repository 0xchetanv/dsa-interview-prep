=== sdn
title: Software-defined networking: one brain, many hands
short: SDN
kind: Concept
aka: control plane, data plane, controller
summary: The deciding part of the network is moved into software, and the devices only forward.
use: Large networks that change often; Clouds where customers create networks by API
avoid: A small stable network where manual setup is simpler
remember: Data plane forwards, control plane decides, management plane configures; A controller writes rules into devices; The devices keep forwarding if the controller is briefly gone
words: Data plane = The part that moves packets; Control plane = The part that decides where they go; Controller = Software that programs all devices; Northbound API = What applications use to ask the controller; Southbound API = What the controller uses to program devices
like: **Traffic lights in a city.** In the old way, every light decides alone from what it sees at its own crossing. With a control centre, one room sees the whole city and sends each light its program. The lights still switch by themselves second by second; the centre only changes the plan.
real: **Every public cloud.** When you create a virtual network, no engineer types commands into a switch. A control plane takes your API call and programs the software on thousands of hosts. Google described using SDN on its private backbone between data centres (the B4 paper, 2013) to run links much fuller than usual.
## What is it?
A classic router does two jobs in one box: it **decides** routes and it **forwards** packets. SDN separates them. A central **controller** sees the whole network and installs rules. Switches just apply them.

### See the split
@ !apps .→ !controller | +switch +switch +switch :: Apps tell the controller what they want. The controller programs the switches.

### See the difference
@ classic: each~box~decides | SDN: one~view~decides :: With one view, a rule can be changed everywhere at once.
## Flow
Admin, Controller, Switch1, Switch2
Admin > Controller: allow A to reach B :: The request is about intent, not about ports.
Controller > Controller: compute path :: It knows the whole map of the network.
Controller > Switch1: install rule :: Match the packet and send it out of port 2.
Controller > Switch2: install rule :: The next device on the path gets its own rule.
Switch1 > Switch2: forward packets :: Data flows without asking the controller.
## Concept
### Three planes
| Plane | Does | Example |
|---|---|---|
| Data | Forwards packets | Switch hardware, a virtual switch |
| Control | Chooses paths and rules | Controller, routing protocols |
| Management | Configures and watches | APIs, dashboards, logs |

### The important APIs
The **northbound** API lets programs ask for things. The **southbound** API sends rules to devices: OpenFlow, gRPC-based P4Runtime, or a vendor's own protocol. NETCONF and gNMI are often used for configuration and monitoring.
## Under the hood
### The controller must not be one point of failure
Production controllers run as a **group** that agrees on state (for example with Raft). Devices keep their current rules if the controller cannot be reached, so existing traffic continues. New changes wait.

### Reactive or proactive
**Reactive:** the switch asks the controller when it meets an unknown packet. It is flexible but slow and easy to flood. **Proactive:** rules are installed before traffic arrives. Real systems are mostly proactive.
## Problem
In a large network, each device was configured by hand. Changes were slow, mistakes were common, and devices could disagree.
## Why
One view of the whole network allows automation, consistent security rules and better use of links.
## Pros and cons
+ Changes by software, in seconds
+ Global decisions, not only local ones
- The controller is critical and must be protected
- A bad rule is spread everywhere quickly
## Worked example
You want guests to reach only the internet. Classic way: log in to 40 switches and write rules on each. SDN way: state one rule, "guest group to internal: deny", and the controller turns it into entries on every device where a guest can appear. Removing it is one action too.
## Code
```python
class Switch:
    def __init__(self):
        self.rules = {}

    def forward(self, destination):
        return self.rules.get(destination, "drop")


def controller(path, destination, switches):
    for name, port in path:                          # program every device on the path
        switches[name].rules[destination] = port


switches = {"s1": Switch(), "s2": Switch()}
controller([("s1", "port2"), ("s2", "port7")], "B", switches)
print(switches["s1"].forward("B"))                   # port2
print(switches["s2"].forward("B"))                   # port7
print(switches["s2"].forward("C"))                   # drop
```
## Questions
? What is the difference between the control plane and the data plane?
The control plane decides where packets should go. The data plane forwards them according to those decisions.
? What happens if the SDN controller fails?
Devices keep forwarding with their installed rules. New changes and new flows that need the controller wait or fail.
## Critical thinking
? How do you roll out a new network rule safely across 1,000 hosts?
Check it against a model, apply it to a few hosts first, watch, then continue, with an automatic way back.
? Is SDN only for hardware switches?
No. In clouds, most SDN lives in software switches inside the servers.
## FAQ
? Is SDN the same as network automation?
Automation can drive old devices by scripts. SDN changes the design: a separate control plane.
? Did SDN replace BGP and OSPF?
No. Many networks mix classic routing with controllers.
## Quiz
? What does the data plane do?
* Forwards packets
- Chooses policy
- Stores backups
- Writes logs
= Decisions come from the control plane.
? Why run several controllers?
* So that one failure does not stop control
- To make packets bigger
- To remove switches
- To avoid rules
= The controller is critical.

=== openflow
title: Flow tables: match and act
short: Flow tables
kind: Protocol
aka: OpenFlow, match-action, Open vSwitch, P4, eBPF
summary: A programmable switch holds rules of the form "if the packet matches this, do that".
use: Understanding how SDN and cloud virtual switches work
avoid: Writing flow rules by hand in production
remember: Match on header fields, then act; The highest priority match wins; No match means the default action
words: Flow = Packets that share the same header values; Match field = A header value to compare; Action = Forward, drop, change or count; Priority = Which rule wins when several match
like: A **mail room with a rule list**: "Letters from the bank: give to accounting. Letters marked urgent: give to the boss first. Everything else: shelf." The clerk reads the labels, finds the highest rule that fits, and does what it says.
real: **Open vSwitch** is a widely used software switch in virtualisation platforms and follows this match-action model. The 2008 OpenFlow paper made the idea popular so that researchers could test new routing ideas on real campus switches without access to vendor code.
## What is it?
A **flow table** is a list of rules. Each rule has a priority, **match** fields (such as source address, destination, port), an **action** and counters. A packet is compared with the rules, and the best one is applied.

### See a rule list
@ !100 port~22 drop | !50 to~10.0.0.5 port~3 | !0 any ask :: The highest priority match is used.

### See the counters
@ .rule .→ +packets +bytes :: Each match is counted, which helps to watch traffic.
## Flow
Packet, Switch, Controller, Host
Packet > Switch: header arrives :: The switch reads the fields.
Switch > Switch: find best match :: No rule for this flow yet.
Switch > Controller: unknown packet :: This is the table-miss rule.
Controller -> Switch: add rule :: The controller installs a rule for this flow.
Switch > Host: forward packet :: Later packets of the flow match and do not ask.
## Concept
### Beyond OpenFlow
OpenFlow offers a fixed set of fields. **P4** lets you program which headers a chip understands. **eBPF** runs safe small programs inside the Linux kernel and is used for fast filtering and load balancing, for example by the Cilium project for Kubernetes.

### A cloud example
A virtual switch on each server holds rules for every virtual machine on it: its security rules, routes and encapsulation. The first packet of a flow may take a slow path; later ones use a cached fast path.
## Under the hood
### Table size
Fast hardware tables are small and expensive. A rule for every connection would not fit, so rules use wildcards, and several tables form a pipeline.

### Speed
Modern servers often move this work to a network card (SmartNIC or DPU), so that the server CPU is left for your program.
## Problem
Fixed devices can do only what their maker built in.
## Why
A match-action table is a simple, general machine: firewall, router and load balancer are just different rules.
## Pros and cons
+ One model for many functions
+ Counters give visibility
- Limited table space
- Rules can conflict in surprising ways
## Worked example
Rules: priority 100, "TCP port 22: drop". Priority 50, "destination 10.0.0.5: port 3". A packet to 10.0.0.5 port 22 matches both. The priority 100 rule wins, so it is dropped. A web packet to 10.0.0.5 goes to port 3.
## Code
```python
rules = [(100, {"dport": 22}, "drop"), (50, {"dst": "10.0.0.5"}, "port3")]


def apply(packet, default="controller"):
    matches = [(p, a) for p, m, a in rules if all(packet.get(k) == v for k, v in m.items())]
    return max(matches)[1] if matches else default


print(apply({"dst": "10.0.0.5", "dport": 22}))       # drop
print(apply({"dst": "10.0.0.5", "dport": 443}))      # port3
print(apply({"dst": "10.0.0.9", "dport": 443}))      # controller
```
## Questions
? What are the parts of a flow rule?
Match fields, priority, actions and counters.
? What is a table miss?
No rule matches. The switch uses the default rule, which often drops or sends to the controller.
## Critical thinking
? Why not send the first packet of every flow to the controller?
It adds delay and lets a flood of new flows overload the controller.
? Two rules have the same priority and overlap. What happens?
It is not defined well, so avoid it by design.
## FAQ
? Is OpenFlow still widely used?
Its ideas are everywhere, but many large systems use their own protocols.
? Is eBPF part of SDN?
It is often used to build the data plane in software.
## Quiz
? Which rule applies when two match?
* The one with the higher priority
- The newest
- The longest name
- Both
= Priority decides.
? What happens on a table miss?
* The default action runs
- The switch stops
- All rules run
- The packet is copied
= It is often "drop" or "ask the controller".

=== overlay
title: Overlay networks: a network on a network
short: Overlays and VXLAN
kind: Concept
aka: VXLAN, Geneve, tunnels, virtual network
summary: Virtual machines send their own packets, which travel wrapped inside packets of the real network.
use: Many tenants share one data centre; Containers need addresses that move with them
avoid: Adding tunnels when plain routing does the job
remember: Outer header moves between hosts, inner header belongs to the tenant; A 24-bit ID gives about 16 million networks; Extra headers reduce usable MTU
words: Underlay = The real physical network; Overlay = The virtual network on top; VNI = The number that names one virtual network; VTEP = The point that wraps and unwraps packets
like: **Sealed envelopes inside a courier bag.** Two companies in one building use the same room numbers. The courier carries each company's letters in its own marked bag between floors. Inside, the letter keeps its own room number, and two companies may both have a "room 5".
real: **Cloud virtual networks and Kubernetes.** Thousands of customers can use `10.0.0.0/16` at the same time without conflict, because each packet carries the ID of its virtual network. VXLAN (RFC 7348) was designed to get past the limit of about 4,000 VLANs in large data centres.
## What is it?
An **overlay** wraps the tenant's frame inside a new packet. The outer packet goes from one host to another over the **underlay**. At the far end it is unwrapped and delivered.

### See the wrapping
@ !outer: hostA→hostB | +VNI~5001 | *inner: VM1→VM2 :: The underlay only looks at the outer part.

### See two tenants
@ tenant~red VNI~1: 10.0.0.5 | tenant~blue VNI~2: 10.0.0.5 :: The same address can exist twice.
## Flow
VM1, HostA, HostB, VM2
VM1 > HostA: frame for VM2 :: VM1 thinks VM2 is on the same network.
HostA > HostA: look up VM2's host :: A table (filled by the control plane) says it is on HostB.
HostA > HostB: VXLAN packet, VNI 5001 :: The frame travels inside a UDP packet.
HostB > HostB: check VNI, unwrap :: Only machines of network 5001 receive it.
HostB > VM2: original frame :: VM2 sees a normal frame.
## Concept
### Sizes and names
VLAN IDs are 12 bits (about 4,000 networks). A VXLAN network ID is 24 bits (about 16 million). **Geneve** is a newer format that can carry extra options.

### Who fills the tables?
Either the switches learn by flooding, or a control plane tells every host where each virtual machine is (for example BGP EVPN, or a cloud's own controller).
## Under the hood
### The MTU cost
VXLAN over IPv4 adds 50 bytes. With an underlay MTU of 1500, the inner MTU must be about 1450. Data centres often raise the underlay MTU to 9000 ("jumbo frames").

### Offload
Wrapping every packet costs CPU time, so network cards do it in hardware.
## Problem
VLANs ran out of numbers, and moving a virtual machine to another rack needed changes in physical switches.
## Why
The physical network stays simple and routed, while virtual networks are created by software in seconds.
## Pros and cons
+ Many isolated networks
+ VMs can move without physical changes
- Extra header and CPU cost
- Harder to trace: two layers to look at
## Worked example
A container cluster shows that pings work but large file transfers stall. Underlay MTU is 1500 and the pod MTU is also 1500. Each full packet becomes 1550 bytes and is dropped. Set the pod MTU to 1450 and the transfers work.
## Code
```python
def wrap(frame, vni, source, target):
    return {"outer": (source, target), "vni": vni, "inner": frame}


def deliver(packet, machines):
    return [m for m, (vni, address) in machines.items()
            if vni == packet["vni"] and address == packet["inner"]["to"]]


machines = {"red-vm": (1, "10.0.0.5"), "blue-vm": (2, "10.0.0.5")}
packet = wrap({"to": "10.0.0.5"}, 2, "hostA", "hostB")
print(deliver(packet, machines))                  # ['blue-vm']
print(1500 - 50, "bytes left for the inner frame")  # 1450 bytes left for the inner frame
```
## Questions
? What is an overlay network?
A virtual network carried inside packets of a physical one.
? Why VXLAN instead of VLAN?
Many more networks (24-bit ID) and it works across routed networks.
## Critical thinking
? Is an overlay encrypted?
Not by itself. Add IPsec, WireGuard or TLS if the underlay is not trusted.
? Do cloud virtual networks use exactly VXLAN?
Providers use their own encapsulation inside. The idea is the same, but you cannot see it.
## FAQ
? Where is the packet unwrapped?
In the virtual switch or network card of the target host.
? Can the underlay see my data?
It can see it unless encrypted.
## Quiz
? What tells which virtual network a packet belongs to?
* The network ID (VNI)
- The TTL
- The port of the VM
- The DNS name
= It is in the added header.
? What problem can the extra header cause?
* Packets larger than the MTU
- Wrong passwords
- Slow DNS
- Lost names
= Reduce the inner MTU or enlarge the underlay.

=== nfv
title: Network functions in software
short: NFV
kind: Concept
aka: network functions virtualisation, virtual appliance, service chaining
summary: Firewalls, routers and balancers run as software on normal servers instead of special boxes.
use: Telecom networks; Clouds, where you cannot install hardware
avoid: When a task needs the speed of dedicated chips
remember: The function is software, the server is ordinary; Functions can be chained; Scale by adding instances
words: Appliance = A box built for one task; VNF = A network function running as software; Service chain = Traffic passed through several functions in order; Scale out = Add more copies
like: A phone that replaced a **camera, map, torch and calculator**. Each is now an app on one general device. You add an app instead of buying a box, and you can remove it just as easily.
real: **Telecom operators** pushed this idea: a group published the first NFV white paper in 2012, and ETSI took up the work. In the cloud, a "virtual firewall appliance" from a vendor that runs on a virtual machine is the same idea.
## What is it?
Instead of buying a hardware firewall, you run a **firewall program** on a server or virtual machine. SDN then steers traffic through it.

### See a chain
@ .traffic .→ !firewall .→ !intrusion~check .→ !balancer .→ +app :: Each step is software and can be replaced.
## Flow
Client, Firewall, Inspector, App
Client > Firewall: request :: The network steers the packet into the chain.
Firewall > Inspector: allowed traffic :: Rules passed.
Inspector > App: clean traffic :: No attack pattern found.
App -> Inspector: answer :: The answer goes back.
Inspector -> Client: answer :: Both directions usually pass the same functions.
## Concept
### NFV and SDN
They are separate ideas that work well together. **NFV** changes *what runs* a function (software instead of a box). **SDN** changes *who controls the paths* (a central controller).

### Cloud shape
Managed services (cloud firewall, load balancer) are network functions that the provider runs for you.
## Under the hood
### Speed
General CPUs are slower than chips at moving packets. Tools such as DPDK skip parts of the kernel, and SmartNICs take work off the CPU.

### State
A firewall remembers connections. When you add instances, both directions of a connection must reach the same one, or the state must be shared.
## Problem
Special hardware takes weeks to buy and install and cannot grow with traffic in minutes.
## Why
Software functions can be created, copied, updated and removed by automation.
## Pros and cons
+ Fast to deploy and to scale
+ Ordinary hardware
- Less raw speed per unit
- State and symmetric paths need care
## Worked example
A shop expects a sale. Before: buy a bigger firewall. Now: add two virtual firewall instances behind a balancer that keeps each connection on one instance, and remove them after the sale.
## Code
```python
def firewall(p):
    return p if p["port"] in (80, 443) else None


def inspector(p):
    return None if "DROP TABLE" in p["body"] else p


def chain(packet, functions=(firewall, inspector)):
    for f in functions:
        packet = f(packet)
        if packet is None:
            return f"blocked by {f.__name__}"
    return "reaches app"


print(chain({"port": 443, "body": "hello"}))          # reaches app
print(chain({"port": 22, "body": "hello"}))           # blocked by firewall
print(chain({"port": 443, "body": "DROP TABLE x"}))   # blocked by inspector
```
## Questions
? What is NFV?
Running network functions as software on standard servers.
? How is NFV different from SDN?
NFV is about where functions run. SDN is about separating control from forwarding.
## Critical thinking
? Why must both directions pass the same firewall instance?
It holds the connection state. The other one would see an unknown answer and drop it.
? When would you still buy hardware?
Very high, steady traffic where chips are cheaper per gigabit.
## FAQ
? Is a container network function possible?
Yes, often called a CNF.
? Is a managed cloud firewall NFV?
It is the same idea, operated by the provider.
## Quiz
? What does NFV replace?
* Special hardware boxes with software
- Cables with radio
- DNS with names
- Disks with memory
= Functions run on ordinary servers.
? What is a service chain?
* Traffic passed through several functions in order
- A list of passwords
- A backup plan
- A DNS zone
= Each function does one step.

=== servicemesh
title: Service mesh: networking between services
short: Service mesh
kind: Concept
aka: sidecar, Istio, Linkerd, Envoy, mTLS
summary: A helper next to each service handles encryption, retries and tracing, controlled from one place.
use: Many services that need the same security and traffic rules
avoid: A few services: the mesh costs more than it gives
remember: Sidecar = data plane, mesh controller = control plane; mTLS between services; Retries can multiply load
words: Sidecar = A helper process next to the service; Proxy = Something that passes on your requests; Traffic splitting = Send part of the requests to a new version; Observability = Seeing what the system does
like: Giving every worker a **personal assistant**. The assistant checks the identity of callers, repeats a call that did not connect, and writes down what happened. The worker only does the work. A head office sends all assistants the same instructions.
real: **Kubernetes clusters with many services.** Teams use Istio or Linkerd to encrypt traffic between services and to move 5% of traffic to a new version first. Newer designs, such as Istio's ambient mode, move some of this out of sidecars to save resources.
## What is it?
Services talk over the network and need the same things: encryption, identity, retries, timeouts and metrics. A **mesh** moves this work out of the code into proxies.

### See the sidecars
@ !serviceA+proxy .→ !proxy+serviceB | !controller :: The services talk to their own proxy. The controller configures the proxies.
## Flow
ServiceA, ProxyA, ProxyB, ServiceB
ServiceA > ProxyA: call B :: The service sends a plain request locally.
ProxyA > ProxyB: mTLS request :: The proxies encrypt and check identity.
ProxyB > ServiceB: forward :: The request arrives locally.
ServiceB -> ProxyB: 503 error :: B fails once.
ProxyA > ProxyB: retry :: The rule says one retry is allowed.
ServiceB -> ServiceA: 200 ok :: A sees only the good answer.
## Concept
### What you get
| Need | Mesh feature |
|---|---|
| Secrecy and identity | Automatic mTLS |
| Resilience | Timeouts, retries, circuit breaking |
| Safe releases | Traffic splitting |
| Insight | Metrics and traces |

### Planes again
The proxies are the **data plane**. The mesh controller is the **control plane**. This is the SDN idea, one level higher.
## Under the hood
### The costs
Each request passes two more proxies, adding some delay and memory per instance. The mesh itself must be upgraded and debugged.

### Retry storms
If three layers each retry 3 times, one user request can become 27 calls. Retry at one layer, and use a budget.
## Problem
Each team writes its own retry and encryption code, in several languages, slightly differently.
## Why
One behaviour for all services, without changing their code.
## Pros and cons
+ Consistent security and traffic rules
+ Visibility between services
- Extra delay, memory and complexity
- Faults may now be in the proxy
## Worked example
A new version of the payment service goes live for 5% of requests. Its error rate is 3 times higher. One change sends 0% to it. No code was redeployed.
## Code
```python
def split(request_id, new_percent):
    return "v2" if request_id % 100 < new_percent else "v1"


def call_with_retry(outcomes, retries=1):
    for attempt, ok in enumerate(outcomes[:retries + 1], 1):
        if ok:
            return f"ok after {attempt}"
    return "failed"


print([split(i, 5) for i in (3, 50)])               # ['v2', 'v1']
print(call_with_retry([False, True]))               # ok after 2
print(call_with_retry([False, False, True]))        # failed
```
## Questions
? What is a service mesh?
Proxies beside services, configured centrally, that handle service-to-service traffic.
? What is mTLS used for here?
To encrypt and to prove the identity of both services.
## Critical thinking
? When would you not add a mesh?
With few services or a small team: a library or the platform's features are cheaper.
? Can retries make an outage worse?
Yes. They add load to a struggling service. Limit them and back off.
## FAQ
? Does a mesh replace a load balancer?
Not the entry point from outside. It balances inside.
? Is Envoy a mesh?
Envoy is a proxy used by many meshes.
## Quiz
? Where does the sidecar run?
* Next to the service
- In the DNS server
- On the user's laptop
- In the database
= It handles the service's traffic.
? What is a risk of automatic retries?
* Multiplying load
- Losing names
- Breaking DNS
- Weakening TLS
= Retries add requests.

=== sdwan
title: SD-WAN: smart links between sites
short: SD-WAN
kind: Concept
aka: software-defined wide area network, MPLS, branch networking
summary: Software chooses, for each kind of traffic, which of several links between offices to use.
use: Companies with many branches and cloud applications
avoid: A single office with one connection
remember: Several links, one policy; Measure each link and move traffic; Encrypt over the public internet
words: WAN = A network across large distances; MPLS = A paid private carrier network; Jitter = How much the delay changes; Policy = The rule that says which traffic takes which path
like: A **delivery company with three roads** to each shop: a toll road, the highway and a small road. A dispatcher watches the jams and sends urgent parcels on the best road, bulk goods on the cheap one.
real: **Branch offices that use video meetings and cloud software.** Instead of sending all traffic to the head office first, SD-WAN sends cloud traffic directly from the branch over the internet, and keeps voice on the cleanest link.
## What is it?
A branch may have a private line, broadband and mobile data. **SD-WAN** measures them and chooses a path per application, following one central policy.

### See the choice
@ !voice .→ lowest~delay | !backup~copy .→ cheapest | !link~fails .→ +switch~over :: Different traffic, different path.
## Flow
Branch, Controller, LinkA, LinkB
Controller > Branch: send the policy :: The same rules go to every branch.
Branch > LinkA: probe delay and loss :: The edge device measures continuously.
Branch > LinkB: probe delay and loss :: Both links are watched.
Branch > LinkA: voice call :: A is best right now.
LinkA -> Branch: loss rises :: The quality drops.
Branch > LinkB: move the voice call :: The policy says switch.
## Concept
### Compare
| | Private line (MPLS) | SD-WAN over internet |
|---|---|---|
| Cost | High | Lower |
| Quality | Promised by contract | Measured and steered |
| New site | Weeks | Days |

### Link to SASE
**SASE** combines this with security services in the cloud, so traffic is checked near the user.
## Under the hood
### Tunnels
Devices build encrypted tunnels between sites, so the public links can be used safely.

### Switching
Moving a flow in the middle of a connection can change its public address and break it. Designs keep addresses stable inside the tunnel.
## Problem
Private lines are expensive and slow to add, and sending all cloud traffic through the head office adds delay.
## Why
Cheaper links plus measurement can give good quality and simple central control.
## Pros and cons
+ Cheaper and faster to set up
+ Uses all links, not only a backup
- Internet quality is not promised
- Vendor products differ and lock you in
## Worked example
Link A: 20 ms and 0.1% loss. Link B: 15 ms and 5% loss. For voice, loss matters, so choose A even though B has less delay. For a big file, choose by price.
## Code
```python
links = {"A": {"delay": 20, "loss": 0.1, "price": 5}, "B": {"delay": 15, "loss": 5.0, "price": 1}}


def choose(kind):
    if kind == "voice":
        good = [n for n, l in links.items() if l["loss"] < 1]
        return min(good, key=lambda n: links[n]["delay"])
    return min(links, key=lambda n: links[n]["price"])


print(choose("voice"))                              # A
print(choose("backup"))                             # B
```
## Questions
? What does SD-WAN do?
It steers traffic between sites over several links according to central policy and live measurements.
? Why can it save money?
It uses cheaper internet links for much of the traffic.
## Critical thinking
? Is SD-WAN a replacement for security?
It encrypts tunnels but does not by itself check users. Combine it with firewalls and identity.
? What happens if the controller is unreachable?
Branches keep working with the last policy.
## FAQ
? Is SD-WAN the same as SDN?
It applies the same idea (central control) to links between sites.
? Do cloud providers offer it?
They offer hubs that connect sites (for example AWS Transit Gateway and Cloud WAN, Azure Virtual WAN, Google Network Connectivity Center).
## Quiz
? What matters most for a voice call?
* Low loss and delay
- Low price
- Large files
- Long TTL
= Voice is sensitive to quality.
? What keeps public links private?
* Encrypted tunnels
- Longer cables
- DNS
- VLANs
= Traffic is encrypted between sites.
