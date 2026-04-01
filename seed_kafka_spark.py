"""Add Kafka and Spark content to Modules 5 and 7."""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models.database import db, Module, Lesson, Project, Quiz, QuizQuestion

app = create_app()

# ============================================================
# MODULE 5: Data Pipelines & Orchestration — Kafka content
# ============================================================

LESSONS_MOD5 = [
    {
        "order": 1,
        "title": "Introduction to Apache Kafka",
        "slug": "kafka-intro",
        "xp": 15,
        "content_markdown": """
## What is Apache Kafka?

Apache Kafka is a **distributed event streaming platform** used by thousands of companies for high-performance data pipelines, streaming analytics, and mission-critical applications.

### Why Kafka Matters for Data Engineers

Traditional data pipelines are **batch-oriented**: extract data, transform it, load it — once per hour or once per day. Kafka enables **real-time streaming**: data flows continuously from producers to consumers.

```
Producers  -->  Kafka Cluster  -->  Consumers
(apps, DBs,     (topics,           (dashboards,
 sensors)        partitions)        warehouses)
```

### Core Concepts

**Topics** — Named categories for organizing messages. Think of them as database tables for events.
```
topic: user-clicks
topic: order-events
topic: sensor-readings
```

**Partitions** — Topics are split into partitions for parallelism. Each partition is an ordered, immutable log.
```
order-events:
  partition-0: [msg1, msg4, msg7, ...]
  partition-1: [msg2, msg5, msg8, ...]
  partition-2: [msg3, msg6, msg9, ...]
```

**Producers** — Applications that publish (write) messages to topics.

**Consumers** — Applications that subscribe to (read) messages from topics.

**Consumer Groups** — Multiple consumers working together to read from a topic. Each partition is read by exactly one consumer in the group.

**Brokers** — Kafka servers that store data and serve clients. A cluster has multiple brokers for fault tolerance.

### Message Anatomy

Every Kafka message has:
- **Key** (optional) — Used for partitioning. Messages with the same key go to the same partition.
- **Value** — The actual data (JSON, Avro, Protobuf, plain text).
- **Timestamp** — When the message was produced.
- **Offset** — The message's position in its partition (assigned by Kafka).

```json
{
  "key": "user-123",
  "value": {"event": "purchase", "amount": 59.99, "product": "Widget"},
  "timestamp": 1706745600000,
  "offset": 42
}
```

### Kafka vs. Traditional Message Queues

| Feature | Kafka | RabbitMQ / SQS |
|---------|-------|-----------------|
| Retention | Keeps messages (configurable) | Deletes after consumption |
| Replay | Consumers can re-read old messages | Once consumed, gone |
| Throughput | Millions of msgs/sec | Thousands of msgs/sec |
| Ordering | Per-partition ordering | Queue-level ordering |
| Use case | Event streaming, data pipelines | Task queues, request/reply |

The key insight: Kafka is a **log**, not a queue. Messages persist and can be replayed — perfect for data engineering.
"""
    },
    {
        "order": 2,
        "title": "Kafka Producers and Consumers in Python",
        "slug": "kafka-producers-consumers",
        "xp": 15,
        "content_markdown": """
## Writing Kafka Producers and Consumers

In practice, you interact with Kafka through client libraries. The most common Python library is `confluent-kafka`, but for learning we'll understand the patterns using simulated code.

### Producer Pattern

```python
from confluent_kafka import Producer
import json

config = {
    'bootstrap.servers': 'localhost:9092',
    'client.id': 'my-producer'
}

producer = Producer(config)

def delivery_callback(err, msg):
    if err:
        print(f'Message delivery failed: {err}')
    else:
        print(f'Message delivered to {msg.topic()} [{msg.partition()}] @ offset {msg.offset()}')

# Produce a message
event = {'user_id': 'U123', 'action': 'click', 'page': '/products'}
producer.produce(
    topic='user-events',
    key='U123',
    value=json.dumps(event),
    callback=delivery_callback
)
producer.flush()  # Wait for all messages to be delivered
```

### Key Producer Concepts

**Serialization** — Messages must be bytes. You serialize (encode) data before sending:
```python
# JSON serialization
value = json.dumps(event).encode('utf-8')

# Key serialization
key = 'user-123'.encode('utf-8')
```

**Partitioning** — If you provide a key, Kafka hashes it to determine the partition. Same key = same partition = ordering guarantee.

**Batching** — Producers batch messages for efficiency. `flush()` forces sending all buffered messages.

**Acknowledgments (acks):**
- `acks=0` — Don't wait for confirmation (fastest, risk of loss)
- `acks=1` — Wait for leader broker confirmation
- `acks=all` — Wait for all replicas (safest, slowest)

### Consumer Pattern

```python
from confluent_kafka import Consumer
import json

config = {
    'bootstrap.servers': 'localhost:9092',
    'group.id': 'my-consumer-group',
    'auto.offset.reset': 'earliest'  # Start from beginning if no offset stored
}

consumer = Consumer(config)
consumer.subscribe(['user-events'])

try:
    while True:
        msg = consumer.poll(timeout=1.0)  # Wait up to 1 second
        if msg is None:
            continue
        if msg.error():
            print(f'Consumer error: {msg.error()}')
            continue

        event = json.loads(msg.value().decode('utf-8'))
        print(f'Received: {event}')

        # Process the event...
finally:
    consumer.close()
```

### Key Consumer Concepts

**Consumer Groups** — Kafka distributes partitions among consumers in a group:
```
Topic: user-events (3 partitions)
Consumer Group: analytics-group
  consumer-1 reads partition-0
  consumer-2 reads partition-1
  consumer-3 reads partition-2
```

**Offset Management** — Consumers track their position (offset) in each partition:
- **Auto-commit**: Kafka periodically saves the offset (easy but can lose messages)
- **Manual commit**: You commit after processing (safer)

```python
# Manual commit after processing
consumer.commit(asynchronous=False)
```

**auto.offset.reset:**
- `earliest` — Start reading from the beginning of the topic
- `latest` — Only read new messages from now on

### The Producer-Consumer Pipeline

```
[Web App] --produce--> [Kafka: clickstream] --consume--> [ETL Job] --write--> [Data Warehouse]
                                             --consume--> [Real-time Dashboard]
                                             --consume--> [Alerting Service]
```

One topic, multiple consumers — that's the power of Kafka's log-based architecture.
"""
    },
    {
        "order": 3,
        "title": "Kafka Architecture and Reliability",
        "slug": "kafka-architecture",
        "xp": 15,
        "content_markdown": """
## Kafka Architecture Deep Dive

Understanding Kafka's internals helps you design reliable data pipelines.

### Partitions and Parallelism

Partitions are Kafka's unit of parallelism. More partitions = more throughput.

```
Topic: orders (4 partitions)

Partition 0: [order-1, order-5, order-9,  ...]  --> Consumer A
Partition 1: [order-2, order-6, order-10, ...]  --> Consumer B
Partition 2: [order-3, order-7, order-11, ...]  --> Consumer C
Partition 3: [order-4, order-8, order-12, ...]  --> Consumer D
```

**Rules:**
- Messages within a partition are **strictly ordered**
- Messages across partitions have **no ordering guarantee**
- You can have at most **one consumer per partition** in a consumer group
- If consumers > partitions, some consumers sit idle

### Replication for Fault Tolerance

Each partition is replicated across multiple brokers:

```
Partition 0:
  Broker 1: Leader   (handles all reads/writes)
  Broker 2: Follower (replicates from leader)
  Broker 3: Follower (replicates from leader)
```

- **Replication factor** — How many copies (typically 3)
- **ISR (In-Sync Replicas)** — Followers that are caught up with the leader
- If the leader fails, one of the ISR followers becomes the new leader

### Data Retention

Kafka isn't a permanent store — it retains data based on configuration:

```
# Time-based retention (default: 7 days)
retention.ms=604800000

# Size-based retention (per partition)
retention.bytes=1073741824  # 1 GB

# Compacted topics: keep latest value per key forever
cleanup.policy=compact
```

**Log compaction** is powerful for maintaining state:
```
Before compaction:
  offset 1: key=user-1, value={name: "Alice"}
  offset 2: key=user-2, value={name: "Bob"}
  offset 3: key=user-1, value={name: "Alice Smith"}

After compaction:
  offset 2: key=user-2, value={name: "Bob"}
  offset 3: key=user-1, value={name: "Alice Smith"}
```

### Exactly-Once Semantics (EOS)

The hardest problem in streaming: processing each message **exactly once**.

**At-most-once:** Commit offset before processing. Fast but can lose messages.
```
1. Read message
2. Commit offset   <-- if crash here, message is lost
3. Process message
```

**At-least-once:** Process before committing. Safe but can duplicate.
```
1. Read message
2. Process message  <-- if crash here, message reprocessed
3. Commit offset
```

**Exactly-once:** Use Kafka transactions + idempotent producers.
```python
producer = Producer({
    'bootstrap.servers': 'localhost:9092',
    'enable.idempotence': True,
    'transactional.id': 'my-transaction'
})
producer.init_transactions()
producer.begin_transaction()
# ... produce messages ...
producer.commit_transaction()
```

### Common Kafka Patterns for Data Engineering

1. **CDC (Change Data Capture):** Database changes streamed to Kafka via Debezium
2. **Event Sourcing:** Store every state change as an event
3. **Stream-Table Join:** Enrich streaming events with reference data
4. **Dead Letter Queue:** Route failed messages to a separate topic for investigation
"""
    },
    {
        "order": 4,
        "title": "Introduction to Apache Spark",
        "slug": "spark-intro",
        "xp": 15,
        "content_markdown": """
## What is Apache Spark?

Apache Spark is a **distributed computing engine** for processing large datasets. It's the workhorse of modern data engineering — used for ETL, analytics, machine learning, and stream processing.

### Why Spark?

| Feature | Spark | Plain Python/Pandas |
|---------|-------|-------------------|
| Data size | Terabytes to petabytes | Gigabytes (fits in memory) |
| Execution | Distributed across cluster | Single machine |
| Fault tolerance | Automatic recovery | Manual |
| SQL support | Full SQL engine | Limited |

### Core Abstraction: DataFrames

Spark DataFrames are like Pandas DataFrames but distributed:

```python
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("MyApp").getOrCreate()

# Read data
df = spark.read.csv("s3://bucket/sales.csv", header=True, inferSchema=True)

# Transform
result = (df
    .filter(df.amount > 100)
    .groupBy("region")
    .agg({"amount": "sum", "order_id": "count"})
    .orderBy("sum(amount)", ascending=False)
)

# Write
result.write.parquet("s3://bucket/output/regional_sales")
```

### Spark Architecture

```
Driver Program
  |
  +-- SparkSession (entry point)
  |
  +-- Cluster Manager (YARN, K8s, Standalone)
       |
       +-- Executor 1 (Worker Node)
       |     Tasks: [partition 0] [partition 1]
       |
       +-- Executor 2 (Worker Node)
       |     Tasks: [partition 2] [partition 3]
       |
       +-- Executor 3 (Worker Node)
             Tasks: [partition 4] [partition 5]
```

- **Driver** — Your main program. Creates the SparkSession, defines transformations, orchestrates work.
- **Executors** — Worker processes that run tasks in parallel.
- **Tasks** — Units of work applied to data partitions.

### Lazy Evaluation

Spark uses **lazy evaluation** — transformations aren't executed until you call an **action**:

```python
# These are TRANSFORMATIONS (lazy — nothing happens yet)
filtered = df.filter(df.amount > 100)
grouped = filtered.groupBy("region")
result = grouped.sum("amount")

# This is an ACTION (triggers execution)
result.show()    # Now Spark actually processes the data
result.count()   # Another action
result.write.parquet("output")  # Another action
```

**Transformations** (lazy): `filter`, `select`, `groupBy`, `join`, `withColumn`
**Actions** (trigger execution): `show`, `count`, `collect`, `write`, `take`

This lets Spark **optimize** the entire pipeline before running it.

### Spark SQL

You can write SQL directly in Spark:

```python
df.createOrReplaceTempView("sales")

result = spark.sql(\"\"\"
    SELECT region,
           SUM(amount) as total_sales,
           COUNT(*) as num_orders
    FROM sales
    WHERE amount > 100
    GROUP BY region
    ORDER BY total_sales DESC
\"\"\")
```

The SQL is optimized by the same engine (Catalyst optimizer) as DataFrame operations.
"""
    },
    {
        "order": 5,
        "title": "Spark Transformations and Performance",
        "slug": "spark-transformations",
        "xp": 15,
        "content_markdown": """
## Spark Transformations and Performance

Writing correct Spark code is one thing. Writing **fast** Spark code requires understanding how data moves across the cluster.

### Narrow vs. Wide Transformations

**Narrow transformations** — Each output partition depends on ONE input partition. No data shuffle.
```python
# Narrow (fast) — data stays on the same node
df.filter(df.amount > 100)
df.select("product", "amount")
df.withColumn("total", df.amount * df.quantity)
```

**Wide transformations** — Output partitions depend on MULTIPLE input partitions. Requires **shuffle** (network transfer).
```python
# Wide (expensive) — data moves between nodes
df.groupBy("region").sum("amount")
df.join(other_df, "customer_id")
df.orderBy("amount")
df.repartition(10)
```

### The Shuffle Problem

Shuffles are the #1 performance killer in Spark:

```
Before shuffle:                    After shuffle:
Node 1: [A1, B1, A2]             Node 1: [A1, A2, A3]  (all A's)
Node 2: [B2, A3, B3]   ------>   Node 2: [B1, B2, B3]  (all B's)
```

Data must be serialized, sent over the network, deserialized, and merged. This is slow.

**How to minimize shuffles:**
1. **Filter before grouping/joining** — reduce data volume first
2. **Broadcast small tables** — avoid shuffle for small-large joins
3. **Use the right partition count** — too few = large partitions, too many = overhead

### Broadcast Joins

When joining a large table with a small table, broadcast the small one:

```python
from pyspark.sql.functions import broadcast

# Bad: Shuffle join (both tables redistributed)
result = large_df.join(small_df, "key")

# Good: Broadcast join (small table sent to all nodes)
result = large_df.join(broadcast(small_df), "key")
```

### Caching and Persistence

If you reuse a DataFrame multiple times, cache it:

```python
# Cache in memory
df.cache()

# Or choose storage level
from pyspark import StorageLevel
df.persist(StorageLevel.MEMORY_AND_DISK)

# Use it multiple times
df.filter(...).show()
df.groupBy(...).count().show()

# Release when done
df.unpersist()
```

### Partitioning Strategies

```python
# Repartition by column (good for repeated groupBy/join on that column)
df = df.repartition(100, "customer_id")

# Coalesce: reduce partitions without full shuffle
df = df.coalesce(10)  # Use when reducing partition count
```

### The Spark UI

Spark provides a web UI (typically port 4040) showing:
- **Jobs** — High-level operations triggered by actions
- **Stages** — Groups of tasks separated by shuffles
- **Tasks** — Individual units of work on partitions
- **Storage** — Cached DataFrames
- **SQL** — Query plans for SQL/DataFrame operations

Key things to look for:
- Stages with many tasks that are much slower than others (**data skew**)
- Large shuffle read/write sizes (**too many shuffles**)
- Tasks that spill to disk (**not enough memory**)

### Common Performance Patterns

```python
# Pattern 1: Filter early
df.filter(df.date > '2024-01-01').groupBy("region").sum()
# NOT: df.groupBy("region").sum().filter(...)

# Pattern 2: Select needed columns
df.select("id", "amount").groupBy("id").sum("amount")
# NOT: df.groupBy("id").sum()  # carries all columns

# Pattern 3: Avoid UDFs when possible
from pyspark.sql.functions import upper, col
df.withColumn("name", upper(col("name")))  # Built-in (fast)
# NOT: df.withColumn("name", my_udf(col("name")))  # UDF (slow)
```
"""
    },
    {
        "order": 6,
        "title": "Spark Structured Streaming + Kafka Integration",
        "slug": "spark-streaming-kafka",
        "xp": 15,
        "content_markdown": """
## Spark Structured Streaming + Kafka

The most powerful combination in modern data engineering: **Kafka** for event transport + **Spark** for processing.

### Structured Streaming Basics

Structured Streaming treats a live data stream as an **unbounded table** that grows with new data:

```python
# Batch: read a fixed dataset
df = spark.read.parquet("data/")

# Streaming: read a continuously growing dataset
stream_df = spark.readStream.format("kafka") \\
    .option("subscribe", "events") \\
    .load()
```

Same DataFrame API, same SQL — just add `readStream` and `writeStream`.

### Reading from Kafka

```python
# Read from Kafka topic
raw_stream = (spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "order-events")
    .option("startingOffsets", "earliest")
    .load()
)

# Kafka messages arrive as binary — parse them
from pyspark.sql.functions import from_json, col
from pyspark.sql.types import StructType, StringType, DoubleType, TimestampType

schema = StructType() \\
    .add("order_id", StringType()) \\
    .add("customer_id", StringType()) \\
    .add("amount", DoubleType()) \\
    .add("timestamp", TimestampType())

parsed = (raw_stream
    .selectExpr("CAST(value AS STRING)")
    .select(from_json(col("value"), schema).alias("data"))
    .select("data.*")
)
```

### Windowed Aggregations

Process events in time windows:

```python
from pyspark.sql.functions import window

# Count orders per 5-minute window
windowed = (parsed
    .groupBy(
        window("timestamp", "5 minutes"),
        "customer_id"
    )
    .count()
)
```

**Window types:**
- **Tumbling window**: Fixed, non-overlapping windows (e.g., every 5 min)
- **Sliding window**: Overlapping windows (e.g., 10-min window every 5 min)
- **Session window**: Based on activity gaps

```python
# Tumbling: window("timestamp", "5 minutes")
# Sliding:  window("timestamp", "10 minutes", "5 minutes")
```

### Writing Results

```python
# Write to console (debugging)
query = windowed.writeStream \\
    .outputMode("update") \\
    .format("console") \\
    .start()

# Write to Kafka (production)
query = (result
    .selectExpr("CAST(customer_id AS STRING) AS key",
                "to_json(struct(*)) AS value")
    .writeStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("topic", "order-summaries")
    .option("checkpointLocation", "/checkpoint/order-summaries")
    .start()
)

# Write to Parquet (data lake)
query = (result.writeStream
    .format("parquet")
    .option("path", "s3://lake/order-summaries")
    .option("checkpointLocation", "/checkpoint/parquet")
    .partitionBy("date")
    .trigger(processingTime="1 minute")
    .start()
)
```

### Output Modes

- **Append** — Only new rows are written (good for raw events)
- **Update** — Only changed rows are written (good for aggregations)
- **Complete** — Entire result table is written (good for small aggregations)

### Checkpointing

Structured Streaming uses **checkpoints** to track progress and ensure fault tolerance:

```python
query = (stream_df.writeStream
    .option("checkpointLocation", "/reliable/path/checkpoint")
    .start()
)
```

If the job crashes, it restarts from the last checkpoint — no data loss, no duplicates.

### Real-World Pipeline

```
[Web App] ---> [Kafka: clickstream] ---> [Spark Streaming] ---> [Data Lake (Parquet)]
                                              |
                                              +---> [Kafka: alerts] ---> [PagerDuty]
                                              |
                                              +---> [Dashboard DB]
```

This is the modern **Lambda/Kappa architecture** in action: real-time processing with reliable, replayable event storage.
"""
    },
]

