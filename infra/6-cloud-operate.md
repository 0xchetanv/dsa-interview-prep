=== iam
title: Identity and access: who may do what
short: Identity and access
kind: Service
aka: IAM, RBAC, Entra ID, roles, policies, service accounts
summary: Every request is checked: who is asking, what they want, on which resource.
use: Every account, always
avoid: Shared passwords, long-lived keys and admin rights "to make it work"
remember: Least privilege; Use roles and short-lived credentials; An explicit deny wins
words: Principal = The one asking; Policy = A document of allowed actions; Role = A set of permissions that can be taken on; MFA = A second proof besides the password
like: **Hotel key cards.** The card says which doors open and until when. Staff get cards for their job only, and a lost card stops working.
real: **Leaked access keys** in public code repositories are found by attackers within minutes, and used to start expensive machines. Short-lived credentials and secret scanning prevent most of this.
## What is it?
The cloud checks each API call: **authentication** (who are you) and **authorization** (are you allowed).

### See a decision
@ .request .→ !deny~rule? +no .→ !allow~rule? +yes .→ +allowed :: Without an allow, the answer is no.
## Flow
App, Identity, Storage
App > Identity: I am service "orders" :: It proves itself with its attached identity.
Identity -> App: token, 1 hour :: Short-lived.
App > Storage: read file + token :: The token goes with the call.
Storage > Identity: may orders read it? :: Policies are checked.
Identity -> Storage: yes :: Allowed by its role.
Storage -> App: file :: No password was stored.
## Concept
### Names
| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Directory of people | IAM Identity Center | Entra ID | Cloud Identity |
| Permissions | IAM policies | Azure RBAC | IAM roles and bindings |
| Identity for code | IAM role | Managed identity | Service account |
| Guard rails | SCPs, permissions boundaries | Azure Policy, management groups | Organization Policy, deny policies |

### Evaluation
In AWS an explicit deny overrides any allow, and an SCP can limit but never grant. Google Cloud has deny policies that are checked before allow. Azure RBAC adds up role assignments, with deny assignments in some cases.
## Under the hood
### Federation
Outside systems, such as a CI pipeline, can swap their own signed token for a cloud token (OpenID Connect). No long-lived key exists to steal.

### Just in time
Give admin rights only for an hour, on request, with a record.
## Problem
Many people and programs need access, and every extra right is a risk.
## Why
Exact, temporary rights limit what a mistake or theft can do.
## Pros and cons
+ Fine control and audit records
+ No passwords in code
- Policies are hard to read
- Too strict slows people; too loose is dangerous
## Worked example
A function needs to read one bucket. Give it: read objects, on that bucket only. Not "storage admin". If its code is hacked, the attacker can read that bucket and nothing else.
## Code
```python
def decide(action, allow, deny):
    if action in deny:
        return "deny"                     # explicit deny wins
    return "allow" if action in allow else "deny"


allow = {"s3:GetObject", "s3:DeleteObject"}
deny = {"s3:DeleteObject"}
print(decide("s3:GetObject", allow, deny))       # allow
print(decide("s3:DeleteObject", allow, deny))    # deny
print(decide("s3:PutObject", allow, deny))       # deny
```
## Questions
? What is least privilege?
Give only the rights needed for the task, only as long as needed.
? What is the difference between authentication and authorization?
Proving who you are, against deciding what you may do.
## Critical thinking
? A developer asks for admin "to debug". What do you offer?
A time-limited role with the needed read rights and logging.
? How do you find unused rights?
Access analyzers and last-used data, then remove them.
## FAQ
? Is a role a user?
No. It is a set of rights that a user or program takes on.
? What is SSO?
One sign-in for many systems.
## Quiz
? Which wins, an allow or an explicit deny?
* The deny
- The allow
- The newest
- The longer one
= Deny overrides.
? What should a program use in place of a stored key?
* Its own cloud identity
- A shared password
- A key in the code
- The root user
= Short-lived tokens.
## Practice
### Policy check with wildcards | Easy | Matching rules
`rules` is a list of `(effect, pattern)` with effect `"allow"` or `"deny"`. A pattern ending in `*` matches every action that starts with the text before it. Write `allowed(rules, action)`: true only if some allow matches and no deny matches.
@hint Check denies and allows separately.
@approach Write one `matches` helper, then `any` for allow and `any` for deny.
@cost O(rules).
```python
def allowed(rules, action):
    def matches(pattern):
        return action.startswith(pattern[:-1]) if pattern.endswith("*") else action == pattern
    hit = {effect for effect, pattern in rules if matches(pattern)}
    return "allow" in hit and "deny" not in hit
```
@followup Add resources, and conditions such as the time of day.
@checks
allowed([("allow", "s3:*")], "s3:GetObject") == True
allowed([("allow", "s3:*"), ("deny", "s3:Delete*")], "s3:DeleteObject") == False
allowed([("allow", "s3:GetObject")], "s3:PutObject") == False
allowed([], "x") == False

