=== objectstore
title: Object storage: S3, Blob Storage, Cloud Storage
short: Object storage
kind: Service
aka: S3, Azure Blob Storage, Google Cloud Storage, buckets
summary: Store any file under a key in a bucket, with very high durability and classes for rarely used data.
use: Files, images, backups, logs, data lakes, static sites
avoid: Data that needs small in-place edits or a real file system
remember: Flat keys, not folders; Colder classes are cheaper to keep and dearer to read; Block public access by default
words: Object = A file plus its metadata; Bucket = The named container; Lifecycle rule = Moves or deletes objects by age; Durability = The chance data is not lost
like: A huge **coat check**. You hand over a coat and get a ticket (the key). You get the coat back by ticket. You cannot sew a button on while it hangs there: you take it, change it and hand in a new one.
real: **Most data lakes and backups** live here. The well-known accidents are public buckets. All three providers now offer settings that block public access.
## What is it?
You PUT an object under a key and GET it back over HTTP. The service keeps copies across devices and, in most classes, across zones.

### See flat keys
@ bucket .→ !photos/2026/cat.png | !photos/2026/dog.png :: The slashes are only part of the name.

### See the classes
@ !hot~(standard) .→ cool .→ cold .→ *archive :: Cheaper to store, costlier or slower to read.
## Flow
App, Bucket, Lifecycle, Archive
App > Bucket: PUT report.pdf :: The object is stored under its key.
Bucket -> App: stored :: Copies are kept for durability.
App > Bucket: GET report.pdf :: Reading is by key.
Lifecycle > Bucket: older than 90 days? :: A rule checks ages.
Lifecycle > Archive: move to colder class :: Storage now costs less.
## Concept
### Names and classes
| | AWS S3 | Azure Blob | Google Cloud Storage |
|---|---|---|---|
| Container | Bucket | Storage account and container | Bucket |
| Frequent | Standard | Hot | Standard |
| Less frequent | Standard-IA (30 days) | Cool (30 days) | Nearline (30 days) |
| Rare | Glacier Instant and Flexible | Cold (90 days) | Coldline (90 days) |
| Archive | Glacier Deep Archive | Archive (180 days) | Archive (365 days) |

The days are minimum storage times: delete earlier and you still pay for them. Automatic options exist: S3 Intelligent-Tiering, Azure smart tier, Google Autoclass.

### Limits and consistency
An S3 object can be up to about 50 TB; one simple upload is limited to 5 GB, so large files go up in parts. S3 gives strong read-after-write consistency, and so does Cloud Storage.
## Under the hood
### Access
Prefer roles and policies on the bucket. For a short-lived link for one user, make a **pre-signed URL** (AWS, Google) or a **SAS token** (Azure).

### Protection
**Versioning** keeps old copies. **Object lock** or immutability stops deletion for a set time, a defence against ransomware. Copy to another region for disasters.
## Problem
File servers run out of space and need backups.
## Why
Practically unlimited space, very durable, and reachable from anywhere by API.
## Pros and cons
+ Cheap and almost unlimited
+ Very durable
- Objects are replaced, not edited
- Requests and data leaving the cloud cost money
## Worked example
100 TB of logs: read often for a week, rarely after. A lifecycle rule moves them to a cool class after 30 days and to archive after 180. Storage cost falls, but a big re-read of archive data is slow and costs money, so keep what you search often warm.
## Code
```python
def storage_class(age_days, reads_per_month):
    if reads_per_month >= 1:
        return "standard"
    return "cold" if age_days < 180 else "archive"


def parts(size_gb, part_gb=0.1):
    return int(-(-size_gb * 1000 // (part_gb * 1000)))


print(storage_class(10, 5), storage_class(60, 0), storage_class(400, 0))  # standard cold archive
print(parts(5))                                  # 50
```
## Questions
? What is object storage, compared with a file system?
A flat store of objects by key, accessed over HTTP, not edited in place.
? How do you give a user temporary access to one file?
A pre-signed URL or SAS token that expires.
## Critical thinking
? Would you put a database on object storage?
Not a classic one: it needs small random writes. Analytics engines and some modern databases do use it for large files.
? How do you protect backups from a hacked admin account?
Immutability, a separate account, and copies in another region.
## FAQ
? Are there folders?
Only as part of the key name. Azure Data Lake Storage adds a real hierarchy as an option.
? Is it safe to host a website from a bucket?
Yes for static files, usually behind a CDN with HTTPS.
## Quiz
? Which class fits data read once a year?
* Archive
- Standard
- Memory
- Block disk
= It is cheapest to keep.
? What happens if you delete an object in a cold class early?
* You still pay the minimum period
- It is free
- It is restored
- The bucket closes
= Minimum storage duration.