# --- Module 5 Projects ---

PROJECTS_MOD5 = [
    {
        "order": 1,
        "title": "Build a Kafka Event Simulator",
        "slug": "kafka-event-simulator",
        "language": "python",
        "instructions": """<h3>Kafka Event Simulator</h3>
<p>Build a Python class that simulates a Kafka-like event system with producers, topics, and consumers.</p>
<p>Your <code>EventBroker</code> class should support:</p>
<ol>
<li><code>create_topic(name, num_partitions)</code> — Create a topic with N partitions</li>
<li><code>produce(topic, key, value)</code> — Send a message, partitioned by key hash</li>
<li><code>consume(topic, partition)</code> — Read all messages from a partition</li>
<li><code>get_stats(topic)</code> — Return dict with total messages and per-partition counts</li>
</ol>
<p><strong>Requirements:</strong></p>
<ul>
<li>Messages with the same key must always go to the same partition</li>
<li>Each message should have: key, value, offset (auto-incrementing per partition), timestamp</li>
<li>Print the stats at the end showing message distribution across partitions</li>
</ul>
<p><strong>Expected output format (last lines):</strong></p>
<pre>Stats: {'total_messages': 6, 'partitions': {0: N, 1: N, 2: N}}</pre>
<p>Where N values show the distribution (will vary based on key hashing).</p>""",
        "starter_code": """import time
import hashlib

class EventBroker:
    def __init__(self):
        self.topics = {}

    def create_topic(self, name, num_partitions=3):
        # Create a topic with empty partitions
        pass

    def produce(self, topic, key, value):
        # Hash the key to determine partition
        # Add message with offset and timestamp
        pass

    def consume(self, topic, partition):
        # Return all messages from a partition
        pass

    def get_stats(self, topic):
        # Return total messages and per-partition counts
        pass

# Test it
broker = EventBroker()
broker.create_topic("orders", num_partitions=3)

# Produce events
events = [
    ("user-1", {"action": "login"}),
    ("user-2", {"action": "purchase", "amount": 59.99}),
    ("user-1", {"action": "click", "page": "/products"}),
    ("user-3", {"action": "login"}),
    ("user-2", {"action": "logout"}),
    ("user-1", {"action": "purchase", "amount": 29.99}),
]

for key, value in events:
    broker.produce("orders", key, value)

# Check that same keys go to same partition
stats = broker.get_stats("orders")
print(f"Stats: {stats}")

# Verify ordering within partition
for p in range(3):
    msgs = broker.consume("orders", p)
    if msgs:
        keys = [m['key'] for m in msgs]
        print(f"Partition {p}: {keys}")
""",
        "solution_code": """import time
import hashlib

class EventBroker:
    def __init__(self):
        self.topics = {}

    def create_topic(self, name, num_partitions=3):
        self.topics[name] = {
            'partitions': {i: [] for i in range(num_partitions)},
            'num_partitions': num_partitions
        }

    def produce(self, topic, key, value):
        t = self.topics[topic]
        partition = int(hashlib.md5(key.encode()).hexdigest(), 16) % t['num_partitions']
        p_msgs = t['partitions'][partition]
        message = {
            'key': key,
            'value': value,
            'offset': len(p_msgs),
            'timestamp': time.time()
        }
        p_msgs.append(message)

    def consume(self, topic, partition):
        return self.topics[topic]['partitions'][partition]

    def get_stats(self, topic):
        t = self.topics[topic]
        total = sum(len(msgs) for msgs in t['partitions'].values())
        per_partition = {p: len(msgs) for p, msgs in t['partitions'].items()}
        return {'total_messages': total, 'partitions': per_partition}

broker = EventBroker()
broker.create_topic("orders", num_partitions=3)

events = [
    ("user-1", {"action": "login"}),
    ("user-2", {"action": "purchase", "amount": 59.99}),
    ("user-1", {"action": "click", "page": "/products"}),
    ("user-3", {"action": "login"}),
    ("user-2", {"action": "logout"}),
    ("user-1", {"action": "purchase", "amount": 29.99}),
]

for key, value in events:
    broker.produce("orders", key, value)

stats = broker.get_stats("orders")
print(f"Stats: {stats}")

for p in range(3):
    msgs = broker.consume("orders", p)
    if msgs:
        keys = [m['key'] for m in msgs]
        print(f"Partition {p}: {keys}")
""",
        "dataset_file": None,
        "test_query": None,
        "expected_output": None,
        "hints": json.dumps([
            "Use hashlib.md5(key.encode()).hexdigest() to get a consistent hash, then int(hash, 16) % num_partitions for the partition",
            "Each partition is a list of messages. The offset is just the current length of the list before appending.",
            "get_stats() should iterate over all partitions and count messages with len()"
        ]),
        "xp": 30,
    },
    {
        "order": 2,
        "title": "Consumer Group Simulator",
        "slug": "consumer-group-sim",
        "language": "python",
        "instructions": """<h3>Consumer Group Simulator</h3>
<p>Extend the event broker concept to simulate <strong>consumer groups</strong> with partition assignment and offset tracking.</p>
<p>Build a <code>ConsumerGroup</code> class that:</p>
<ol>
<li>Takes a broker, topic name, and group name</li>
<li><code>add_consumer(consumer_id)</code> — Adds a consumer and rebalances partition assignments</li>
<li><code>poll(consumer_id)</code> — Returns the next unread message for that consumer (from its assigned partitions)</li>
<li><code>commit(consumer_id, partition, offset)</code> — Saves the consumer's position</li>
<li><code>get_assignments()</code> — Returns dict of consumer_id to list of partition numbers</li>
</ol>
<p><strong>Partition assignment rule:</strong> Distribute partitions evenly across consumers using round-robin.</p>
<p>The script should produce 9 messages across 3 partitions, create 2 consumers, and show each consumer processing only its assigned partitions.</p>""",
        "starter_code": """import time
import hashlib

class EventBroker:
    def __init__(self):
        self.topics = {}

    def create_topic(self, name, num_partitions=3):
        self.topics[name] = {
            'partitions': {i: [] for i in range(num_partitions)},
            'num_partitions': num_partitions
        }

    def produce(self, topic, key, value):
        t = self.topics[topic]
        partition = int(hashlib.md5(key.encode()).hexdigest(), 16) % t['num_partitions']
        p_msgs = t['partitions'][partition]
        message = {'key': key, 'value': value, 'offset': len(p_msgs), 'timestamp': time.time()}
        p_msgs.append(message)

    def get_messages(self, topic, partition, from_offset=0):
        return self.topics[topic]['partitions'][partition][from_offset:]


class ConsumerGroup:
    def __init__(self, broker, topic, group_name):
        self.broker = broker
        self.topic = topic
        self.group_name = group_name
        self.consumers = []
        self.assignments = {}
        self.offsets = {}  # {(consumer_id, partition): offset}

    def add_consumer(self, consumer_id):
        # Add consumer and rebalance partitions
        pass

    def _rebalance(self):
        # Distribute partitions round-robin across consumers
        pass

    def poll(self, consumer_id):
        # Get next unread message from assigned partitions
        pass

    def commit(self, consumer_id, partition, offset):
        # Save consumer's position
        pass

    def get_assignments(self):
        return self.assignments


# Test it
broker = EventBroker()
broker.create_topic("events", num_partitions=3)

# Produce messages
for i in range(9):
    broker.produce("events", f"key-{i % 3}", {"event_num": i})

# Create consumer group with 2 consumers
group = ConsumerGroup(broker, "events", "my-group")
group.add_consumer("consumer-A")
group.add_consumer("consumer-B")

print("Assignments:", group.get_assignments())

# Each consumer polls its messages
for consumer_id in ["consumer-A", "consumer-B"]:
    print(f"\\n{consumer_id} messages:")
    while True:
        msg = group.poll(consumer_id)
        if msg is None:
            break
        print(f"  partition={msg['partition']}, key={msg['key']}, value={msg['value']}")
        group.commit(consumer_id, msg['partition'], msg['offset'] + 1)
""",
        "solution_code": """import time
import hashlib

class EventBroker:
    def __init__(self):
        self.topics = {}

    def create_topic(self, name, num_partitions=3):
        self.topics[name] = {
            'partitions': {i: [] for i in range(num_partitions)},
            'num_partitions': num_partitions
        }

    def produce(self, topic, key, value):
        t = self.topics[topic]
        partition = int(hashlib.md5(key.encode()).hexdigest(), 16) % t['num_partitions']
        p_msgs = t['partitions'][partition]
        message = {'key': key, 'value': value, 'offset': len(p_msgs), 'timestamp': time.time()}
        p_msgs.append(message)

    def get_messages(self, topic, partition, from_offset=0):
        return self.topics[topic]['partitions'][partition][from_offset:]


class ConsumerGroup:
    def __init__(self, broker, topic, group_name):
        self.broker = broker
        self.topic = topic
        self.group_name = group_name
        self.consumers = []
        self.assignments = {}
        self.offsets = {}

    def add_consumer(self, consumer_id):
        self.consumers.append(consumer_id)
        self._rebalance()

    def _rebalance(self):
        num_partitions = self.broker.topics[self.topic]['num_partitions']
        self.assignments = {c: [] for c in self.consumers}
        for p in range(num_partitions):
            consumer = self.consumers[p % len(self.consumers)]
            self.assignments[consumer].append(p)

    def poll(self, consumer_id):
        for partition in self.assignments.get(consumer_id, []):
            current_offset = self.offsets.get((consumer_id, partition), 0)
            messages = self.broker.get_messages(self.topic, partition, current_offset)
            if messages:
                msg = messages[0]
                msg['partition'] = partition
                return msg
        return None

    def commit(self, consumer_id, partition, offset):
        self.offsets[(consumer_id, partition)] = offset

    def get_assignments(self):
        return self.assignments


broker = EventBroker()
broker.create_topic("events", num_partitions=3)

for i in range(9):
    broker.produce("events", f"key-{i % 3}", {"event_num": i})

group = ConsumerGroup(broker, "events", "my-group")
group.add_consumer("consumer-A")
group.add_consumer("consumer-B")

print("Assignments:", group.get_assignments())

for consumer_id in ["consumer-A", "consumer-B"]:
    print(f"\\n{consumer_id} messages:")
    while True:
        msg = group.poll(consumer_id)
        if msg is None:
            break
        print(f"  partition={msg['partition']}, key={msg['key']}, value={msg['value']}")
        group.commit(consumer_id, msg['partition'], msg['offset'] + 1)
""",
        "dataset_file": None,
        "test_query": None,
        "expected_output": None,
        "hints": json.dumps([
            "In _rebalance(), loop through partition indices and assign each to consumers[partition_index % len(consumers)]",
            "In poll(), iterate over assigned partitions, check the committed offset, and return the first unread message",
            "Remember to add the 'partition' key to the message dict before returning from poll()"
        ]),
        "xp": 35,
    },
    {
        "order": 3,
        "title": "Spark-Style DataFrame Transformations",
        "slug": "spark-dataframe-sim",
        "language": "sql",
        "instructions": """<h3>Spark-Style Analytical Pipeline</h3>
<p>Spark SQL and DuckDB share very similar SQL capabilities. Build a pipeline query that mirrors what you'd write in PySpark.</p>
<p>Using the <code>sales</code> table, write a single query (using CTEs) that produces a <strong>sales performance report</strong>:</p>
<ol>
<li><strong>CTE 1</strong> (<code>daily_sales</code>): Calculate daily total revenue and order count</li>
<li><strong>CTE 2</strong> (<code>with_moving_avg</code>): Add a 3-day moving average of revenue using a window function</li>
<li><strong>Final query</strong>: Show all columns plus a <code>trend</code> column that says 'above_avg' if daily revenue > moving average, otherwise 'below_avg'</li>
</ol>
<p><strong>Expected columns:</strong> order_date, daily_revenue, order_count, moving_avg_3d, trend</p>
<p><strong>Order by:</strong> order_date</p>
<p>This is exactly how you'd build this in PySpark — CTE by CTE, transformation by transformation.</p>""",
        "starter_code": "-- Spark-style analytical pipeline in SQL\n-- This mirrors: df.groupBy().agg() -> .withColumn(window) -> .withColumn(case)\n\nWITH daily_sales AS (\n    -- Step 1: Daily aggregation (like df.groupBy('order_date').agg(...))\n    SELECT\n        order_date,\n        SUM(amount * quantity) as daily_revenue,\n        COUNT(*) as order_count\n    FROM sales\n    GROUP BY order_date\n),\nwith_moving_avg AS (\n    -- Step 2: Add 3-day moving average (like Window.orderBy().rowsBetween(-2, 0))\n    SELECT *,\n        -- YOUR WINDOW FUNCTION HERE\n        0 as moving_avg_3d\n    FROM daily_sales\n)\n-- Step 3: Add trend column (like F.when().otherwise())\nSELECT\n    order_date,\n    daily_revenue,\n    order_count,\n    moving_avg_3d,\n    -- YOUR CASE EXPRESSION HERE\n    'unknown' as trend\nFROM with_moving_avg\nORDER BY order_date;\n",
        "solution_code": "WITH daily_sales AS (\n    SELECT\n        order_date,\n        SUM(amount * quantity) as daily_revenue,\n        COUNT(*) as order_count\n    FROM sales\n    GROUP BY order_date\n),\nwith_moving_avg AS (\n    SELECT *,\n        ROUND(AVG(daily_revenue) OVER (\n            ORDER BY order_date\n            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW\n        ), 2) as moving_avg_3d\n    FROM daily_sales\n)\nSELECT\n    order_date,\n    daily_revenue,\n    order_count,\n    moving_avg_3d,\n    CASE\n        WHEN daily_revenue > moving_avg_3d THEN 'above_avg'\n        ELSE 'below_avg'\n    END as trend\nFROM with_moving_avg\nORDER BY order_date;",
        "dataset_file": "sales.csv",
        "test_query": None,
        "expected_output": None,
        "hints": json.dumps([
            "For the 3-day moving average: AVG(daily_revenue) OVER (ORDER BY order_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)",
            "For the trend column: CASE WHEN daily_revenue > moving_avg_3d THEN 'above_avg' ELSE 'below_avg' END",
            "ROUND(value, 2) keeps the moving average clean"
        ]),
        "xp": 30,
    },
]

