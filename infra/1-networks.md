=== netmodel
title: Network layers: envelopes inside envelopes
short: Network layers
kind: Concept
aka: OSI model, TCP/IP model, encapsulation
summary: A network is built in layers. Each layer adds its own envelope and solves one problem.
use: You must find where a connection problem is; You design or explain any system that talks over a network
avoid: Treating the seven OSI layers as exact rules: real protocols cross them
remember: Application, transport, internet, link; Each layer adds a header on the way down and removes it on the way up; Routers read addresses, not your data
words: Protocol = Agreed rules for how two sides talk; Header = Data added in front, like the writing on an envelope; Packet = One piece of data with its addresses; Encapsulation = Putting one message inside another
like: You send a **gift through the post**. You write a card (the message). The shop puts it in a box with a packing slip (which order). The post puts the box in a sack with a city label. A truck carries the sack. Each worker reads **only their own label**. The truck driver never opens your card.
real: **Every web page you open.** Your browser writes an HTTP request. TCP cuts it into numbered pieces. IP puts the address of the server on each piece. Wi-Fi sends each piece over the air to your router. The router removes the Wi-Fi envelope, reads the IP address and puts a new envelope on the piece for the next cable. At the server, the envelopes are opened in the opposite order.
## What is it?
Sending data between two computers is many problems at once: finding the other computer, not losing pieces, keeping the order, and understanding the content. Networks solve them **in layers**. Each layer does one job and uses the layer below it.

### See the four layers
@ !application .→ HTTP,~DNS | !transport .→ TCP,~UDP | !internet .→ IP | !link .→ Ethernet,~Wi-Fi :: The top layer is closest to your program. The bottom layer is closest to the cable.

### See the envelopes
@ *HTTP | .→ !TCP *HTTP | .→ +IP !TCP *HTTP :: Each layer puts its header in front of everything from above.
@ .router~reads +IP .→ .next~cable :: A router needs only the IP envelope. It does not need the content.
## Flow
Browser, TCP, IP, Wi-Fi
Browser > TCP: send(request) :: The program hands its message to the transport layer.
TCP > TCP: cut into segments :: Long messages are cut into numbered pieces.
TCP > IP: segment to port 443 :: The port says which program on the server should get it.
IP > Wi-Fi: packet to 93.184.216.34 :: The IP address says which computer.
Wi-Fi > Wi-Fi: frame to the router :: The link layer needs only the next hop, not the final computer.
Wi-Fi -> Browser: answer comes back :: The answer climbs the layers in the opposite order.
## Concept
### Two models
| TCP/IP (used in practice) | OSI number | Example | Address |
|---|---|---|---|
| Application | 5 to 7 | HTTP, DNS | name, URL |
| Transport | 4 | TCP, UDP, QUIC | port |
| Internet | 3 | IP, ICMP | IP address |
| Link | 1 and 2 | Ethernet, Wi-Fi | MAC address |

People still say "a layer 4 load balancer" or "a layer 7 firewall". These numbers come from OSI.

### Which address changes on the way?
The **IP addresses** stay the same from end to end (except with NAT). The **MAC addresses** change at every hop, because they name only the two ends of one cable or radio link.
## Under the hood
### Sizes
A normal Ethernet frame carries at most 1500 bytes of data. This limit is the **MTU**. An IPv4 header is at least 20 bytes and a TCP header at least 20 bytes, so one segment carries about 1460 bytes of your data. Tunnels add more headers, so less space remains. A wrong MTU gives a strange fault: small requests work and large ones hang.

### Where to look when it fails
Work from the bottom up. Is there a link? Is there an IP address? Can you reach the router (ping)? Does the name resolve (DNS)? Does the port answer (TCP)? Does the program answer correctly (HTTP)?
## Problem
Without layers, every program would need to know the cable, the radio, the route and the error handling. A new kind of cable would break every program.
## Why
Layers let you **change one part without the others**. Your browser did not change when Wi-Fi replaced cables. HTTP/3 replaced TCP with QUIC and IP stayed the same.
## Pros and cons
+ Each layer can be improved alone
+ Faults can be searched layer by layer
- Headers cost space on every packet
- Some tasks need knowledge from two layers, and layers hide it
## Worked example
A user says "the site does not work". `ping` to the server works, so layers 1 to 3 are fine. A test connection to port 443 hangs. So the problem is at layer 4: often a firewall rule. You did not need to read one line of application code.
## Code
```python
def send(message):
    packet = message
    for header in ["TCP", "IP", "WIFI"]:      # going down: add envelopes
        packet = f"[{header}]{packet}"
    return packet


def receive(packet):
    for header in ["WIFI", "IP", "TCP"]:      # going up: open them in reverse order
        packet = packet.removeprefix(f"[{header}]")
    return packet


wire = send("GET /")
print(wire)                                   # [WIFI][IP][TCP]GET /
print(receive(wire))                          # GET /
print((1500 - 20 - 20), "bytes of data per full packet")  # 1460 bytes of data per full packet
```
## Questions
? What happens to a message as it goes down the layers?
Each layer adds its own header in front. On the receiving side, the layers remove the headers in the opposite order.
? Which addresses change at each router?
The MAC addresses change at each hop. The IP addresses normally stay the same, unless NAT rewrites them.
## Critical thinking
? Small requests succeed but uploads hang through a VPN. What do you suspect?
The MTU. The tunnel adds headers, so full packets no longer fit. If the message that should report this is blocked, the sender keeps sending packets that are too large.
? Is a layer 7 load balancer always better than a layer 4 one?
No. It can route by URL and headers, but it must read and often decrypt the traffic. That costs time and needs the certificate.
## FAQ
? Where is TLS?
Between transport and application. Books place it in different layers. What matters: it encrypts the application data, and IP addresses and ports stay readable.
? Do I need the seven OSI layers?
Know the numbers 3, 4 and 7. They are used in daily talk.
## Quiz
? Which part of a packet does a router use to choose the next hop?
* The destination IP address
- The URL
- The content of the message
- The name of the program
= Routing works at the internet layer.
? What is the port for?
* To choose the program on the computer
- To choose the computer
- To choose the cable
- To encrypt data
= The IP address finds the computer, the port finds the program.

=== ipaddr
title: IP addresses and subnets
short: IP and subnets
kind: Concept
aka: CIDR, IPv4, IPv6, netmask
summary: An IP address names a network and a computer in it. A prefix such as /24 says where the split is.
use: You plan a cloud network; You write firewall rules; You must say if two machines are in the same network
avoid: Choosing very small ranges "to save space": changing them later is hard
remember: /24 has 256 addresses; Each step of 1 in the prefix halves or doubles the size; Ranges that will be connected must not overlap
words: CIDR = A range written as address and prefix length; Prefix = The first bits, which name the network; Private address = An address used only inside your own network; Gateway = The router that leads out of the subnet
like: A **street address**. The first part is the street, the last part is the house. The postman first goes to the right street, and only there looks for the house number. A short street name such as "/8" covers a whole district. A long one such as "/28" covers only a few houses.
real: **Every virtual network in a cloud.** You first choose a range such as `10.20.0.0/16`, then cut it into subnets for web servers, applications and databases. Two companies that both chose `10.0.0.0/16` cannot connect their networks later without translating addresses. This is one of the most common and most expensive early mistakes.
## What is it?
An IPv4 address is 32 bits, written as four numbers from 0 to 255. A **prefix length** says how many of the first bits name the network. The rest name the computer.

### See the split
@ .10.20.5.37/24 .→ !network~10.20.5 *host~37 :: The first 24 bits are the network, the last 8 are the host.
@ /24~=~256 /25~=~128 | /26~=~64 /28~=~16 :: One more bit in the prefix halves the range.

