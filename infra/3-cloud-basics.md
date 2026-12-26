=== cloudmodel
title: Cloud basics: who manages what
short: Cloud basics
kind: Concept
aka: IaaS, PaaS, SaaS, shared responsibility
summary: In the cloud you rent computers and services by API, and the work is split between the provider and you.
use: Demand changes; You want services that someone else operates; You must start quickly
avoid: Steady, predictable load where own hardware is clearly cheaper and you can run it
remember: The more managed the service, the less you operate; You are always responsible for your data and access; Pay for what runs, even if idle
words: IaaS = Rent machines, disks and networks; PaaS = Rent a platform and give it your code; SaaS = Use finished software; Elastic = Grows and shrinks with demand
like: **Food at home or out.** Buying ingredients and cooking is your own data centre. A rented kitchen is IaaS. A meal kit is PaaS: you only cook. A restaurant is SaaS. In every case you still decide who sits at your table.
real: **A start-up launches in an afternoon** on a managed database and a serverless platform, with no server to patch. The famous failures are often on the customer's side of the line: a storage bucket left open to the public exposes millions of records.
## What is it?
A cloud provider runs data centres and offers computers, storage, networks and services through APIs. You create them in minutes and pay for use.

### See the ladder
@ !IaaS .→ !PaaS .→ +SaaS :: Each step gives the provider more of the work.

### See the split
@ *you: data, identities, settings | !provider: buildings, hardware :: The line moves with the service type, but your data and access stay yours.
## Flow
You, Portal, Provider, Server
You > Portal: create a VM :: You ask through a web page, command line or code.
Portal > Provider: API call :: Everything in a cloud is an API call.
Provider > Server: start it :: The provider places it on real hardware.
Server -> Provider: running :: The machine is ready.
Provider -> You: address + bill :: You pay for the time it exists.
## Concept
### Who does what
| Layer | IaaS | PaaS | SaaS |
|---|---|---|---|
| Data and access | You | You | You |
| Application | You | You | Provider |
| Operating system | You | Provider | Provider |
| Hardware and buildings | Provider | Provider | Provider |

### Examples
| Kind | AWS | Azure | Google Cloud |
|---|---|---|---|
| IaaS | EC2 | Virtual Machines | Compute Engine |
| PaaS | Elastic Beanstalk, Lambda | App Service, Functions | App Engine, Cloud Run |
| SaaS | Amazon Connect | Microsoft 365 | Google Workspace |
## Under the hood
### How sharing works
One physical server runs many customers' virtual machines, separated by a **hypervisor**. Providers build their own chips and cards to keep this safe and fast, for example the AWS Nitro system.

### Portability
Virtual machines and containers move fairly easily. Managed services differ in behaviour, so moving them means changing code. Use them when the time they save is worth this.
## Problem
Buying hardware takes weeks, you must guess the peak, and idle machines still cost money.
## Why
Renting by API turns a large guess into small, reversible steps.
## Pros and cons
+ Start in minutes, grow on demand
+ Managed services remove toil
- Costs can grow without notice
- Dependence on one provider's services
## Worked example
A shop needs 2 servers normally and 20 for one week a year. Own hardware: buy 20 and leave 18 idle. Cloud: run 2 and add 18 for that week. If instead 20 are busy all year, owning or long-term discounts may be cheaper. Do the numbers.
## Code
```python
def yearly(servers, weeks, price_per_week):
    return servers * weeks * price_per_week


own_peak = yearly(20, 52, 30)
elastic = yearly(2, 52, 50) + yearly(18, 1, 50)
print(own_peak, elastic)                      # 31200 6100
print(yearly(20, 52, 30) < yearly(20, 52, 50))  # True
```
## Questions
? What is the shared responsibility model?
The provider secures the cloud itself; you secure what you put in it: data, identities, settings and, for virtual machines, the operating system.
? What is the difference between IaaS and PaaS?
With IaaS you manage the operating system. With PaaS you give code or a container and the provider runs it.
## Critical thinking
? Is the cloud always cheaper?
No. It is cheaper for changing or small loads. Large steady loads need discounts or a comparison with own hardware.
? Who is at fault if a public bucket leaks data?
The customer: access settings are on their side. Providers add defaults that block public access to help.
## FAQ
? What is multi-cloud?
Using more than one provider. It reduces one risk and adds skills, cost and complexity.
? What is hybrid cloud?
Own data centre and cloud connected and used together.
## Quiz
? Who patches the operating system of a virtual machine?
* You
- The provider
- Nobody
- The DNS server
= That is the IaaS line.
? What is always your responsibility?
* Your data and who can access it
- The building
- The cooling
- The physical network
= This never moves to the provider.