# --- Module 5 Quiz ---

QUIZ_MOD5 = {
    "order": 1,
    "title": "Kafka & Spark Fundamentals Quiz",
    "slug": "kafka-spark-quiz",
    "xp": 25,
    "questions": [
        {
            "order": 1,
            "question_text": "In Kafka, what guarantees ordering of messages?",
            "question_type": "multiple_choice",
            "options": [
                "Messages are ordered across all partitions in a topic",
                "Messages are ordered within a single partition only",
                "Messages are ordered by timestamp globally",
                "Kafka does not guarantee any ordering"
            ],
            "correct_answer": "Messages are ordered within a single partition only",
            "explanation": "Kafka only guarantees ordering within a single partition. Messages across partitions have no ordering guarantee. This is why key-based partitioning is important — messages with the same key go to the same partition and maintain order."
        },
        {
            "order": 2,
            "question_text": "What happens when you have more consumers than partitions in a Kafka consumer group?",
            "question_type": "multiple_choice",
            "options": [
                "Messages are duplicated to extra consumers",
                "Extra consumers sit idle (no partitions assigned)",
                "Kafka automatically creates more partitions",
                "The consumer group crashes"
            ],
            "correct_answer": "Extra consumers sit idle (no partitions assigned)",
            "explanation": "Each partition is assigned to exactly one consumer in a group. If you have 3 partitions and 5 consumers, 2 consumers will be idle. This is why partition count sets the upper bound on consumer parallelism."
        },
        {
            "order": 3,
            "question_text": "What is the key difference between Spark transformations and actions?",
            "question_type": "multiple_choice",
            "options": [
                "Transformations modify data; actions only read data",
                "Transformations are lazy (not executed immediately); actions trigger computation",
                "Transformations run on the driver; actions run on executors",
                "There is no difference — they are interchangeable terms"
            ],
            "correct_answer": "Transformations are lazy (not executed immediately); actions trigger computation",
            "explanation": "Spark uses lazy evaluation. Transformations (filter, map, groupBy) build up a plan but don't execute. Actions (show, count, write) trigger actual computation across the cluster."
        },
        {
            "order": 4,
            "question_text": "Why are shuffles expensive in Spark?",
            "question_type": "multiple_choice",
            "options": [
                "They use too much CPU",
                "They require data to be serialized, sent over the network, and deserialized",
                "They delete the original data",
                "They only work with small datasets"
            ],
            "correct_answer": "They require data to be serialized, sent over the network, and deserialized",
            "explanation": "Shuffles move data between nodes across the network. Data must be serialized (encoded for transfer), sent to other machines, and deserialized. This network I/O is much slower than in-memory operations."
        },
        {
            "order": 5,
            "question_text": "In Spark Structured Streaming, what does a checkpoint provide?",
            "question_type": "multiple_choice",
            "options": [
                "Better query performance",
                "Fault tolerance — the job can restart from where it left off",
                "Data compression for storage efficiency",
                "Real-time alerting on failures"
            ],
            "correct_answer": "Fault tolerance — the job can restart from where it left off",
            "explanation": "Checkpoints save the streaming job's progress (offsets, state) to reliable storage. If the job crashes, it restarts from the last checkpoint — ensuring no data loss and exactly-once processing."
        },
        {
            "order": 6,
            "question_text": "What is the benefit of a broadcast join in Spark?",
            "question_type": "multiple_choice",
            "options": [
                "It compresses both tables for faster I/O",
                "It sends a small table to all nodes, avoiding an expensive shuffle of the large table",
                "It caches both tables in memory permanently",
                "It converts the join to a filter operation"
            ],
            "correct_answer": "It sends a small table to all nodes, avoiding an expensive shuffle of the large table",
            "explanation": "In a broadcast join, the small table is sent to every executor. Each executor can then join its partition of the large table with the small table locally — no shuffle of the large table needed."
        },
        {
            "order": 7,
            "question_text": "What is Kafka log compaction used for?",
            "question_type": "multiple_choice",
            "options": [
                "Compressing messages to save disk space",
                "Keeping only the latest value for each key, removing older entries",
                "Deleting all messages older than 7 days",
                "Merging multiple partitions into one"
            ],
            "correct_answer": "Keeping only the latest value for each key, removing older entries",
            "explanation": "Log compaction retains the last known value for each message key. Older values for the same key are removed. This is useful for maintaining current state (like a user profile table) as a Kafka topic."
        },
    ]
}