### Private ranges
@ 10.0.0.0/8 | 172.16.0.0/12 | 192.168.0.0/16 :: These are free to use inside your network. They do not travel on the public internet (RFC 1918).
## Flow
Laptop, Router, Server
Laptop > Laptop: is 10.0.2.9 near me? :: It compares the first bits of both addresses with its own mask.
Laptop > Router: send to gateway :: Not the same subnet, so the packet goes to the gateway.
Router > Server: deliver to 10.0.2.9 :: The router has a port in that subnet.
Server > Router: answer to 10.0.1.5 :: The server makes the same test and uses its own gateway.
Router -> Laptop: answer arrives :: The answer is delivered in the first subnet.
## Concept
### Reading a range
| Range | Addresses | Typical use |
|---|---|---|
| /16 | 65,536 | A whole virtual network |
| /20 | 4,096 | A large subnet, for container nodes |
| /24 | 256 | A normal subnet |
| /28 | 16 | A tiny subnet |

Clouds keep a few addresses in every subnet for themselves. AWS and Azure keep 5, so a /28 in them gives 11 usable addresses.

### IPv6
128 bits, written in hexadecimal: `2001:db8::1`. Subnets are usually /64. There are so many addresses that NAT is normally not needed.
## Under the hood
### The mask is a bit operation
To test if two addresses are in the same network, keep only the first n bits of each and compare: `(a >> (32 - n)) == (b >> (32 - n))`. Routers do this with special hardware, millions of times a second.

### Plan for growth
Write one table for all environments and regions before you create the first network. Give each its own range. Containers can use many addresses: one per pod in some setups. A node range that looked large can fill up.
## Problem
Without structure in addresses, a router would need one table entry per computer in the world. With prefixes, one entry covers a whole range.
## Why
Subnets let you **separate** parts (public web, private database), apply different routes and rules to each, and keep a fault or attack in one place.
## Pros and cons
+ Short routing tables
+ Clear borders for security rules
- Ranges are hard to change once used
- IPv4 addresses are scarce, so private ranges and NAT are needed
## Worked example
You get `10.20.0.0/22`, which is 1,024 addresses, and need four equal subnets. Two more bits give /24 each: `10.20.0.0/24`, `10.20.1.0/24`, `10.20.2.0/24` and `10.20.3.0/24`. If a fifth subnet is needed, there is no space left. That is why you start with more than you need.
## Code
```python
from ipaddress import ip_address, ip_network

vnet = ip_network("10.20.0.0/22")
print(vnet.num_addresses)                          # 1024
print([str(s) for s in vnet.subnets(new_prefix=24)][:2])  # ['10.20.0.0/24', '10.20.1.0/24']
print(ip_address("10.20.1.77") in vnet)            # True
print(vnet.overlaps(ip_network("10.20.3.0/24")))   # True
print(vnet.overlaps(ip_network("10.21.0.0/16")))   # False
print(ip_address("192.168.1.9").is_private)        # True
```
## Questions
? How many addresses are in a /26?
32 minus 26 is 6 host bits, so 64 addresses. A cloud keeps some of them.
? Why must connected networks not overlap?
A router could not know which side an address belongs to.
## Critical thinking
? Your company buys another company that uses the same 10.0.0.0/16. What now?
Either renumber one side, which is slow but clean, or translate addresses at the border, which is fast but makes logs and rules harder to read.
? Should every environment get a /16?
It is simple, but the private space is limited. Plan sizes from expected use and write down the whole plan.
## FAQ
? Is 127.0.0.1 a real address?
It is the loopback address: your own computer. It never leaves the machine.
? What is 0.0.0.0/0?
The range that matches every address. In a routing table it is the default route.
## Quiz
? Which range is larger?
* /16
- /24
- /28
- /32
= A shorter prefix leaves more bits for hosts.
? How many addresses does a /32 cover?
* One
- 32
- 256
- None
= All 32 bits are fixed.
## Practice
### Are they in the same subnet? | Easy | Bit masks
Write `same_subnet(a, b, prefix)` for two IPv4 addresses as text and a prefix length from 0 to 32.
@hint Turn each address into one number of 32 bits.
@approach Join the four parts into a number. Shift both right by 32 minus prefix, then compare.
@cost O(1).
```python
def same_subnet(a, b, prefix):
    def number(text):
        n = 0
        for part in text.split("."):
            n = n * 256 + int(part)
        return n
    shift = 32 - prefix
    return number(a) >> shift == number(b) >> shift
```
@followup Now find the smallest prefix range that contains a whole list of addresses.
@checks
same_subnet("10.0.1.5", "10.0.1.200", 24) == True
same_subnet("10.0.1.5", "10.0.2.5", 24) == False
same_subnet("10.0.1.5", "10.0.2.5", 16) == True
same_subnet("1.2.3.4", "200.9.9.9", 0) == True

=== routing
title: Routing: choosing the next hop
short: Routing and BGP
kind: Concept
aka: routing table, longest prefix match, OSPF, BGP
summary: A router looks up the destination in a table and picks the most specific matching route.
use: Traffic goes the wrong way; You connect networks, clouds or an office
avoid: Adding many narrow routes by hand when a routing protocol can learn them
remember: The longest matching prefix wins; Each router decides only the next hop; BGP connects independent networks, OSPF works inside one
words: Next hop = The next router to send the packet to; Default route = The route used when nothing else matches; Autonomous system = A network run by one organisation, with its own number; Convergence = The time until all routers agree again after a change
like: **Road signs.** At each crossing, a sign says which road leads towards your town. No sign shows the whole journey. A sign "Berlin, Mitte district" is more exact than a sign "Germany", so you follow the exact one. If a bridge closes, signs are changed one after the other, and for a short time some point the wrong way.
real: **The whole internet.** Tens of thousands of networks tell each other which ranges they can reach, using BGP. In October 2021, Facebook's own change withdrew the routes to its DNS servers. The servers were running, but nobody on the internet knew the way to them, and the services were gone for about six hours.
## What is it?
A router has a table: **this range goes to that next hop**. For each packet it finds all ranges that contain the destination and takes the **longest prefix**, the most exact one.

### See the choice
@ .to~10.1.2.3 | !0.0.0.0/0~→A | !10.0.0.0/8~→B | +10.1.2.0/24~→C :: Three routes match. The /24 is the most exact, so C wins.
@ .to~8.8.8.8 .→ !0.0.0.0/0~→A :: Only the default route matches.

### Who fills the table?
By hand (static routes), or by a protocol: **OSPF** inside one network finds the shortest paths, like Dijkstra. **BGP** between organisations chooses by policy first, such as cost and agreements.
## Flow
Host, R1, R2, Server
Host > R1: packet for 10.1.2.3 :: The host sends to its gateway.
R1 > R1: longest prefix match :: R1 finds the most exact route in its table.
R1 > R2: forward to next hop :: Only the MAC addresses change. The IP addresses stay.
R2 > R2: subtract 1 from TTL :: A packet in a loop dies when TTL reaches 0.
R2 > Server: deliver :: R2 is directly connected to the destination.
## Concept
### Inside and between
| | OSPF | BGP |
|---|---|---|
| Where | Inside one organisation | Between organisations |
| Chooses by | Lowest total link cost | Policy, then path length and more |
| Speed of change | Seconds | Can be minutes |

### In the cloud
Every subnet has a route table. Adding `0.0.0.0/0 → internet gateway` makes a subnet public on AWS. Links to your office often use BGP, so new ranges are learned by themselves.
## Under the hood
### Fast lookup
A **prefix tree** (trie) over the bits finds the longest match in at most 32 steps for IPv4. Hardware routers use a special memory that compares all entries at once.