=== regions
title: Regions and zones: where things run
short: Regions and zones
kind: Concept
aka: availability zone, high availability, edge location
summary: A region is an area with data centres; zones are separate parts of it that fail independently.
use: Every design that must stay up
avoid: Spreading over regions before one region with several zones is done well
remember: Zone: one data centre group fails; Region: several zones; Replication across regions adds delay
words: Region = A geographic area with several data centres; Availability zone = One or more data centres with their own power and cooling; Latency = Delay; Data residency = Rules about where data may be stored
like: A **city with several power grids**. A zone is one grid: it can fail alone. A region is the city. Another city is another region: safer from a citywide disaster, but farther away, so letters take longer.
real: **Zone and region outages happen.** Applications spread across zones usually keep running when one zone fails. A problem in a heavily used region can still affect many companies that run only there.
## What is it?
Providers have many **regions**. Most have several **availability zones**: physically separate, with their own power, cooling and network, close enough for fast copies.

### See the levels
@ !region .→ zone~1 zone~2 zone~3 :: Put copies in different zones.

### See the trade
@ same~zone: fastest | across~zones: ~ms | across~regions: tens~to~hundreds~ms :: Distance costs time.
## Flow
User, LB, ZoneA, ZoneB
User > LB: request :: The load balancer spans the zones.
LB > ZoneA: send :: Zone A answers for now.
LB > ZoneA: health check :: Suddenly there is no answer.
LB > ZoneB: send instead :: Zone B takes all traffic.
ZoneB -> User: response :: The user sees little or nothing.
## Concept
### Names
| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Area | Region | Region | Region |
| Separate part | Availability Zone | Availability zone | Zone |
| Points near users | Edge locations | Edge (Front Door) | Edge points of presence |

### Scopes matter
Each service is zonal, regional or global. A zonal disk or virtual machine dies with its zone. A regional service keeps copies in several zones for you. Check this for every service you choose.
## Under the hood
### Fast copies
Zones in a region are far enough apart not to fail together, yet close enough that data can be written to two zones before answering (synchronous). Azure says its zones are typically several kilometres and usually within 100 km apart; AWS says up to about 100 km.

### Across regions
Copies are usually **asynchronous**: the far region lags a little, and a disaster can lose the last seconds.

### Not every region has everything
Some regions have no zones or lack a service. Check before you choose.
## Problem
Any single building can lose power, network or cooling.
## Why
Spreading copies over zones turns a data centre failure into a small event.
## Pros and cons
+ Higher availability
+ Data close to users
- Cross-zone and cross-region traffic can cost money
- More copies to keep correct
## Worked example
Each server is up 99.5% of the time. Two in different zones, assuming independent failures: both down 0.005 x 0.005, so 99.9975% up. In the same rack their failures are not independent, and the number is wrong.
## Code
```python
def together(availability, copies):
    return 1 - (1 - availability) ** copies


def downtime_minutes_per_year(availability):
    return round((1 - availability) * 365 * 24 * 60)


print(round(together(0.995, 2), 6))               # 0.999975
print(downtime_minutes_per_year(0.995))           # 2628
print(downtime_minutes_per_year(together(0.995, 2)))  # 13
```
## Questions
? What is an availability zone?
An isolated part of a region, with separate power and network.
? Why not put everything in one zone?
One failure takes down everything.
## Critical thinking
? Two zones or three?
Three allows a majority vote for databases and loses only a third of capacity when one fails.
? Your users are in Europe and India. How do you place data?
Think about delay and legal rules. Serve reads from nearby copies, and decide where writes happen.
## FAQ
? Do zones share names between accounts?
Not always: in AWS, zone "a" may be a different building for another account. Use zone IDs to compare.
? Is a region a single data centre?
No, several.
## Quiz
? What fails independently inside a region?
* Availability zones
- Accounts
- Users
- DNS records
= That is their purpose.
? Why are cross-region copies usually asynchronous?
* Waiting for a far copy makes writes slow
- They are not allowed
- Zones are missing
- It costs nothing
= Distance adds delay.

