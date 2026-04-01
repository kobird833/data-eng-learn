"""Add Data Ingestion, DAG Orchestration, and Data Validation content to Modules 3, 5, and 6."""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models.database import db, Module, Lesson, Project, Quiz, QuizQuestion

app = create_app()

# ============================================================
# MODULE 3: ETL/ELT — Data Ingestion (2 lessons + 1 project)
# Existing: 4 lessons (order 1-4), 2 projects (order 1-2), 1 quiz
# ============================================================

LESSONS_MOD3_EXTRAS = [
    {
        "order": 5, "title": "Data Ingestion Patterns", "slug": "data-ingestion-patterns", "xp": 15,
        "content_markdown": """
## Data Ingestion Patterns

Data ingestion is the process of moving raw data from source systems into your data platform. Choosing the right ingestion pattern determines your pipeline's reliability, latency, and complexity.

### Pull vs Push

**Pull (polling)** — Your pipeline reaches out to the source on a schedule.
```
Pipeline  -->  "Any new data?"  -->  Source API
Pipeline  <--  [new records]    <--  Source API
```

**Push (webhook/event)** — The source sends data to your pipeline when something happens.
```
Source  -->  "Here's new data"  -->  Your endpoint
```

| Pattern | Pros | Cons |
|---------|------|------|
| Pull | You control timing, simpler to implement | May miss data between polls, wastes calls if nothing changed |
| Push | Real-time, efficient | Requires you to run an endpoint, must handle retries |

### API Polling

Most data ingestion starts with polling REST APIs:

```python
import requests
import time

def poll_api(base_url, interval_seconds=60):
    last_id = load_checkpoint()  # Resume from where we left off
    while True:
        response = requests.get(
            f"{base_url}/records",
            params={"since_id": last_id, "limit": 100}
        )
        records = response.json()["data"]
        if records:
            save_records(records)
            last_id = records[-1]["id"]
            save_checkpoint(last_id)
        time.sleep(interval_seconds)
```

Key concepts:
- **Checkpointing** — Save your position so you can resume after failures
- **Idempotency** — Processing the same record twice should produce the same result

### Pagination

APIs return data in pages. Common patterns:

**Offset-based:**
```python
def fetch_all_offset(url):
    offset = 0
    limit = 100
    while True:
        resp = requests.get(url, params={"offset": offset, "limit": limit})
        data = resp.json()["results"]
        if not data:
            break
        yield from data
        offset += limit
```

**Cursor-based** (preferred for large datasets):
```python
def fetch_all_cursor(url):
    cursor = None
    while True:
        params = {"limit": 100}
        if cursor:
            params["cursor"] = cursor
        resp = requests.get(url, params=params)
        body = resp.json()
        yield from body["results"]
        cursor = body.get("next_cursor")
        if not cursor:
            break
```

### Rate Limiting

APIs enforce rate limits. Respect them or get blocked:

```python
import time

def rate_limited_fetch(url, max_per_second=5):
    min_interval = 1.0 / max_per_second
    last_call = 0
    def fetch(params):
        nonlocal last_call
        elapsed = time.time() - last_call
        if elapsed < min_interval:
            time.sleep(min_interval - elapsed)
        response = requests.get(url, params=params)
        last_call = time.time()
        if response.status_code == 429:  # Too Many Requests
            retry_after = int(response.headers.get("Retry-After", 60))
            time.sleep(retry_after)
            return fetch(params)  # Retry
        return response
    return fetch
```

### Batch File Ingestion

For file-based sources (SFTP, S3, shared drives):

```python
def ingest_files(source_dir, processed_dir):
    for filename in sorted(os.listdir(source_dir)):
        filepath = os.path.join(source_dir, filename)
        records = parse_file(filepath)
        load_records(records)
        # Move to processed folder (don't re-process)
        os.rename(filepath, os.path.join(processed_dir, filename))
```

### Change Data Capture (CDC)

CDC detects and captures changes (inserts, updates, deletes) from a source database:

```
Source DB  -->  Change Log  -->  Pipeline  -->  Target
```

**Approaches:**
- **Timestamp-based** — Query `WHERE updated_at > last_run`. Simple but misses deletes.
- **Log-based** — Read the database's transaction log (binlog, WAL). Captures everything but requires DB access.
- **Trigger-based** — Database triggers write changes to a staging table. Adds overhead to the source.

### Choosing an Ingestion Pattern

| Scenario | Recommended Pattern |
|----------|-------------------|
| Third-party API (Stripe, GitHub) | API polling with pagination |
| Partner sends files daily | Batch file ingestion |
| Real-time from own database | CDC (log-based) |
| Webhook-capable source | Push with acknowledgment |
| Large historical backfill | Batch with parallelism |
"""
    },
    {
        "order": 6, "title": "File Formats for Data Engineering", "slug": "file-formats-de", "xp": 15,
        "content_markdown": """
## File Formats for Data Engineering

Choosing the right file format can make your pipeline 10x faster or 10x slower. Each format has trade-offs in read speed, write speed, compression, and schema enforcement.

### CSV (Comma-Separated Values)

The simplest format — human-readable text with one record per line.

```csv
id,name,amount,date
1,Alice,100.50,2024-01-15
2,Bob,200.75,2024-01-16
```

**Pros:** Universal, human-readable, easy to debug
**Cons:** No types (everything is a string), no schema, large file sizes, delimiter conflicts

```python
import csv
with open("data.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        # row["amount"] is a string "100.50", not a float!
        amount = float(row["amount"])
```

### JSON (JavaScript Object Notation)

Semi-structured format with nested data support.

```json
[
  {"id": 1, "name": "Alice", "amount": 100.50, "tags": ["vip", "early"]},
  {"id": 2, "name": "Bob", "amount": 200.75, "tags": ["new"]}
]
```

**Pros:** Supports nested data, types (numbers, booleans, nulls), widely supported
**Cons:** Verbose (keys repeated every row), slow to parse large files, no columnar access

**JSON Lines (JSONL)** — One JSON object per line. Preferred for streaming:
```
{"id": 1, "name": "Alice", "amount": 100.50}
{"id": 2, "name": "Bob", "amount": 200.75}
```

### Parquet (Columnar)

The gold standard for analytical data engineering. Stores data by **column** instead of by row.

```
Row format:      [Alice, 100.50, 2024-01-15] [Bob, 200.75, 2024-01-16]
Column format:   names: [Alice, Bob]  amounts: [100.50, 200.75]  dates: [...]
```

**Pros:**
- **Compression** — Similar values in a column compress extremely well (10-100x smaller than CSV)
- **Column pruning** — Read only the columns you need (skip the rest)
- **Embedded schema** — Types, column names, and nullability stored in the file
- **Predicate pushdown** — Skip entire row groups that don't match your filter

**Cons:** Not human-readable, write overhead, requires libraries to read

```python
import pyarrow.parquet as pq

# Read only specific columns (fast!)
table = pq.read_table("data.parquet", columns=["name", "amount"])

# Write with compression
pq.write_table(table, "output.parquet", compression="snappy")
```

### Schema-on-Read vs Schema-on-Write

**Schema-on-write** (Parquet, Avro) — Schema is defined when data is written. Reading is fast because the structure is guaranteed.

**Schema-on-read** (CSV, JSON) — No schema enforced at write time. The reader must interpret the structure. Flexible but error-prone.

```
Schema-on-write:  Write slower, Read faster, Errors caught early
Schema-on-read:   Write faster, Read slower, Errors caught late
```

Data engineering best practice: Use **schema-on-read** for raw/landing zones and **schema-on-write** for processed/curated zones.

### Compression

| Algorithm | Speed | Ratio | Best For |
|-----------|-------|-------|----------|
| Snappy | Very fast | Moderate | Real-time pipelines (Kafka, Spark) |
| Gzip | Slow | High | Archival, cold storage |
| Zstd | Fast | High | Best all-around (modern pipelines) |
| LZ4 | Fastest | Low | In-memory caching |

### When to Use Each Format

| Stage | Recommended Format | Why |
|-------|-------------------|-----|
| API responses | JSON / JSONL | Native API format |
| Landing zone (raw) | JSONL or CSV | Simple, append-only |
| Processing / transforms | Parquet | Fast columnar reads |
| Data warehouse | Parquet | Compression + column pruning |
| Data exchange | CSV or Parquet | CSV for humans, Parquet for machines |
| Streaming | JSON + Snappy | Low latency |

### File Format Comparison

| Feature | CSV | JSON | Parquet |
|---------|-----|------|---------|
| Human readable | Yes | Yes | No |
| Schema embedded | No | No | Yes |
| Nested data | No | Yes | Yes |
| Column pruning | No | No | Yes |
| Compression | Poor | Poor | Excellent |
| Type safety | None | Partial | Full |
| Append friendly | Yes | Yes (JSONL) | No (must rewrite) |
"""
    },
]