=== blockfile
title: Disks and shared files: EBS, Managed Disks, Persistent Disk
short: Block and file storage
kind: Service
aka: EBS, EFS, Azure Files, Persistent Disk, Filestore, IOPS
summary: A block disk is a drive for one machine; a file share is a folder many machines can use.
use: Operating systems and databases (block); Shared folders (file)
avoid: Sharing data between many apps when object storage or a database fits better
remember: Block is fast and attached; File is shared; Snapshots are your backup of a disk
words: IOPS = Reads and writes per second; Throughput = Megabytes per second; Snapshot = A point-in-time copy; NFS and SMB = Two common file-sharing protocols
like: A **disk is your own notebook**: fast to write in, and only you hold it. A **file share is a whiteboard** in the hall: everyone reads and writes, and it is a little slower.
real: **A database server** keeps its data on a provisioned-speed disk and takes automatic snapshots. **A content system** with many web servers keeps uploads on a shared file system, or better on object storage.
## What is it?
**Block storage** looks like a raw drive that you format. **File storage** gives a ready file system over the network.

### See the difference
@ !VM .→ disk | !VM~1 !VM~2 !VM~3 .→ shared~folder :: One owner, or many.
## Flow
VM, Disk, Snapshot, NewVM
VM > Disk: write data :: Blocks are written over the storage network.
Disk > Snapshot: take snapshot :: Only changed blocks are stored after the first.
NewVM > Snapshot: create disk from it :: Restore or clone.
Snapshot -> NewVM: new disk :: It holds the data of that moment.
## Concept
### Names
| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Block | EBS | Managed Disks | Persistent Disk, Hyperdisk |
| Very fast, temporary | Instance store | Temporary / local NVMe disk | Local SSD |
| Shared files | EFS (NFS), FSx | Azure Files (SMB, NFS) | Filestore (NFS) |

### Zones
Block disks usually live in **one zone**. Some offer replicas over two. Check before you assume a disk survives a zone failure.
## Under the hood
### Local disks vanish
Instance store or local SSD is physically on the host. If the machine stops or moves, the data is gone. Use it for caches.

### Speed has limits at both ends
Both the disk and the machine size cap IOPS and throughput. A fast disk on a small machine is wasted.
## Problem
A machine's data must survive it, and several machines may need the same files.
## Why
Managed storage separates data from compute and adds snapshots.
## Pros and cons
+ Disks are fast and simple
+ File shares need no code changes
- One zone for most disks
- Shared files are slower and dearer than object storage
## Worked example
A database does 3,000 writes of 16 KB a second. That is 3,000 IOPS and 48 MB/s. Choose a disk and a machine that both allow it, with room to grow.
## Code
```python
def throughput_mb(iops, block_kb):
    return iops * block_kb / 1000


def effective(disk_iops, vm_iops):
    return min(disk_iops, vm_iops)


print(throughput_mb(3000, 16))       # 48.0
print(effective(16000, 4000))        # 4000
```
## Questions
? What is the difference between block and file storage?
Block gives a raw disk to one machine; file gives a shared file system over the network.
? What is a snapshot?
A point-in-time copy of a disk, used to restore or clone.
## Critical thinking
? Is a snapshot a full backup plan?
Not alone. Copy it to another region or account and test restoring.
? A disk is slow although it is large. Why?
Limits of the disk type or machine. Check IOPS and throughput metrics.
## FAQ
? Can two machines write to one block disk?
Only with special multi-attach and a cluster file system.
? Are snapshots free?
No, you pay for stored data.
## Quiz
? What happens to local SSD data when the machine is removed?
* It is lost
- It moves automatically
- It becomes a snapshot
- It goes to DNS
= It is physically on that host.
? Which gives a shared folder for many VMs?
* File storage
- Block disk
- Instance store
- Cache
= Over NFS or SMB.