=== aws
title: AWS: how it is organised
short: AWS overview
kind: Service
aka: Amazon Web Services, account, organization, IAM
summary: AWS is built around accounts, grouped in an organization, with services in regions.
use: You design or review a system on AWS
avoid: Putting every team and environment into one account
remember: The account is the main boundary; Organizations and SCPs set limits above accounts; Most resources belong to a region
words: Account = A container for resources and billing; Organization = A tree of accounts; ARN = The unique name of a resource; SCP = A guard rail that limits what accounts can do
like: A **company campus**. Each account is its own building with its own keys and bill. The campus office (organization) sets rules that no building may break, such as "no open doors at night".
real: **Large companies run hundreds of AWS accounts**: one for production, one for testing, one for logs and one for security for each team. A mistake or a leaked key in one account cannot reach the others.
## What is it?
You create resources in an **account**, in a **region**. Each resource has a unique **ARN**. **AWS Organizations** arranges accounts in groups called organizational units.

### See the tree
@ !organization | .OU~prod .OU~test | account account :: Policies flow down the tree.

### Core services to know
@ !compute EC2 Lambda | !data S3 RDS | !network VPC ELB :: Start with these.
## Flow
Dev, IAM, S3, Org
Dev > IAM: sign in, assume role :: People get temporary credentials.
IAM -> Dev: temporary keys :: They expire by themselves.
Dev > S3: put object :: The request is signed.
S3 > Org: allowed by SCPs? :: Guard rails are checked.
Org -> S3: yes :: And the role's policy must also allow it.
S3 -> Dev: 200 stored :: The action succeeds.
## Concept
### The service map
| Need | Service |
|---|---|
| Virtual machines | EC2 |
| Containers | ECS, EKS, Fargate (no servers to manage) |
| Functions | Lambda |
| Files and objects | S3, EBS, EFS |
| Databases | RDS, Aurora, DynamoDB |
| Queues and events | SQS, SNS, EventBridge, Kinesis |
| Network | VPC, Elastic Load Balancing, Route 53, CloudFront |
| Security | IAM, KMS, Secrets Manager, GuardDuty |
| Watching | CloudWatch, CloudTrail |

### Infrastructure as code
CloudFormation, the CDK (write templates in a programming language), or Terraform.
## Under the hood
### The Well-Architected pillars
AWS reviews designs on six topics: operational excellence, security, reliability, performance efficiency, cost optimization and sustainability.

### Quotas
Every account has limits per region, for example on how many machines. Many can be raised, but ask before a launch, not during it.
## Problem
Without boundaries, one team's mistake affects all, and nobody knows who spends what.
## Why
Accounts give a strong, simple line for access, limits and billing.
## Pros and cons
+ Very wide set of services
+ Accounts isolate well
- Many similar services to choose between
- IAM takes time to learn
## Worked example
Set up a new product: an organization with units `prod` and `nonprod`; one account each; a central account for logs; an SCP that forbids switching off CloudTrail and using unapproved regions; people sign in once through IAM Identity Center and assume roles.
## Code
```python
def arn(service, region, account, resource):
    return f"arn:aws:{service}:{region}:{account}:{resource}"


print(arn("lambda", "eu-west-1", "123456789012", "function:resize"))  # arn:aws:lambda:eu-west-1:123456789012:function:resize
print(arn("s3", "", "", "my-bucket/cat.png"))     # arn:aws:s3:::my-bucket/cat.png
```
## Questions
? Why use many accounts?
To limit the damage of mistakes and attacks, separate bills and apply different rules.
? What does an SCP do?
It limits the most an account may do. It never grants anything by itself.
## Critical thinking
? Your role allows s3:DeleteBucket but it fails. Why can that be?
An SCP, a bucket policy or a permissions boundary may deny it. An explicit deny wins.
? Should developers have permanent access keys?
No. Use sign-in with temporary credentials and roles.
## FAQ
? Is AWS one global system?
Regions are largely separate. A few services, such as IAM and Route 53, are global.
? What is the root user?
The account owner identity. Protect it with multi-factor login and do not use it for daily work.
## Quiz
? What is the strongest isolation boundary in AWS?
* The account
- The tag
- The security group
- The bucket name
= Permissions, limits and bills are per account.
? What does an SCP grant?
* Nothing
- Admin rights
- Read access
- Billing access
= It only limits.