# ============================================================
# MODULE 7: Cloud Concepts & Production — Advanced content
# ============================================================

LESSONS_MOD7 = [
    {
        "order": 1,
        "title": "Production Kafka Pipelines",
        "slug": "production-kafka",
        "xp": 15,
        "content_markdown": """
## Designing Production Kafka Pipelines

Moving from development to production Kafka requires careful planning around reliability, monitoring, and schema management.

### Schema Registry

In production, you need schema enforcement. **Schema Registry** manages schemas for Kafka messages:

```python
# Producer with Avro schema
from confluent_kafka.avro import AvroProducer

schema_str = \"\"\"
{
    "type": "record",
    "name": "Order",
    "fields": [
        {"name": "order_id", "type": "string"},
        {"name": "amount", "type": "double"},
        {"name": "customer_id", "type": "string"},
        {"name": "timestamp", "type": "long"}
    ]
}
\"\"\"

producer = AvroProducer({
    'bootstrap.servers': 'kafka:9092',
    'schema.registry.url': 'http://schema-registry:8081'
}, default_value_schema=schema)
```

**Schema evolution rules:**
- **Backward compatible**: New schema can read old data (add optional fields)
- **Forward compatible**: Old schema can read new data (remove optional fields)
- **Full compatible**: Both directions work

### Dead Letter Queues (DLQ)

Messages that fail processing go to a DLQ instead of being lost:

```python
def process_message(msg):
    try:
        data = json.loads(msg.value())
        transform_and_load(data)
        consumer.commit()
    except Exception as e:
        # Send to dead letter queue
        dlq_producer.produce(
            topic="orders-dlq",
            key=msg.key(),
            value=json.dumps({
                "original_value": msg.value().decode(),
                "error": str(e),
                "original_topic": "orders",
                "timestamp": time.time()
            })
        )
        consumer.commit()  # Don't block the pipeline
```

### Monitoring Kafka in Production

Key metrics to track:

| Metric | Alert Threshold | Why It Matters |
|--------|----------------|----------------|
| Consumer lag | > 10,000 messages | Consumers falling behind producers |
| Under-replicated partitions | > 0 | Data at risk of loss |
| Request latency (p99) | > 100ms | Performance degradation |
| Active controller count | != 1 | Cluster leadership issues |
| ISR shrink rate | > 0/hour | Replicas falling behind |

### Kafka Connect

For common integrations, use **Kafka Connect** instead of custom code:

```json
{
    "name": "postgres-source",
    "config": {
        "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
        "database.hostname": "postgres",
        "database.port": "5432",
        "database.user": "replicator",
        "database.dbname": "mydb",
        "table.include.list": "public.orders,public.customers",
        "topic.prefix": "cdc"
    }
}
```

This captures every INSERT/UPDATE/DELETE from PostgreSQL and streams it to Kafka topics automatically.
"""
    },
    {
        "order": 2,
        "title": "Production Spark Pipelines",
        "slug": "production-spark",
        "xp": 15,
        "content_markdown": """
## Production Spark Best Practices

Running Spark in production is different from running it locally. Here's what matters.

### Resource Configuration

```python
spark = SparkSession.builder \\
    .appName("Production ETL") \\
    .config("spark.executor.memory", "8g") \\
    .config("spark.executor.cores", "4") \\
    .config("spark.executor.instances", "10") \\
    .config("spark.sql.shuffle.partitions", "200") \\
    .config("spark.sql.adaptive.enabled", "true") \\
    .getOrCreate()
```

**Key configurations:**
- `executor.memory` — RAM per executor (too little = spills to disk)
- `executor.cores` — CPU cores per executor (2-5 is typical)
- `shuffle.partitions` — Default partition count for shuffles (default 200)
- `adaptive.enabled` — Spark auto-tunes partitions at runtime (always enable)

### Handling Data Skew

Data skew = some partitions have much more data than others:

```
Partition 0: 1,000 rows     (fast)
Partition 1: 1,000 rows     (fast)
Partition 2: 10,000,000 rows (very slow!)
```

**Solutions:**

1. **Salted keys** — Add random prefix to break up hot keys:
```python
from pyspark.sql.functions import concat, lit, rand, floor

df_salted = df.withColumn(
    "salted_key",
    concat(col("customer_id"), lit("_"), floor(rand() * 10))
)
# Group by salted key, then re-aggregate
```

2. **Adaptive Query Execution (AQE)** — Spark 3.0+ auto-handles skew:
```python
spark.conf.set("spark.sql.adaptive.skewJoin.enabled", "true")
```

### Data Quality Checks in Spark

Build quality gates into your pipeline:

```python
def validate_dataframe(df, name):
    checks = []

    # Check row count
    count = df.count()
    checks.append(("row_count", count > 0, count))

    # Check for nulls in critical columns
    null_count = df.filter(col("order_id").isNull()).count()
    checks.append(("no_null_ids", null_count == 0, null_count))

    # Check value ranges
    neg_count = df.filter(col("amount") < 0).count()
    checks.append(("no_negative_amounts", neg_count == 0, neg_count))

    for check_name, passed, value in checks:
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {name}.{check_name}: {value}")
        if not passed:
            raise ValueError(f"Quality check failed: {check_name}")
```

### Delta Lake / Iceberg

Modern production pipelines use **table formats** on top of Parquet:

```python
# Delta Lake: ACID transactions on data lake
df.write.format("delta").mode("overwrite").save("s3://lake/orders")

# Time travel: read old versions
spark.read.format("delta").option("versionAsOf", 5).load("s3://lake/orders")

# Merge (upsert): update existing + insert new
deltaTable.merge(
    newData, "old.id = new.id"
).whenMatchedUpdateAll().whenNotMatchedInsertAll().execute()
```

### Monitoring Spark Jobs

The **Spark UI** (port 4040) shows:
- **Event Timeline** — Visual representation of job execution
- **DAG Visualization** — How stages connect
- **Executor Tab** — Memory usage, GC time, shuffle data
- **SQL Tab** — Physical plan for SQL/DataFrame queries

**Key things to watch:**
- Tasks with much higher duration than others (skew)
- Stages with large shuffle write (optimize with fewer shuffles)
- Executor GC time > 10% of task time (increase memory)
"""
    },
    {
        "order": 3,
        "title": "End-to-End Streaming Architecture",
        "slug": "streaming-architecture",
        "xp": 15,
        "content_markdown": """
## End-to-End Streaming Architecture

Let's put Kafka and Spark together into a complete production system.

### The Lambda Architecture

Combines batch and real-time processing:

```
                              +-> [Batch Layer: Spark]  -> [Serving Layer]
[Data Sources] -> [Kafka] -> |
                              +-> [Speed Layer: Spark Streaming] -> [Real-time Views]
```

- **Batch layer**: Complete, accurate processing (runs hourly/daily)
- **Speed layer**: Approximate, real-time processing
- **Serving layer**: Merges batch + speed results for queries

### The Kappa Architecture (Simplified)

Everything through streaming — no separate batch layer:

```
[Data Sources] -> [Kafka] -> [Spark Streaming] -> [Data Lake / Warehouse]
                                    |
                                    +-> [Real-time Dashboard]
```

Reprocessing = replay Kafka from an earlier offset. Simpler but requires Kafka to retain more data.

### Complete Pipeline Example

```
[Web App]  ─┐
[Mobile]   ─┼─> [Kafka: raw-events] ─> [Spark Streaming] ─┬─> [S3: Parquet / Delta Lake]
[IoT]      ─┘         |                       |            |
                       |                       |            +─> [Kafka: enriched-events]
                       |                       |                        |
                       |                       +─> [Redis: real-time    +─> [Dashboard]
                       |                           aggregates]
                       |
                       +─> [Kafka Connect: CDC] ─> [Kafka: db-changes] ─> [Data Warehouse]
```

### Infrastructure Components

| Component | Purpose | Tools |
|-----------|---------|-------|
| Ingestion | Collect events from sources | Kafka producers, Kafka Connect, Debezium |
| Transport | Reliable event delivery | Kafka cluster (3+ brokers) |
| Processing | Transform and enrich | Spark Streaming, Flink |
| Storage | Persist processed data | S3 + Delta Lake, Data Warehouse |
| Serving | Query layer for users | Trino, Redshift, BigQuery |
| Orchestration | Schedule batch jobs | Airflow, Dagster, Prefect |
| Monitoring | Track pipeline health | Prometheus + Grafana, Datadog |

### Sizing Guidelines

**Kafka cluster:**
- Start with 3 brokers (minimum for replication)
- Partitions per topic: 3-12 for most workloads
- Retention: 7 days for streaming, 30+ days for replay capability

**Spark cluster:**
- Driver: 4-8 GB memory
- Executors: 8-16 GB memory each, 2-4 cores
- Number of executors: depends on data volume (start with 5-10)
- Shuffle partitions: 2-3x the number of cores

### Common Failure Modes and Solutions

| Failure | Impact | Solution |
|---------|--------|----------|
| Kafka broker down | Temporary unavailability | Replication factor >= 3 |
| Consumer lag growing | Delayed processing | Scale consumers, optimize processing |
| Spark executor OOM | Job failure | Increase memory, reduce partition size |
| Data skew in Spark | Slow tasks | Salted keys, AQE |
| Schema change | Broken consumers | Schema Registry, backward compatibility |
| Network partition | Split brain | Proper ZooKeeper/KRaft quorum |
"""
    },
]