=== sqldb
title: Managed relational databases: RDS, Azure SQL, Cloud SQL
short: Relational databases
kind: Service
aka: RDS, Aurora, Azure SQL, Cloud SQL, AlloyDB, Spanner
summary: The provider runs the database server, backups and failover; you design tables and queries.
use: Data with relations and transactions
avoid: Huge write volume on one machine without a plan to split
remember: Replicas for reads and for failover are different things; Test restores; Pool connections
words: Transaction = Changes that happen all or none; Failover = Switching to a standby; Read replica = A copy used for reading; RPO = How much data you can lose
like: **Hiring a librarian** who looks after the books, makes copies and takes over if ill. You still decide how the shelves are organised.
real: **Teams move from their own database servers** to managed ones to stop doing patching and backups at night. The query that is slow stays slow: indexes are still your job.
## What is it?
A relational database (PostgreSQL, MySQL, SQL Server and others) run for you, with automatic backups, patching and standby copies.

### See two kinds of copy
@ !primary .→ standby~(failover) | .→ read~replica~(reads) :: A standby waits. A replica serves reads and may lag.
## Flow
App, Primary, Standby, Replica
App > Primary: write order :: All writes go to the primary.
Primary > Standby: synchronous copy :: Before it confirms.
Primary -> App: committed :: The data is in two zones.
Primary > Replica: asynchronous copy :: It may lag a little.
App > Replica: read report :: Reads can use replicas.
## Concept
### Names
| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Managed engines | RDS | Azure Database for PostgreSQL, MySQL | Cloud SQL |
| SQL Server | RDS for SQL Server | Azure SQL Database, Managed Instance | Cloud SQL for SQL Server |
| Cloud-built | Aurora | Azure SQL Hyperscale | AlloyDB |
| Scales across regions | Aurora DSQL, Aurora global | Geo-replication | Spanner |
| Warehouse | Redshift | Fabric, Synapse | BigQuery |

### How the cloud-built ones differ
They separate compute from a distributed storage layer. Aurora, for example, keeps six copies of data across three zones. Azure SQL Hyperscale supports databases up to 128 TB.
## Under the hood
### Failover
The DNS name or endpoint moves to the standby. It takes seconds to minutes, and open connections break. Your app must reconnect and retry.

### Spanner
Spanner splits data over many machines and keeps **external consistency** with its TrueTime clocks. You pay for this with write delay across regions.
## Problem
Running a database well means backups, patching, failover and monitoring, all day and night.
## Why
The provider automates the routine so that you focus on data design.
## Pros and cons
+ Backups and failover built in
+ Easy to start
- Less control over the server
- Costs for standby and replicas
## Worked example
A user updates their name and the page shows the old one: it was read from a lagging replica. Fix: read your own writes from the primary for a short time after writing.
## Code
```python
def route(query, wrote_recently):
    if query == "write" or wrote_recently:
        return "primary"
    return "replica"


print(route("write", False))        # primary
print(route("read", True))          # primary
print(route("read", False))         # replica
```
## Questions
? What is the difference between a standby and a read replica?
A standby is for failover and is usually synchronous. A replica is for reads and is usually asynchronous.
? What do you still own with a managed database?
Schema, indexes, queries, access and restore testing.
## Critical thinking
? When do you pick a distributed SQL database?
When one machine cannot take the writes, or you need writes safe across regions, and you accept the cost.
? Your app opens 5,000 connections from functions. What breaks?
The database's connection limit. Use a pooler or proxy.
## FAQ
? Are backups automatic?
Usually, with point-in-time restore, but check the retention period.
? Can I get the operating system?
No, except in special offers. That is the trade.
## Quiz
? Why can a read replica show old data?
* It copies asynchronously
- It is broken
- It has no disk
- It deletes rows
= There is lag.
? Who designs indexes?
* You
- The provider always
- DNS
- The load balancer
= Query design stays yours.