PROJECTS_MOD3_EXTRAS = [
    {
        "order": 3, "title": "Build an API Data Ingester", "slug": "api-data-ingester",
        "language": "python",
        "instructions": """<h3>Build an API Data Ingester</h3>
<p>Implement a paginated API client that fetches records in batches, handles errors, and tracks state for incremental fetches.</p>
<p>You'll work with a simulated API (no external calls needed). The <code>SimulatedAPI</code> class is provided — it behaves like a real paginated REST API.</p>
<ol>
<li><strong>Implement <code>fetch_page(page_num)</code></strong> — Call <code>api.get_records(page, page_size)</code>, handle errors by returning an empty list, return the records</li>
<li><strong>Implement <code>fetch_all_records()</code></strong> — Fetch pages starting from <code>self.state["last_page"]</code>, stop when a page returns fewer records than <code>page_size</code>, update <code>self.state</code> with the last page fetched and total records count</li>
<li><strong>Implement <code>get_new_records()</code></strong> — Use <code>self.state["last_record_id"]</code> to filter and return only records with an <code>id</code> greater than the last seen, then update the state</li>
</ol>
<p>The ingester should print a summary showing pages fetched, total records, and new records found.</p>""",
        "starter_code": """# API Data Ingester — fetch paginated data with state tracking

import json

class SimulatedAPI:
    \"\"\"Simulates a paginated REST API with 47 records.\"\"\"
    def __init__(self):
        self.data = [
            {"id": i, "customer": f"customer_{i:03d}",
             "amount": round(50 + (i * 7.3 % 100), 2),
             "status": ["pending", "completed", "failed"][i % 3],
             "timestamp": f"2024-01-{(i % 28) + 1:02d}T{(i * 3) % 24:02d}:00:00"}
            for i in range(1, 48)
        ]
        self.call_count = 0

    def get_records(self, page, page_size=10):
        \"\"\"Returns a page of records. Raises RuntimeError on every 5th call.\"\"\"
        self.call_count += 1
        if self.call_count % 5 == 0:
            raise RuntimeError("API rate limit exceeded — try again")
        start = (page - 1) * page_size
        end = start + page_size
        return self.data[start:end]


class APIIngester:
    def __init__(self, api, page_size=10):
        self.api = api
        self.page_size = page_size
        self.state = {
            "last_page": 0,
            "last_record_id": 0,
            "total_records": 0,
        }
        self.records = []

    def fetch_page(self, page_num):
        \"\"\"Fetch a single page. Return records list, or empty list on error.\"\"\"
        # TODO: Call self.api.get_records(page_num, self.page_size)
        # Handle RuntimeError by returning empty list
        pass

    def fetch_all_records(self):
        \"\"\"Fetch all pages starting from last checkpoint.
        Stop when a page returns fewer records than page_size.
        Update self.state with progress.\"\"\"
        # TODO: Loop through pages, starting from self.state["last_page"] + 1
        # Append results to self.records
        # Update state: last_page, total_records
        pass

    def get_new_records(self):
        \"\"\"Return only records not yet seen (id > last_record_id).
        Update state with new last_record_id.\"\"\"
        # TODO: Filter self.records for new records
        # Update self.state["last_record_id"]
        pass


# --- Run the ingester ---
api = SimulatedAPI()
ingester = APIIngester(api, page_size=10)

ingester.fetch_all_records()
new = ingester.get_new_records()

print(f"Pages fetched: {ingester.state['last_page']}")
print(f"Total records: {ingester.state['total_records']}")
print(f"New records: {len(new)}")
print(f"Last record ID: {ingester.state['last_record_id']}")
print(f"Sample record: {json.dumps(new[0]) if new else 'None'}")
""",
        "solution_code": """# API Data Ingester — fetch paginated data with state tracking

import json

class SimulatedAPI:
    \"\"\"Simulates a paginated REST API with 47 records.\"\"\"
    def __init__(self):
        self.data = [
            {"id": i, "customer": f"customer_{i:03d}",
             "amount": round(50 + (i * 7.3 % 100), 2),
             "status": ["pending", "completed", "failed"][i % 3],
             "timestamp": f"2024-01-{(i % 28) + 1:02d}T{(i * 3) % 24:02d}:00:00"}
            for i in range(1, 48)
        ]
        self.call_count = 0

    def get_records(self, page, page_size=10):
        \"\"\"Returns a page of records. Raises RuntimeError on every 5th call.\"\"\"
        self.call_count += 1
        if self.call_count % 5 == 0:
            raise RuntimeError("API rate limit exceeded — try again")
        start = (page - 1) * page_size
        end = start + page_size
        return self.data[start:end]


class APIIngester:
    def __init__(self, api, page_size=10):
        self.api = api
        self.page_size = page_size
        self.state = {
            "last_page": 0,
            "last_record_id": 0,
            "total_records": 0,
        }
        self.records = []

    def fetch_page(self, page_num):
        \"\"\"Fetch a single page. Return records list, or empty list on error.\"\"\"
        try:
            return self.api.get_records(page_num, self.page_size)
        except RuntimeError:
            return []

    def fetch_all_records(self):
        \"\"\"Fetch all pages starting from last checkpoint.\"\"\"
        page = self.state["last_page"] + 1
        while True:
            results = self.fetch_page(page)
            if not results:
                # Could be an error — retry once
                results = self.fetch_page(page)
            if not results:
                break
            self.records.extend(results)
            self.state["last_page"] = page
            self.state["total_records"] = len(self.records)
            if len(results) < self.page_size:
                break  # Last page
            page += 1

    def get_new_records(self):
        \"\"\"Return only records not yet seen (id > last_record_id).\"\"\"
        new = [r for r in self.records if r["id"] > self.state["last_record_id"]]
        if new:
            self.state["last_record_id"] = max(r["id"] for r in new)
        return new


# --- Run the ingester ---
api = SimulatedAPI()
ingester = APIIngester(api, page_size=10)

ingester.fetch_all_records()
new = ingester.get_new_records()

print(f"Pages fetched: {ingester.state['last_page']}")
print(f"Total records: {ingester.state['total_records']}")
print(f"New records: {len(new)}")
print(f"Last record ID: {ingester.state['last_record_id']}")
print(f"Sample record: {json.dumps(new[0]) if new else 'None'}")
""",
        "dataset_file": None,
        "test_query": None,
        "expected_output": "Pages fetched: 5\nTotal records: 47\nNew records: 47\nLast record ID: 47",
        "hints": json.dumps([
            "In fetch_page, wrap the API call in a try/except RuntimeError block",
            "In fetch_all_records, start from self.state['last_page'] + 1 and increment each loop",
            "Stop fetching when len(results) < self.page_size — that's the last page",
            "If fetch_page returns empty (error), try once more before giving up",
            "In get_new_records, use a list comprehension: [r for r in self.records if r['id'] > self.state['last_record_id']]",
        ]),
        "xp": 25,
    },
]