PROJECTS_MOD7 = [
    {
        "order": 1,
        "title": "Build a Stream Processing Pipeline",
        "slug": "stream-processing-pipeline",
        "language": "python",
        "instructions": """<h3>Stream Processing Pipeline</h3>
<p>Build a simplified stream processing engine that mimics Spark Structured Streaming reading from Kafka.</p>
<p>Your <code>StreamProcessor</code> should:</p>
<ol>
<li>Read events from a simulated Kafka topic (list of dicts)</li>
<li>Support <code>filter()</code>, <code>map()</code>, and <code>window_agg()</code> transformations (lazy)</li>
<li>Execute all transformations when <code>collect()</code> is called (action)</li>
<li>The <code>window_agg()</code> groups events into time windows and aggregates</li>
</ol>
<p><strong>Requirements:</strong></p>
<ul>
<li>Transformations should be lazy (just stored, not executed)</li>
<li>Only <code>collect()</code> triggers execution</li>
<li>Window aggregation should group by a configurable time field and window size</li>
</ul>
<p>Feed in the sample events, filter for purchases, map to extract amount, and aggregate by 1-hour windows. Print the window results.</p>""",
        "starter_code": """from datetime import datetime

class StreamProcessor:
    def __init__(self, data):
        self.data = data
        self.transforms = []  # Lazy: store transforms, don't execute

    def filter(self, predicate):
        # Add filter transform (lazy)
        pass
        return self  # Enable chaining

    def map(self, func):
        # Add map transform (lazy)
        pass
        return self

    def window_agg(self, time_field, window_seconds, agg_field, agg_func="sum"):
        # Add windowed aggregation transform (lazy)
        pass
        return self

    def collect(self):
        # Execute all transforms (action!)
        result = list(self.data)
        # Apply each transform in order
        # Return final result
        pass

# Simulated Kafka events
events = [
    {"user": "alice", "action": "purchase", "amount": 59.99, "ts": "2024-01-15 10:05:00"},
    {"user": "bob",   "action": "click",    "amount": 0,     "ts": "2024-01-15 10:10:00"},
    {"user": "alice", "action": "purchase", "amount": 129.99,"ts": "2024-01-15 10:30:00"},
    {"user": "carol", "action": "purchase", "amount": 25.00, "ts": "2024-01-15 10:45:00"},
    {"user": "bob",   "action": "purchase", "amount": 89.99, "ts": "2024-01-15 11:15:00"},
    {"user": "alice", "action": "click",    "amount": 0,     "ts": "2024-01-15 11:20:00"},
    {"user": "carol", "action": "purchase", "amount": 199.99,"ts": "2024-01-15 11:45:00"},
    {"user": "dave",  "action": "purchase", "amount": 45.00, "ts": "2024-01-15 12:05:00"},
]

# Pipeline: filter purchases -> extract amounts -> aggregate by hour
result = (StreamProcessor(events)
    .filter(lambda e: e["action"] == "purchase")
    .map(lambda e: {"amount": e["amount"], "ts": e["ts"]})
    .window_agg(time_field="ts", window_seconds=3600, agg_field="amount", agg_func="sum")
    .collect()
)

for window in sorted(result, key=lambda w: w["window_start"]):
    print(f"Window {window['window_start']}: total=${window['total']:.2f}, count={window['count']}")
""",
        "solution_code": """from datetime import datetime

class StreamProcessor:
    def __init__(self, data):
        self.data = data
        self.transforms = []

    def filter(self, predicate):
        self.transforms.append(("filter", predicate))
        return self

    def map(self, func):
        self.transforms.append(("map", func))
        return self

    def window_agg(self, time_field, window_seconds, agg_field, agg_func="sum"):
        self.transforms.append(("window_agg", {
            "time_field": time_field,
            "window_seconds": window_seconds,
            "agg_field": agg_field,
            "agg_func": agg_func
        }))
        return self

    def collect(self):
        result = list(self.data)
        for transform_type, transform in self.transforms:
            if transform_type == "filter":
                result = [r for r in result if transform(r)]
            elif transform_type == "map":
                result = [transform(r) for r in result]
            elif transform_type == "window_agg":
                windows = {}
                for r in result:
                    ts = datetime.strptime(r[transform["time_field"]], "%Y-%m-%d %H:%M:%S")
                    epoch = int(ts.timestamp())
                    window_start = epoch - (epoch % transform["window_seconds"])
                    window_key = datetime.fromtimestamp(window_start).strftime("%Y-%m-%d %H:%M:%S")
                    if window_key not in windows:
                        windows[window_key] = {"window_start": window_key, "total": 0, "count": 0}
                    windows[window_key]["total"] += r[transform["agg_field"]]
                    windows[window_key]["count"] += 1
                result = list(windows.values())
        return result

events = [
    {"user": "alice", "action": "purchase", "amount": 59.99, "ts": "2024-01-15 10:05:00"},
    {"user": "bob",   "action": "click",    "amount": 0,     "ts": "2024-01-15 10:10:00"},
    {"user": "alice", "action": "purchase", "amount": 129.99,"ts": "2024-01-15 10:30:00"},
    {"user": "carol", "action": "purchase", "amount": 25.00, "ts": "2024-01-15 10:45:00"},
    {"user": "bob",   "action": "purchase", "amount": 89.99, "ts": "2024-01-15 11:15:00"},
    {"user": "alice", "action": "click",    "amount": 0,     "ts": "2024-01-15 11:20:00"},
    {"user": "carol", "action": "purchase", "amount": 199.99,"ts": "2024-01-15 11:45:00"},
    {"user": "dave",  "action": "purchase", "amount": 45.00, "ts": "2024-01-15 12:05:00"},
]

result = (StreamProcessor(events)
    .filter(lambda e: e["action"] == "purchase")
    .map(lambda e: {"amount": e["amount"], "ts": e["ts"]})
    .window_agg(time_field="ts", window_seconds=3600, agg_field="amount", agg_func="sum")
    .collect()
)

for window in sorted(result, key=lambda w: w["window_start"]):
    print(f"Window {window['window_start']}: total=${window['total']:.2f}, count={window['count']}")
""",
        "dataset_file": None,
        "test_query": None,
        "expected_output": None,
        "hints": json.dumps([
            "Store transforms as tuples: ('filter', predicate), ('map', func), ('window_agg', config_dict)",
            "In collect(), loop through self.transforms and apply each one sequentially to the result list",
            "For window_agg: parse the timestamp, compute window_start = epoch - (epoch % window_seconds), group events by window_start"
        ]),
        "xp": 40,
    },
    {
        "order": 2,
        "title": "Data Quality Pipeline with DuckDB",
        "slug": "data-quality-pipeline",
        "language": "sql",
        "instructions": """<h3>Production Data Quality Checks</h3>
<p>In production Spark/Kafka pipelines, data quality checks run after every batch. Build a SQL-based quality report using the <code>sales</code> table.</p>
<p>Write a single query that produces a <strong>data quality report</strong> with these checks:</p>
<ol>
<li><code>check_name</code>: Name of the check</li>
<li><code>result</code>: 'PASS' or 'FAIL'</li>
<li><code>detail</code>: Numeric detail (count or value)</li>
</ol>
<p><strong>Checks to implement (use UNION ALL):</strong></p>
<ul>
<li><code>row_count</code>: PASS if > 0 rows exist, detail = row count</li>
<li><code>no_null_orders</code>: PASS if no NULL order_ids, detail = null count</li>
<li><code>no_negative_amounts</code>: PASS if no negative amounts, detail = negative count</li>
<li><code>no_future_dates</code>: PASS if no dates after '2024-12-31', detail = future date count</li>
<li><code>unique_order_ids</code>: PASS if all order_ids are unique, detail = duplicate count</li>
</ul>
<p><strong>Order by:</strong> check_name</p>""",
        "starter_code": "-- Data quality report for production pipeline\n-- Use UNION ALL to combine multiple checks\n\n-- Your query here\n",
        "solution_code": "SELECT 'no_future_dates' as check_name,\n       CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END as result,\n       COUNT(*) as detail\nFROM sales WHERE order_date > '2024-12-31'\nUNION ALL\nSELECT 'no_negative_amounts',\n       CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END,\n       COUNT(*)\nFROM sales WHERE amount < 0\nUNION ALL\nSELECT 'no_null_orders',\n       CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END,\n       COUNT(*)\nFROM sales WHERE order_id IS NULL\nUNION ALL\nSELECT 'row_count',\n       CASE WHEN COUNT(*) > 0 THEN 'PASS' ELSE 'FAIL' END,\n       COUNT(*)\nFROM sales\nUNION ALL\nSELECT 'unique_order_ids',\n       CASE WHEN COUNT(*) - COUNT(DISTINCT order_id) = 0 THEN 'PASS' ELSE 'FAIL' END,\n       COUNT(*) - COUNT(DISTINCT order_id)\nFROM sales\nORDER BY check_name;",
        "dataset_file": "sales.csv",
        "test_query": None,
        "expected_output": None,
        "hints": json.dumps([
            "Each check is a separate SELECT that returns check_name, result, detail — combine with UNION ALL",
            "Use CASE WHEN condition THEN 'PASS' ELSE 'FAIL' END for the result column",
            "For unique_order_ids: COUNT(*) - COUNT(DISTINCT order_id) gives the number of duplicates",
            "Put ORDER BY check_name at the very end, after all UNION ALL blocks"
        ]),
        "xp": 30,
    },
]