### BGP trusts its neighbours
A network can announce ranges that it does not own, by mistake or on purpose. Traffic then goes to the wrong place. **RPKI** lets owners sign which network may announce a range.
## Problem
No device can hold the full path to every computer and keep it current. Hop-by-hop routing needs only a local table.
## Why
Routing gives **several paths**. When a link fails, another path is chosen without anyone changing the programs.
## Pros and cons
+ Survives broken links
+ Scales by joining ranges into larger ones
- Loops and black holes can appear while routers disagree
- One wrong announcement can have worldwide effect
## Worked example
A table holds `0.0.0.0/0 → internet`, `10.0.0.0/16 → local` and `10.0.9.0/24 → firewall`. A packet for `10.0.9.4` matches all three. The /24 is longest, so it goes to the firewall. A packet for `10.0.3.4` stays local. One for `1.1.1.1` goes to the internet.
## Code
```python
from ipaddress import ip_address, ip_network

routes = {"0.0.0.0/0": "internet", "10.0.0.0/16": "local", "10.0.9.0/24": "firewall"}


def next_hop(destination):
    matches = [ip_network(r) for r in routes if ip_address(destination) in ip_network(r)]
    best = max(matches, key=lambda n: n.prefixlen)     # longest prefix wins
    return routes[str(best)]


print(next_hop("10.0.9.4"))                            # firewall
print(next_hop("10.0.3.4"))                            # local
print(next_hop("1.1.1.1"))                             # internet
```
## Questions
? What is longest prefix match?
Of all routes that contain the destination, the router uses the one with the longest prefix, because it is the most specific.
? Why does the internet use BGP and not a shortest-path protocol?
Networks belong to different organisations that choose routes by money and agreements, and no one wants to share its full inside map.
## Critical thinking
? You add a route for 10.0.0.0/8 to a VPN. Some local servers become unreachable. Why could this be?
A more specific local route should still win. If local ranges are not listed as more specific routes, they now go into the VPN.
? Why is a TTL field needed?
Without it, a packet in a routing loop would circle for ever and fill the links.
## FAQ
? What does traceroute show?
The routers on the way, found by sending packets with TTL 1, 2, 3 and reading who reports that they expired.
? Are the two directions always the same path?
No. The way back can be different, and a stateful firewall may then drop it.
## Quiz
? Which route is used for 10.1.2.3 when 10.0.0.0/8 and 10.1.0.0/16 both match?
* 10.1.0.0/16
- 10.0.0.0/8
- Both
- Neither
= The longer prefix is more exact.
? Which protocol connects independent networks on the internet?
* BGP
- DHCP
- ARP
- HTTP
= BGP exchanges reachable ranges between organisations.
## Practice
### Longest prefix match | Medium | Binary trie
`routes` is a list of pairs `(bits, name)`, where `bits` is a text of 0 and 1 (possibly empty). Write `match(routes, address_bits)` that returns the name of the longest prefix of the address, or `None`.
@hint Store the prefixes in a tree, one bit per level.
@approach Put all routes in a dictionary. Try the prefixes of the address from long to short, and return the first that is there.
@cost O(n + L²) with slicing; a trie gives O(L) per lookup.
```python
def match(routes, address_bits):
    table = dict(routes)
    for length in range(len(address_bits), -1, -1):
        if address_bits[:length] in table:
            return table[address_bits[:length]]
    return None
```
@followup Build the trie so that one million lookups stay fast.
@checks
match([("", "default"), ("10", "b"), ("101", "c")], "10110") == "c"
match([("", "default"), ("10", "b")], "1000") == "b"
match([("", "default"), ("10", "b")], "0111") == "default"
match([("11", "x")], "0000") == None

=== ethernet
title: Local networks: switches, MAC and ARP
short: Switches and ARP
kind: Concept
aka: Ethernet, MAC address, ARP, DHCP, VLAN
summary: Inside one network, devices find each other by hardware addresses, and a switch learns where each one is.
use: You debug a local network; You want to understand what a cloud network hides from you
avoid: One huge flat network for everything: broadcasts and faults reach all
remember: ARP asks "who has this IP?"; A switch learns from the sender address; A VLAN splits one switch into separate networks
words: MAC address = The hardware address of a network card; ARP = Finds the MAC address for an IP address; DHCP = Gives a new device its address automatically; Broadcast = A message to everyone in the local network
like: A **large office without name signs**. You shout "Who is Mr Lee?" and Lee answers "desk 12" (ARP). The mail clerk notes, for every letter that comes in, which desk it came from (the switch learns). Next time the clerk walks straight there. Walls between departments mean that a shout is heard only in its own room (VLAN).
real: **Plugging a laptop into an office network.** The laptop asks for an address (DHCP) and gets an IP, a mask, a gateway and a DNS server. Then it asks "who has the gateway address?" (ARP). Only after that can the first web request leave. Cloud networks behave as if this happens, but the provider's software answers, not a real switch.
## What is it?
IP addresses are logical. A cable or radio link needs a **hardware address**: the MAC address. **ARP** finds it. A **switch** forwards frames only to the port where the receiver is.

### See the switch learn
@ .frame~from~A~port~1 .→ !table: A~→1 | B~unknown .→ .send~to~all | B~answers .→ !table: A~→1 B~→2 :: The switch first floods, then remembers.

### See the walls
@ !VLAN~10 A B | +VLAN~20 C D :: Same switch, two separate networks. A broadcast from A does not reach C.
## Flow
Laptop, Switch, Router
Laptop > Switch: DHCP: who gives addresses? :: The new device has no address yet, so it broadcasts.
Switch > Router: flood the question :: The switch sends a broadcast out of every port.
Router -> Laptop: your IP and gateway :: The DHCP server answers with the settings.
Laptop > Switch: ARP: who has .1? :: It needs the MAC address of the gateway.
Router -> Laptop: .1 is at aa:bb :: Now the laptop can send frames to the router.
## Concept
### Three helpers
| Protocol | Question it answers |
|---|---|
| DHCP | Which address and settings do I use? |
| ARP | Which MAC address has this IP address? |
| DNS | Which IP address has this name? |

IPv6 uses "neighbor discovery" in place of ARP.
## Under the hood
### Loops are deadly
A frame has no TTL. If cables form a loop, a broadcast circles and multiplies until the network stops. The **spanning tree protocol** switches off links to break loops.

### Trust
ARP accepts answers from anyone. An attacker in the same network can claim to be the gateway. Encryption (TLS) protects the content even then.
## Problem
Without switching, every frame would go to every device, and the network would slow down with each new machine.
## Why
Switching keeps traffic where it belongs. VLANs separate guests from servers without a second set of cables.
## Pros and cons
+ Plug in and it works
+ Traffic goes only where needed
- Large flat networks suffer from broadcasts
- Old protocols trust every device
## Worked example
A company puts printers, guests and servers in one network. A guest laptop with malware can reach the servers directly. With three VLANs and a router between them, guest traffic to servers must pass a rule, and the rule says no.
## Code
```python
table = {}                                      # MAC address -> port


def receive(source, destination, port):
    table[source] = port                        # learn from the sender
    if destination in table:
        return f"port {table[destination]}"
    return "flood"


print(receive("A", "B", 1))                     # flood
print(receive("B", "A", 2))                     # port 1
print(receive("A", "B", 1))                     # port 2
```
## Questions
? How does a switch learn where a device is?
It reads the sender's MAC address of each incoming frame and notes the port.
? What is the difference between a switch and a router?
A switch moves frames inside one network by MAC address. A router moves packets between networks by IP address.
## Critical thinking
? Two devices have the same IP address. What do you see?
The connection works sometimes and fails sometimes, because ARP answers change between the two.
? Why do cloud networks not allow you to listen to other machines' traffic?
The provider's software delivers each packet only to its target, so there is no shared cable to listen on.
## FAQ
? Does a MAC address leave my network?
No. It is replaced at each router.
? Can I change my MAC address?
Often yes. So it is not proof of identity.
## Quiz
? What does ARP find?
* The MAC address for an IP address
- The IP address for a name
- The route to the internet
- A free port
= ARP links the two kinds of address in one local network.
? What separates two VLANs?
* They are separate networks and need a router to talk
- A different cable colour
- A faster speed
- Nothing
= Broadcasts do not cross VLANs.