=== azure
title: Azure: how it is organised
short: Azure overview
kind: Service
aka: Microsoft Azure, subscription, resource group, Entra ID
summary: Azure uses a tree of management groups, subscriptions, resource groups and resources, with Entra ID for identity.
use: You design on Azure, often with Microsoft 365 and Windows or .NET already in use
avoid: Creating resources by hand with no naming and group plan
remember: Management group, subscription, resource group, resource; Everything goes through Azure Resource Manager; Identity comes from Microsoft Entra ID
words: Subscription = The billing and limit container; Resource group = A folder for things that live and die together; Entra ID = The identity service, formerly Azure Active Directory; Azure Resource Manager = The single API layer for all changes
like: A **filing cabinet**. Management groups are rooms, subscriptions are cabinets with their own budget, resource groups are folders, resources are papers. A rule pinned on the room applies to everything inside.
real: **Companies that use Microsoft 365** already have their users in Entra ID, so the same identity signs in to Azure. This is a main reason enterprises choose it.
## What is it?
Every change goes to **Azure Resource Manager**. Resources sit in **resource groups**, which sit in **subscriptions**, which can be grouped in **management groups**.

### See the tree
@ !management~group .→ !subscription .→ !resource~group .→ app database disk :: Access and policy are inherited downwards.
## Flow
Dev, Entra, ARM, Azure
Dev > Entra: sign in :: Entra ID checks who you are.
Entra -> Dev: token :: A signed, short-lived token.
Dev > ARM: create a web app :: The token goes with the request.
ARM > ARM: check RBAC and Policy :: Are you allowed, and is this allowed here?
ARM > Azure: create it :: The resource provider does the work.
Azure -> Dev: ready :: It appears in its resource group.
## Concept
### The service map
| Need | Service |
|---|---|
| Virtual machines | Virtual Machines, Scale Sets |
| Containers | AKS, Container Apps, Container Instances |
| Web apps and functions | App Service, Functions |
| Storage | Blob, Files, Managed Disks |
| Databases | Azure SQL, Database for PostgreSQL, Cosmos DB |
| Messages | Service Bus, Event Hubs, Event Grid |
| Network | Virtual Network, Load Balancer, Application Gateway, Front Door, DNS |
| Security | Entra ID, Key Vault, Defender for Cloud |
| Watching | Azure Monitor, Log Analytics, Application Insights |

### Two kinds of permission
**Entra roles** manage the directory (users, apps). **Azure RBAC** roles manage resources. They are different and often confused.
## Under the hood
### Azure Policy
Policies check or block configurations, such as "no public IP on virtual machines" or "only these regions". They work on the settings, while RBAC works on who may act.

### Managed identity
A resource can have its own identity in Entra ID, so code calls other services **without any stored password**.

### Code
ARM templates and **Bicep** (a shorter language for them), or Terraform.
## Problem
Many teams, subscriptions and rules need a structure that applies them automatically.
## Why
The tree lets you set access and policy once, high up, and have it inherited.
## Pros and cons
+ Strong link to Microsoft identity and tools
+ Clear inheritance with management groups
- Two role systems confuse people
- Some names change over the years
## Worked example
A web app must read a secret. Wrong way: a password in the config file. Right way: give the app a managed identity, grant it the Key Vault secrets role on that vault, and the code asks for the secret with no password.
## Code
```python
tree = {"mg": None, "sub": "mg", "rg": "sub", "app": "rg"}
grants = {("ana", "sub"): "Reader", ("ben", "rg"): "Contributor"}


def role(user, scope):
    while scope:                                   # walk up: roles are inherited
        if (user, scope) in grants:
            return grants[user, scope]
        scope = tree[scope]
    return "none"


print(role("ana", "app"), role("ben", "app"), role("ben", "sub"))  # Reader Contributor none
```
## Questions
? Name the levels of the Azure hierarchy.
Management group, subscription, resource group, resource.
? What is a managed identity?
An identity for a resource, managed by Azure, so no password is stored.
## Critical thinking
? Should one resource group hold all of production?
No. Group things with the same life cycle, so you can delete or manage them together.
? A user is Global Administrator in Entra ID. Can they delete any VM?
Not automatically: resource rights come from Azure RBAC, though they can raise their access. Treat this role with great care.
## FAQ
? What happened to Azure Active Directory?
It was renamed Microsoft Entra ID.
? Is a subscription like an AWS account?
Roughly: a boundary for billing and limits.
## Quiz
? What is the correct order, from top to bottom?
* Management group, subscription, resource group, resource
- Resource, subscription, group, management group
- Subscription, management group, resource, group
- Group, resource, subscription, tag
= Rules are inherited downwards.
? Which lets code call a service without a stored password?
* Managed identity
- Resource group
- Tag
- DNS zone
= Azure manages the credential.