# ============================================================
# MODULE 5: Pipelines & Orchestration — DAG Orchestration
# Existing: 6 lessons (order 1-6), 3 projects (order 1-3), 1 quiz
# ============================================================

LESSONS_MOD5_EXTRAS = [
    {
        "order": 7, "title": "DAG Scheduling and Orchestration", "slug": "dag-scheduling-orchestration", "xp": 15,
        "content_markdown": """
## DAG Scheduling and Orchestration

In production data engineering, pipelines are not standalone scripts — they're managed by **orchestrators** that handle scheduling, dependencies, retries, and monitoring.

### What is a DAG?

A **Directed Acyclic Graph** (DAG) is a collection of tasks with dependencies between them, where:
- **Directed** — Dependencies flow in one direction (A must run before B)
- **Acyclic** — No circular dependencies (A -> B -> A is not allowed)

```
    extract_users ──┐
                    ├──> transform ──> load
    extract_orders ─┘
```

This DAG says: extract_users and extract_orders can run in **parallel**, but transform can't start until both finish, and load waits for transform.

### Airflow Concepts

Apache Airflow is the most popular orchestrator. Its core concepts:

**DAG** — The pipeline definition. Specifies tasks and their dependencies.
```python
# Airflow DAG definition (conceptual)
with DAG("daily_etl", schedule="0 2 * * *") as dag:
    extract = PythonOperator(task_id="extract", python_callable=extract_fn)
    transform = PythonOperator(task_id="transform", python_callable=transform_fn)
    load = PythonOperator(task_id="load", python_callable=load_fn)

    extract >> transform >> load  # Define dependencies
```

**Operators** — Templates for tasks:
- `PythonOperator` — Run a Python function
- `BashOperator` — Run a shell command
- `SqlOperator` — Run a SQL query
- `S3Sensor` — Wait for a file to appear in S3

**Task Instance** — A specific run of a task for a specific date.

**Execution Date** — The logical date the DAG run represents (not when it actually runs).

### Scheduling Patterns

**Cron-based scheduling** — Run at fixed intervals:
```
"0 2 * * *"    # Daily at 2 AM
"0 */6 * * *"  # Every 6 hours
"0 0 * * 0"    # Weekly on Sunday midnight
"0 0 1 * *"    # Monthly on the 1st
```

**Event-driven** — Run when something happens:
- A file lands in S3
- An API webhook fires
- Another DAG completes
- A database table is updated

**Hybrid** — Scheduled with sensors that wait for conditions:
```python
wait_for_file = S3KeySensor(
    task_id="wait_for_file",
    bucket_name="raw-data",
    bucket_key="daily/{{ ds }}/users.csv",
    timeout=3600,  # Wait up to 1 hour
)
wait_for_file >> extract >> transform >> load
```

### Backfills

When you deploy a new pipeline or fix a bug, you need to reprocess historical data:

```bash
# Airflow backfill command
airflow dags backfill daily_etl \\
    --start-date 2024-01-01 \\
    --end-date 2024-01-31
```

This runs the DAG once for each day in the range, as if it had been scheduled. Your tasks must be **idempotent** — running them twice for the same date produces the same result.

### Topological Sort

The orchestrator uses **topological sort** to determine execution order:

```python
from collections import deque

def topological_sort(graph):
    \"\"\"Kahn's algorithm: find valid execution order.\"\"\"
    in_degree = {node: 0 for node in graph}
    for node in graph:
        for dep in graph[node]:
            in_degree[dep] += 1

    queue = deque([n for n in in_degree if in_degree[n] == 0])
    order = []

    while queue:
        node = queue.popleft()
        order.append(node)
        for dep in graph[node]:
            in_degree[dep] -= 1
            if in_degree[dep] == 0:
                queue.append(dep)

    if len(order) != len(graph):
        raise ValueError("Cycle detected!")
    return order
```

### DAG Best Practices

1. **Keep tasks atomic** — Each task does one thing. Don't put extract + transform in one task.
2. **Make tasks idempotent** — Running twice should be safe (use UPSERT, not INSERT).
3. **Use meaningful task IDs** — `extract_users`, not `task_1`.
4. **Set timeouts** — Don't let tasks run forever.
5. **Define SLAs** — Alert if the pipeline hasn't finished by a deadline.
"""
    },
    {
        "order": 8, "title": "Retry Logic and Failure Handling", "slug": "retry-failure-handling", "xp": 15,
        "content_markdown": """
## Retry Logic and Failure Handling

In production, failures are normal. Networks drop, APIs time out, files are missing. Good pipelines handle failures gracefully instead of crashing.

### Retry Strategies

**Fixed interval** — Wait the same amount of time between retries:
```python
def retry_fixed(func, max_retries=3, delay=5):
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            time.sleep(delay)
```

**Exponential backoff** — Double the wait time each retry. This prevents overwhelming a struggling service:
```python
def retry_exponential(func, max_retries=5, base_delay=1):
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            delay = base_delay * (2 ** attempt)  # 1, 2, 4, 8, 16 seconds
            time.sleep(delay)
```

**Exponential backoff with jitter** — Add randomness to prevent thundering herd:
```python
import random

def retry_with_jitter(func, max_retries=5, base_delay=1):
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            delay = base_delay * (2 ** attempt)
            jitter = random.uniform(0, delay * 0.5)
            time.sleep(delay + jitter)
```

### Airflow Retry Configuration

```python
default_args = {
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,
    "max_retry_delay": timedelta(minutes=60),
}
```

### Dead Letter Queues (DLQ)

When records fail processing, don't lose them — send them to a **dead letter queue** for later inspection:

```python
def process_with_dlq(records, process_fn):
    succeeded = []
    failed = []
    for record in records:
        try:
            result = process_fn(record)
            succeeded.append(result)
        except Exception as e:
            failed.append({
                "record": record,
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
            })
    # Save failed records for investigation
    if failed:
        save_to_dlq(failed)
    return succeeded
```

### Circuit Breakers

If a downstream service is failing, stop hammering it. A circuit breaker "trips" after too many failures:

```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, reset_timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.last_failure_time = None
        self.state = "closed"  # closed = normal, open = blocking

    def call(self, func):
        if self.state == "open":
            if time.time() - self.last_failure_time > self.reset_timeout:
                self.state = "half-open"  # Try one request
            else:
                raise RuntimeError("Circuit breaker is open")

        try:
            result = func()
            if self.state == "half-open":
                self.state = "closed"
                self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            if self.failure_count >= self.failure_threshold:
                self.state = "open"
            raise
```

### Alerting

Don't wait for users to report failures. Set up alerts:

```python
def alert_on_failure(task_id, error, context):
    message = {
        "task": task_id,
        "error": str(error),
        "dag_run": context["dag_run_id"],
        "execution_date": context["execution_date"],
    }
    send_slack_alert(f"Pipeline failure: {message}")
    send_pagerduty(message)  # For critical pipelines
```

In Airflow:
```python
def on_failure_callback(context):
    send_slack_alert(f"Task {context['task_instance'].task_id} failed!")

task = PythonOperator(
    task_id="critical_transform",
    python_callable=transform_fn,
    on_failure_callback=on_failure_callback,
)
```

### Idempotency in Orchestration

**Idempotent** means running an operation multiple times produces the same result as running it once. This is critical for retries and backfills.

**Non-idempotent (dangerous):**
```sql
INSERT INTO daily_summary (date, total)
VALUES ('2024-01-15', 1500);
-- Running twice creates duplicate rows!
```

**Idempotent (safe):**
```sql
DELETE FROM daily_summary WHERE date = '2024-01-15';
INSERT INTO daily_summary (date, total)
VALUES ('2024-01-15', 1500);
-- Running twice produces same result
```

Or better, use UPSERT:
```sql
INSERT INTO daily_summary (date, total)
VALUES ('2024-01-15', 1500)
ON CONFLICT (date) DO UPDATE SET total = EXCLUDED.total;
```

### Failure Handling Checklist

| Concern | Solution |
|---------|----------|
| Transient errors (network, timeouts) | Retry with exponential backoff |
| Persistent errors (bad data) | Dead letter queue |
| Downstream service down | Circuit breaker |
| Silent failures | Alerting + monitoring |
| Duplicate processing on retry | Idempotent operations |
| Partial failures in batch | Process individually, track failures |
"""
    },
]