=== nat
title: NAT: one public address for many
short: NAT
kind: Concept
aka: network address translation, PAT, NAT gateway
summary: A device at the border rewrites private addresses into a public one and remembers who asked.
use: Private machines must reach the internet; There are not enough IPv4 addresses
avoid: When the outside must start the connection: use a load balancer or a private link
remember: Outgoing works, incoming does not by itself; The table maps address and port; Idle entries are removed
words: Public address = An address reachable on the internet; Port mapping = The note that links an outside port to an inside machine; Egress = Traffic going out; Ingress = Traffic coming in
like: A **company with one phone number**. Workers call out, and the outside sees only the main number. The switchboard notes who called whom, so a return call reaches the right desk. A stranger who calls the main number without a name gets nowhere.
real: **Your home router** and **cloud NAT gateways**. Servers in a private subnet download updates through a NAT gateway, but nobody can connect to them from outside. In the cloud you pay for the gateway and often per gigabyte, and a forgotten large data transfer through NAT is a classic surprise on the bill.
## What is it?
Private addresses cannot travel on the internet. A NAT device replaces the private **source address and port** with its public ones, stores the pair, and reverses it for the answer.

### See the table
@ 10.0.0.5:5000 .→ !203.0.113.7:40001 | 10.0.0.6:5000 .→ !203.0.113.7:40002 :: The same inside port gets different outside ports.
@ answer~to~40002 .→ +10.0.0.6:5000 :: The table tells where to send it.
## Flow
Server, NAT, Web
Server > NAT: from 10.0.0.5:5000 :: A private machine sends a request.
NAT > NAT: store mapping :: It chooses a free public port.
NAT > Web: from 203.0.113.7:40001 :: The outside sees only the public address.
Web -> NAT: to 203.0.113.7:40001 :: The answer goes back to the public address.
NAT -> Server: to 10.0.0.5:5000 :: NAT restores the private address.
## Concept
### Kinds
| Kind | What it rewrites | Use |
|---|---|---|
| Source NAT | The sender | Private machines going out |
| Destination NAT | The receiver | Port forwarding to an inside server |

### Ports are limited
One public address has about 64,000 ports for each destination address and port. Thousands of connections to the same service can use them all. The sign: new connections fail while the server is healthy. Fix: reuse connections, or add public addresses.
## Under the hood
### Timeouts
NAT removes entries that are silent for some minutes. A long idle database connection then dies without notice. **Keepalive** messages prevent this.

### Peer to peer
Two devices behind NAT cannot call each other directly. They use a helper server to learn their public address (STUN), or pass all traffic through a relay (TURN).
## Problem
There are only about 4.3 billion IPv4 addresses, far fewer than devices.
## Why
NAT saves addresses and, as a side effect, hides inside machines. It is not a full firewall.
## Pros and cons
+ Many machines share one address
+ Unrequested incoming traffic has no mapping
- Breaks protocols that put addresses inside the data
- Limited ports, and state that is lost if the box fails
## Worked example
50 servers call one payment service 2,000 times a second and open a new connection each time. Closed connections keep their port for a while, so ports run out. Keeping 20 open connections per server needs only 1,000 ports, and the errors stop.
## Code
```python
table, next_port = {}, 40000


def out(private):
    global next_port
    if private not in table:
        next_port += 1
        table[private] = next_port
    return table[private]


def back(public_port):
    return next((p for p, q in table.items() if q == public_port), "dropped")


print(out("10.0.0.5:5000"))                     # 40001
print(out("10.0.0.6:5000"))                     # 40002
print(back(40002))                              # 10.0.0.6:5000
print(back(41000))                              # dropped
```
## Questions
? Why can an outside computer not start a connection to a machine behind NAT?
There is no mapping yet, so NAT does not know which inside machine to send it to.
? What is port exhaustion?
All outside ports for a destination are in use, so new connections cannot be opened.
## Critical thinking
? Is NAT a security feature?
It helps by accident. Use firewall rules for security, because mappings, port forwarding and outgoing connections can still expose machines.
? How would you avoid NAT costs for traffic to the cloud's own storage?
Use a private endpoint or service endpoint, so the traffic stays on the provider's network.
## FAQ
? Does IPv6 need NAT?
Normally not. Firewalls do the protection.
? Does NAT change the data?
It changes addresses, ports and checksums, not the content.
## Quiz
? Who can start a connection through a source NAT?
* A machine inside
- Any machine outside
- Only the web server
- Nobody
= The mapping is created by outgoing traffic.
? What helps most against port exhaustion?
* Reusing connections
- A faster disk
- A longer URL
- A larger MTU
= Fewer connections need fewer ports.

=== tcp
title: TCP and UDP: reliable or quick
short: TCP and UDP
kind: Protocol
aka: handshake, congestion control, flow control
summary: TCP delivers all bytes in order and slows down for a busy network. UDP just sends.
use: TCP for web, databases and files; UDP for voice, video, games and DNS
avoid: Opening a new TCP connection for every small request
remember: Three steps to open: SYN, SYN-ACK, ACK; Lost data is sent again; Throughput is limited by window divided by round-trip time
words: ACK = A message that says "I received it"; Round-trip time = Time to go there and back; Window = How much may be on the way without an ACK; Congestion = More traffic than a link can carry
like: **TCP is registered post**: every parcel is numbered, signed for, and sent again if lost. **UDP is shouting across a yard**: fast, and if a word is lost, you do not stop the sentence to repeat it. For a phone call, a lost moment of sound is better than a delayed one.
real: **Loading a page on a phone with weak signal.** TCP notices lost packets and sends them again, so the page is complete but slow. A video call over UDP keeps moving and just looks blurry for a second. HTTP/3 runs on **QUIC**, which is built on UDP and adds its own reliability, so that one lost packet does not stop all other streams.
## What is it?
IP can lose, repeat and reorder packets. **TCP** repairs this: it numbers bytes, confirms them, resends the lost ones and controls the speed. **UDP** adds only port numbers and a checksum.

### See the handshake
@ .client .→ SYN .→ .server | .client .← SYN-ACK .← .server | .client .→ ACK .→ .server :: One round trip passes before data can be sent.

### See the speed grow
@ 10 .→ 20 .→ 40 .→ *loss .→ 20 .→ 21 :: Slow start doubles the window each round, then backs off on loss and grows gently.
## Flow
Client, Network, Server
Client > Server: SYN :: "I want to talk, my numbers start here."
Server -> Client: SYN-ACK :: "Agreed, and here is my start number."
Client > Server: ACK + request :: The connection is open.
Server > Network: data 1, 2, 3 :: The server sends several segments without waiting.
Network > Client: 1 and 3 arrive :: Segment 2 is lost.
Client > Server: ACK 1 again :: Repeated ACKs tell the server that 2 is missing.
Server > Client: resend 2 :: After it arrives, the data is passed on in order.
## Concept
### Compare
| | TCP | UDP |
|---|---|---|
| Order and delivery | Guaranteed while the connection lives | Not guaranteed |
| Setup | One round trip | None |
| Speed control | Yes | The application must do it |
| Use | Web, mail, databases | DNS, voice, video, QUIC |

### Two different brakes
**Flow control** protects the receiver: it says how much buffer is free. **Congestion control** protects the network: the sender guesses how much the path can carry.
## Under the hood
### The speed limit of distance
With a 64 KB window and a 100 ms round trip, one connection moves at most about 5 Mbit/s, however fat the link is. Modern systems use larger windows (window scaling).