=== gcp
title: Google Cloud: how it is organised
short: Google Cloud overview
kind: Service
aka: GCP, project, folder, service account
summary: Google Cloud groups resources into projects, inside folders, inside an organization.
use: Data analysis, machine learning and Kubernetes work, or any design on Google Cloud
avoid: One project for everything
remember: The project is the main unit; IAM policies are inherited down the tree; VPC networks are global, subnets are regional
words: Project = A container for resources, APIs and billing; Folder = A group of projects; Service account = An identity for a program; Principal = Who is asking
like: A **library system**. The organization is the city library, folders are departments, projects are reading rooms with their own register. A rule from the city applies in every room.
real: **Kubernetes came from Google**, and GKE is often named as a reason to choose Google Cloud, together with BigQuery for analysis of very large data with no servers to manage.
## What is it?
Resources live in **projects**. Projects sit in **folders** under an **organization**. Access is given by **IAM policies** that say who has which role on which level.

### See the tree
@ !organization .→ !folder .→ !project .→ vm bucket topic :: A role given high up applies below.

### Global network
@ !VPC (global) .→ subnet:~Europe subnet:~Asia :: One private network can span regions.
## Flow
Dev, IAM, Project, API
Dev > IAM: sign in :: A Google identity, often from the company directory.
Dev > API: create bucket :: The request names a project.
API > IAM: does a role allow it? :: Inherited roles count.
IAM -> API: allowed :: Deny policies are checked too.
API > Project: create :: The bucket belongs to the project.
Project -> Dev: done :: Costs go to the project's billing account.
## Concept
### The service map
| Need | Service |
|---|---|
| Virtual machines | Compute Engine |
| Containers | GKE, Cloud Run |
| Functions | Cloud Run functions |
| Storage | Cloud Storage, Persistent Disk, Filestore |
| Databases | Cloud SQL, AlloyDB, Spanner, Firestore, Bigtable |
| Analysis | BigQuery, Dataflow |
| Messages | Pub/Sub |
| Network | VPC, Cloud Load Balancing, Cloud DNS, Cloud CDN |
| Security | Cloud IAM, Secret Manager, Cloud KMS |
| Watching | Cloud Monitoring, Cloud Logging, Cloud Trace |

### Turn on APIs
Each service's API must be enabled in a project before use.
## Under the hood
### Service accounts
Programs act as service accounts. Attach one to a VM or service instead of downloading a key file. Key files are a common leak.

### Infrastructure as code
Terraform, or **Infrastructure Manager** which runs it for you. The older Deployment Manager reached end of support on March 31, 2026.
## Problem
Teams need separate spaces with their own limits and bills but common rules.
## Why
Projects are easy to create and delete, and inheritance keeps rules in one place.
## Pros and cons
+ Clear, simple project model
+ Global network and strong data tools
- Fewer services and regions choices than the largest rivals in some areas
- Inherited broad roles are easy to overgrant
## Worked example
A team needs a test environment: a folder `nonprod`, a new project, APIs enabled, a budget alert, and deletion of the whole project when done. Deleting the project removes its resources together.
## Code
```python
parents = {"org": None, "folder": "org", "project": "folder", "bucket": "project"}
bindings = {"org": {"auditor": "viewer"}, "project": {"dev": "editor"}}


def roles(who, resource):
    found = []
    while resource:                                 # add up all levels
        if who in bindings.get(resource, {}):
            found.append(bindings[resource][who])
        resource = parents[resource]
    return found


print(roles("auditor", "bucket"), roles("dev", "bucket"), roles("dev", "org"))  # ['viewer'] ['editor'] []
```
## Questions
? What is a project?
The basic container for resources, APIs, permissions and billing.
? Is a Google Cloud VPC regional?
No. It is global; its subnets are regional.
## Critical thinking
? Why avoid the basic roles Owner and Editor?
They are very broad. Use roles for the exact service and task.
? How do you stop service account key leaks?
Do not create keys. Attach service accounts, or use workload identity federation from outside.
## FAQ
? What is workload identity federation?
A way for outside systems, such as a CI service, to get short-lived access without keys.
? Do projects have numbers?
Yes: an ID you choose and a number that is assigned.
## Quiz
? What contains resources and billing in Google Cloud?
* A project
- A zone
- A subnet
- A tag
= Every resource belongs to a project.
? Where does a role granted on the organization apply?
* Everywhere below
- Only the organization object
- Only one region
- Nowhere
= Policies are inherited.