PROJECTS_MOD5_EXTRAS = [
    {
        "order": 4, "title": "Build a DAG Scheduler", "slug": "dag-scheduler",
        "language": "python",
        "instructions": """<h3>Build a DAG Scheduler</h3>
<p>Implement a mini DAG execution engine in pure Python. Your engine will define tasks with dependencies, determine execution order using topological sort, and execute tasks with retry logic.</p>
<ol>
<li><strong>Implement <code>add_task(name, func, dependencies)</code></strong> — Register a task with its callable and list of dependency task names</li>
<li><strong>Implement <code>_topological_sort()</code></strong> — Return a valid execution order using Kahn's algorithm. Raise <code>ValueError</code> if a cycle is detected.</li>
<li><strong>Implement <code>run()</code></strong> — Execute all tasks in topological order. For each task: retry up to <code>max_retries</code> times on failure (with doubling delay), track status as "success" or "failed", continue to next task even if one fails (but skip tasks whose dependencies failed).</li>
</ol>
<p>The provided tasks simulate a real ETL pipeline with occasional failures.</p>""",
        "starter_code": """# DAG Scheduler — topological sort + execution with retries

import time
from collections import deque

class DAGScheduler:
    def __init__(self, max_retries=2, base_delay=0.1):
        self.tasks = {}        # name -> {"func": callable, "deps": [names]}
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.results = {}      # name -> {"status": str, "result": any, "attempts": int}

    def add_task(self, name, func, dependencies=None):
        \"\"\"Register a task with its function and dependencies.\"\"\"
        # TODO: Store the task in self.tasks
        pass

    def _topological_sort(self):
        \"\"\"Return execution order using Kahn's algorithm.
        Raise ValueError if cycle detected.\"\"\"
        # TODO: Build in-degree map, process nodes with 0 in-degree
        pass

    def run(self):
        \"\"\"Execute all tasks in order. Retry failures. Skip if dependency failed.\"\"\"
        # TODO:
        # 1. Get execution order from _topological_sort()
        # 2. For each task, check if all dependencies succeeded
        # 3. If dependencies failed, mark task as "skipped"
        # 4. Otherwise, try running with retries
        # 5. Store result in self.results
        pass


# --- Simulated ETL tasks ---
call_counts = {}

def make_flaky_task(name, fail_first_n=0):
    \"\"\"Creates a task that fails the first N times, then succeeds.\"\"\"
    call_counts[name] = 0
    def task():
        call_counts[name] += 1
        if call_counts[name] <= fail_first_n:
            raise RuntimeError(f"{name} failed (attempt {call_counts[name]})")
        return f"{name}_done"
    return task

# Define pipeline tasks
extract_users = make_flaky_task("extract_users")
extract_orders = make_flaky_task("extract_orders", fail_first_n=1)  # Fails once
transform = make_flaky_task("transform")
validate = make_flaky_task("validate")
load = make_flaky_task("load")

# Build and run DAG
dag = DAGScheduler(max_retries=2, base_delay=0.01)
dag.add_task("extract_users", extract_users)
dag.add_task("extract_orders", extract_orders)
dag.add_task("transform", transform, ["extract_users", "extract_orders"])
dag.add_task("validate", validate, ["transform"])
dag.add_task("load", load, ["validate"])

dag.run()

# Print results
for name, info in dag.results.items():
    print(f"{name}: {info['status']} (attempts: {info['attempts']})")
""",
        "solution_code": """# DAG Scheduler — topological sort + execution with retries

import time
from collections import deque

class DAGScheduler:
    def __init__(self, max_retries=2, base_delay=0.1):
        self.tasks = {}        # name -> {"func": callable, "deps": [names]}
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.results = {}      # name -> {"status": str, "result": any, "attempts": int}

    def add_task(self, name, func, dependencies=None):
        \"\"\"Register a task with its function and dependencies.\"\"\"
        self.tasks[name] = {"func": func, "deps": dependencies or []}

    def _topological_sort(self):
        \"\"\"Return execution order using Kahn's algorithm.\"\"\"
        in_degree = {name: 0 for name in self.tasks}
        for name, task in self.tasks.items():
            for dep in task["deps"]:
                in_degree[dep] = in_degree.get(dep, 0)

        # Build adjacency: dep -> [dependents]
        dependents = {name: [] for name in self.tasks}
        for name, task in self.tasks.items():
            for dep in task["deps"]:
                dependents[dep].append(name)
                in_degree[name] += 1

        queue = deque([n for n in in_degree if in_degree[n] == 0])
        order = []

        while queue:
            node = queue.popleft()
            order.append(node)
            for dependent in dependents[node]:
                in_degree[dependent] -= 1
                if in_degree[dependent] == 0:
                    queue.append(dependent)

        if len(order) != len(self.tasks):
            raise ValueError("Cycle detected in DAG!")
        return order

    def run(self):
        \"\"\"Execute all tasks in order. Retry failures. Skip if dependency failed.\"\"\"
        order = self._topological_sort()

        for name in order:
            task = self.tasks[name]

            # Check if all dependencies succeeded
            deps_ok = all(
                self.results.get(dep, {}).get("status") == "success"
                for dep in task["deps"]
            )
            if not deps_ok:
                self.results[name] = {"status": "skipped", "result": None, "attempts": 0}
                continue

            # Try running with retries
            for attempt in range(1, self.max_retries + 1):
                try:
                    result = task["func"]()
                    self.results[name] = {"status": "success", "result": result, "attempts": attempt}
                    break
                except Exception as e:
                    if attempt == self.max_retries:
                        self.results[name] = {"status": "failed", "result": str(e), "attempts": attempt}
                    else:
                        time.sleep(self.base_delay * (2 ** (attempt - 1)))


# --- Simulated ETL tasks ---
call_counts = {}

def make_flaky_task(name, fail_first_n=0):
    \"\"\"Creates a task that fails the first N times, then succeeds.\"\"\"
    call_counts[name] = 0
    def task():
        call_counts[name] += 1
        if call_counts[name] <= fail_first_n:
            raise RuntimeError(f"{name} failed (attempt {call_counts[name]})")
        return f"{name}_done"
    return task

# Define pipeline tasks
extract_users = make_flaky_task("extract_users")
extract_orders = make_flaky_task("extract_orders", fail_first_n=1)  # Fails once
transform = make_flaky_task("transform")
validate = make_flaky_task("validate")
load = make_flaky_task("load")

# Build and run DAG
dag = DAGScheduler(max_retries=2, base_delay=0.01)
dag.add_task("extract_users", extract_users)
dag.add_task("extract_orders", extract_orders)
dag.add_task("transform", transform, ["extract_users", "extract_orders"])
dag.add_task("validate", validate, ["transform"])
dag.add_task("load", load, ["validate"])

dag.run()

# Print results
for name, info in dag.results.items():
    print(f"{name}: {info['status']} (attempts: {info['attempts']})")
""",
        "dataset_file": None,
        "test_query": None,
        "expected_output": "extract_users: success (attempts: 1)\nextract_orders: success (attempts: 2)\ntransform: success (attempts: 1)\nvalidate: success (attempts: 1)\nload: success (attempts: 1)",
        "hints": json.dumps([
            "In add_task, store {'func': func, 'deps': dependencies or []} in self.tasks[name]",
            "For topological sort, build an in_degree dict and a dependents adjacency list",
            "Start with nodes that have in_degree 0, then decrement dependents' in_degree",
            "If len(order) != len(self.tasks), there's a cycle — raise ValueError",
            "In run(), before executing a task check that all its deps have status 'success'",
            "For retries, loop from 1 to max_retries, using time.sleep(base_delay * 2^(attempt-1)) between attempts",
        ]),
        "xp": 25,
    },
]


