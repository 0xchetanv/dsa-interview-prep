=== cloudnet
title: Cloud networks: VPC and VNet
short: VPC and VNet
kind: Service
aka: VPC, Virtual Network, subnets, peering, Transit Gateway, PrivateLink
summary: Your own private network in the cloud, with subnets, routes, rules and doors to the outside.
use: Every cloud system that is not a single public function
avoid: Overlapping address ranges and public addresses on private parts
remember: AWS and Azure networks are regional, Google's is global; Private by default, open only what is needed; Plan addresses first
words: VPC or VNet = Your private cloud network; Peering = A direct link between two networks; Hub and spoke = One central network that others connect to; Private endpoint = A private address for a cloud service
like: A **gated office park** you design yourself: buildings (subnets), roads with signs (routes), guards at doors (security rules) and a gate to the city (internet gateway).
real: **A typical three-tier app**: a public load balancer, private application servers and a private database. Servers reach the internet for updates through a NAT gateway; nobody can reach them from outside.
## What is it?
A software-defined network (see the SDN pages). You choose address ranges, cut subnets, and set routes and rules.

### See the tiers
@ internet .→ !public:~LB .→ !app~subnet .→ +db~subnet :: Only the first tier is reachable from outside.
## Flow
User, LB, App, DB, NAT
User > LB: HTTPS :: The only public door.
LB > App: forward :: The app has a private address.
App > DB: query :: The rule allows the app subnet only.
App > NAT: download update :: Outbound goes through NAT.
NAT -> App: package :: No inbound path was opened.
## Concept
### The three side by side
| | AWS VPC | Azure VNet | Google Cloud VPC |
|---|---|---|---|
| Scope | Regional | Regional | Global |
| Subnet scope | One zone | Spans zones | Regional |
| Rules | Security groups, network ACLs | Network security groups | Firewall rules and policies |
| Hub | Transit Gateway, Cloud WAN | Virtual WAN, hub VNet with firewall | Network Connectivity Center |
| Private access to services | VPC endpoints, PrivateLink | Private Link, service endpoints | Private Service Connect |
| Link to your site | Site-to-Site VPN, Direct Connect | VPN Gateway, ExpressRoute | Cloud VPN, Cloud Interconnect |

AWS and Azure keep 5 addresses in each subnet; Google keeps 4 in each primary range.

### Outbound defaults changed
For new Azure virtual networks made with API versions released after March 31, 2026, subnets are private by default: add a NAT gateway or another explicit way out.
## Under the hood
### Peering is not transitive
If A peers with B and B with C, A does not reach C through B. Use a hub for many networks.

### How it is built
Virtual switches on each host apply your rules and wrap packets in an overlay. There is no physical firewall that your traffic walks through for security groups.
## Problem
Resources need to talk to each other without being exposed to the whole internet.
## Why
Isolation and clear paths are the base of cloud security.
## Pros and cons
+ Created by code in minutes
+ Fine-grained rules
- Easy to build tangles of peering
- Data transfer between zones and regions can cost money
## Worked example
Plan 10.0.0.0/16 for production and 10.1.0.0/16 for test, not overlapping the office 10.10.0.0/16. In production, three zones: per zone one public /24, one app /22 and one database /24. Leave room to grow.
## Code
```python
from ipaddress import ip_network


def usable(cidr, reserved=5):
    return ip_network(cidr).num_addresses - reserved


def clash(a, b):
    return ip_network(a).overlaps(ip_network(b))


print(usable("10.0.1.0/24"), usable("10.0.1.0/28"))       # 251 11
print(clash("10.0.0.0/16", "10.0.1.0/24"))                # True
print(clash("10.0.0.0/16", "10.1.0.0/16"))                # False
```
## Questions
? What makes a subnet public on AWS?
A route to an internet gateway, and resources with public addresses.
? How do you reach a cloud storage service privately?
Through a private or service endpoint, so traffic stays on the provider's network.
## Critical thinking
? You have 30 accounts that must talk. Full peering?
That is 435 links. Use a transit hub.
? Security group or network ACL?
Start with security groups (stateful, per resource). Add ACLs for broad subnet-level blocks.
## FAQ
? Can one VPC span regions on AWS?
No. Peer or use a transit gateway between regions.
? What is the difference between ExpressRoute and a VPN?
A private line from a provider, against an encrypted tunnel over the internet.
## Quiz
? Which provider's VPC is global?
* Google Cloud
- AWS
- Azure
- None
= Its subnets are regional.
? A peers B and B peers C. Can A reach C?
* Not through that alone
- Yes always
- Only by DNS
- Only at night
= Peering is not transitive.
## Practice
### Find the overlapping ranges | Medium | Sort and sweep
Write `overlaps(cidrs)` that returns `True` if any two IPv4 ranges in the list overlap.
@hint Turn each range into a start and an end number.
@approach Sort by start. If a range starts before or at the largest end seen so far, there is an overlap.
@cost O(n log n).
```python
def overlaps(cidrs):
    spans = []
    for c in cidrs:
        address, prefix = c.split("/")
        start = 0
        for part in address.split("."):
            start = start * 256 + int(part)
        size = 2 ** (32 - int(prefix))
        start -= start % size
        spans.append((start, start + size - 1))
    end = -1
    for start, last in sorted(spans):
        if start <= end:
            return True
        end = max(end, last)
    return False
```
@followup Now return the free gaps inside a given parent range.
@checks
overlaps(["10.0.0.0/24", "10.0.1.0/24"]) == False
overlaps(["10.0.0.0/16", "10.0.9.0/24"]) == True
overlaps(["10.1.0.0/16", "10.0.0.0/8", "11.0.0.0/8"]) == True
overlaps([]) == False