QUIZ_MOD7 = {
    "order": 1,
    "title": "Production Pipelines Quiz",
    "slug": "production-pipelines-quiz",
    "xp": 25,
    "questions": [
        {
            "order": 1,
            "question_text": "What is the purpose of a Schema Registry in a Kafka pipeline?",
            "question_type": "multiple_choice",
            "options": [
                "To compress messages for faster transfer",
                "To enforce and manage schemas for message compatibility across producers and consumers",
                "To encrypt messages at rest",
                "To route messages to the correct partition"
            ],
            "correct_answer": "To enforce and manage schemas for message compatibility across producers and consumers",
            "explanation": "Schema Registry stores and validates schemas (Avro, Protobuf, JSON Schema). It ensures producers and consumers agree on message format, and supports schema evolution with compatibility checks."
        },
        {
            "order": 2,
            "question_text": "What is a Dead Letter Queue (DLQ)?",
            "question_type": "multiple_choice",
            "options": [
                "A queue for messages that have expired based on TTL",
                "A separate topic/queue where messages that fail processing are sent for investigation",
                "A backup of all messages for disaster recovery",
                "A queue that only processes messages during off-peak hours"
            ],
            "correct_answer": "A separate topic/queue where messages that fail processing are sent for investigation",
            "explanation": "A DLQ catches messages that can't be processed (bad format, validation errors, etc.) instead of losing them or blocking the pipeline. Engineers can investigate and reprocess them later."
        },
        {
            "order": 3,
            "question_text": "How does Spark's Adaptive Query Execution (AQE) help with data skew?",
            "question_type": "multiple_choice",
            "options": [
                "It deletes skewed data before processing",
                "It automatically detects skewed partitions at runtime and splits them into smaller tasks",
                "It forces all partitions to have equal row counts",
                "It skips processing of skewed partitions entirely"
            ],
            "correct_answer": "It automatically detects skewed partitions at runtime and splits them into smaller tasks",
            "explanation": "AQE monitors partition sizes during execution. When it detects a skewed partition (much larger than others), it automatically splits it into smaller sub-tasks for better parallelism."
        },
        {
            "order": 4,
            "question_text": "What is the main advantage of the Kappa architecture over Lambda?",
            "question_type": "multiple_choice",
            "options": [
                "Higher throughput for batch processing",
                "Simplicity — one processing path (streaming) instead of maintaining both batch and streaming",
                "Better data accuracy for historical queries",
                "Lower infrastructure costs"
            ],
            "correct_answer": "Simplicity — one processing path (streaming) instead of maintaining both batch and streaming",
            "explanation": "Lambda architecture requires maintaining two separate codebases (batch + streaming) that must produce consistent results. Kappa simplifies this to a single streaming pipeline. Reprocessing is done by replaying from Kafka."
        },
        {
            "order": 5,
            "question_text": "What does Delta Lake's time travel feature allow you to do?",
            "question_type": "multiple_choice",
            "options": [
                "Schedule jobs to run at specific times",
                "Query previous versions of your data as it existed at a specific point in time",
                "Transfer data between time zones automatically",
                "Predict future data trends"
            ],
            "correct_answer": "Query previous versions of your data as it existed at a specific point in time",
            "explanation": "Delta Lake maintains a transaction log of all changes. Time travel lets you read data as it was at any previous version or timestamp — useful for debugging, auditing, and reproducing analyses."
        },
    ]
}