=== vms
title: Virtual machines: EC2, Azure VMs, Compute Engine
short: Virtual machines
kind: Service
aka: EC2, Azure Virtual Machines, Compute Engine, autoscaling
summary: A virtual machine is a rented computer; groups of them can grow and shrink automatically.
use: You need full control of the system; Software that cannot run in a managed platform
avoid: Short event tasks or simple web apps that a managed platform can run
remember: Pick the family for CPU, memory or GPU; Spot machines are cheap and can be taken back; Treat machines as replaceable
words: Instance = One virtual machine; Image = The disk template a machine starts from; Autoscaling = Add or remove machines by a rule; Spot = Spare capacity at a discount
like: **Renting a car.** Choose small, large or a truck. Pay by the time you hold it. A "stand-by" offer is very cheap but the company may ask for it back.
real: **Batch jobs on spot machines** cost far less, because the job saves its progress and restarts if the machine is taken. Web front ends use an autoscaling group across zones so that a failed machine is replaced without a person.
## What is it?
You choose a size, an operating system image, disks and a network. The provider starts it in minutes. You manage everything from the operating system up.

### See autoscaling
@ .load~up .→ !rule .→ +add~machines | .load~down .→ !rule .→ remove~machines :: A rule follows a metric.

### See the price kinds
@ !on~demand | +commit: cheaper | *spot: cheapest,~can~stop :: Choose by how steady and interruptible the work is.
## Flow
Metric, Autoscaler, Group, LB
Metric > Autoscaler: CPU at 80% :: The group is busy.
Autoscaler > Group: add 2 instances :: From the same template.
Group > LB: register them :: After the health check passes.
LB -> Group: traffic :: The load is spread.
Metric > Autoscaler: CPU at 20% :: Later it is quiet.
Autoscaler > Group: remove 1 :: It drains first.
## Concept
### Names
| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Machine | EC2 instance | Virtual machine | Compute Engine VM |
| Group | Auto Scaling group | Virtual Machine Scale Set | Managed instance group |
| Template | Launch template | Image + scale set model | Instance template |
| Cheap, interruptible | Spot Instances | Spot VMs | Spot VMs |
| Commitment discount | Savings Plans, Reserved | Reservations, savings plan | Committed use |

### Families
General purpose, compute optimised, memory optimised, storage optimised, and accelerated (GPU or special chips). All three offer Arm processors too, such as AWS Graviton, Azure Cobalt and Google Axion.
## Under the hood
### Immutable servers
Do not repair a running machine. Change the image, start new machines, remove old ones. Then every machine is the same.

### Startup time
Scaling takes minutes. For sudden spikes keep some spare capacity or scale earlier on a schedule.
## Problem
Buying servers for the peak wastes money for the rest of the time.
## Why
Machines can be created and removed to follow demand.
## Pros and cons
+ Full control
+ Runs almost anything
- You patch and secure the system
- Slower to scale than containers or functions
## Worked example
Traffic needs 6 machines at noon and 2 at night. A target of 60% CPU: 6 machines at 80% means about 6 x 80 / 60 = 8 are wanted. The group grows to 8 and later shrinks.
## Code
```python
from math import ceil


def wanted(current, cpu, target=60, low=2, high=10):
    return max(low, min(high, ceil(current * cpu / target)))


print(wanted(6, 80))            # 8
print(wanted(6, 20))            # 2
print(wanted(8, 95))            # 10
```
## Questions
? When do you use spot machines?
For work that can stop and resume, such as batch jobs, test runs and stateless workers.
? What is an image?
A template of the disk used to start identical machines.
## Critical thinking
? Scaling on CPU does not help your queue workers. Why?
The real signal is the queue length or age. Scale on that.
? Why keep state off the machine?
Machines come and go. State belongs in a database or storage.
## FAQ
? Do I pay for a stopped machine?
Usually not for compute, but disks and fixed addresses can still cost.
? Which is fastest to start?
A prepared image with little setup at boot.
## Quiz
? What is true about spot machines?
* The provider can take them back
- They are the most expensive
- They never stop
- They have no disk
= That is why they are cheap.
? Who patches the guest operating system?
* You
- The provider
- The load balancer
- Nobody
= It is yours in IaaS.