=== cloudedge
title: Traffic in: load balancers, DNS and CDN
short: Cloud load balancing
kind: Service
aka: ALB, NLB, Application Gateway, Front Door, Cloud Load Balancing, Route 53
summary: How user requests find the right region and server in each cloud.
use: Any public application
avoid: Exposing servers directly to the internet
remember: Global entry first, then regional balancing; DNS steers, balancers distribute; Put a WAF at the entry
words: Global load balancer = One entry that serves users worldwide; Anycast = One IP address announced from many places; WAF = A web firewall; Health probe = A check of a backend
like: An **airport**: signs lead you to the right terminal (DNS and global entry), then a queue manager sends you to a free desk (regional balancer).
real: **Multi-region sites** put a global service in front, which ends TLS near the user, blocks attacks and sends requests to the healthy region.
## What is it?
Three layers usually work together: **DNS**, a **global entry** (CDN and global balancer) and a **regional balancer**.

### See the layers
@ user .→ !DNS .→ !global~entry .→ !regional~LB .→ +servers :: Each step narrows the choice.
## Flow
User, DNS, Edge, LB, App
User > DNS: where is shop.com? :: Answer: the edge service.
User > Edge: HTTPS :: TLS ends near the user; WAF checks.
Edge > LB: to healthy region :: Region A is healthy.
LB > App: pick a server :: Least busy one.
App -> User: response :: Back the same way.
## Concept
### Names
| Job | AWS | Azure | Google Cloud |
|---|---|---|---|
| DNS | Route 53 | Azure DNS, Traffic Manager | Cloud DNS |
| Layer 4 | Network Load Balancer | Load Balancer | Network Load Balancer |
| Layer 7 | Application Load Balancer | Application Gateway | Application Load Balancer |
| Global entry and CDN | CloudFront, Global Accelerator | Front Door | Global external Application Load Balancer, Cloud CDN |
| WAF and DDoS | AWS WAF, Shield | WAF, DDoS Protection | Cloud Armor |

### Traffic Manager is DNS
Azure Traffic Manager answers DNS queries; it does not carry the traffic. Front Door does.
## Under the hood
### Failover chain
Health probes at the edge remove a region. DNS-only failover is slower because of caches.

### Real client address
Behind a balancer the server sees the balancer's address. Read the `X-Forwarded-For` header, and trust it only from your own balancer.
## Problem
Users are everywhere and servers fail.
## Why
Layered entry gives speed, protection and failover without client changes.
## Pros and cons
+ Managed and scalable
+ Protection at the edge
- Many product names that overlap
- Each layer adds cost and settings
## Worked example
A site runs in two regions. The edge sends EU users to Europe. Europe fails its probes: all users go to the US region, which must have capacity for them, or it fails too.
## Code
```python
regions = {"eu": {"healthy": True, "near": ["DE", "FR"]}, "us": {"healthy": True, "near": ["US"]}}


def pick(country):
    healthy = [r for r, v in regions.items() if v["healthy"]]
    near = [r for r in healthy if country in regions[r]["near"]]
    return (near or healthy)[0]


print(pick("DE"), pick("US"))          # eu us
regions["eu"]["healthy"] = False
print(pick("DE"))                      # us
```
## Questions
? Why put a CDN or global balancer in front?
To end TLS near the user, cache, block attacks and fail over between regions.
? What is anycast?
Many places announce one IP address and routing takes users to the nearest.
## Critical thinking
? Is active-active better than active-passive?
It uses all capacity and fails over smoothly, but data must be correct in two places.
? All health probes pass but users see errors. Why?
The probe is too shallow. Watch real error rates too.
## FAQ
? Do I need a WAF?
For public web apps it is a sensible default, with rules tuned to avoid blocking real users.
? Where is TLS ended?
Often at the edge or balancer; decide if traffic behind must be encrypted again.
## Quiz
? Which works by DNS answers only?
* Azure Traffic Manager
- Application Gateway
- Network Load Balancer
- A security group
= It does not proxy traffic.
? Which layer can route by URL path?
* Layer 7
- Layer 4
- Layer 2
- DNS
= It reads HTTP.