### Head of line
TCP delivers bytes in order. One lost segment makes all later ones wait, even if they belong to a different request. QUIC gives each stream its own order.

### Closing
After closing, one side keeps the connection in **TIME_WAIT** for a while, so late packets cannot confuse a new connection. Many short connections fill this list.
## Problem
Without TCP, every program would write its own code for lost and reordered data, and a fast sender would flood slow links.
## Why
TCP gives a simple promise, a stream of bytes in order, on top of an unreliable network. Choose UDP when old data is worthless.
## Pros and cons
+ TCP: no lost or reordered bytes
+ TCP: fair sharing of links
- TCP: setup delay and head-of-line waiting
- UDP: you must handle loss and speed yourself
## Worked example
A service is 80 ms away. Without connection reuse, each call costs one round trip for TCP and one more for TLS 1.3 before the request leaves: 80 + 80 + 80 = 240 ms. With a kept-open connection it costs 80 ms.
## Code
```python
def throughput_mbit(window_kb, rtt_ms):
    return round(window_kb * 1024 * 8 / (rtt_ms / 1000) / 1_000_000, 1)


def deliver(arrived, expected=1):
    waiting, out = set(), []
    for number in arrived:
        waiting.add(number)
        while expected in waiting:              # hand over only in order
            out.append(expected)
            expected += 1
    return out


print(throughput_mbit(64, 100))                 # 5.2
print(deliver([1, 3, 4]))                       # [1]
print(deliver([1, 3, 4, 2]))                    # [1, 2, 3, 4]
```
## Questions
? Why is the TCP handshake three steps?
Both sides must send their start number and learn that the other side received it. The server's answer combines two of the four messages.
? When do you choose UDP?
When low delay matters more than every byte, or when the protocol above handles reliability itself, as QUIC does.
## Critical thinking
? A large file copy between continents uses 2% of the link. Why?
The window is too small for the long round trip, or loss keeps cutting the speed. Use larger windows, better congestion control, or several connections.
? Does TCP guarantee that the server processed your request?
No. It confirms bytes reached the other machine's TCP, not the program. The application needs its own answer, and safe retries.
## FAQ
? Is TCP encrypted?
No. TLS adds encryption on top.
? What is a port number?
A 16-bit number that separates connections and programs on one computer.
## Quiz
? What happens in TCP when a segment is lost?
* It is sent again and later data waits
- It is skipped
- The connection closes
- UDP takes over
= Data is passed to the program only in order.
? What limits a connection with a long round trip?
* The window size
- The port number
- The MAC address
- The DNS name
= Only one window can be on the way per round trip.

=== dns
title: DNS: names into addresses
short: DNS
kind: Protocol
aka: domain name system, resolver, TTL, records
summary: DNS is a shared, cached phone book that turns a name into an address, level by level.
use: Every time a name is used; Moving a service to new servers; Sending users to a near region
avoid: Relying on DNS for fast failover: old answers stay cached
remember: Resolver asks root, then the top level, then the owner; TTL says how long to cache; A and AAAA give addresses, CNAME gives another name
words: Resolver = The server that does the searching for you; Authoritative server = The server that holds the true records of a domain; TTL = Seconds an answer may be kept; Record = One entry, such as a name and its address
like: Asking for someone's number through **a chain of helpful offices**. The first says "for .com, ask that office". The second says "for example.com, ask the company's own desk". The company desk gives the number. You write it down with a date, "good for one hour", and do not ask again until then.
real: **Moving a website.** You change the address record, but some users still go to the old server for hours, because their resolver kept the old answer until its TTL ran out. Good teams lower the TTL a day before the move. DNS failures also take large services down, because nothing can start without names.
## What is it?
Names are for people, addresses are for machines. A **resolver** asks a chain of servers, from the root down, and caches each answer for its TTL.

### See the chain
@ .shop.example.com | !root .→ .com | !.com .→ .example.com | +example.com~server .→ 203.0.113.9 :: Each step knows only who to ask next.

### See the cache
@ .1st~ask .→ .walk~the~chain | .2nd~ask~within~TTL .→ +answer~at~once :: Caching keeps the root and others from being flooded.
## Flow
Browser, Resolver, Root, TLD, Owner
Browser > Resolver: A of shop.example.com? :: The browser asks its resolver.
Resolver > Root: who knows .com? :: Only if nothing is cached.
Resolver > TLD: who knows example.com? :: The .com servers name the owner's servers.
Resolver > Owner: A of shop.example.com? :: The owner's server holds the true record.
Owner -> Resolver: 203.0.113.9, TTL 300 :: The answer may be kept 300 seconds.
Resolver -> Browser: 203.0.113.9 :: The browser can now open a connection.
## Concept
### Record types
| Record | Meaning |
|---|---|
| A / AAAA | Name to IPv4 / IPv6 address |
| CNAME | Name is another name |
| MX | Where mail goes |
| NS | Which servers are authoritative |
| TXT | Free text, often used to prove ownership |

A CNAME may not sit on the bare domain (`example.com`) together with its other records. Cloud DNS services offer "alias" records for this.

### DNS for routing
A DNS service can give different answers by location, weight or health: a simple global load balancer.
## Under the hood
### Failover speed
With TTL 300, some users wait up to 5 minutes or more, and some programs cache longer than told. For fast failover, use a load balancer or anycast, where many places share one IP address and routing picks the near one.

### Security
Plain DNS can be read and faked. **DNSSEC** signs records. **DNS over HTTPS** hides the question from the local network.
## Problem
People cannot remember addresses, and addresses change when servers move.
## Why
DNS separates **what you call something** from **where it is**, and spreads the load with caching and many servers.
## Pros and cons
+ Very scalable and simple to use
+ Can steer users between regions
- Changes are slow because of caches
- A DNS mistake can take everything offline
## Worked example
Move `api.example.com` from old to new servers. Day 1: lower the TTL from 3600 to 60. Day 2: after the old TTL has passed, switch the record. Keep the old servers running while traffic fades. Then raise the TTL again.
## Code
```python
zones = {"root": {"com": "tld"}, "tld": {"example.com": "owner"},
         "owner": {"shop.example.com": "203.0.113.9"}}
cache = {}


def resolve(name, now):
    if name in cache and cache[name][1] > now:
        return cache[name][0], 0                # answer and number of questions
    zones["root"]["com"], zones["tld"]["example.com"]       # walk down the chain
    address = zones["owner"][name]
    cache[name] = (address, now + 300)          # keep it for the TTL
    return address, 3


print(resolve("shop.example.com", 0))           # ('203.0.113.9', 3)
print(resolve("shop.example.com", 100))         # ('203.0.113.9', 0)
zones["owner"]["shop.example.com"] = "203.0.113.50"
print(resolve("shop.example.com", 200))         # ('203.0.113.9', 0)
print(resolve("shop.example.com", 400))         # ('203.0.113.50', 3)
```
## Questions
? What happens when you type a name in the browser, as far as DNS goes?
The browser and system caches are checked, then a resolver walks root, top level and authoritative servers and caches the answer.
? Why can a DNS change take long to be seen?
Resolvers and programs keep the old answer until its TTL ends.
## Critical thinking
? Would you fail over between regions with DNS alone?
It is simple, but caches make it slow and uneven. For strict targets add anycast or a global load balancer.
? Your new server has the right record but some users cannot reach it. What do you check?
Old cached answers, a leftover AAAA record that points elsewhere, and whether split DNS inside companies gives another answer.
## FAQ
? Does DNS use TCP or UDP?
Mostly UDP on port 53, TCP for large answers, and encrypted forms over TLS or HTTPS.
? What is a zone?
The part of the name tree that one owner manages.
## Quiz
? What does the TTL control?
* How long an answer may be cached
- How fast the server is
- How long the name is owned
- The size of the record
= After the TTL, the resolver asks again.
? Which record gives an IPv6 address?
* AAAA
- A
- MX
- CNAME
= A is for IPv4.