def seed():
    with app.app_context():
        mod5 = Module.query.filter_by(number=5).first()
        mod7 = Module.query.filter_by(number=7).first()

        if not mod5 or not mod7:
            print("Error: Modules 5 and 7 must exist. Run seed_data.py first.")
            return

        # Check if already seeded
        if Lesson.query.filter_by(slug="kafka-intro").first():
            print("Kafka/Spark content already seeded.")
            return

        # --- Module 5: Kafka + Spark lessons ---
        for l in LESSONS_MOD5:
            db.session.add(Lesson(module_id=mod5.id, **l))

        for p in PROJECTS_MOD5:
            db.session.add(Project(module_id=mod5.id, **p))

        quiz5 = Quiz(module_id=mod5.id, order=QUIZ_MOD5["order"], title=QUIZ_MOD5["title"],
                      slug=QUIZ_MOD5["slug"], xp=QUIZ_MOD5["xp"])
        db.session.add(quiz5)
        db.session.flush()
        for q in QUIZ_MOD5["questions"]:
            db.session.add(QuizQuestion(quiz_id=quiz5.id, order=q["order"], question_text=q["question_text"],
                question_type=q["question_type"], options=json.dumps(q["options"]),
                correct_answer=q["correct_answer"], explanation=q["explanation"]))

        # --- Module 7: Production Kafka + Spark lessons ---
        for l in LESSONS_MOD7:
            db.session.add(Lesson(module_id=mod7.id, **l))

        for p in PROJECTS_MOD7:
            db.session.add(Project(module_id=mod7.id, **p))

        quiz7 = Quiz(module_id=mod7.id, order=QUIZ_MOD7["order"], title=QUIZ_MOD7["title"],
                      slug=QUIZ_MOD7["slug"], xp=QUIZ_MOD7["xp"])
        db.session.add(quiz7)
        db.session.flush()
        for q in QUIZ_MOD7["questions"]:
            db.session.add(QuizQuestion(quiz_id=quiz7.id, order=q["order"], question_text=q["question_text"],
                question_type=q["question_type"], options=json.dumps(q["options"]),
                correct_answer=q["correct_answer"], explanation=q["explanation"]))

        db.session.commit()
        print("Kafka & Spark content seeded successfully!")
        print(f"  Module 5: {len(LESSONS_MOD5)} lessons, {len(PROJECTS_MOD5)} projects, 1 quiz ({len(QUIZ_MOD5['questions'])} questions)")
        print(f"  Module 7: {len(LESSONS_MOD7)} lessons, {len(PROJECTS_MOD7)} projects, 1 quiz ({len(QUIZ_MOD7['questions'])} questions)")


if __name__ == "__main__":
    seed()