# ============================================================
# MODULE 6: Data Quality — Data Validation
# Existing: 4 lessons (order 1-4), 2 projects (order 1-2), 1 quiz
# ============================================================

LESSONS_MOD6_EXTRAS = [
    {
        "order": 5, "title": "Schema Validation", "slug": "schema-validation", "xp": 15,
        "content_markdown": """
## Schema Validation

Schema validation checks that data conforms to an expected structure before it enters your pipeline. Catching schema issues early prevents corrupt data from propagating downstream.

### What is a Schema?

A schema defines the **expected structure** of your data:
- Column names and order
- Data types (string, integer, float, date)
- Constraints (nullable, unique, value ranges)

```python
expected_schema = {
    "columns": {
        "id": {"type": "integer", "nullable": False, "unique": True},
        "name": {"type": "string", "nullable": False},
        "email": {"type": "string", "nullable": True},
        "amount": {"type": "float", "nullable": False, "min": 0},
        "created_at": {"type": "date", "nullable": False},
    }
}
```

### Column Validation

The most basic check — are the expected columns present?

```python
def validate_columns(data, expected_columns):
    actual = set(data[0].keys()) if data else set()
    missing = expected_columns - actual
    extra = actual - expected_columns
    return {
        "valid": len(missing) == 0,
        "missing_columns": missing,
        "extra_columns": extra,
    }
```

Missing columns break downstream transforms. Extra columns may indicate schema drift.

### Type Validation

Check that values match expected types:

```python
TYPE_CHECKS = {
    "integer": lambda v: isinstance(v, int) or (isinstance(v, str) and v.isdigit()),
    "float": lambda v: isinstance(v, (int, float)) or _is_numeric_string(v),
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool) or v in ("true", "false", "0", "1"),
    "date": lambda v: _is_valid_date(v),
}

def validate_types(record, schema):
    errors = []
    for col, rules in schema["columns"].items():
        value = record.get(col)
        if value is None:
            continue  # Handled by nullable check
        checker = TYPE_CHECKS.get(rules["type"])
        if checker and not checker(value):
            errors.append(f"{col}: expected {rules['type']}, got {type(value).__name__}")
    return errors
```

### Constraint Validation

Beyond types, validate business rules:

```python
def validate_constraints(record, schema):
    errors = []
    for col, rules in schema["columns"].items():
        value = record.get(col)

        # Nullable check
        if not rules.get("nullable", True) and value is None:
            errors.append(f"{col}: cannot be null")
            continue

        if value is None:
            continue

        # Range checks
        if "min" in rules and value < rules["min"]:
            errors.append(f"{col}: {value} below minimum {rules['min']}")
        if "max" in rules and value > rules["max"]:
            errors.append(f"{col}: {value} above maximum {rules['max']}")

        # Allowed values
        if "allowed" in rules and value not in rules["allowed"]:
            errors.append(f"{col}: {value} not in {rules['allowed']}")

    return errors
```

### Schema Evolution

Schemas change over time. Changes are either **breaking** or **non-breaking**:

**Non-breaking changes (safe):**
- Adding a new nullable column
- Widening a type (int -> float)
- Removing a constraint (making a field nullable)

**Breaking changes (dangerous):**
- Removing a column
- Renaming a column
- Changing a type (string -> int)
- Adding a NOT NULL constraint to existing column

### Managing Schema Changes

```python
def check_compatibility(old_schema, new_schema):
    issues = []
    for col in old_schema["columns"]:
        if col not in new_schema["columns"]:
            issues.append(f"BREAKING: Column '{col}' removed")
        else:
            old_type = old_schema["columns"][col]["type"]
            new_type = new_schema["columns"][col]["type"]
            if old_type != new_type:
                issues.append(f"BREAKING: Column '{col}' type changed: {old_type} -> {new_type}")

            old_nullable = old_schema["columns"][col].get("nullable", True)
            new_nullable = new_schema["columns"][col].get("nullable", True)
            if old_nullable and not new_nullable:
                issues.append(f"BREAKING: Column '{col}' made non-nullable")
    return issues
```

### Schema Validation in Practice

Where to validate in your pipeline:

```
Source --> [Schema Validation] --> Transform --> [Schema Validation] --> Load
              (input schema)                       (output schema)
```

1. **At ingestion** — Validate raw data matches expected source schema
2. **After transformation** — Validate output matches warehouse schema
3. **Before loading** — Final gate before data enters production tables

### Schema Registries

In large organizations, schemas are stored in a **schema registry**:
- Central catalog of all schemas and versions
- Automatic compatibility checking
- Schema evolution history
- Used by Kafka (Confluent Schema Registry), Avro, Protobuf
"""
    },
    {
        "order": 6, "title": "Runtime Data Validation", "slug": "runtime-data-validation", "xp": 15,
        "content_markdown": """
## Runtime Data Validation

Schema validation checks structure. **Runtime validation** checks the actual values flowing through your pipeline — catching anomalies, business rule violations, and data quality issues in real time.

### Row-Level Validation

Check individual records against rules:

```python
def validate_row(row, rules):
    errors = []
    for rule in rules:
        if not rule["check"](row):
            errors.append({
                "rule": rule["name"],
                "severity": rule.get("severity", "error"),
                "row": row,
            })
    return errors

# Define validation rules
rules = [
    {"name": "amount_positive", "check": lambda r: r["amount"] > 0, "severity": "error"},
    {"name": "email_present", "check": lambda r: "@" in str(r.get("email", "")), "severity": "warning"},
    {"name": "date_not_future", "check": lambda r: r["date"] <= today(), "severity": "error"},
]
```

### Great Expectations-Style Patterns

Great Expectations popularized **declarative data validation** — you describe what you expect, and the framework checks it:

```python
class DataExpectation:
    def __init__(self, data):
        self.data = data
        self.results = []

    def expect_column_values_to_not_be_null(self, column):
        nulls = sum(1 for row in self.data if row.get(column) is None)
        self.results.append({
            "expectation": f"{column} not null",
            "success": nulls == 0,
            "details": f"{nulls} null values found",
        })
        return self

    def expect_column_values_to_be_between(self, column, min_val, max_val):
        violations = [
            row for row in self.data
            if row.get(column) is not None
            and not (min_val <= row[column] <= max_val)
        ]
        self.results.append({
            "expectation": f"{column} between {min_val} and {max_val}",
            "success": len(violations) == 0,
            "details": f"{len(violations)} violations",
        })
        return self

    def expect_column_values_to_be_unique(self, column):
        values = [row[column] for row in self.data if row.get(column) is not None]
        dupes = len(values) - len(set(values))
        self.results.append({
            "expectation": f"{column} unique",
            "success": dupes == 0,
            "details": f"{dupes} duplicates found",
        })
        return self
```

Usage:
```python
validator = DataExpectation(data)
validator.expect_column_values_to_not_be_null("id")
validator.expect_column_values_to_be_between("amount", 0, 10000)
validator.expect_column_values_to_be_unique("id")

for result in validator.results:
    status = "PASS" if result["success"] else "FAIL"
    print(f"[{status}] {result['expectation']}: {result['details']}")
```

### Validation at Pipeline Boundaries

Place validation checks at the boundaries between pipeline stages:

```
[Extract] --> Validate --> [Transform] --> Validate --> [Load]
                 |                            |
                 v                            v
          Quarantine Table             Quarantine Table
```

```python
def validated_stage(input_data, process_fn, validation_rules):
    # Validate input
    valid_input, quarantined = [], []
    for row in input_data:
        errors = validate_row(row, validation_rules)
        if any(e["severity"] == "error" for e in errors):
            quarantined.append({"row": row, "errors": errors})
        else:
            valid_input.append(row)

    # Process only valid data
    output = process_fn(valid_input)

    # Log quarantined records
    if quarantined:
        save_quarantine(quarantined)
        print(f"Quarantined {len(quarantined)} records")

    return output
```

### Quarantine Tables

Bad records shouldn't be silently dropped or block the pipeline. Store them in a **quarantine table**:

```sql
CREATE TABLE quarantine (
    id SERIAL PRIMARY KEY,
    source_table VARCHAR(100),
    record_data JSONB,
    error_message TEXT,
    quarantined_at TIMESTAMP DEFAULT NOW(),
    resolved BOOLEAN DEFAULT FALSE
);
```

Benefits:
- No data loss — bad records are preserved
- Debugging — you can inspect why records failed
- Recovery — fix and replay quarantined records
- Metrics — track data quality over time

### Aggregate Validation

Beyond row-level checks, validate dataset-level properties:

```python
def validate_dataset(data, checks):
    results = []

    if "min_rows" in checks:
        results.append({
            "check": f"Row count >= {checks['min_rows']}",
            "passed": len(data) >= checks["min_rows"],
            "actual": len(data),
        })

    if "max_null_pct" in checks:
        for col, max_pct in checks["max_null_pct"].items():
            null_count = sum(1 for r in data if r.get(col) is None)
            null_pct = null_count / len(data) * 100 if data else 0
            results.append({
                "check": f"{col} null% <= {max_pct}%",
                "passed": null_pct <= max_pct,
                "actual": f"{null_pct:.1f}%",
            })

    if "unique_columns" in checks:
        for col in checks["unique_columns"]:
            values = [r[col] for r in data if r.get(col) is not None]
            results.append({
                "check": f"{col} is unique",
                "passed": len(values) == len(set(values)),
                "actual": f"{len(values) - len(set(values))} duplicates",
            })

    return results
```

### Validation Strategy Summary

| Validation Type | When | What It Catches |
|----------------|------|-----------------|
| Schema validation | On arrival | Wrong structure, missing columns |
| Type validation | On arrival | Wrong data types |
| Row-level rules | During processing | Business rule violations |
| Aggregate checks | After processing | Missing data, anomalies |
| Cross-dataset | Before loading | Referential integrity issues |
"""
    },
]