=== http
title: HTTP: requests and answers on the web
short: HTTP
kind: Protocol
aka: HTTP/2, HTTP/3, QUIC, REST, status codes, caching
summary: A client sends a method and a path, and the server answers with a status, headers and a body.
use: Web pages and most service APIs
avoid: HTTP polling for constant live updates: use WebSocket or server-sent events
remember: GET reads and is safe, PUT and DELETE can be repeated, POST may create twice; 4xx is your fault, 5xx is the server's; Cache headers save work
words: Method = What you want to do, such as GET; Status code = A number that says how it went; Idempotent = Doing it twice has the same result as once; Stateless = Each request carries everything needed
like: Ordering at a **counter with forms**. Each form is complete: what you want, who you are, any papers. The clerk does not remember your last visit; your ticket (cookie or token) carries that. The answer always starts with a stamp: done, not found, not allowed, our mistake.
real: **Payment APIs.** A network error leaves the client unsure if a charge happened. Services such as Stripe accept an **idempotency key**: the client sends the same key again, and the server returns the first result instead of charging twice.
## What is it?
HTTP is a text-style conversation: **request** (method, path, headers, body) and **response** (status, headers, body). The server keeps no memory of earlier requests.

### See the status families
@ 2xx~good 3xx~moved | 4xx~you 5xx~server :: The first digit tells who must act.

### See the versions
@ !1.1 one~at~a~time | !2 streams~on~TCP | +3 on~QUIC :: Each version removed a waiting problem.
## Flow
Client, Cache, Server
Client > Cache: GET /logo.png :: A cache on the way is asked first.
Cache > Server: GET /logo.png :: Nothing stored yet.
Server -> Cache: 200, max-age=3600 :: The header allows one hour of caching.
Cache -> Client: 200 + image :: The client gets it.
Client > Cache: GET /logo.png :: Again, ten minutes later.
Cache -> Client: 200 from cache :: The server does not work at all.
## Concept
### Methods
| Method | Use | Safe to repeat? |
|---|---|---|
| GET | Read | Yes |
| PUT | Replace | Yes |
| DELETE | Remove | Yes |
| POST | Create or act | No, not by itself |
| PATCH | Change a part | Not guaranteed |

### Useful codes
200 OK, 201 created, 204 no content, 301 and 302 moved, 304 not changed, 400 bad request, 401 not logged in, 403 not allowed, 404 not found, 409 conflict, 429 too many requests, 500 error, 502 bad gateway, 503 unavailable, 504 gateway timeout.
## Under the hood
### HTTP/2 and HTTP/3
HTTP/2 sends many requests at once on one TCP connection, but a lost TCP packet stops them all. HTTP/3 runs on QUIC over UDP, where each stream waits only for itself, and setup is faster.

### Caching
`Cache-Control: max-age` says how long to keep an answer. An **ETag** is a version mark: the client asks "still version v5?", and the server can say `304` without sending the body.

### Live data
**WebSocket** keeps one two-way channel. **Server-sent events** push from server to client. **Long polling** holds a request open until there is news.
## Problem
Programs written by different teams need a common way to ask, answer and report errors.
## Why
HTTP is understood by every tool: caches, proxies, firewalls, load balancers and logs.
## Pros and cons
+ Simple and supported everywhere
+ Caching built in
- Headers add weight to small messages
- Not designed for the server to start a talk
## Worked example
A client creates an order with POST and the connection drops. Was it created? Without protection, a retry may make two orders. With a header `Idempotency-Key: 42`, the server stores the result under 42 and returns it for the retry.
## Code
```python
orders, seen = [], {}


def post_order(item, key):
    if key in seen:                             # same request again
        return 200, seen[key]
    orders.append(item)
    seen[key] = len(orders)
    return 201, seen[key]


print(post_order("book", "k1"))                 # (201, 1)
print(post_order("book", "k1"))                 # (200, 1)
print(post_order("pen", "k2"))                  # (201, 2)
print(len(orders))                              # 2
```
## Questions
? What does idempotent mean, and which methods are?
Repeating gives the same result as doing once. GET, PUT and DELETE are defined so. POST is not.
? What is the difference between 401 and 403?
401: we do not know who you are. 403: we know, and you may not.
## Critical thinking
? When should a client retry a failed request?
For timeouts and 502, 503, 504 or 429, if the request is idempotent, with growing random waits and a limit. Never retry a 400.
? Is REST the same as HTTP?
No. REST is a style that uses HTTP's methods and resources. gRPC uses HTTP/2 in another style.
## FAQ
? What is a cookie?
A small value the server asks the browser to send with later requests.
? Is HTTPS a different protocol?
It is HTTP inside TLS.
## Quiz
? Which status says "you send too much"?
* 429
- 301
- 404
- 201
= 429 means too many requests.
? Which request is risky to repeat blindly?
* POST
- GET
- PUT
- DELETE
= It may create something twice.

=== tls
title: TLS: secret and genuine connections
short: TLS and certificates
kind: Protocol
aka: HTTPS, SSL, certificates, mTLS, PKI
summary: TLS encrypts a connection and proves with a certificate that the server is who it says.
use: All traffic over networks you do not control, and best inside your own too
avoid: Turning off certificate checks to "fix" an error
remember: Certificates prove identity, keys encrypt; A trusted authority signs certificates; Certificates expire, so renew them automatically
words: Certificate = A signed card that links a name to a public key; Certificate authority = An organisation that signs certificates; Public and private key = A pair: one is shared, one is secret; mTLS = Both sides show certificates
like: A **sealed letter with a checked passport**. Before you hand over secrets, the other side shows a passport signed by an office you trust. Then you both agree on a new lock that only the two of you can open. Others see that letters move, and between which houses, but not what they say.
real: **Expired certificates** are one of the most common causes of outages at large companies. The servers are healthy, but every client refuses to talk. This is why services such as Let's Encrypt and cloud certificate managers renew automatically, and why you alert weeks before expiry.
## What is it?
TLS gives three things: **secrecy** (nobody can read), **integrity** (nobody can change unnoticed) and **identity** (you talk to the right server).

### See the chain of trust
@ !root~authority .→ !middle .→ +shop.example.com :: Your device trusts the root. Each link is signed by the one above.

### See who can see what
@ .visible: IP ports size | +hidden: path headers body :: The server name is usually visible during setup.
## Flow
Client, Server
Client > Server: hello + key share :: The client offers methods and half of a secret.
Server -> Client: certificate + key share :: The server proves its name and sends the other half.
Client > Client: check the signature :: Is it signed by a trusted root, for this name, not expired?
Client > Server: finished + request :: Both now have the same keys.
Server -> Client: encrypted answer :: All later data is encrypted.
## Concept
### Two kinds of keys
Public-key math is slow. It is used only to prove identity and agree on a secret. The data is then encrypted with a fast **shared** key.

### TLS 1.3
The current version needs one round trip to set up (the older 1.2 needs two), and removed weak choices. Because new keys are made for each session, a stolen server key does not open old recorded traffic (**forward secrecy**).
## Under the hood
### mTLS
In **mutual TLS**, the client shows a certificate too. Service meshes use it so that each service proves who it is, without passwords.