=== containers
title: Containers and Kubernetes: ECS, EKS, AKS, GKE
short: Containers, Kubernetes
kind: Service
aka: Docker, Kubernetes, EKS, AKS, GKE, Cloud Run, Fargate
summary: A container packages a program with its needs; an orchestrator runs many of them and keeps them healthy.
use: Many services; The same build should run everywhere
avoid: One small app where a managed web platform is enough
remember: You declare the wanted state, the system makes it true; Pods are replaceable; Managed Kubernetes still needs care
words: Image = The packaged program; Pod = The smallest unit Kubernetes runs; Deployment = Keeps a number of pods and updates them; Control plane = The brain of the cluster
like: **Shipping containers.** The box has a standard shape, so any ship or crane can move it. A harbour master (orchestrator) decides which ship takes each box and replaces a damaged one.
real: **Many companies run hundreds of services on managed Kubernetes.** A rolling update replaces pods a few at a time; if health checks fail, the rollout stops and can be rolled back.
## What is it?
A **container** holds your program and its libraries, sharing the host's kernel. An **orchestrator** such as Kubernetes places containers on machines and restarts failed ones.

### See desired state
@ !want: 3~pods .→ +have: 3 | *one~dies .→ !have: 2 .→ +start~1 :: The system keeps comparing.
## Flow
Dev, Registry, Cluster, Pod
Dev > Registry: push image v2 :: The build goes to an image store.
Dev > Cluster: update deployment :: Declare the new version.
Cluster > Registry: pull v2 :: Nodes fetch the image.
Cluster > Pod: start new, check health :: A few at a time.
Pod -> Cluster: ready :: Old pods are then removed.
Cluster -> Dev: rollout done :: No downtime.
## Concept
### Choose a service
| Level | AWS | Azure | Google Cloud |
|---|---|---|---|
| Managed Kubernetes | EKS | AKS | GKE |
| Simpler orchestrator or platform | ECS (with Express Mode) | Container Apps | Cloud Run |
| No nodes to manage | Fargate | Container Apps, AKS Automatic | GKE Autopilot, Cloud Run |
| Image registry | ECR | Container Registry | Artifact Registry |

AWS App Runner is closed to new customers. AWS points them to ECS Express Mode.

### Kubernetes words
**Service** gives pods a stable address. **Ingress** or **Gateway API** brings traffic in. **ConfigMap** and **Secret** hold settings. **Requests and limits** say how much CPU and memory a pod needs.
## Under the hood
### The loop
You write the wanted state. Controllers compare it with the real state and act. This **reconciliation loop** is the heart of Kubernetes.

### Cluster networking
Every pod gets an IP address. Plugins (CNI) connect them, often with an overlay or with addresses from the cloud network, which can use up subnet space.

### What "managed" means
The provider runs the control plane. You still choose versions and upgrades, access rules, and often the nodes.
## Problem
"Works on my machine", and many services to place and keep alive by hand.
## Why
Same package everywhere, and self-healing by declared state.
## Pros and cons
+ Portable and efficient
+ Rolling updates and self-healing
- Kubernetes is complex to run well
- Networking and security need design
## Worked example
A pod asks for 0.5 CPU and 1 GiB. A node offers 4 CPU and 16 GiB. CPU allows 8 pods, memory 16, so 8 fit (less in real life: system pods need room). Set requests honestly, or nodes are wasted or overloaded.
## Code
```python
def pods_per_node(node_cpu, node_gb, pod_cpu, pod_gb):
    return int(min(node_cpu / pod_cpu, node_gb / pod_gb))


def reconcile(want, have):
    return f"start {want - have}" if want > have else f"stop {have - want}" if have > want else "ok"


print(pods_per_node(4, 16, 0.5, 1))          # 8
print(reconcile(3, 2), reconcile(3, 3), reconcile(2, 4))  # start 1 ok stop 2
```
## Questions
? What is the difference between a container and a virtual machine?
A VM has its own operating system kernel. Containers share the host's kernel, so they are smaller and start faster, with weaker isolation.
? What does a Deployment do?
It keeps the wanted number of pods running and updates them step by step.
## Critical thinking
? When not to use Kubernetes?
A few services and a small team: a simpler platform costs far less attention.
? A pod is killed again and again with "out of memory". What do you do?
Check the real use, raise the limit or fix the leak, and set requests to match.
## FAQ
? Is Docker the same as Kubernetes?
Docker builds and runs containers; Kubernetes manages many across machines.
? Can containers be stateful?
Yes, with persistent volumes, but databases are often better as managed services.
## Quiz
? What keeps three pods running when one dies?
* The controller comparing wanted and real state
- A person
- DNS
- The image registry
= Reconciliation.
? What is Fargate or GKE Autopilot for?
* Running containers without managing nodes
- Storing images
- DNS
- Encrypting disks
= The provider handles the machines.