PROJECTS_MOD6_EXTRAS = [
    {
        "order": 3, "title": "Build a Schema Validator", "slug": "schema-validator",
        "language": "python",
        "instructions": """<h3>Build a Schema Validator</h3>
<p>Implement a <code>SchemaValidator</code> class that validates data records against a defined schema, checking column presence, data types, and constraints.</p>
<ol>
<li><strong>Implement <code>validate_columns(record)</code></strong> — Check that all required columns exist in the record. Return a list of error strings for missing columns.</li>
<li><strong>Implement <code>validate_types(record)</code></strong> — Check that non-null values match expected types ("string", "integer", "float"). Return error strings for type mismatches.</li>
<li><strong>Implement <code>validate_constraints(record)</code></strong> — Check nullable, unique (across all validated records), and range (min/max) constraints. Return error strings for violations.</li>
<li><strong>Implement <code>validate(dataset)</code></strong> — Run all checks on every record. Return a report dict with total_records, valid_count, invalid_count, and errors list.</li>
</ol>
<p>The schema and test data represent financial transactions. Your validator should catch all the planted issues.</p>""",
        "starter_code": """# Schema Validator — validate records against schema rules

class SchemaValidator:
    def __init__(self, schema):
        self.schema = schema  # {"columns": {"col_name": {"type": ..., "nullable": ..., ...}}}
        self.seen_values = {}  # Track values for uniqueness checks

    def validate_columns(self, record):
        \"\"\"Check all required columns exist. Return list of error strings.\"\"\"
        # TODO: Compare record keys against schema columns
        # Return errors like: "Missing column: id"
        pass

    def validate_types(self, record):
        \"\"\"Check value types match schema. Return list of error strings.\"\"\"
        # TODO: For each column, check if value matches expected type
        # Skip None values (handled by nullable check)
        # Types: "string" -> str, "integer" -> int, "float" -> int or float
        # Return errors like: "Type mismatch: amount expected float, got str"
        pass

    def validate_constraints(self, record):
        \"\"\"Check nullable, unique, min/max constraints. Return error strings.\"\"\"
        # TODO: Check each constraint defined in schema
        # nullable: False means value cannot be None
        # unique: True means value must not repeat across records
        # min/max: numeric bounds
        # Track seen values in self.seen_values for uniqueness
        pass

    def validate(self, dataset):
        \"\"\"Validate all records. Return report dict.\"\"\"
        # TODO: Run all validations on each record
        # Return: {"total_records": N, "valid_count": N,
        #          "invalid_count": N, "errors": [...]}
        pass


# --- Schema definition ---
schema = {
    "columns": {
        "txn_id": {"type": "integer", "nullable": False, "unique": True},
        "customer": {"type": "string", "nullable": False},
        "amount": {"type": "float", "nullable": False, "min": 0, "max": 50000},
        "currency": {"type": "string", "nullable": False},
        "status": {"type": "string", "nullable": False},
    }
}

# --- Test data (has intentional issues) ---
transactions = [
    {"txn_id": 1, "customer": "Alice", "amount": 150.00, "currency": "USD", "status": "completed"},
    {"txn_id": 2, "customer": "Bob", "amount": 2500.00, "currency": "EUR", "status": "pending"},
    {"txn_id": 3, "customer": None, "amount": 75.50, "currency": "USD", "status": "completed"},
    {"txn_id": "4", "customer": "Diana", "amount": 300.00, "currency": "GBP", "status": "completed"},
    {"txn_id": 5, "customer": "Eve", "amount": -50.00, "currency": "USD", "status": "failed"},
    {"txn_id": 6, "customer": "Frank", "amount": 1200.00, "currency": "USD", "status": "completed"},
    {"txn_id": 6, "customer": "Grace", "amount": 800.00, "currency": "EUR", "status": "pending"},
    {"txn_id": 8, "customer": "Hank", "amount": 60000.00, "currency": "USD", "status": "completed"},
    {"txn_id": 9, "customer": "Ivy", "amount": None, "currency": "JPY", "status": "pending"},
    {"txn_id": 10, "customer": "Jack", "amount": 500.00, "status": "completed"},
]

# --- Run validation ---
validator = SchemaValidator(schema)
report = validator.validate(transactions)

print(f"Total records: {report['total_records']}")
print(f"Valid: {report['valid_count']}")
print(f"Invalid: {report['invalid_count']}")
print(f"\\nErrors found:")
for err in report["errors"]:
    print(f"  Record {err['record_index']}: {err['error']}")
""",
        "solution_code": """# Schema Validator — validate records against schema rules

class SchemaValidator:
    def __init__(self, schema):
        self.schema = schema
        self.seen_values = {}  # col -> set of seen values

    def validate_columns(self, record):
        \"\"\"Check all required columns exist.\"\"\"
        errors = []
        for col in self.schema["columns"]:
            if col not in record:
                errors.append(f"Missing column: {col}")
        return errors

    def validate_types(self, record):
        \"\"\"Check value types match schema.\"\"\"
        errors = []
        type_map = {
            "string": str,
            "integer": int,
            "float": (int, float),
        }
        for col, rules in self.schema["columns"].items():
            value = record.get(col)
            if value is None:
                continue
            expected = type_map.get(rules["type"])
            if expected and not isinstance(value, expected):
                errors.append(
                    f"Type mismatch: {col} expected {rules['type']}, got {type(value).__name__}"
                )
        return errors

    def validate_constraints(self, record):
        \"\"\"Check nullable, unique, min/max constraints.\"\"\"
        errors = []
        for col, rules in self.schema["columns"].items():
            value = record.get(col)

            # Nullable check
            if not rules.get("nullable", True) and value is None:
                errors.append(f"Null violation: {col} cannot be null")
                continue

            if value is None:
                continue

            # Unique check
            if rules.get("unique", False):
                if col not in self.seen_values:
                    self.seen_values[col] = set()
                if value in self.seen_values[col]:
                    errors.append(f"Unique violation: {col} value {value} is duplicate")
                self.seen_values[col].add(value)

            # Range checks
            if "min" in rules and isinstance(value, (int, float)):
                if value < rules["min"]:
                    errors.append(f"Range violation: {col} value {value} below min {rules['min']}")
            if "max" in rules and isinstance(value, (int, float)):
                if value > rules["max"]:
                    errors.append(f"Range violation: {col} value {value} above max {rules['max']}")

        return errors

    def validate(self, dataset):
        \"\"\"Validate all records. Return report dict.\"\"\"
        all_errors = []
        valid_count = 0

        for i, record in enumerate(dataset):
            record_errors = []
            record_errors.extend(self.validate_columns(record))
            record_errors.extend(self.validate_types(record))
            record_errors.extend(self.validate_constraints(record))

            if record_errors:
                for err in record_errors:
                    all_errors.append({"record_index": i, "error": err})
            else:
                valid_count += 1

        return {
            "total_records": len(dataset),
            "valid_count": valid_count,
            "invalid_count": len(dataset) - valid_count,
            "errors": all_errors,
        }


# --- Schema definition ---
schema = {
    "columns": {
        "txn_id": {"type": "integer", "nullable": False, "unique": True},
        "customer": {"type": "string", "nullable": False},
        "amount": {"type": "float", "nullable": False, "min": 0, "max": 50000},
        "currency": {"type": "string", "nullable": False},
        "status": {"type": "string", "nullable": False},
    }
}

# --- Test data (has intentional issues) ---
transactions = [
    {"txn_id": 1, "customer": "Alice", "amount": 150.00, "currency": "USD", "status": "completed"},
    {"txn_id": 2, "customer": "Bob", "amount": 2500.00, "currency": "EUR", "status": "pending"},
    {"txn_id": 3, "customer": None, "amount": 75.50, "currency": "USD", "status": "completed"},
    {"txn_id": "4", "customer": "Diana", "amount": 300.00, "currency": "GBP", "status": "completed"},
    {"txn_id": 5, "customer": "Eve", "amount": -50.00, "currency": "USD", "status": "failed"},
    {"txn_id": 6, "customer": "Frank", "amount": 1200.00, "currency": "USD", "status": "completed"},
    {"txn_id": 6, "customer": "Grace", "amount": 800.00, "currency": "EUR", "status": "pending"},
    {"txn_id": 8, "customer": "Hank", "amount": 60000.00, "currency": "USD", "status": "completed"},
    {"txn_id": 9, "customer": "Ivy", "amount": None, "currency": "JPY", "status": "pending"},
    {"txn_id": 10, "customer": "Jack", "amount": 500.00, "status": "completed"},
]

# --- Run validation ---
validator = SchemaValidator(schema)
report = validator.validate(transactions)

print(f"Total records: {report['total_records']}")
print(f"Valid: {report['valid_count']}")
print(f"Invalid: {report['invalid_count']}")
print(f"\\nErrors found:")
for err in report["errors"]:
    print(f"  Record {err['record_index']}: {err['error']}")
""",
        "dataset_file": None,
        "test_query": None,
        "expected_output": "Total records: 10\nValid: 3\nInvalid: 7",
        "hints": json.dumps([
            "In validate_columns, loop through self.schema['columns'] and check if each key exists in the record",
            "In validate_types, use a dict mapping type names to Python types: 'string' -> str, 'integer' -> int, 'float' -> (int, float)",
            "Skip None values in type checking — nullability is handled by validate_constraints",
            "For uniqueness, use self.seen_values as a dict of sets: {col: set()} to track seen values across records",
            "In validate, call all three validation methods for each record and collect errors with the record index",
        ]),
        "xp": 25,
    },
]