### Where TLS ends
Often a load balancer decrypts ("TLS termination"). Behind it, traffic is plain unless you encrypt again. Know exactly where your data is readable.
## Problem
Anyone on the path, a café Wi-Fi or a hacked router, could read or change plain traffic.
## Why
TLS makes untrusted networks usable for passwords, money and private data.
## Pros and cons
+ Protects data in transit
+ Proves the server's identity
- Certificates must be managed and renewed
- Termination points see the plain data
## Worked example
A client gets the error "name mismatch". The certificate is for `example.com`, but the client connects to `api.example.com`. Add the name to the certificate, or use a wildcard `*.example.com`. Do not switch off the check.
## Code
```python
from fnmatch import fnmatchcase


def check(certificate, host, today, trusted=("GoodRoot",)):
    if certificate["issuer"] not in trusted:
        return "untrusted issuer"
    if today > certificate["expires"]:
        return "expired"
    ok = any(fnmatchcase(host, n) and host.count(".") == n.count(".")
             for n in certificate["names"])
    return "ok" if ok else "name mismatch"


card = {"issuer": "GoodRoot", "expires": 200, "names": ["example.com", "*.example.com"]}
print(check(card, "api.example.com", 100))      # ok
print(check(card, "a.b.example.com", 100))      # name mismatch
print(check(card, "api.example.com", 300))      # expired
```
## Questions
? What happens in a TLS handshake?
The two sides agree on a method and a shared secret, the server proves its identity with a certificate, and then data is encrypted.
? Why are two kinds of cryptography used?
Public-key is good for identity and key agreement but slow. Shared-key encryption is fast for the data.
## Critical thinking
? Is traffic inside your cloud network safe without TLS?
It is better protected, but one hacked machine or wrong rule changes that. Encrypt inside too when the data is sensitive.
? A developer sets "verify = false". What is the risk?
The connection is encrypted but you do not know with whom. An attacker in the middle can read everything.
## FAQ
? Is SSL still used?
The old SSL versions are unsafe. The name stuck, but the protocol today is TLS.
? What is SNI?
The server name sent at the start, so one address can serve many names.
## Quiz
? What does a certificate prove?
* That a public key belongs to a name
- That the site is honest
- That the server is fast
- That data is backed up
= It is about identity, not good behaviour.
? Who must show a certificate in mTLS?
* Both sides
- Only the client
- Only the server
- Neither
= Mutual means both.

=== loadbalancing
title: Load balancing: share the work
short: Load balancing
kind: Concept
aka: L4, L7, round robin, health check, anycast
summary: A load balancer spreads requests over several servers and stops sending to broken ones.
use: More than one server; Updates without downtime; Surviving a failed machine or zone
avoid: A single balancer that can itself fail
remember: L4 sees addresses and ports, L7 sees URLs and headers; Health checks remove bad servers; Keep servers stateless so any one can answer
words: Backend = A server behind the balancer; Health check = A small test request; Sticky session = The same user goes to the same server; Draining = Finish current requests before removing a server
like: A **host at a busy restaurant**. Guests arrive at one door. The host seats them at tables with space, skips the table whose waiter is ill, and warns a table to finish before closing it. Guests never pick a waiter themselves.
real: **Every large website.** When a team releases a new version, the balancer drains one server, updates it, checks its health and adds it back, then the next. Users notice nothing. The classic mistake is keeping the login in one server's memory: users are then logged out when the balancer sends them elsewhere.
## What is it?
Clients talk to **one address**. The balancer passes each connection or request to one of many servers, using a rule, and checks which servers are alive.

### See the rules
@ !round~robin 1 2 3 1 | +least~busy 1~has~9 2~has~2~→pick | *hash~of~key .→ same~server :: Choose by what matters: fairness, load or stickiness.

### See a failure
@ .balancer .→ 1 2 *3~down | .balancer .→ 1 2 :: The health check removes server 3.
## Flow
Client, Balancer, Server1, Server2
Balancer > Server1: GET /health :: The balancer checks each server again and again.
Server1 -> Balancer: 200 :: Server1 is healthy.
Balancer > Server2: GET /health :: Server2 does not answer.
Balancer > Balancer: mark Server2 down :: It gets no more traffic.
Client > Balancer: GET /cart :: The client knows only one address.
Balancer > Server1: forward request :: Server1 does the work.
Balancer -> Client: response :: The client cannot tell which server answered.
## Concept
### Layer 4 and layer 7
| | Layer 4 | Layer 7 |
|---|---|---|
| Sees | IP and port | URL, headers, cookies |
| Can | Forward fast, any protocol | Route by path, retry, check logins |
| Cost | Low | Reads and often decrypts traffic |

### Cloud names
AWS: Network Load Balancer (L4) and Application Load Balancer (L7). Azure: Load Balancer (L4) and Application Gateway (L7), Front Door for global. Google Cloud: Cloud Load Balancing has both kinds.
## Under the hood
### Which rule?
Round robin is fine for equal, short requests. With very different request times, "least connections" is better. "Power of two choices", pick two at random and take the less busy, is nearly as good and cheap.

### Health checks
A check that only tests "is the process alive" keeps a server with a dead database in the pool. A check that needs every dependency can remove **all** servers at once. Balance this.

### Consistent hashing
To send the same key to the same server, and move few keys when servers change, use a hash ring (see the page on consistent hashing).
## Problem
One server is a single point of failure and has a fixed limit.
## Why
Balancing gives **more capacity** and **higher availability**, and allows changes without downtime.
## Pros and cons
+ Add servers to grow
+ Hides failures from users
- Sticky sessions unbalance load
- Another part to run and pay for
## Worked example
Three servers each handle 100 requests a second. Traffic is 180. One dies: two servers carry 90 each. That works. With 250 traffic it would not: plan capacity for the loss of one server or one zone.
## Code
```python
from itertools import cycle

healthy = {"a": True, "b": False, "c": True}
turn = cycle(healthy)


def pick():
    for server in turn:
        if healthy[server]:
            return server


def least_busy(load):
    return min((s for s in load if healthy[s]), key=load.get)


print([pick() for _ in range(4)])               # ['a', 'c', 'a', 'c']
print(least_busy({"a": 9, "b": 0, "c": 2}))     # c
```
## Questions
? What is the difference between L4 and L7 load balancing?
L4 forwards connections by address and port. L7 understands HTTP and can route by path or header.
? How do you update servers without downtime?
Drain one, update, check health, add back, continue. Old and new versions must work together.
## Critical thinking
? What happens if the balancer itself dies?
Run several, share the address between them, or use a managed service that is spread over zones.
? All servers fail the health check. Should traffic stop?
Many balancers then "fail open" and send to all, because a doubtful server is better than none.
## FAQ
? Do I need sticky sessions?
Only if state lives in server memory. Better: keep state in a shared store or in a signed token.
? Is DNS load balancing enough?
It spreads users roughly, but reacts slowly to failures.
## Quiz
? Which balancer can route /images to other servers than /api?
* Layer 7
- Layer 4
- A switch
- DHCP
= The path is visible only at layer 7.
? Why check health?
* To stop sending traffic to broken servers
- To make servers faster
- To encrypt traffic
- To count users
= Otherwise users get errors.

=== cdn
title: CDN: copies close to users
short: CDN
kind: Concept
aka: content delivery network, edge, caching
summary: Servers in many cities keep copies of your content, so users get it from nearby.
use: Images, video, scripts, downloads; Users far from your servers; Protection from traffic spikes
avoid: Caching private pages by mistake
remember: A hit is served at the edge, a miss goes to the origin; Cache keys and TTL decide what is reused; Version file names to replace content
words: Edge = A server near the user; Origin = Your own server with the true content; Cache hit = The copy was already there; Purge = Delete copies before they expire
like: **Local bakeries** that stock bread from one central kitchen. You buy at the shop around the corner. Only when the shop runs out does a van drive to the kitchen. If the recipe changes, you either wait for old bread to sell out, or give the new loaf a new name.
real: **Video and software downloads.** When millions of people start the same episode, the company's own servers would drown. The CDN's edge servers answer almost all of them. A CDN also absorbs many attack floods, because the attack hits a huge network and not one server.
## What is it?
A CDN is a worldwide set of caches. The user is sent to the nearest one. It answers if it has a fresh copy, and otherwise fetches from the **origin** and keeps it.