=== serverless
title: Serverless functions: Lambda, Functions, Cloud Run
short: Serverless
kind: Service
aka: AWS Lambda, Azure Functions, Cloud Run functions, FaaS
summary: You give code, the platform runs it when events arrive and scales it, down to zero.
use: Events, spiky or small traffic, glue between services
avoid: Long steady heavy work, or very tight latency with cold starts
remember: No server to manage, but limits on time and memory; Make functions safe to run twice; Watch the number of parallel copies
words: Trigger = What starts the function; Cold start = The delay when a new copy is prepared; Concurrency = How many run at once; Idempotent = Running twice does no harm
like: A **taxi instead of your own car**. You call when you need it and pay for the ride. Sometimes you wait a moment for it to arrive (cold start).
real: **A thumbnail service.** A photo lands in storage, an event starts a function that makes a small version and writes it back. With no uploads at night, nothing runs and nothing costs.
## What is it?
You upload a function. An **event** (an HTTP call, a new file, a message, a timer) runs it. The platform creates as many copies as needed.

### See scaling
@ 0~events .→ 0~copies | 100~at~once .→ many~copies | quiet .→ 0 :: You pay for use.

### See cold start
@ *cold: start + run | +warm: run :: A kept copy answers faster.
## Flow
Upload, Storage, Function, Output
Upload > Storage: new photo :: A user uploads a file.
Storage > Function: event :: The storage service triggers the function.
Function > Function: cold start :: A new copy loads the code.
Function > Storage: read photo :: It fetches the input.
Function > Output: write thumbnail :: It stores the result.
Function -> Storage: done :: The copy may stay warm a while.
## Concept
### Limits to remember
| | AWS Lambda | Azure Functions | Cloud Run |
|---|---|---|---|
| Time limit | Up to 30 minutes | Flex Consumption: default 30 min, no fixed maximum | Requests: default 5 min, up to 60 min |
| Size | 128 MB to 10,240 MB memory | By plan and instance size | By CPU and memory setting |
| Note | CPU grows with memory | The old Consumption plan is legacy | Runs any container |

Azure HTTP requests have a shorter limit for the response itself, because of the load balancer. Check the current documentation before you rely on any number.

### Long work
Use a workflow tool: AWS Step Functions, Azure Durable Functions, Google Workflows.
## Under the hood
### Failures and retries
Event-driven calls may be delivered again after an error. Design the function so that a repeat does no harm, and send messages that keep failing to a **dead letter** queue.

### Downstream pressure
A thousand copies can open a thousand database connections. Limit concurrency, or use a connection proxy or a queue.
## Problem
Servers that wait idle cost money, and scaling by hand is slow.
## Why
The platform scales per event, and you write only the logic.
## Pros and cons
+ No servers, pay per use
+ Automatic scaling
- Cold starts and time limits
- Harder to test and debug locally
## Worked example
A job takes 200 ms with 1 GB and runs 1 million times a month. That is 200,000 GB-seconds. Doubling memory doubles the rate per second, but if it then finishes in 100 ms, the cost is the same and users wait half as long. Measure.
## Code
```python
def gb_seconds(calls, seconds, gb):
    return int(calls * seconds * gb)


done = set()


def handle(event_id):
    if event_id in done:
        return "skipped"
    done.add(event_id)
    return "processed"


print(gb_seconds(1_000_000, 0.2, 1), gb_seconds(1_000_000, 0.1, 2))  # 200000 200000
print(handle("e1"), handle("e1"), handle("e2"))  # processed skipped processed
```
## Questions
? What is a cold start?
The extra delay when the platform must prepare a new copy before running your code.
? Why must functions be idempotent?
Events can be delivered more than once.
## Critical thinking
? When is a function more expensive than a server?
With high steady traffic: paying per use then costs more than a busy machine.
? How do you avoid overloading a database behind functions?
Cap concurrency, pool connections, or put a queue in between.
## FAQ
? Is there really no server?
There is; you do not manage it.
? Can I keep state in memory?
Not reliably. Copies come and go.
## Quiz
? What usually triggers a function?
* An event
- A person logging in to the server
- A cable
- A subnet
= Events start them.
? What should you do about duplicate events?
* Make the function idempotent
- Ignore them
- Use a bigger memory
- Delete the queue
= Repeats must be harmless.