=== secrets
title: Secrets and encryption keys
short: Secrets and keys
kind: Service
aka: KMS, Key Vault, Secrets Manager, Secret Manager, envelope encryption
summary: Passwords and keys live in a managed vault; data is encrypted with keys that you control.
use: Any password, token, certificate or encrypted data
avoid: Secrets in code, images or environment files in a repository
remember: Store, limit access, rotate, record; Envelope encryption: a data key locked by a master key; Deleting a key can lose the data
words: Secret = A value that must stay private; KMS = Key management service; Envelope encryption = Encrypt data with a key, then encrypt that key; Rotation = Replacing a secret regularly
like: A **hotel safe with a log**. Guests do not write the code on the door. The desk records who opened what, and the code is changed regularly.
real: **Secret scanning on code hosts** finds keys pushed by mistake. The fix is not to delete the commit but to **revoke and replace** the key, because it must be assumed stolen.
## What is it?
A **secret manager** stores secrets and hands them to allowed identities. A **key management service** keeps encryption keys and uses them without giving them out.

### See the envelope
@ data .→ !data~key~encrypts | data~key .→ !master~key~(in~KMS) :: Only a small key is sent to KMS.
## Flow
App, KMS, Storage
App > KMS: give me a data key :: KMS returns a key plain and locked.
App > App: encrypt the file :: With the plain key, then forget it.
App > Storage: save file + locked key :: The plain key is never stored.
App > KMS: unlock the data key :: Later, to read. Access is checked.
KMS -> App: plain data key :: The call is recorded.
## Concept
### Names
| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Secrets | Secrets Manager, Parameter Store | Key Vault | Secret Manager |
| Keys | KMS, CloudHSM | Key Vault keys, Managed HSM | Cloud KMS, Cloud HSM |
| Certificates | Certificate Manager (ACM) | Key Vault certificates | Certificate Manager |

Providers encrypt stored data by default. **Customer-managed keys** let you control and revoke.
## Under the hood
### Rotation without downtime
Keep two valid versions for a while: create the new one, move users to it, then disable the old.

### Deleting keys
Losing a key means losing all data locked with it. That is why deletion has a waiting period.
## Problem
Secrets copied into code and chat are leaked sooner or later.
## Why
A central vault gives access control, records and rotation.
## Pros and cons
+ One place to control and audit
+ Easy rotation
- Another dependency at startup
- Calls and limits to manage: cache briefly
## Worked example
A database password leaks. With a vault: create a new password, update the secret, apps read it again, disable the old one. Without it: search every server and repository by hand.
## Code
```python
def xor(data, key):                      # a toy cipher, only to show the idea
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


master, data_key = b"MASTER", b"k9x2"
stored = (xor(b"salary", data_key), xor(data_key, master))

opened_key = xor(stored[1], master)
print(xor(stored[0], opened_key))        # b'salary'
print(stored[0] == b"salary")            # False
```
## Questions
? What is envelope encryption?
Data is encrypted with a data key, and the data key is encrypted with a master key kept in KMS.
? What do you do when a secret leaks?
Revoke and replace it, then check what it accessed.
## Critical thinking
? Is an environment variable a safe place?
Better than code, but visible to the process, crash dumps and some tools. Fetch from a vault when you can.
? Should every team share one vault?
Separate them by environment and application, so access stays narrow.
## FAQ
? Does encryption at rest protect against a stolen app login?
No. The app decrypts for whoever it lets in.
? Never write your own cipher?
Right. Use the provided ones. The code here is only a toy.
## Quiz
? What is stored next to the encrypted file in envelope encryption?
* The encrypted data key
- The plain master key
- The password
- Nothing
= The plain key is not kept.
? First step after a key is pushed to a public repository?
* Revoke it
- Delete the commit and wait
- Rename the file
- Nothing
= Assume it is stolen.

=== observability
title: Monitoring: metrics, logs and traces
short: Monitoring
kind: Service
aka: CloudWatch, Azure Monitor, Cloud Monitoring, OpenTelemetry, SLO
summary: Three kinds of signals tell you if the system works, what happened and where the time went.
use: Every system that someone depends on
avoid: Alerts on everything: people stop reading them
remember: Metrics show that, logs show what, traces show where; Alert on user pain; Set targets
words: Metric = A number over time; Trace = The path of one request through services; SLI and SLO = The measure and the target; Error budget = How much failure the target allows
like: A **car dashboard** (metrics), the **mechanic's notebook** (logs) and a **GPS track of one trip** (trace).
real: **Teams with many services** use tracing to find that a slow page spends most of its time waiting for one slow call, which no single service's logs would show.
## What is it?
The system sends signals; tools store, show and alert on them.