=== messaging
title: Queues and events: SQS, Service Bus, Pub/Sub
short: Queues and events
kind: Service
aka: SQS, SNS, EventBridge, Kinesis, Service Bus, Event Hubs, Event Grid, Pub/Sub, Kafka
summary: Services that let parts of a system talk without waiting for each other.
use: Work that can happen later; Spikes; Many readers of one event
avoid: A request that needs an answer right now
remember: Queue: one worker per message; Topic: every subscriber gets it; Stream: keeps an ordered log you can re-read; Expect duplicates
words: Producer and consumer = Who sends and who receives; Dead letter queue = Where failing messages go; Visibility timeout = The time a taken message is hidden from others; Ordering key = Messages with one key keep their order
like: A **kitchen ticket rail** (queue): each ticket is cooked once. A **loudspeaker** (topic): everyone hears. A **diary** (stream): you can go back and read again.
real: **An online order** is put on a queue or topic; payment, e-mail and warehouse services each work at their own speed. If e-mail is down, orders still go through.
## What is it?
A sender hands a message to a managed service and continues. Receivers take it when ready.

### See the three shapes
@ queue: msg .→ !one~worker | topic: msg .→ !A !B !C | stream: 1 2 3 4 .↑ reader :: Choose by who needs it and whether to replay.
## Flow
Shop, Queue, Worker
Shop > Queue: send order 42 :: The shop answers the user at once.
Worker > Queue: receive :: The message is hidden for others.
Worker > Worker: process :: It takes a few seconds.
Worker > Queue: delete order 42 :: Only now is it gone.
Worker > Queue: crash before delete :: Another time: the message reappears.
## Concept
### Which service
| Need | AWS | Azure | Google Cloud |
|---|---|---|---|
| Queue | SQS | Queue Storage, Service Bus | Pub/Sub, Cloud Tasks |
| Publish to many | SNS | Service Bus topics | Pub/Sub |
| Event routing | EventBridge | Event Grid | Eventarc |
| Stream | Kinesis, MSK (Kafka) | Event Hubs | Pub/Sub, Managed Service for Apache Kafka |

### Limits worth knowing
An SQS message is at most 1 MiB, and is kept 4 days by default, up to 14. A Pub/Sub message can be up to 10 MB. Service Bus allows 256 KB in the standard tier and more in premium. For big data, store it in object storage and send a link.
## Under the hood
### At least once
Most services can deliver a message more than once. Consumers must be **idempotent**. "Exactly once" options exist with limits and do not cover your own side effects.

### Order
Order costs throughput. Ask for it only per key, for example per customer (FIFO queues, sessions, ordering keys, partitions).
## Problem
If every part calls every other directly, one slow part slows everything.
## Why
A buffer between them absorbs spikes and outages.
## Pros and cons
+ Loose coupling and smooth load
+ Retries built in
- Results come later
- Duplicates, order and poison messages to handle
## Worked example
Orders arrive at 100 a second in a sale; a worker handles 10 a second. With 2 workers the queue grows by 80 a second: 48,000 after ten minutes. With 12 workers it shrinks. Watch queue age and scale on it.
## Code
```python
def backlog(seconds, arrive, workers, per_worker):
    return max(0, (arrive - workers * per_worker) * seconds)


handled = []


def consume(message_id):
    if message_id not in handled:
        handled.append(message_id)


for m in (1, 2, 1):
    consume(m)
print(backlog(600, 100, 2, 10), backlog(600, 100, 12, 10))  # 48000 0
print(handled)                                              # [1, 2]
```
## Questions
? Queue or topic?
A queue gives each message to one consumer. A topic gives it to all subscribers.
? Why must consumers be idempotent?
A message may arrive twice after a timeout or retry.
## Critical thinking
? A message always fails. What happens without a dead letter queue?
It is retried again and again, wasting work and blocking others.
? When do you choose a stream over a queue?
When several consumers must read the same data or replay the past.
## FAQ
? Is Kafka a queue?
It is a log. Consumers keep their position and share partitions.
? How do I update a database and send a message safely?
Use the outbox pattern: write both in one database transaction, then publish.
## Quiz
? What goes to a dead letter queue?
* Messages that keep failing
- New messages
- Deleted users
- Logs
= So they can be checked.
? What does a visibility timeout do?
* Hides a taken message from others for a while
- Deletes it
- Encrypts it
- Orders it
= If not deleted in time, it returns.