# ============================================================
# Seed function
# ============================================================

def _add_content(mod, lessons, projects):
    """Add lessons and projects to an existing module."""
    for l in lessons:
        db.session.add(Lesson(module_id=mod.id, **l))
    for p in projects:
        db.session.add(Project(module_id=mod.id, **p))


def seed():
    with app.app_context():
        # Check if already seeded
        if Lesson.query.filter_by(slug="data-ingestion-patterns").first():
            print("DE extras (ingestion/orchestration/validation) already seeded.")
            return

        mod3 = Module.query.filter_by(number=3).first()
        mod5 = Module.query.filter_by(number=5).first()
        mod6 = Module.query.filter_by(number=6).first()

        if not all([mod3, mod5, mod6]):
            print("Error: Modules 3, 5, 6 must exist. Run seed_data.py first.")
            return

        _add_content(mod3, LESSONS_MOD3_EXTRAS, PROJECTS_MOD3_EXTRAS)
        _add_content(mod5, LESSONS_MOD5_EXTRAS, PROJECTS_MOD5_EXTRAS)
        _add_content(mod6, LESSONS_MOD6_EXTRAS, PROJECTS_MOD6_EXTRAS)

        db.session.commit()
        print("DE extras seeded successfully!")
        print(f"  Module 3: +{len(LESSONS_MOD3_EXTRAS)} lessons, +{len(PROJECTS_MOD3_EXTRAS)} projects (data ingestion)")
        print(f"  Module 5: +{len(LESSONS_MOD5_EXTRAS)} lessons, +{len(PROJECTS_MOD5_EXTRAS)} projects (DAG orchestration)")
        print(f"  Module 6: +{len(LESSONS_MOD6_EXTRAS)} lessons, +{len(PROJECTS_MOD6_EXTRAS)} projects (data validation)")


if __name__ == "__main__":
    seed()