### See one trace
@ request .→ api~20ms .→ !db~180ms .→ done :: The longest step is visible at once.
## Flow
App, Collector, Monitor, Engineer
App > Collector: metrics, logs, traces :: Sent by a library such as OpenTelemetry.
Collector > Monitor: store :: The cloud service keeps them.
Monitor > Monitor: error rate above 1%? :: A rule checks.
Monitor > Engineer: page! :: The person on call is told.
Engineer > Monitor: open the trace :: It shows the slow step.
## Concept
### Names
| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Metrics and alerts | CloudWatch | Azure Monitor | Cloud Monitoring |
| Logs | CloudWatch Logs | Log Analytics | Cloud Logging |
| Traces | X-Ray | Application Insights | Cloud Trace |
| Audit of API calls | CloudTrail | Activity log | Cloud Audit Logs |

**OpenTelemetry** is an open standard to send these signals to any of them.
## Under the hood
### Four golden signals
Latency, traffic, errors and saturation (from Google's SRE book).

### Percentiles
An average hides slow users. Watch p95 or p99.

### Cost
Logs and high-cardinality metrics (a label per user) can cost more than the app. Sample and set retention.
## Problem
Without signals you learn about failures from customers.
## Why
Good signals shorten the time to notice and to fix.
## Pros and cons
+ Faster repair
+ Facts for capacity and design
- Cost and noise
- Secrets and personal data can leak into logs
## Worked example
SLO: 99.9% of requests succeed in 30 days. With 10 million requests, 10,000 may fail. If 6,000 failed in the first week, slow down risky releases.
## Code
```python
def percentile(values, p):
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(len(ordered) * p / 100))]


def budget_left(total, slo, failed):
    return round(total * (1 - slo)) - failed


times = [20] * 95 + [900] * 5
print(sum(times) / len(times), percentile(times, 50), percentile(times, 99))  # 64.0 20 900
print(budget_left(10_000_000, 0.999, 6000))      # 4000
```
## Questions
? What are the three pillars of observability?
Metrics, logs and traces.
? Why percentiles instead of averages?
Averages hide the slow tail that real users feel.
## Critical thinking
? What should wake someone at night?
Something that hurts users now and needs a person. The rest can wait.
? Logs cost too much. What do you cut?
Debug noise, repeated lines and long retention; sample successful requests.
## FAQ
? Is an audit log the same as an app log?
No. It records who changed what in the cloud.
? What is a runbook?
Written steps for a known alert.
## Quiz
? Which signal shows the path of one request?
* A trace
- A metric
- A bill
- A tag
= It links the steps.
? What is an error budget?
* The failure the target allows
- Money for errors
- A log file
- A retry count
= 100% minus the SLO.

=== iac
title: Infrastructure as code: Terraform, CloudFormation, Bicep
short: Infrastructure as code
kind: Concept
aka: Terraform, OpenTofu, CloudFormation, CDK, Bicep, Infrastructure Manager
summary: Describe cloud resources in files, and let a tool make the cloud match them.
use: Anything you must create more than once or review
avoid: Hand edits in the console on managed resources
remember: Declare the wanted state; Review the plan before apply; Protect the state file
words: Declarative = Say what you want, not the steps; Plan = The preview of changes; State = The tool's record of what it made; Drift = Reality differs from the files
like: An **architect's drawing**. Builders follow it, changes are drawn first, and you can build the same house again.
real: **A mistake in a plan can delete a database.** Teams run the plan in a pull request, require approval, and protect important resources from deletion.
## What is it?
You write files; the tool compares them with reality and creates, changes or deletes.

### See the plan
@ file: 3~servers | cloud: 2 .→ plan: +1~create :: Review before it happens.
## Flow
Dev, Repo, Tool, Cloud
Dev > Repo: change the file :: Add a subnet.
Repo > Tool: run plan :: In a pull request.
Tool > Cloud: read current state :: Compare.
Tool -> Dev: 1 to add, 0 to destroy :: A person reviews.
Tool > Cloud: apply :: After approval.
## Concept
### Tools
| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Native | CloudFormation, CDK | ARM templates, Bicep | Infrastructure Manager (runs Terraform) |
| Cross-cloud | Terraform, OpenTofu, Pulumi | same | same |

Google's older Deployment Manager reached end of support on March 31, 2026.
## Under the hood
### State
Terraform keeps a state file that may contain secrets. Store it remotely, encrypted, with a lock so that two people cannot apply at once.

### Order
The tool builds a graph of which resource needs which and creates them in that order: a topological sort.
## Problem
Hand-built systems cannot be rebuilt exactly, and nobody knows who changed what.
## Why
Files give history, review and repeatable environments.
## Pros and cons
+ Reviewable and repeatable
+ Easy to rebuild
- State and drift to manage
- A wrong file changes many things at once
## Worked example
Someone opens a port by hand at night. The next plan shows the difference. Either put it into the file, or let apply close it again.
## Code
```python
def plan(wanted, actual):
    return {"create": sorted(wanted.keys() - actual.keys()),
            "delete": sorted(actual.keys() - wanted.keys()),
            "change": sorted(k for k in wanted.keys() & actual.keys() if wanted[k] != actual[k])}


wanted = {"vm1": "small", "vm2": "large", "db": "v16"}
actual = {"vm1": "small", "vm2": "small", "old": "x"}
print(plan(wanted, actual))     # {'create': ['db'], 'delete': ['old'], 'change': ['vm2']}
```
## Questions
? What does declarative mean here?
You describe the result; the tool works out the steps.
? What is drift?
Reality no longer matches the files.
## Critical thinking
? Terraform or the native tool?
Native gets new features first and keeps no separate state for you to manage; Terraform works across clouds with one language.
? How do you split a large setup?
By team and life cycle, so a mistake in one part cannot destroy another.
## FAQ
? Is Terraform open source?
Its licence changed in 2023; OpenTofu is the open-source fork.
? Can I import existing resources?
Yes, most tools can.
## Quiz
? What should you read before apply?
* The plan
- The DNS zone
- The bill
- The logs of last year
= It shows what will change.
? Why lock the state?
* To stop two changes at once
- To hide prices
- To speed DNS
- To delete resources
= Concurrent writes break it.

=== resilience
title: Disaster recovery: getting back after failure
short: Disaster recovery
kind: Concept
aka: RPO, RTO, backup, multi-region, failover
summary: Decide how much data and time you may lose, then choose a design that meets it, and test it.
use: Any system where loss or downtime costs money or trust
avoid: An expensive two-region design for something that may be down for a day
remember: RPO is data lost, RTO is time down; Replication copies mistakes too, so keep backups; Untested recovery is only hope
words: RPO = Recovery point objective: how much recent data may be lost; RTO = Recovery time objective: how long until working; Pilot light = Only the core runs in the second region; Blast radius = How far a failure spreads
like: **Spare tyres and insurance.** A spare in the boot gets you moving in minutes; a second car ready in the drive is faster and costs far more.
real: **A wrong delete is replicated to every copy at once.** Teams that survive this kept point-in-time backups in another account.
## What is it?
You choose targets and then a level of preparation.

### See the levels
@ backup/restore .→ pilot~light .→ warm~standby .→ active-active :: Faster recovery, higher cost.
## Flow
Region1, Region2, DNS, Team
Region1 > Region2: copy data :: Asynchronous replication.
Region1 > Region1: fails :: The whole region is unreachable.
Team > Region2: promote database :: The standby becomes primary.
Team > DNS: point to Region2 :: Users are moved.
Region2 -> Team: serving :: Time from failure to here is the RTO.
## Concept
### Choose a level
| Level | RTO | Cost |
|---|---|---|
| Backup and restore | Hours or more | Low |
| Pilot light | Tens of minutes | Low to medium |
| Warm standby | Minutes | Medium |
| Active-active | Near zero | High |

Tools: AWS Backup and Elastic Disaster Recovery, Azure Backup and Site Recovery, Google Cloud Backup and DR.
## Under the hood
### Hidden dependencies
Recovery fails on small things: an image only in the first region, a quota too low, a secret not copied, a console that needs the failed region. Practice finds them.

### Who decides
Failover can lose data. Decide in advance who may press the button.
## Problem
Regions, people and software fail, and without a plan the first test is the real event.
## Why
Clear targets make the cost a business choice.
## Pros and cons
+ Predictable recovery
+ Protection against mistakes and attacks
- Money for idle capacity
- Regular practice takes time
## Worked example
Nightly backup: RPO 24 hours. A shop cannot lose a day of orders: add point-in-time recovery, RPO minutes. It can be down an hour: warm standby is enough, no active-active.
## Code
```python
def level(rto_minutes):
    if rto_minutes < 1:
        return "active-active"
    if rto_minutes < 15:
        return "warm standby"
    if rto_minutes < 60:
        return "pilot light"
    return "backup and restore"


for m in (0.5, 5, 30, 600):
    print(level(m))                   # active-active / warm standby / pilot light / backup and restore
```
## Questions
? What are RPO and RTO?
The most data you may lose, and the longest you may be down.
? Why are replicas not backups?
A deletion or corruption is copied to them immediately.
## Critical thinking
? How do you test recovery without risk?
Restore into a separate account on a schedule, and run game days.
? Do you need multi-cloud for disaster recovery?
Rarely. Multi-region usually covers the risk with far less complexity.
## FAQ
? Is high availability the same as disaster recovery?
No. The first handles small failures by itself; the second handles large ones.
? Where do backups go?
Another region and account, with immutability.
## Quiz
? Which target says how much data may be lost?
* RPO
- RTO
- SLA
- TTL
= Point, not time.
? What is missing if you never restored a backup?
* Proof that it works
- A larger disk
- A new region
- A DNS record
= Test it.

=== cloudcost
title: Cloud cost: paying for what you use
short: Cloud cost
kind: Concept
aka: FinOps, egress, savings plans, reservations, tagging
summary: Know what drives the bill, give every cost an owner, and remove waste.
use: From the first day, not after the surprise
avoid: Saving small money at the price of reliability or many engineer hours
remember: Compute, storage, data transfer; Tag everything; Right-size before you commit
words: Egress = Data leaving a zone, region or cloud; Commitment discount = Lower price for promised use; Right-sizing = Choosing a size that fits the load; FinOps = Teams managing cloud cost together
like: A **household electricity bill**. You find the heater left on (idle resources), use the night rate (discounts) and put a meter on each room (tags).
real: **Common surprises**: forgotten test machines, unattached disks, old snapshots, NAT and cross-region traffic, and logs kept for ever.
## What is it?
Cloud bills follow usage. Cost control is measuring, assigning and reducing.

### See the levers
@ !remove~idle .→ !right-size .→ !commit .→ !redesign :: Do the cheap steps first.
## Flow
Team, Cloud, Budget, Owner
Team > Cloud: create with tags :: Owner and project are set.
Cloud > Budget: daily cost :: Usage is summed.
Budget > Owner: 80% reached :: An early alert.
Owner > Cloud: stop idle test VMs :: The waste is removed.
## Concept
### Tools
| | AWS | Azure | Google Cloud |
|---|---|---|---|
| See cost | Cost Explorer | Cost Management | Cloud Billing reports |
| Alerts | Budgets | Budgets | Budgets and alerts |
| Discounts | Savings Plans, Spot | Reservations, savings plan, Spot | Committed use, Spot |

A budget **alert** does not stop spending by itself.
## Under the hood
### Unit cost
Watch cost per order or per user. A growing bill with flat unit cost can be healthy growth.

### Data transfer
Traffic in is usually free; traffic out and between zones or regions often is not. Keep chatty parts close and use private endpoints.
## Problem
Anyone can create resources in seconds, and nobody sees the price at that moment.
## Why
Visibility and owners keep the flexibility without waste.
## Pros and cons
+ Lower bills, better design
+ Clear responsibility
- Work to tag and review
- Commitments can lock in the wrong size
## Worked example
A test cluster runs all week but is used 50 hours. Stopping it outside those hours saves about 70% of its compute cost.
## Code
```python
def saved_percent(used_hours, week_hours=168):
    return round(100 * (1 - used_hours / week_hours))


def committed(on_demand, discount, used_share):
    return round(on_demand * (1 - discount)), round(on_demand * used_share)


print(saved_percent(50))             # 70
print(committed(1000, 0.4, 0.5))     # (600, 500)
print(committed(1000, 0.4, 0.9))     # (600, 900)
```
## Questions
? What drives most cloud bills?
Compute, storage and data transfer, plus managed service usage.
? When does a commitment discount pay off?
When the use is steady enough: here, above 60% of the time at a 40% discount.
## Critical thinking
? The bill doubled this month. How do you search?
Group by service, account, region and tag; find the step date; match it with deployments.
? Is serverless always cheaper?
No. With steady high load a fixed machine can be cheaper.
## FAQ
? Can I set a hard spending limit?
Mostly not by default; use alerts, quotas and automation.
? What is showback?
Showing each team its cost without charging it.
## Quiz
? Which step comes before buying commitments?
* Right-sizing
- Adding regions
- Deleting logs of today
- More machines
= Do not commit to waste.
? Does a budget alert stop resources?
* No, not by itself
- Yes always
- Only at night
- Only for storage
= It informs.