=== nosqldb
title: NoSQL and caches: DynamoDB, Cosmos DB, Firestore
short: NoSQL and caches
kind: Service
aka: DynamoDB, Cosmos DB, Firestore, Bigtable, ElastiCache, Memorystore
summary: Key-based stores that scale out, and in-memory caches for speed.
use: Huge scale with known access patterns; Caching hot data
avoid: Ad-hoc queries and joins across many entities
remember: Design from the queries backwards; A bad partition key makes a hot spot; A cache can be stale or empty
words: Partition key = The value that decides where data lives; Hot partition = One part that gets most of the traffic; Eventual consistency = Copies agree after a short time; TTL = When an item expires
like: **Lockers numbered by name.** Finding your locker is instant, however many there are. Asking "which lockers hold a red coat?" means opening all of them.
real: **Shopping carts and session data** often live in key-value stores; Amazon's Dynamo paper (2007) started from the need that "add to cart" must always work. Caches in front of databases absorb most reads.
## What is it?
NoSQL services store items by key and spread them over many machines. **Caches** keep copies in memory.

### See partitioning
@ hash(user) .→ !part~1 !part~2 !part~3 :: A good key spreads evenly.

### See a hot spot
@ key=today .→ *part~2~(all~load) :: One value for everyone overloads one part.
## Flow
App, Cache, DB
App > Cache: get user 7 :: Ask the cache first.
Cache -> App: miss :: Not there.
App > DB: get user 7 :: Read by key.
DB -> App: the item :: Fast, by partition key.
App > Cache: set, TTL 60s :: Keep it for the next reads.
App > Cache: get user 7 :: A later request.
Cache -> App: hit :: The database is not asked.
## Concept
### Names
| Kind | AWS | Azure | Google Cloud |
|---|---|---|---|
| Key-value / document | DynamoDB, DocumentDB | Cosmos DB | Firestore |
| Wide column | Keyspaces | Cosmos DB for Apache Cassandra | Bigtable |
| Cache | ElastiCache, MemoryDB | Azure Managed Redis | Memorystore |

Azure Cache for Redis (Basic, Standard, Premium) is being retired on September 30, 2028; new work should use Azure Managed Redis.

### Consistency
DynamoDB reads are eventually consistent by default, with a strongly consistent option in one region. Cosmos DB offers five levels: strong, bounded staleness, session, consistent prefix and eventual.
## Under the hood
### Limits shape design
A DynamoDB item is at most 400 KB. Put large files in object storage and keep a link.

### Cache problems
When a popular item expires, many requests hit the database at once (**stampede**). Refresh early or let only one request rebuild it.
## Problem
One database server cannot take unlimited traffic.
## Why
Partitioning by key scales almost without limit and keeps latency low.
## Pros and cons
+ Very high scale and low delay
+ Little to operate
- Queries must be planned
- Changing the key later is hard
## Worked example
Order history: query is "orders of one user, newest first". Partition key: user ID. Sort key: order time. One partition, one query. A partition key of the date would put all of today's writes on one part.
## Code
```python
cache, reads = {}, 0


def get(key):
    global reads
    if key not in cache:
        reads += 1                       # go to the database
        cache[key] = f"value of {key}"
    return cache[key]


def spread(keys, parts=4):
    return len({sum(map(ord, k)) % parts for k in keys})


get("u7"), get("u7"), get("u7")
print(reads)                                        # 1
print(spread(["u1", "u2", "u3", "u4"]), spread(["today"] * 4))  # 4 1
```
## Questions
? How do you pick a partition key?
A value with many different values that your main queries know, and that spreads traffic evenly.
? What does eventual consistency mean?
A read may return old data for a short time after a write.
## Critical thinking
? When do you choose SQL over NoSQL?
When relations, transactions across many items and flexible queries matter and one large server is enough.
? Your cache goes down. What happens?
All reads hit the database. Plan for it: limits, warm-up and graceful degradation.
## FAQ
? Is NoSQL schemaless?
The database does not force a schema, but your code still has one.
? Can NoSQL do transactions?
Often yes, within limits.
## Quiz
? What causes a hot partition?
* A key with few values that takes most traffic
- Too many replicas
- A long TTL
- A small table
= The load is not spread.
? What is a cache stampede?
* Many requests rebuild the same expired item at once
- A disk failure
- A slow DNS
- A full queue
= Protect with a single rebuild.