### See hit and miss
@ .user~1 !edge *miss | .edge origin +stored | .user~2 !edge +hit :: Only the first request travels far.

### See the cost of distance
@ far: 200~ms~round~trip | near: 10~ms :: Light in fibre is fast but not instant. Many round trips add up.
## Flow
User, Edge, Origin
User > Edge: GET /video.mp4 :: DNS or anycast led the user to a near edge.
Edge > Origin: GET /video.mp4 :: Not cached yet.
Origin -> Edge: 200, max-age=86400 :: The origin allows caching for a day.
Edge -> User: stream the video :: The first user waits a little longer.
User > Edge: GET /video.mp4 :: The next user in the city asks.
Edge -> User: from the cache :: The origin is not involved.
## Concept
### What to cache
| Content | Cache? |
|---|---|
| Images, fonts, scripts with a version in the name | Yes, for a long time |
| News front page | Yes, for seconds |
| Your bank balance | No |

### Cloud names
AWS CloudFront, Azure Front Door, Google Cloud CDN and Media CDN. Independent ones include Cloudflare, Akamai and Fastly.
## Under the hood
### The cache key
The edge stores by URL, and optionally by some headers, cookies or query values. Too many in the key: almost no hits. Too few: one user gets another user's page. This is a real security bug.

### Stale while revalidate
The edge can give a slightly old copy at once and fetch a new one in the background. Users never wait.
## Problem
Long distances make pages slow, and one origin cannot serve a sudden crowd.
## Why
Caching near users lowers delay, load and often bandwidth cost.
## Pros and cons
+ Fast for users everywhere
+ Protects the origin
- Old copies can stay
- Wrong cache rules can leak private data
## Worked example
A page uses `app.js`. You release a fix, but users still have the old file for a day. Name the file by its content, `app.3f9a.js`, and cache it for a year. The HTML points to the new name and is cached only briefly.
## Code
```python
store, origin_calls = {}, 0


def get(url, now, ttl=60):
    global origin_calls
    if url in store and store[url] > now:
        return "hit"
    origin_calls += 1
    store[url] = now + ttl
    return "miss"


print([get("/a.png", t) for t in (0, 10, 59, 61)])  # ['miss', 'hit', 'hit', 'miss']
print(origin_calls)                                  # 2
```
## Questions
? How does a CDN reduce latency?
It answers from a server near the user, so round trips are short.
? How do you update cached content?
Use versioned file names, or purge, or short TTLs for things that change.
## Critical thinking
? The hit rate is 20%. What do you check?
The cache key (random query strings, cookies), short TTLs, and many rarely used files. A second cache layer in front of the origin can help.
? Can a CDN help dynamic pages?
Yes, by ending TLS near the user and using fast long-distance links, even when nothing is cached.
## FAQ
? Is a CDN only for large sites?
No. Many small static sites use one, and GitHub Pages is served through one.
? What is edge computing?
Running small pieces of code at the edge, for example to check a login or rewrite a request.
## Quiz
? What is the origin?
* The server with the true content
- The user's browser
- The nearest edge
- The DNS root
= Edges copy from it.
? What goes wrong if a private page is cached with only the URL as key?
* Another user may see it
- It loads slowly
- It is encrypted twice
- Nothing
= The key must separate users, or the page must not be cached.

=== firewall
title: Firewalls, VPNs and zero trust
short: Firewalls and VPN
kind: Concept
aka: security group, NACL, WAF, IPsec, WireGuard, zero trust
summary: Firewalls allow only wanted traffic, VPNs make an encrypted tunnel, and zero trust checks every request.
use: Any network with data worth protecting; Connecting an office or home to a private network
avoid: One hard outer wall with everything open inside
remember: Deny by default; A stateful firewall allows the answers by itself; Being inside a network should not mean trusted
words: Stateful = Remembers connections; WAF = A firewall that reads web requests; Tunnel = Packets wrapped inside other encrypted packets; Least privilege = Give only the access that is needed
like: A **building with a guard** (firewall) who has a list of who may enter which door. A **private corridor** (VPN) lets a remote worker walk in from home without being seen on the street. **Zero trust** means that even inside, each room checks your badge again.
real: **The 2013 Target breach** started with stolen login data of a heating contractor and spread inside the network to the payment systems. A wall at the edge was not enough. Today, companies separate networks and check identity on every request.
## What is it?
A **firewall** filters packets by rules. A **VPN** carries private traffic through public networks in an encrypted tunnel. **Zero trust** stops trusting a place and checks identity every time.

### See default deny
@ .rules: !443~from~anywhere | !5432~from~app~only | *everything~else~denied :: Only listed traffic passes.

### See the tunnel
@ laptop .→ !encrypted~tunnel .→ gateway .→ private~network :: Outsiders see only the tunnel, not what is inside.
## Flow
Laptop, Gateway, App, Database
Laptop > Gateway: VPN login :: The user proves who they are.
Gateway -> Laptop: tunnel is open :: The laptop gets an inside address.
Laptop > App: GET /report :: The request goes through the tunnel.
App > Database: query on 5432 :: The rule allows only the app to reach the database.
Laptop > Database: connect on 5432 :: A direct try from the laptop.
Database -> Laptop: blocked :: No rule allows it.
## Concept
### Cloud forms
| Level | AWS | Azure | Google Cloud |
|---|---|---|---|
| Around a machine | Security group (stateful) | Network security group | Firewall rules / policies |
| Around a subnet | Network ACL (stateless) | Network security group | Firewall policies |
| Web requests | AWS WAF | Azure WAF | Cloud Armor |

### Kinds of VPN
**Site to site** joins two networks, usually with IPsec. **Remote access** joins one user's device, with IPsec, TLS or WireGuard.
## Under the hood
### Stateful or not
A stateful firewall sees an outgoing request and allows the answer. A stateless one needs a rule for each direction, including the high "ephemeral" ports that answers come back to.

### Zero trust
NIST 800-207 describes it: no implicit trust from network location; verify identity and device for each access; give the least access; record everything.
## Problem
Open networks let one stolen password or one hacked device reach everything.
## Why
Layers of rules limit how far an attacker can go, and make unusual traffic visible.
## Pros and cons
+ Small attack surface
+ Clear record of allowed paths
- Rules grow and become hard to understand
- A VPN trusts the whole inside if nothing else checks
## Worked example
Allow web traffic to the web tier, web to app on 8080, app to database on 5432. Nothing else. If the web server is hacked, it still cannot open the database directly.
## Code
```python
rules = [("internet", "web", 443), ("web", "app", 8080), ("app", "db", 5432)]


def allowed(source, target, port):
    return (source, target, port) in rules          # everything else is denied


print(allowed("internet", "web", 443))              # True
print(allowed("internet", "db", 5432))              # False
print(allowed("web", "db", 5432))                   # False
print(allowed("app", "db", 5432))                   # True
```
## Questions
? What does default deny mean?
Traffic is blocked unless a rule allows it.
? What is the difference between a firewall and a WAF?
A firewall filters addresses and ports. A WAF reads HTTP requests and blocks attacks such as SQL injection patterns.
## Critical thinking
? Is a VPN enough for remote work?
It protects the path, but then the device is often trusted with much. Add per-application identity checks and device checks.
? Who should be able to change firewall rules?
Few people, through reviewed code, with a record. A hand change at night is easy to forget.
## FAQ
? Does HTTPS make a firewall unnecessary?
No. Encryption hides content; it does not decide who may connect.
? What is a bastion host?
One guarded machine used to reach private ones. Cloud services can now replace it with identity-based access.
## Quiz
? What should happen to traffic that matches no rule?
* It is denied
- It is allowed
- It is logged and allowed
- It waits
= That is default deny.
? Which one reads the content of web requests?
* WAF
- Switch
- NAT
- DHCP
= A web application firewall works at layer 7.