=== analytics
title: Analytics: warehouses and data lakes
short: Analytics
kind: Service
aka: BigQuery, Redshift, Synapse, Fabric, data lake, Spark, ETL
summary: Store large amounts of data cheaply and ask questions over all of it.
use: Reports and questions over millions or billions of rows
avoid: Serving single user requests with a warehouse
remember: Columns, not rows; Read less to pay less; Keep raw data in cheap storage
words: Warehouse = A database built for analysis; Data lake = Raw files in object storage; Columnar = Each column is stored together; ETL = Extract, transform, load
like: An **accountant's ledger arranged by column**. To total all prices you read only the price column, not every whole line of every order.
real: **Companies copy data from their apps into a warehouse** overnight or continuously, so that heavy reports do not slow the live database.
## What is it?
Analysis engines scan huge data in parallel. A **lake** holds files; a **warehouse** holds tables; the **lakehouse** idea joins them with table formats such as Iceberg and Delta.

### See columns
@ row~store: id,name,price id,name,price | column~store: !price,price,price :: Summing one column reads far less.
## Flow
App, Lake, Warehouse, Analyst
App > Lake: write raw events :: Cheap files in object storage.
Lake > Warehouse: load and clean :: A pipeline shapes the data.
Analyst > Warehouse: SELECT sum(price) :: A question over millions of rows.
Warehouse -> Analyst: result :: Many machines scan in parallel.
## Concept
### Names
| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Warehouse | Redshift | Fabric Warehouse, Synapse | BigQuery |
| Query files | Athena | Fabric, Synapse serverless | BigQuery external tables |
| Spark | EMR, Glue | Databricks, Fabric | Dataproc |
| Streaming | Kinesis, MSK | Event Hubs, Stream Analytics | Pub/Sub, Dataflow |
| Catalog | Glue Data Catalog | Microsoft Purview | Dataplex |

Microsoft's newer work goes into **Fabric**; Synapse remains for existing users.
## Under the hood
### Pay for what you scan
Several engines charge by data scanned or by compute time. **Partition** tables by date and select only needed columns, or one careless query can cost a lot.

### Batch or stream
Batch is simple and cheap. Streaming gives fresh results and more moving parts.
## Problem
Big questions on the live database slow down real users.
## Why
Separate systems built for scanning answer quickly and protect the app.
## Pros and cons
+ Huge data, fast answers
+ Serverless options need little care
- Data arrives with a delay
- Costly if queries scan everything
## Worked example
A table has 1 TB over 100 days with 20 equal columns. A query for one day and 2 columns with date partitions reads 1/100 x 2/20 of the data: 1 GB instead of 1,000 GB.
## Code
```python
def scanned_gb(total_gb, days, wanted_days, columns, wanted_columns):
    return total_gb * wanted_days / days * wanted_columns / columns


print(scanned_gb(1000, 100, 1, 20, 2))       # 1.0
print(scanned_gb(1000, 100, 100, 20, 20))    # 1000.0
```
## Questions
? What is the difference between a transaction database and a warehouse?
One serves many small reads and writes; the other scans huge amounts to answer questions.
? Why do columnar formats help?
Only the needed columns are read, and similar values compress well.
## Critical thinking
? A dashboard query costs too much. What do you do?
Partition and cluster, select fewer columns, pre-aggregate and cache.
? Do you need streaming?
Only if a decision must be made in seconds. Otherwise batch is simpler.
## FAQ
? What is Parquet?
A popular columnar file format.
? What is data governance?
Rules for who may see what, and knowing where data came from.
## Quiz
? What reduces data scanned most?
* Partitioning and selecting fewer columns
- A larger screen
- More users
- Longer names
= Less read means less cost.
? Where does raw data usually live in a lake?
* Object storage
- RAM
- DNS
- A block disk
= Cheap and large.
