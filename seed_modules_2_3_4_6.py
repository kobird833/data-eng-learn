"""Add content for Modules 2, 3, 4, and 6."""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models.database import db, Module, Lesson, Project, Quiz, QuizQuestion

app = create_app()

# ============================================================
# MODULE 2: Python for Data Engineering
# ============================================================

LESSONS_MOD2 = [
    {
        "order": 1, "title": "Generators and Iterators", "slug": "python-generators", "xp": 15,
        "content_markdown": """
## Generators: Memory-Efficient Data Processing

When processing millions of rows, loading everything into a list will crash your program. Generators solve this by producing values **one at a time**.

### The Problem with Lists

```python
# BAD: loads ALL rows into memory at once
def get_all_rows(filename):
    with open(filename) as f:
        return [line.strip().split(',') for line in f]

rows = get_all_rows('huge_file.csv')  # 10GB in RAM!
```

### The Generator Solution

```python
# GOOD: yields one row at a time
def get_rows(filename):
    with open(filename) as f:
        for line in f:
            yield line.strip().split(',')

for row in get_rows('huge_file.csv'):  # only 1 row in RAM
    process(row)
```

The `yield` keyword pauses the function, returns a value, and resumes where it left off on the next call.

### Generator Expressions

Like list comprehensions, but with parentheses:

```python
# List comprehension: builds entire list in memory
squares = [x**2 for x in range(1_000_000)]

# Generator expression: computes on demand
squares = (x**2 for x in range(1_000_000))
```

### Chaining Generators (Pipeline Pattern)

This is the key pattern for data engineering:

```python
def read_csv(filename):
    with open(filename) as f:
        header = next(f).strip().split(',')
        for line in f:
            values = line.strip().split(',')
            yield dict(zip(header, values))

def filter_valid(records):
    for r in records:
        if r.get('amount') and float(r['amount']) > 0:
            yield r

def transform(records):
    for r in records:
        r['amount'] = float(r['amount'])
        r['total'] = r['amount'] * int(r.get('quantity', 1))
        yield r

# Pipeline: read -> filter -> transform
pipeline = transform(filter_valid(read_csv('sales.csv')))
for record in pipeline:
    print(record)
```

Each function processes one record at a time. The entire pipeline uses constant memory regardless of file size.

### `itertools` for Data Engineering

```python
import itertools

# Process in chunks (batching)
def chunked(iterable, size):
    it = iter(iterable)
    while True:
        chunk = list(itertools.islice(it, size))
        if not chunk:
            break
        yield chunk

# Insert in batches of 1000
for batch in chunked(read_csv('huge.csv'), 1000):
    db.insert_many(batch)
```
"""
    },
    {
        "order": 2, "title": "Classes for Data Pipelines", "slug": "python-classes-pipelines", "xp": 15,
        "content_markdown": """
## Object-Oriented Pipeline Design

Classes help you organize pipeline logic into reusable, testable components.

### The Pipeline Step Pattern

```python
class PipelineStep:
    \"\"\"Base class for all pipeline steps.\"\"\"
    def process(self, record):
        raise NotImplementedError

    def run(self, records):
        for record in records:
            result = self.process(record)
            if result is not None:
                yield result
```

Now each step is a class:

```python
class CleanAmount(PipelineStep):
    def process(self, record):
        try:
            record['amount'] = float(record['amount'])
            return record
        except (ValueError, KeyError):
            return None  # Skip bad records

class FilterRegion(PipelineStep):
    def __init__(self, region):
        self.region = region

    def process(self, record):
        if record.get('region') == self.region:
            return record
        return None
```

### The Pipeline Class

```python
class Pipeline:
    def __init__(self):
        self.steps = []

    def add_step(self, step):
        self.steps.append(step)
        return self  # Enable chaining

    def run(self, records):
        data = records
        for step in self.steps:
            data = step.run(data)
        return data

# Usage
pipeline = Pipeline()
pipeline.add_step(CleanAmount())
pipeline.add_step(FilterRegion('North'))

for record in pipeline.run(read_csv('sales.csv')):
    print(record)
```

### Dataclasses for Clean Data Models

Python dataclasses give you structured records without boilerplate:

```python
from dataclasses import dataclass, field
from datetime import date

@dataclass
class SalesRecord:
    order_id: int
    customer_id: str
    product: str
    amount: float
    quantity: int = 1
    order_date: date = None

    @property
    def total(self):
        return self.amount * self.quantity

    def is_valid(self):
        return self.amount > 0 and self.quantity > 0
```

### Context Managers for Resources

Always clean up database connections, file handles, and temp files:

```python
class DatabaseConnection:
    def __init__(self, connection_string):
        self.conn_str = connection_string
        self.conn = None

    def __enter__(self):
        self.conn = connect(self.conn_str)
        return self.conn

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.conn:
            self.conn.close()

with DatabaseConnection('sqlite:///app.db') as conn:
    conn.execute('SELECT * FROM sales')
```
"""
    },
    {
        "order": 3, "title": "Decorators and Functional Patterns", "slug": "python-decorators", "xp": 15,
        "content_markdown": """
## Decorators for Pipeline Infrastructure

Decorators add behavior to functions without modifying them — perfect for logging, timing, retries, and validation.

### Timing Decorator

```python
import time
import functools

def timed(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        print(f'{func.__name__} took {elapsed:.2f}s')
        return result
    return wrapper

@timed
def extract_data(source):
    # ... expensive operation
    return data
```

### Retry Decorator

Essential for unreliable APIs and databases:

```python
def retry(max_attempts=3, delay=1):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts:
                        raise
                    print(f'Attempt {attempt} failed: {e}. Retrying in {delay}s...')
                    time.sleep(delay)
        return wrapper
    return decorator

@retry(max_attempts=3, delay=2)
def call_api(url):
    response = requests.get(url)
    response.raise_for_status()
    return response.json()
```

### Validation Decorator

```python
def validate_output(schema):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            for key in schema:
                if key not in result:
                    raise ValueError(f'Missing required field: {key}')
            return result
        return wrapper
    return decorator

@validate_output({'order_id', 'amount', 'customer_id'})
def transform_record(raw):
    return {
        'order_id': int(raw['id']),
        'amount': float(raw['price']),
        'customer_id': raw['customer'],
    }
```

### Functional Patterns: Map, Filter, Reduce

```python
from functools import reduce

records = [{'amount': 10}, {'amount': 20}, {'amount': 30}]

# Map: transform each record
totals = list(map(lambda r: r['amount'] * 1.1, records))

# Filter: keep matching records
big = list(filter(lambda r: r['amount'] > 15, records))

# Reduce: aggregate to single value
total = reduce(lambda acc, r: acc + r['amount'], records, 0)
```
"""
    },
    {
        "order": 4, "title": "Working with Files and Formats", "slug": "python-file-formats", "xp": 10,
        "content_markdown": """
## File Formats for Data Engineering

Data engineers work with CSV, JSON, Parquet, and Avro daily. Understanding their tradeoffs is essential.

### CSV: Simple but Limited

```python
import csv

# Reading with DictReader
with open('sales.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        print(row['product'], float(row['amount']))

# Writing
with open('output.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['product', 'total'])
    writer.writeheader()
    writer.writerow({'product': 'Laptop', 'total': 1200})
```

**Pros:** Human-readable, universal support.
**Cons:** No types (everything is a string), no compression, slow for large files.

### JSON / JSONL (JSON Lines)

```python
import json

# JSONL: one JSON object per line (streaming-friendly)
with open('events.jsonl') as f:
    for line in f:
        event = json.loads(line)
        process(event)

# Writing JSONL
with open('output.jsonl', 'w') as f:
    for record in records:
        f.write(json.dumps(record) + '\\n')
```

**Pros:** Nested structures, widely supported.
**Cons:** Verbose, no schema enforcement, slow to parse at scale.

### Parquet: The Data Engineering Standard

```python
import duckdb

# DuckDB can read/write Parquet natively
con = duckdb.connect()
df = con.execute("SELECT * FROM read_parquet('sales.parquet')").fetchdf()

# Write query results to Parquet
con.execute("COPY (SELECT * FROM sales) TO 'output.parquet' (FORMAT PARQUET)")
```

**Pros:** Columnar (fast analytics), compressed, typed, schema included.
**Cons:** Not human-readable, requires special tools.

| Format | Best For | Size (1M rows) | Read Speed |
|--------|----------|-----------------|------------|
| CSV | Small data, interchange | ~100 MB | Slow |
| JSON | APIs, nested data | ~150 MB | Slow |
| Parquet | Analytics, data lakes | ~15 MB | Fast |
"""
    },
]

PROJECTS_MOD2 = [
    {
        "order": 1, "title": "Generator-Based CSV Pipeline", "slug": "generator-pipeline",
        "language": "python",
        "instructions": """<h3>Build a Generator Pipeline</h3>
<p>Build a data processing pipeline using generators that processes records one at a time.</p>
<ol>
<li>Write a <code>parse_records()</code> generator that takes a list of raw dicts and yields cleaned dicts with proper types</li>
<li>Write a <code>filter_above(records, field, threshold)</code> generator that only yields records where field > threshold</li>
<li>Write a <code>aggregate(records, group_field, sum_field)</code> function that groups and sums</li>
<li>Chain them: parse -> filter -> aggregate</li>
</ol>
<p><strong>Expected output:</strong> Print each group's total, showing that generators work lazily through the pipeline.</p>""",
        "starter_code": """# Generator Pipeline Project

raw_data = [
    {"id": "1", "region": "North", "amount": "150.50", "quantity": "2"},
    {"id": "2", "region": "South", "amount": "89.99", "quantity": "1"},
    {"id": "3", "region": "North", "amount": "200.00", "quantity": "3"},
    {"id": "4", "region": "East", "amount": "45.00", "quantity": "5"},
    {"id": "5", "region": "South", "amount": "310.00", "quantity": "1"},
    {"id": "6", "region": "North", "amount": "75.25", "quantity": "2"},
    {"id": "7", "region": "East", "amount": "420.00", "quantity": "1"},
    {"id": "8", "region": "South", "amount": "60.00", "quantity": "4"},
]

def parse_records(raw_records):
    \"\"\"Yield records with amount and quantity converted to proper types.\"\"\"
    # Convert 'amount' to float, 'quantity' to int, 'id' to int
    pass

def filter_above(records, field, threshold):
    \"\"\"Yield only records where record[field] > threshold.\"\"\"
    pass

def aggregate(records, group_field, sum_field):
    \"\"\"Consume the generator and return a dict of {group: total}.\"\"\"
    totals = {}
    # Group and sum
    pass
    return totals

# Chain the pipeline
pipeline = filter_above(parse_records(raw_data), "amount", 80)
result = aggregate(pipeline, "region", "amount")

for region, total in sorted(result.items()):
    print(f"{region}: ${total:.2f}")
""",
        "solution_code": """raw_data = [
    {"id": "1", "region": "North", "amount": "150.50", "quantity": "2"},
    {"id": "2", "region": "South", "amount": "89.99", "quantity": "1"},
    {"id": "3", "region": "North", "amount": "200.00", "quantity": "3"},
    {"id": "4", "region": "East", "amount": "45.00", "quantity": "5"},
    {"id": "5", "region": "South", "amount": "310.00", "quantity": "1"},
    {"id": "6", "region": "North", "amount": "75.25", "quantity": "2"},
    {"id": "7", "region": "East", "amount": "420.00", "quantity": "1"},
    {"id": "8", "region": "South", "amount": "60.00", "quantity": "4"},
]

def parse_records(raw_records):
    for r in raw_records:
        yield {
            "id": int(r["id"]),
            "region": r["region"],
            "amount": float(r["amount"]),
            "quantity": int(r["quantity"]),
        }

def filter_above(records, field, threshold):
    for r in records:
        if r[field] > threshold:
            yield r

def aggregate(records, group_field, sum_field):
    totals = {}
    for r in records:
        key = r[group_field]
        totals[key] = totals.get(key, 0) + r[sum_field]
    return totals

pipeline = filter_above(parse_records(raw_data), "amount", 80)
result = aggregate(pipeline, "region", "amount")

for region, total in sorted(result.items()):
    print(f"{region}: ${total:.2f}")
""",
        "dataset_file": None, "test_query": None, "expected_output": "East: $420.00\nNorth: $350.50\nSouth: $459.99",
        "hints": json.dumps([
            "parse_records: use yield with a dict that converts types using float() and int()",
            "filter_above: use 'if r[field] > threshold: yield r'",
            "aggregate: loop through records, use dict.get(key, 0) to accumulate sums"
        ]),
        "xp": 25,
    },
    {
        "order": 2, "title": "Build a Retry Decorator", "slug": "retry-decorator",
        "language": "python",
        "instructions": """<h3>Production Retry Decorator</h3>
<p>Build a <code>retry</code> decorator that handles transient failures — a must-have for any data pipeline.</p>
<ol>
<li>The decorator should accept <code>max_attempts</code> and <code>delay</code> parameters</li>
<li>On failure, it retries up to max_attempts times, printing each attempt</li>
<li>If all attempts fail, it raises the last exception</li>
<li>On success, it returns the result normally</li>
</ol>
<p>Test it with a simulated flaky API that fails randomly.</p>""",
        "starter_code": """import functools
import time
import random

def retry(max_attempts=3, delay=0.1):
    \"\"\"Decorator that retries a function on failure.\"\"\"
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Implement retry logic here
            pass
        return wrapper
    return decorator

# Simulated flaky function
call_count = 0

@retry(max_attempts=4, delay=0.1)
def flaky_api_call(endpoint):
    global call_count
    call_count += 1
    if call_count < 3:
        raise ConnectionError(f"Connection failed (attempt {call_count})")
    return {"status": "ok", "data": [1, 2, 3]}

# Test 1: Should succeed after retries
call_count = 0
result = flaky_api_call("/api/data")
print(f"Result: {result}")

# Test 2: Function that always works
@retry(max_attempts=3, delay=0.1)
def reliable_func(x):
    return x * 2

print(f"Reliable: {reliable_func(5)}")

# Test 3: Function that always fails
@retry(max_attempts=3, delay=0.1)
def always_fails():
    raise ValueError("Permanent error")

try:
    always_fails()
except ValueError as e:
    print(f"Caught expected error: {e}")
""",
        "solution_code": """import functools
import time
import random

def retry(max_attempts=3, delay=0.1):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"  Attempt {attempt}/{max_attempts} failed: {e}")
                    if attempt == max_attempts:
                        raise
                    time.sleep(delay)
        return wrapper
    return decorator

call_count = 0

@retry(max_attempts=4, delay=0.1)
def flaky_api_call(endpoint):
    global call_count
    call_count += 1
    if call_count < 3:
        raise ConnectionError(f"Connection failed (attempt {call_count})")
    return {"status": "ok", "data": [1, 2, 3]}

call_count = 0
result = flaky_api_call("/api/data")
print(f"Result: {result}")

@retry(max_attempts=3, delay=0.1)
def reliable_func(x):
    return x * 2

print(f"Reliable: {reliable_func(5)}")

@retry(max_attempts=3, delay=0.1)
def always_fails():
    raise ValueError("Permanent error")

try:
    always_fails()
except ValueError as e:
    print(f"Caught expected error: {e}")
""",
        "dataset_file": None, "test_query": None, "expected_output": None,
        "hints": json.dumps([
            "Use a for loop: for attempt in range(1, max_attempts + 1)",
            "Wrap func(*args, **kwargs) in try/except. On success, return immediately.",
            "On the last attempt (attempt == max_attempts), re-raise the exception instead of retrying"
        ]),
        "xp": 30,
    },
]

QUIZ_MOD2 = {
    "order": 1, "title": "Python for DE Quiz", "slug": "python-de-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "What is the main advantage of generators over lists for processing large datasets?",
            "options": ["Generators are faster", "Generators use constant memory regardless of data size", "Generators support more operations", "Generators are easier to debug"],
            "correct_answer": "Generators use constant memory regardless of data size",
            "explanation": "Generators yield one item at a time using lazy evaluation. A list of 10 million records fills RAM; a generator processes one record at a time."
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "What does the 'yield' keyword do in Python?",
            "options": ["Returns a value and terminates the function", "Pauses the function and returns a value; resumes on next call", "Creates a new thread for parallel processing", "Converts a function into a class method"],
            "correct_answer": "Pauses the function and returns a value; resumes on next call",
            "explanation": "yield pauses the function's execution state and produces a value. The next time the generator is iterated, execution resumes right after the yield."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "What does @functools.wraps(func) do in a decorator?",
            "options": ["Makes the function run faster", "Preserves the original function's name and docstring", "Adds type checking to the function", "Makes the decorator thread-safe"],
            "correct_answer": "Preserves the original function's name and docstring",
            "explanation": "Without @wraps, the decorated function's __name__ and __doc__ would be replaced by the wrapper's. @wraps copies these attributes from the original function."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "Why is Parquet preferred over CSV for analytical workloads?",
            "options": ["Parquet is human-readable", "Parquet uses columnar storage with compression and embedded types", "Parquet is the only format Spark supports", "Parquet files are smaller than any other format"],
            "correct_answer": "Parquet uses columnar storage with compression and embedded types",
            "explanation": "Parquet stores data column-by-column, enabling efficient compression and fast column-level reads. It also embeds the schema, eliminating type inference issues common with CSV."
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "What is a context manager (with statement) used for in data engineering?",
            "options": ["Running code in parallel", "Ensuring resources like DB connections and files are properly closed", "Creating global variables", "Caching database queries"],
            "correct_answer": "Ensuring resources like DB connections and files are properly closed",
            "explanation": "Context managers guarantee that cleanup code runs even if an exception occurs. __enter__ acquires the resource, __exit__ releases it — preventing connection leaks and file handle exhaustion."
        },
    ]
}

# ============================================================
# MODULE 3: ETL/ELT Fundamentals
# ============================================================

LESSONS_MOD3 = [
    {
        "order": 1, "title": "ETL vs ELT: When and Why", "slug": "etl-vs-elt", "xp": 10,
        "content_markdown": """
## ETL vs ELT

The two fundamental approaches to moving and transforming data.

### ETL: Extract, Transform, Load

Data is transformed **before** loading into the destination:

```
Source DB  -->  Extract  -->  Transform (Python/Spark)  -->  Load  -->  Warehouse
```

**When to use ETL:**
- Data needs cleaning or enrichment before loading
- Destination has limited compute (can't run complex transforms)
- You need to filter out sensitive data before it enters the warehouse
- Legacy systems with strict schema requirements

### ELT: Extract, Load, Transform

Raw data is loaded first, then transformed **inside** the warehouse:

```
Source DB  -->  Extract  -->  Load (raw)  -->  Warehouse  -->  Transform (SQL)
```

**When to use ELT:**
- Your warehouse is powerful (BigQuery, Snowflake, DuckDB)
- You want to preserve raw data for future use
- Transformations are primarily SQL-based
- Schema-on-read is acceptable

### Comparison

| Aspect | ETL | ELT |
|--------|-----|-----|
| Transform location | External (Python/Spark) | In-warehouse (SQL) |
| Raw data preserved? | Usually no | Yes |
| Compute cost | External servers | Warehouse compute |
| Flexibility | High (any language) | SQL-focused |
| Complexity | More infrastructure | Simpler architecture |
| Best for | Complex transformations | SQL-heavy analytics |

### Modern Trend: ELT is Winning

Cloud warehouses are so powerful that most teams now do ELT:
1. Use tools like Fivetran/Airbyte to **extract and load** raw data
2. Use dbt (data build tool) to **transform** with SQL inside the warehouse
3. Keep raw data as a "source of truth" for re-transforming later
"""
    },
    {
        "order": 2, "title": "Handling Dirty Data", "slug": "etl-dirty-data", "xp": 15,
        "content_markdown": """
## Handling Dirty Data

Real-world data is messy. Every pipeline must handle these common issues.

### Common Data Quality Issues

1. **Missing values** — NULL, empty strings, sentinel values (-999, N/A)
2. **Inconsistent formats** — dates (2024-01-15 vs 01/15/2024), casing (North vs NORTH)
3. **Duplicates** — Same record appearing multiple times
4. **Invalid values** — Negative prices, future dates, impossible ages
5. **Type mismatches** — Numbers stored as strings, dates as integers

### Cleaning Strategy: Detect, Log, Fix

```python
class DataCleaner:
    def __init__(self):
        self.issues = []

    def clean_record(self, record):
        cleaned = dict(record)

        # Fix casing
        if 'region' in cleaned:
            cleaned['region'] = cleaned['region'].strip().title()
        if 'category' in cleaned:
            cleaned['category'] = cleaned['category'].strip().title()
        if 'product' in cleaned:
            cleaned['product'] = cleaned['product'].strip().title()

        # Fix missing amounts
        if not cleaned.get('amount') or cleaned['amount'] == '':
            self.issues.append(f"Missing amount in order {cleaned.get('order_id')}")
            cleaned['amount'] = 0

        # Fix negative amounts
        amount = float(cleaned['amount'])
        if amount < 0:
            self.issues.append(f"Negative amount {amount} in order {cleaned.get('order_id')}")
            cleaned['amount'] = abs(amount)

        return cleaned
```

### Date Parsing with Multiple Formats

```python
from datetime import datetime

def parse_date(date_str):
    formats = ['%Y-%m-%d', '%Y/%m/%d', '%d/%m/%Y', '%m/%d/%Y']
    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt).date()
        except ValueError:
            continue
    return None  # Unparseable
```

### Deduplication

```python
def deduplicate(records, key_field):
    seen = set()
    for record in records:
        key = record[key_field]
        if key not in seen:
            seen.add(key)
            yield record
```

### The Golden Rule

Never silently drop data. Always **log** what you fixed or skipped:

```python
clean_count = 0
skip_count = 0
for record in raw_data:
    cleaned = cleaner.clean_record(record)
    if cleaned:
        load(cleaned)
        clean_count += 1
    else:
        skip_count += 1

print(f"Processed: {clean_count}, Skipped: {skip_count}")
print(f"Issues found: {len(cleaner.issues)}")
```
"""
    },
    {
        "order": 3, "title": "Incremental Loads", "slug": "etl-incremental", "xp": 15,
        "content_markdown": """
## Incremental Loading

Full reloads are simple but slow. Incremental loads process only **new or changed** data.

### Full Load vs Incremental

```
Full Load:     Extract ALL rows  -->  Truncate table  -->  Load ALL rows
Incremental:   Extract NEW rows  -->  Append/Upsert  -->  Update watermark
```

### Watermark Pattern

Track the "high-water mark" — the latest timestamp or ID you've processed:

```python
def get_watermark(conn, table_name):
    result = conn.execute(
        f"SELECT MAX(updated_at) FROM {table_name}"
    ).fetchone()
    return result[0] if result[0] else '1970-01-01'

def extract_incremental(source_conn, watermark):
    return source_conn.execute(
        "SELECT * FROM orders WHERE updated_at > ?",
        [watermark]
    ).fetchall()

# Pipeline
watermark = get_watermark(warehouse_conn, 'orders')
new_records = extract_incremental(source_conn, watermark)
load(warehouse_conn, 'orders', new_records)
```

### Upsert (Insert or Update)

When records can be both new and updated:

```sql
-- DuckDB / PostgreSQL style
INSERT INTO target_table (id, name, amount, updated_at)
VALUES (?, ?, ?, ?)
ON CONFLICT (id)
DO UPDATE SET
    name = EXCLUDED.name,
    amount = EXCLUDED.amount,
    updated_at = EXCLUDED.updated_at;
```

### Change Data Capture (CDC)

Instead of polling for changes, **stream** them:

```
Database  -->  Transaction Log  -->  CDC Tool (Debezium)  -->  Kafka  -->  Pipeline
```

CDC captures every INSERT, UPDATE, DELETE as it happens — no watermarks needed.

### Choosing Your Strategy

| Strategy | Complexity | Latency | Data Volume |
|----------|-----------|---------|-------------|
| Full load | Low | High (hours) | Small tables |
| Watermark | Medium | Medium (minutes) | Medium tables |
| CDC | High | Low (seconds) | Large tables |
"""
    },
    {
        "order": 4, "title": "Error Handling in Pipelines", "slug": "etl-error-handling", "xp": 10,
        "content_markdown": """
## Error Handling in Production Pipelines

A pipeline that crashes on one bad record loses all progress. Production pipelines handle errors gracefully.

### The Dead Letter Pattern

Route bad records to a separate location instead of crashing:

```python
def process_with_dlq(records, process_func):
    successes = []
    dead_letters = []

    for record in records:
        try:
            result = process_func(record)
            successes.append(result)
        except Exception as e:
            dead_letters.append({
                'record': record,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })

    return successes, dead_letters
```

### Circuit Breaker Pattern

If too many records fail, stop the pipeline:

```python
class CircuitBreaker:
    def __init__(self, failure_threshold=10, reset_after=60):
        self.failures = 0
        self.threshold = failure_threshold
        self.last_failure = None
        self.reset_after = reset_after

    def record_failure(self):
        self.failures += 1
        self.last_failure = time.time()
        if self.failures >= self.threshold:
            raise RuntimeError(
                f"Circuit breaker open: {self.failures} consecutive failures"
            )

    def record_success(self):
        self.failures = 0
```

### Idempotent Operations

Make your pipeline safe to re-run:

```python
# BAD: Running twice doubles the data
def load(records):
    db.insert_many(records)

# GOOD: Running twice produces same result
def load_idempotent(records):
    for record in records:
        db.execute(
            "INSERT OR REPLACE INTO target (id, value) VALUES (?, ?)",
            [record['id'], record['value']]
        )
```

### Key Principles

1. **Never crash on a single bad record** — use dead letter queues
2. **Make operations idempotent** — safe to retry
3. **Log everything** — you'll need to debug at 3 AM
4. **Set circuit breakers** — don't process millions of bad records
5. **Track metrics** — success rate, processing time, error counts
"""
    },
]

PROJECTS_MOD3 = [
    {
        "order": 1, "title": "Clean the Dirty Sales Data", "slug": "clean-dirty-data",
        "language": "python",
        "instructions": """<h3>ETL: Clean Dirty Sales Data</h3>
<p>You have a CSV file with messy sales data. Build a cleaning pipeline that fixes these issues:</p>
<ol>
<li><strong>Inconsistent casing</strong> — product and category should be Title Case, region should be Title Case</li>
<li><strong>Missing values</strong> — replace missing amounts with 0, missing quantities with 1, missing regions with 'Unknown'</li>
<li><strong>Duplicate rows</strong> — remove duplicate order_ids (keep first occurrence)</li>
<li><strong>Negative amounts</strong> — convert to positive (absolute value)</li>
</ol>
<p>Print a summary: total records, cleaned records, duplicates removed, issues fixed.</p>""",
        "starter_code": """# ETL Pipeline: Clean dirty sales data

raw_data = [
    {"order_id": "2001", "customer_id": "C001", "product": "Laptop", "category": "Electronics", "amount": "1200.00", "quantity": "1", "region": "North"},
    {"order_id": "2002", "customer_id": "C002", "product": "headphones", "category": "electronics", "amount": "85.00", "quantity": "2", "region": "South"},
    {"order_id": "2003", "customer_id": "C003", "product": "Desk Chair", "category": "Furniture", "amount": "450.00", "quantity": "1", "region": "East"},
    {"order_id": "2004", "customer_id": "C001", "product": "Mouse", "category": "Electronics", "amount": "", "quantity": "3", "region": "North"},
    {"order_id": "2005", "customer_id": "C004", "product": "Monitor", "category": "Electronics", "amount": "350.00", "quantity": "2", "region": "West"},
    {"order_id": "2006", "customer_id": "", "product": "Keyboard", "category": "Electronics", "amount": "75.00", "quantity": "1", "region": "South"},
    {"order_id": "2007", "customer_id": "C005", "product": "Bookshelf", "category": "furniture", "amount": "200.00", "quantity": "1", "region": "East"},
    {"order_id": "2008", "customer_id": "C003", "product": "LAPTOP", "category": "ELECTRONICS", "amount": "1200.00", "quantity": "1", "region": "East"},
    {"order_id": "2009", "customer_id": "C006", "product": "Webcam", "category": "Electronics", "amount": "60.00", "quantity": "1", "region": "North"},
    {"order_id": "2010", "customer_id": "C004", "product": "Desk", "category": "Furniture", "amount": "600.00", "quantity": "", "region": "West"},
    {"order_id": "2011", "customer_id": "C001", "product": "Tablet", "category": "Electronics", "amount": "500.00", "quantity": "1", "region": "North"},
    {"order_id": "2012", "customer_id": "C007", "product": "Headphones", "category": "Electronics", "amount": "85.00", "quantity": "1", "region": ""},
    {"order_id": "2013", "customer_id": "C005", "product": "Printer", "category": "Electronics", "amount": "-300.00", "quantity": "1", "region": "East"},
    {"order_id": "2001", "customer_id": "C001", "product": "Laptop", "category": "Electronics", "amount": "1200.00", "quantity": "1", "region": "North"},
    {"order_id": "2014", "customer_id": "C008", "product": "desk chair", "category": "FURNITURE", "amount": "450.00", "quantity": "2", "region": "West"},
]

issues_fixed = 0

def clean_record(record):
    global issues_fixed
    cleaned = dict(record)
    # Fix casing for product, category, region
    # Fix missing amounts (default 0) and quantities (default 1)
    # Fix missing regions (default 'Unknown')
    # Fix negative amounts
    return cleaned

def deduplicate(records):
    # Remove duplicate order_ids, keep first
    pass

# Pipeline
cleaned = [clean_record(r) for r in raw_data]
deduped = list(deduplicate(cleaned))

print(f"Raw records: {len(raw_data)}")
print(f"After cleaning & dedup: {len(deduped)}")
print(f"Duplicates removed: {len(raw_data) - len(deduped)}")
print(f"Issues fixed: {issues_fixed}")
print()
for r in deduped:
    print(f"  {r['order_id']} | {r['product']:12s} | {r['category']:12s} | ${float(r['amount']):>8.2f} | qty={r['quantity']} | {r['region']}")
""",
        "solution_code": """raw_data = [
    {"order_id": "2001", "customer_id": "C001", "product": "Laptop", "category": "Electronics", "amount": "1200.00", "quantity": "1", "region": "North"},
    {"order_id": "2002", "customer_id": "C002", "product": "headphones", "category": "electronics", "amount": "85.00", "quantity": "2", "region": "South"},
    {"order_id": "2003", "customer_id": "C003", "product": "Desk Chair", "category": "Furniture", "amount": "450.00", "quantity": "1", "region": "East"},
    {"order_id": "2004", "customer_id": "C001", "product": "Mouse", "category": "Electronics", "amount": "", "quantity": "3", "region": "North"},
    {"order_id": "2005", "customer_id": "C004", "product": "Monitor", "category": "Electronics", "amount": "350.00", "quantity": "2", "region": "West"},
    {"order_id": "2006", "customer_id": "", "product": "Keyboard", "category": "Electronics", "amount": "75.00", "quantity": "1", "region": "South"},
    {"order_id": "2007", "customer_id": "C005", "product": "Bookshelf", "category": "furniture", "amount": "200.00", "quantity": "1", "region": "East"},
    {"order_id": "2008", "customer_id": "C003", "product": "LAPTOP", "category": "ELECTRONICS", "amount": "1200.00", "quantity": "1", "region": "East"},
    {"order_id": "2009", "customer_id": "C006", "product": "Webcam", "category": "Electronics", "amount": "60.00", "quantity": "1", "region": "North"},
    {"order_id": "2010", "customer_id": "C004", "product": "Desk", "category": "Furniture", "amount": "600.00", "quantity": "", "region": "West"},
    {"order_id": "2011", "customer_id": "C001", "product": "Tablet", "category": "Electronics", "amount": "500.00", "quantity": "1", "region": "North"},
    {"order_id": "2012", "customer_id": "C007", "product": "Headphones", "category": "Electronics", "amount": "85.00", "quantity": "1", "region": ""},
    {"order_id": "2013", "customer_id": "C005", "product": "Printer", "category": "Electronics", "amount": "-300.00", "quantity": "1", "region": "East"},
    {"order_id": "2001", "customer_id": "C001", "product": "Laptop", "category": "Electronics", "amount": "1200.00", "quantity": "1", "region": "North"},
    {"order_id": "2014", "customer_id": "C008", "product": "desk chair", "category": "FURNITURE", "amount": "450.00", "quantity": "2", "region": "West"},
]

issues_fixed = 0

def clean_record(record):
    global issues_fixed
    cleaned = dict(record)
    cleaned['product'] = cleaned['product'].strip().title()
    cleaned['category'] = cleaned['category'].strip().title()
    old_region = cleaned['region']
    cleaned['region'] = cleaned['region'].strip().title() if cleaned['region'].strip() else 'Unknown'
    if cleaned['region'] != old_region:
        issues_fixed += 1
    if not cleaned['amount'] or cleaned['amount'].strip() == '':
        cleaned['amount'] = '0'
        issues_fixed += 1
    if float(cleaned['amount']) < 0:
        cleaned['amount'] = str(abs(float(cleaned['amount'])))
        issues_fixed += 1
    if not cleaned['quantity'] or cleaned['quantity'].strip() == '':
        cleaned['quantity'] = '1'
        issues_fixed += 1
    return cleaned

def deduplicate(records):
    seen = set()
    for r in records:
        if r['order_id'] not in seen:
            seen.add(r['order_id'])
            yield r

cleaned = [clean_record(r) for r in raw_data]
deduped = list(deduplicate(cleaned))

print(f"Raw records: {len(raw_data)}")
print(f"After cleaning & dedup: {len(deduped)}")
print(f"Duplicates removed: {len(raw_data) - len(deduped)}")
print(f"Issues fixed: {issues_fixed}")
print()
for r in deduped:
    print(f"  {r['order_id']} | {r['product']:12s} | {r['category']:12s} | ${float(r['amount']):>8.2f} | qty={r['quantity']} | {r['region']}")
""",
        "dataset_file": None, "test_query": None, "expected_output": None,
        "hints": json.dumps([
            "Use .strip().title() to normalize casing for product, category, and region",
            "Check for empty strings with: if not value or value.strip() == ''",
            "For deduplication, use a set to track seen order_ids and only yield new ones"
        ]),
        "xp": 30,
    },
    {
        "order": 2, "title": "Build an Incremental Loader", "slug": "incremental-loader",
        "language": "python",
        "instructions": """<h3>Incremental Load with Watermarks</h3>
<p>Build an incremental loading system that only processes <strong>new records</strong> since the last run.</p>
<ol>
<li>Implement a <code>Warehouse</code> class with an in-memory store and watermark tracking</li>
<li><code>get_watermark()</code> returns the latest loaded order_id</li>
<li><code>extract_new(source, watermark)</code> returns only records with order_id > watermark</li>
<li><code>load(records)</code> inserts records and updates the watermark</li>
</ol>
<p>Simulate 3 pipeline runs where new data arrives each time. Show that only new records are processed each run.</p>""",
        "starter_code": """# Incremental Loading Pipeline

class Warehouse:
    def __init__(self):
        self.data = []
        self.watermark = 0  # Latest order_id loaded

    def get_watermark(self):
        return self.watermark

    def load(self, records):
        # Add records and update watermark
        pass

    def count(self):
        return len(self.data)

def extract_new(source_data, watermark):
    \"\"\"Return only records with order_id > watermark.\"\"\"
    pass

def run_pipeline(warehouse, source_data, run_number):
    watermark = warehouse.get_watermark()
    new_records = extract_new(source_data, watermark)
    warehouse.load(new_records)
    print(f"Run {run_number}: watermark={watermark}, new_records={len(new_records)}, total={warehouse.count()}")

# Simulate 3 batches of source data arriving over time
batch_1 = [
    {"order_id": 1, "product": "Laptop", "amount": 1200},
    {"order_id": 2, "product": "Mouse", "amount": 25},
    {"order_id": 3, "product": "Keyboard", "amount": 75},
]

batch_2 = batch_1 + [
    {"order_id": 4, "product": "Monitor", "amount": 350},
    {"order_id": 5, "product": "Headphones", "amount": 85},
]

batch_3 = batch_2 + [
    {"order_id": 6, "product": "Webcam", "amount": 60},
    {"order_id": 7, "product": "Desk", "amount": 600},
    {"order_id": 8, "product": "Chair", "amount": 450},
]

wh = Warehouse()
run_pipeline(wh, batch_1, 1)
run_pipeline(wh, batch_2, 2)
run_pipeline(wh, batch_3, 3)
run_pipeline(wh, batch_3, 4)  # No new data — should load 0
""",
        "solution_code": """class Warehouse:
    def __init__(self):
        self.data = []
        self.watermark = 0

    def get_watermark(self):
        return self.watermark

    def load(self, records):
        for r in records:
            self.data.append(r)
            if r['order_id'] > self.watermark:
                self.watermark = r['order_id']

    def count(self):
        return len(self.data)

def extract_new(source_data, watermark):
    return [r for r in source_data if r['order_id'] > watermark]

def run_pipeline(warehouse, source_data, run_number):
    watermark = warehouse.get_watermark()
    new_records = extract_new(source_data, watermark)
    warehouse.load(new_records)
    print(f"Run {run_number}: watermark={watermark}, new_records={len(new_records)}, total={warehouse.count()}")

batch_1 = [
    {"order_id": 1, "product": "Laptop", "amount": 1200},
    {"order_id": 2, "product": "Mouse", "amount": 25},
    {"order_id": 3, "product": "Keyboard", "amount": 75},
]
batch_2 = batch_1 + [
    {"order_id": 4, "product": "Monitor", "amount": 350},
    {"order_id": 5, "product": "Headphones", "amount": 85},
]
batch_3 = batch_2 + [
    {"order_id": 6, "product": "Webcam", "amount": 60},
    {"order_id": 7, "product": "Desk", "amount": 600},
    {"order_id": 8, "product": "Chair", "amount": 450},
]

wh = Warehouse()
run_pipeline(wh, batch_1, 1)
run_pipeline(wh, batch_2, 2)
run_pipeline(wh, batch_3, 3)
run_pipeline(wh, batch_3, 4)
""",
        "dataset_file": None, "test_query": None,
        "expected_output": "Run 1: watermark=0, new_records=3, total=3\nRun 2: watermark=3, new_records=2, total=5\nRun 3: watermark=5, new_records=3, total=8\nRun 4: watermark=8, new_records=0, total=8",
        "hints": json.dumps([
            "extract_new: filter with a list comprehension where r['order_id'] > watermark",
            "load: iterate records, append to self.data, update self.watermark to max order_id seen",
            "Run 4 should load 0 records since watermark=8 and no records have order_id > 8"
        ]),
        "xp": 30,
    },
]

QUIZ_MOD3 = {
    "order": 1, "title": "ETL Fundamentals Quiz", "slug": "etl-fundamentals-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "What is the key difference between ETL and ELT?",
            "options": ["ETL is newer than ELT", "ETL transforms before loading; ELT loads raw data then transforms in the warehouse", "ELT doesn't do any transformations", "ETL only works with SQL databases"],
            "correct_answer": "ETL transforms before loading; ELT loads raw data then transforms in the warehouse",
            "explanation": "ETL transforms data externally before loading. ELT loads raw data into the warehouse first, then transforms using the warehouse's compute power (SQL)."
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "What is a 'watermark' in incremental loading?",
            "options": ["A digital signature for data integrity", "The highest timestamp or ID already processed, used to fetch only newer records", "A rate limit on how fast data can be loaded", "A visual indicator in the data pipeline UI"],
            "correct_answer": "The highest timestamp or ID already processed, used to fetch only newer records",
            "explanation": "The watermark tracks your pipeline's progress. On each run, you only extract records with a timestamp/ID above the watermark, avoiding reprocessing old data."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "What is the Dead Letter Queue pattern?",
            "options": ["A queue for deleting old messages", "Routing records that fail processing to a separate location for investigation", "A backup of all processed records", "A queue that processes messages in reverse order"],
            "correct_answer": "Routing records that fail processing to a separate location for investigation",
            "explanation": "Instead of crashing the entire pipeline on one bad record, the DLQ pattern routes failures to a separate queue. The pipeline continues, and engineers investigate failed records later."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "Why should pipeline operations be idempotent?",
            "options": ["To make them run faster", "So running them multiple times produces the same result, making retries safe", "To reduce memory usage", "Idempotency is only needed for real-time pipelines"],
            "correct_answer": "So running them multiple times produces the same result, making retries safe",
            "explanation": "Pipelines fail and get retried. If an operation isn't idempotent, retrying could duplicate data. INSERT OR REPLACE and upserts ensure the same result regardless of how many times you run."
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "What is Change Data Capture (CDC)?",
            "options": ["Manually exporting data from a database", "Streaming database changes (inserts, updates, deletes) from the transaction log in real time", "Capturing screenshots of data dashboards for auditing", "A technique for compressing data during transfer"],
            "correct_answer": "Streaming database changes (inserts, updates, deletes) from the transaction log in real time",
            "explanation": "CDC reads the database's transaction log to capture every change as it happens. Tools like Debezium stream these changes to Kafka, enabling real-time data pipelines without polling."
        },
    ]
}

# ============================================================
# MODULE 4: Data Modeling & Warehousing
# ============================================================

LESSONS_MOD4 = [
    {
        "order": 1, "title": "Dimensional Modeling and Star Schemas", "slug": "star-schemas", "xp": 15,
        "content_markdown": """
## Dimensional Modeling

Dimensional modeling organizes data for **fast analytical queries**. It's the foundation of every data warehouse.

### OLTP vs OLAP

| Aspect | OLTP (Transactional) | OLAP (Analytical) |
|--------|---------------------|-------------------|
| Purpose | Run the business | Analyze the business |
| Queries | Simple lookups/inserts | Complex aggregations |
| Schema | Normalized (3NF) | Denormalized (star/snowflake) |
| Example | "Insert order #1234" | "Total revenue by region last quarter" |

### The Star Schema

A central **fact table** surrounded by **dimension tables**:

```
              dim_customer
                  |
dim_product --- fact_sales --- dim_date
                  |
              dim_region
```

**Fact tables** contain:
- Measurements (amount, quantity, revenue)
- Foreign keys to dimension tables
- Usually the largest table

**Dimension tables** contain:
- Descriptive attributes (customer name, product category, date details)
- Usually smaller, change slowly

### Example Star Schema

```sql
-- Fact table
CREATE TABLE fact_sales (
    sale_id INTEGER PRIMARY KEY,
    customer_key INTEGER REFERENCES dim_customer(customer_key),
    product_key INTEGER REFERENCES dim_product(product_key),
    date_key INTEGER REFERENCES dim_date(date_key),
    quantity INTEGER,
    unit_price DECIMAL(10,2),
    total_amount DECIMAL(10,2)
);

-- Dimension tables
CREATE TABLE dim_customer (
    customer_key INTEGER PRIMARY KEY,
    customer_id VARCHAR,
    name VARCHAR,
    city VARCHAR,
    segment VARCHAR
);

CREATE TABLE dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE,
    year INTEGER,
    quarter INTEGER,
    month INTEGER,
    month_name VARCHAR,
    day_of_week VARCHAR,
    is_weekend BOOLEAN
);
```

### Why Star Schemas?

1. **Simple queries** — analysts join facts to dimensions with straightforward SQL
2. **Fast aggregations** — fact table is narrow (just keys and measures)
3. **Predictable performance** — query patterns are well-understood
4. **BI tool friendly** — Tableau, Power BI, Looker all work best with star schemas
"""
    },
    {
        "order": 2, "title": "Slowly Changing Dimensions (SCDs)", "slug": "slowly-changing-dimensions", "xp": 15,
        "content_markdown": """
## Slowly Changing Dimensions

What happens when a customer moves to a new city? Or a product changes categories? SCDs handle dimension changes over time.

### SCD Type 1: Overwrite

Simply update the record. **No history preserved.**

```sql
-- Customer moved from New York to Boston
UPDATE dim_customer
SET city = 'Boston'
WHERE customer_id = 'C001';
```

**Use when:** History doesn't matter (fixing typos, non-critical attributes).

### SCD Type 2: Add New Row

Create a new record for each change. **Full history preserved.**

```sql
-- Before: one row for customer C001
-- customer_key=1, customer_id='C001', city='New York', valid_from='2023-01-01', valid_to='9999-12-31', is_current=true

-- After move: expire old row, insert new
UPDATE dim_customer SET valid_to = '2024-06-15', is_current = false WHERE customer_key = 1;
INSERT INTO dim_customer VALUES (101, 'C001', 'Alice', 'Boston', '2024-06-15', '9999-12-31', true);
```

Key columns for SCD Type 2:
- `valid_from` / `valid_to` — date range when this version was active
- `is_current` — flag for the latest version
- `surrogate_key` — separate from natural key (customer_id)

**Use when:** You need to analyze historical state ("What was revenue by region when the customer was in NY?")

### SCD Type 3: Add Column

Add a "previous" column. **Limited history (one change).**

```sql
ALTER TABLE dim_customer ADD COLUMN previous_city VARCHAR;

UPDATE dim_customer
SET previous_city = city, city = 'Boston'
WHERE customer_id = 'C001';
```

**Use when:** You only need to track the most recent change.

### Choosing SCD Type

| Type | History | Complexity | Storage | Common Use |
|------|---------|-----------|---------|------------|
| Type 1 | None | Low | Low | Error corrections |
| Type 2 | Full | High | High | Customer/product tracking |
| Type 3 | Last change only | Medium | Medium | Simple before/after |
"""
    },
    {
        "order": 3, "title": "Building a Date Dimension", "slug": "date-dimension", "xp": 10,
        "content_markdown": """
## The Date Dimension

Every warehouse needs a date dimension. It converts raw dates into queryable attributes.

### Why Not Just Use Dates?

Raw dates require functions for every query:
```sql
-- Without date dimension (ugly, slow)
SELECT EXTRACT(MONTH FROM order_date), SUM(amount)
FROM sales
WHERE EXTRACT(YEAR FROM order_date) = 2024
  AND DAYOFWEEK(order_date) NOT IN (1, 7)
GROUP BY EXTRACT(MONTH FROM order_date);

-- With date dimension (clean, fast)
SELECT d.month_name, SUM(f.amount)
FROM fact_sales f
JOIN dim_date d ON f.date_key = d.date_key
WHERE d.year = 2024 AND d.is_weekend = false
GROUP BY d.month_name;
```

### Generating a Date Dimension in DuckDB

```sql
CREATE TABLE dim_date AS
SELECT
    CAST(STRFTIME(d, '%Y%m%d') AS INTEGER) as date_key,
    d as full_date,
    EXTRACT(YEAR FROM d) as year,
    EXTRACT(QUARTER FROM d) as quarter,
    EXTRACT(MONTH FROM d) as month,
    STRFTIME(d, '%B') as month_name,
    EXTRACT(DAY FROM d) as day_of_month,
    STRFTIME(d, '%A') as day_name,
    CASE WHEN DAYOFWEEK(d) IN (0, 6) THEN true ELSE false END as is_weekend,
    EXTRACT(WEEK FROM d) as week_of_year
FROM generate_series(DATE '2023-01-01', DATE '2025-12-31', INTERVAL 1 DAY) t(d);
```

This generates a row for every day from 2023-2025 with pre-computed attributes.

### Fiscal Calendars

Many companies use fiscal years that don't start in January:

```sql
-- Fiscal year starting in April
CASE
    WHEN month >= 4 THEN year
    ELSE year - 1
END as fiscal_year,
CASE
    WHEN month >= 4 THEN month - 3
    ELSE month + 9
END as fiscal_month
```
"""
    },
    {
        "order": 4, "title": "Data Marts and Aggregation Layers", "slug": "data-marts", "xp": 10,
        "content_markdown": """
## Data Marts

A data mart is a **focused subset** of the warehouse for a specific team or use case.

### Warehouse vs Data Mart

```
Raw Data  -->  Data Warehouse (all data)  -->  Sales Data Mart
                                          -->  Marketing Data Mart
                                          -->  Finance Data Mart
```

### Building a Sales Data Mart

```sql
CREATE TABLE mart_sales_summary AS
SELECT
    d.year,
    d.quarter,
    d.month_name,
    c.segment,
    p.category,
    r.region_name,
    COUNT(*) as num_orders,
    SUM(f.total_amount) as total_revenue,
    AVG(f.total_amount) as avg_order_value,
    SUM(f.quantity) as total_units
FROM fact_sales f
JOIN dim_date d ON f.date_key = d.date_key
JOIN dim_customer c ON f.customer_key = c.customer_key
JOIN dim_product p ON f.product_key = p.product_key
JOIN dim_region r ON f.region_key = r.region_key
GROUP BY d.year, d.quarter, d.month_name, c.segment, p.category, r.region_name;
```

### Pre-Aggregation Patterns

| Level | Grain | Use Case |
|-------|-------|----------|
| Raw facts | Per transaction | Detailed analysis |
| Daily summary | Per day per product | Trend analysis |
| Monthly rollup | Per month per category | Executive dashboards |
| Yearly totals | Per year per segment | Strategic planning |

### Materialized Views

Some warehouses support materialized views — pre-computed queries that refresh automatically:

```sql
CREATE MATERIALIZED VIEW mv_daily_sales AS
SELECT
    order_date,
    region,
    SUM(amount * quantity) as revenue,
    COUNT(*) as orders
FROM sales
GROUP BY order_date, region;
```

This stores the result physically and can be queried like a table, but much faster than running the aggregation each time.
"""
    },
]

PROJECTS_MOD4 = [
    {
        "order": 1, "title": "Build a Star Schema from Raw Sales", "slug": "build-star-schema",
        "language": "sql",
        "instructions": """<h3>Build a Star Schema</h3>
<p>Transform the raw <code>sales</code> and <code>customers</code> tables into a proper star schema.</p>
<ol>
<li>Create <code>dim_product</code> with unique products and their categories</li>
<li>Create <code>dim_customer</code> from the customers table</li>
<li>Create <code>dim_region</code> with unique regions</li>
<li>Create <code>fact_sales</code> joining to dimension surrogate keys</li>
<li>Write a query against your star schema: total revenue by customer segment and product category</li>
</ol>
<p>Use CTEs or CREATE TABLE statements. The final SELECT should show segment, category, and total_revenue ordered by total_revenue DESC.</p>""",
        "starter_code": "-- Build a star schema from raw sales + customers data\n-- The sales table and customers table are pre-loaded\n\n-- Step 1: Create dim_product\n\n-- Step 2: Create dim_customer\n\n-- Step 3: Create dim_region\n\n-- Step 4: Create fact_sales with surrogate keys\n\n-- Step 5: Query - revenue by segment and category\n",
        "solution_code": "CREATE TABLE dim_product AS\nSELECT\n    ROW_NUMBER() OVER (ORDER BY product) as product_key,\n    product as product_name,\n    category\nFROM (SELECT DISTINCT product, category FROM sales);\n\nCREATE TABLE dim_region AS\nSELECT\n    ROW_NUMBER() OVER (ORDER BY region) as region_key,\n    region as region_name\nFROM (SELECT DISTINCT region FROM sales);\n\nCREATE TABLE dim_customer AS\nSELECT\n    ROW_NUMBER() OVER (ORDER BY customer_id) as customer_key,\n    customer_id,\n    name,\n    city,\n    state,\n    segment\nFROM customers;\n\nCREATE TABLE fact_sales AS\nSELECT\n    s.order_id as sale_id,\n    dc.customer_key,\n    dp.product_key,\n    dr.region_key,\n    s.quantity,\n    s.amount as unit_price,\n    s.amount * s.quantity as total_amount\nFROM sales s\nLEFT JOIN dim_customer dc ON s.customer_id = dc.customer_id\nLEFT JOIN dim_product dp ON s.product = dp.product_name\nLEFT JOIN dim_region dr ON s.region = dr.region_name;\n\nSELECT\n    dc.segment,\n    dp.category,\n    SUM(f.total_amount) as total_revenue\nFROM fact_sales f\nJOIN dim_customer dc ON f.customer_key = dc.customer_key\nJOIN dim_product dp ON f.product_key = dp.product_key\nGROUP BY dc.segment, dp.category\nORDER BY total_revenue DESC;",
        "dataset_file": "sales.csv",
        "test_query": None, "expected_output": None,
        "hints": json.dumps([
            "Use SELECT DISTINCT to get unique products/regions, then ROW_NUMBER() for surrogate keys",
            "For fact_sales, JOIN the raw sales table to each dimension on the natural key to get surrogate keys",
            "The final query joins fact_sales back to dimensions for readable labels"
        ]),
        "xp": 35,
    },
    {
        "order": 2, "title": "Generate a Date Dimension", "slug": "generate-date-dim",
        "language": "sql",
        "instructions": """<h3>Generate a Date Dimension Table</h3>
<p>Create a complete date dimension table using DuckDB's <code>generate_series</code>.</p>
<p>Your <code>dim_date</code> table should include:</p>
<ul>
<li><code>date_key</code> (INTEGER, format YYYYMMDD)</li>
<li><code>full_date</code> (DATE)</li>
<li><code>year</code>, <code>quarter</code>, <code>month</code>, <code>day_of_month</code></li>
<li><code>month_name</code> (January, February...)</li>
<li><code>day_name</code> (Monday, Tuesday...)</li>
<li><code>is_weekend</code> (BOOLEAN)</li>
</ul>
<p>Generate dates for all of 2024. Then write a query that joins <code>sales</code> to your date dimension and shows total revenue by month name, ordered chronologically.</p>""",
        "starter_code": "-- Generate a date dimension for 2024\n-- Then join it to sales for monthly revenue\n\n-- Step 1: Create dim_date\n\n-- Step 2: Monthly revenue using the date dimension\n",
        "solution_code": "CREATE TABLE dim_date AS\nSELECT\n    CAST(STRFTIME(d, '%Y%m%d') AS INTEGER) as date_key,\n    d as full_date,\n    EXTRACT(YEAR FROM d) as year,\n    EXTRACT(QUARTER FROM d) as quarter,\n    EXTRACT(MONTH FROM d) as month,\n    EXTRACT(DAY FROM d) as day_of_month,\n    STRFTIME(d, '%B') as month_name,\n    STRFTIME(d, '%A') as day_name,\n    CASE WHEN DAYOFWEEK(d) IN (0, 6) THEN true ELSE false END as is_weekend\nFROM generate_series(DATE '2024-01-01', DATE '2024-12-31', INTERVAL 1 DAY) t(d);\n\nSELECT\n    dd.month,\n    dd.month_name,\n    SUM(s.amount * s.quantity) as total_revenue,\n    COUNT(*) as num_orders\nFROM sales s\nJOIN dim_date dd ON CAST(s.order_date AS DATE) = dd.full_date\nGROUP BY dd.month, dd.month_name\nORDER BY dd.month;",
        "dataset_file": "sales.csv",
        "test_query": None, "expected_output": None,
        "hints": json.dumps([
            "Use generate_series(DATE '2024-01-01', DATE '2024-12-31', INTERVAL 1 DAY) to generate all dates",
            "STRFTIME(d, '%B') gives full month name, STRFTIME(d, '%A') gives day name",
            "Join sales to dim_date on CAST(s.order_date AS DATE) = dd.full_date"
        ]),
        "xp": 30,
    },
]

QUIZ_MOD4 = {
    "order": 1, "title": "Data Modeling Quiz", "slug": "data-modeling-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "In a star schema, what does a fact table contain?",
            "options": ["Descriptive attributes like names and categories", "Measurements and foreign keys to dimension tables", "Only primary keys", "Aggregated monthly summaries"],
            "correct_answer": "Measurements and foreign keys to dimension tables",
            "explanation": "Fact tables hold quantitative measures (revenue, quantity) and foreign keys linking to dimension tables. They record 'what happened' at the lowest grain."
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "What is a surrogate key?",
            "options": ["The primary key from the source system", "A system-generated key (often auto-increment) independent of business data", "A composite key made from multiple columns", "A key stored in a separate lookup table"],
            "correct_answer": "A system-generated key (often auto-increment) independent of business data",
            "explanation": "Surrogate keys are warehouse-generated (1, 2, 3...) and never change. Natural keys (like customer_id) come from source systems and can change or collide across sources."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "When should you use SCD Type 2?",
            "options": ["When you want to fix data entry errors", "When you need to track the full history of changes to a dimension attribute", "When you only need the current value", "When dimension tables are too large"],
            "correct_answer": "When you need to track the full history of changes to a dimension attribute",
            "explanation": "SCD Type 2 creates a new row for each change with valid_from/valid_to dates. This preserves full history — you can analyze data as it was at any point in time."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "Why do data warehouses use a date dimension instead of raw dates?",
            "options": ["Raw dates take more storage space", "Date dimensions provide pre-computed attributes (month name, is_weekend, fiscal quarter) for simpler queries", "SQL can't filter on date columns directly", "Date dimensions are required by the SQL standard"],
            "correct_answer": "Date dimensions provide pre-computed attributes (month name, is_weekend, fiscal quarter) for simpler queries",
            "explanation": "Date dimensions pre-compute useful attributes. Instead of EXTRACT(MONTH FROM date) in every query, you just join and filter: WHERE d.is_weekend = false AND d.fiscal_quarter = 3."
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "What is a data mart?",
            "options": ["A store where you buy data", "A focused subset of the data warehouse serving a specific business area or team", "The raw data staging area before the warehouse", "A backup of the data warehouse"],
            "correct_answer": "A focused subset of the data warehouse serving a specific business area or team",
            "explanation": "Data marts are purpose-built views of warehouse data for specific teams (sales mart, marketing mart). They pre-aggregate and filter data for faster, simpler queries."
        },
    ]
}

# ============================================================
# MODULE 6: Data Quality & Testing
# ============================================================

LESSONS_MOD6 = [
    {
        "order": 1, "title": "Data Quality Frameworks", "slug": "data-quality-frameworks", "xp": 15,
        "content_markdown": """
## Data Quality Dimensions

Data quality isn't just "is the data correct?" It has measurable dimensions.

### The Six Dimensions of Data Quality

| Dimension | Question | Example Check |
|-----------|----------|---------------|
| **Completeness** | Is all expected data present? | No NULL required fields |
| **Accuracy** | Does data reflect reality? | Prices match source system |
| **Consistency** | Does data agree across systems? | Order totals match invoice totals |
| **Timeliness** | Is data available when needed? | Data arrives within SLA |
| **Validity** | Does data conform to rules? | Emails match regex pattern |
| **Uniqueness** | Are there no unwanted duplicates? | One row per order_id |

### Building a Quality Check Framework

```python
class QualityCheck:
    def __init__(self, name, check_func, severity="error"):
        self.name = name
        self.check_func = check_func
        self.severity = severity  # error, warning, info

    def run(self, data):
        passed, detail = self.check_func(data)
        return {
            "check": self.name,
            "passed": passed,
            "severity": self.severity,
            "detail": detail,
        }

class QualitySuite:
    def __init__(self):
        self.checks = []

    def add_check(self, check):
        self.checks.append(check)

    def run_all(self, data):
        results = [c.run(data) for c in self.checks]
        passed = all(r["passed"] for r in results if r["severity"] == "error")
        return {"passed": passed, "results": results}
```

### Implementing Common Checks

```python
def check_not_null(data, column):
    nulls = sum(1 for row in data if row.get(column) is None or row[column] == '')
    return nulls == 0, f"{nulls} null values in {column}"

def check_unique(data, column):
    values = [row[column] for row in data]
    dupes = len(values) - len(set(values))
    return dupes == 0, f"{dupes} duplicate values in {column}"

def check_range(data, column, min_val, max_val):
    out_of_range = sum(1 for row in data
                       if float(row[column]) < min_val or float(row[column]) > max_val)
    return out_of_range == 0, f"{out_of_range} values outside [{min_val}, {max_val}]"

def check_row_count(data, min_rows):
    count = len(list(data))
    return count >= min_rows, f"Expected >= {min_rows} rows, got {count}"
```

### When to Run Quality Checks

1. **After extraction** — Did we get all the data?
2. **After transformation** — Did we break anything?
3. **Before loading** — Gate to prevent bad data entering the warehouse
4. **After loading** — Final verification in the destination
"""
    },
    {
        "order": 2, "title": "Data Contracts", "slug": "data-contracts", "xp": 15,
        "content_markdown": """
## Data Contracts

A data contract is a **formal agreement** between data producers and consumers about what the data will look like.

### Why Data Contracts?

Without contracts:
```
Producer changes column name  -->  Consumer's pipeline breaks  -->  3 AM incident
```

With contracts:
```
Producer proposes schema change  -->  Contract validation fails  -->  Change blocked until consumers update
```

### Anatomy of a Data Contract

```yaml
# data_contract.yaml
contract:
  name: orders
  owner: commerce-team
  version: 2.1

schema:
  fields:
    - name: order_id
      type: integer
      required: true
      unique: true
    - name: customer_id
      type: string
      required: true
      pattern: "^C[0-9]{3}$"
    - name: amount
      type: decimal
      required: true
      constraints:
        min: 0
        max: 100000
    - name: order_date
      type: date
      required: true
      constraints:
        max: today

quality:
  freshness: 1 hour
  completeness: 99.5%
  row_count_min: 100
```

### Implementing Contract Validation in Python

```python
def validate_contract(data, contract):
    errors = []
    for field in contract['schema']['fields']:
        name = field['name']

        # Check required
        if field.get('required'):
            nulls = sum(1 for r in data if not r.get(name))
            if nulls > 0:
                errors.append(f"{name}: {nulls} null values (required field)")

        # Check type
        if field.get('type') == 'integer':
            bad = sum(1 for r in data if r.get(name) and not str(r[name]).isdigit())
            if bad > 0:
                errors.append(f"{name}: {bad} non-integer values")

        # Check constraints
        constraints = field.get('constraints', {})
        if 'min' in constraints:
            below = sum(1 for r in data if r.get(name) and float(r[name]) < constraints['min'])
            if below:
                errors.append(f"{name}: {below} values below minimum {constraints['min']}")

    return len(errors) == 0, errors
```

### Data Contracts in Practice

**Tools:** Great Expectations, Soda, dbt tests, Monte Carlo

**Process:**
1. Producer defines schema + quality expectations
2. Both teams agree on the contract
3. Automated checks validate every data delivery
4. Breaking changes require contract version bump + consumer notification
"""
    },
    {
        "order": 3, "title": "Reconciliation and Anomaly Detection", "slug": "reconciliation-anomaly", "xp": 15,
        "content_markdown": """
## Data Reconciliation

Reconciliation ensures data matches **across systems** — source to warehouse, warehouse to reports.

### Row Count Reconciliation

The simplest check — do row counts match?

```sql
-- Source count
SELECT COUNT(*) as source_count FROM source_db.orders
WHERE order_date = CURRENT_DATE;

-- Warehouse count
SELECT COUNT(*) as warehouse_count FROM warehouse.fact_orders
WHERE date_key = CAST(STRFTIME(CURRENT_DATE, '%Y%m%d') AS INTEGER);

-- Compare: should match (or be within tolerance)
```

### Aggregate Reconciliation

Compare totals between systems:

```sql
-- Source totals
SELECT
    SUM(amount) as total_amount,
    COUNT(DISTINCT customer_id) as unique_customers
FROM source_db.orders;

-- Warehouse totals (should match)
SELECT
    SUM(total_amount) as total_amount,
    COUNT(DISTINCT customer_key) as unique_customers
FROM warehouse.fact_orders;
```

### Anomaly Detection with SQL

Use statistical methods to find outliers:

```sql
-- Z-score anomaly detection
WITH stats AS (
    SELECT
        AVG(amount) as mean_amount,
        STDDEV(amount) as std_amount
    FROM transactions
),
scored AS (
    SELECT
        t.*,
        (t.amount - s.mean_amount) / NULLIF(s.std_amount, 0) as z_score
    FROM transactions t, stats s
)
SELECT * FROM scored
WHERE ABS(z_score) > 3;  -- More than 3 std deviations = anomaly
```

### Day-over-Day Comparison

Detect sudden changes in data volume or values:

```sql
WITH daily AS (
    SELECT
        order_date,
        COUNT(*) as order_count,
        SUM(amount) as total_revenue
    FROM sales
    GROUP BY order_date
),
with_prev AS (
    SELECT *,
        LAG(order_count) OVER (ORDER BY order_date) as prev_count,
        LAG(total_revenue) OVER (ORDER BY order_date) as prev_revenue
    FROM daily
)
SELECT
    order_date,
    order_count,
    prev_count,
    ROUND(100.0 * (order_count - prev_count) / NULLIF(prev_count, 0), 1) as count_pct_change
FROM with_prev
WHERE ABS(order_count - prev_count) > prev_count * 0.5;  -- >50% change
```
"""
    },
    {
        "order": 4, "title": "Testing Data Pipelines", "slug": "testing-pipelines", "xp": 10,
        "content_markdown": """
## Testing Data Pipelines

Data pipelines need tests just like application code. Here are the testing layers.

### Unit Tests: Individual Functions

```python
def test_clean_amount():
    assert clean_amount("100.50") == 100.50
    assert clean_amount("") == 0.0
    assert clean_amount("-50") == 50.0
    assert clean_amount(None) == 0.0

def test_parse_date():
    assert parse_date("2024-01-15") == date(2024, 1, 15)
    assert parse_date("01/15/2024") == date(2024, 1, 15)
    assert parse_date("garbage") is None
```

### Integration Tests: Pipeline Stages

```python
def test_extract_returns_expected_schema():
    data = extract(test_source)
    assert len(data) > 0
    required_fields = {'order_id', 'amount', 'customer_id'}
    assert required_fields.issubset(data[0].keys())

def test_transform_handles_nulls():
    input_data = [{"order_id": 1, "amount": None}]
    result = list(transform(input_data))
    assert result[0]["amount"] == 0.0
```

### Data Tests (dbt-style)

```sql
-- Test: no null primary keys
SELECT COUNT(*) FROM fact_sales WHERE sale_id IS NULL;
-- Expected: 0

-- Test: referential integrity
SELECT COUNT(*) FROM fact_sales f
LEFT JOIN dim_customer c ON f.customer_key = c.customer_key
WHERE c.customer_key IS NULL;
-- Expected: 0

-- Test: amounts are positive
SELECT COUNT(*) FROM fact_sales WHERE total_amount < 0;
-- Expected: 0
```

### The Testing Pyramid for Data

```
          /\\
         /  \\     Data Quality Monitors (production)
        /    \\    - Row counts, freshness, anomalies
       /------\\
      /        \\  Integration Tests
     /          \\  - End-to-end pipeline runs on test data
    /            \\  - Schema validation
   /--------------\\
  /                \\ Unit Tests
 /                  \\ - Individual transform functions
/____________________\\ - Parsing, cleaning, aggregation logic
```

### Key Principles

1. **Test with realistic data** — synthetic data that mimics production edge cases
2. **Test the contract** — validate schema, types, and constraints
3. **Test idempotency** — run twice, verify same result
4. **Monitor in production** — tests catch known issues; monitoring catches unknowns
"""
    },
]

PROJECTS_MOD6 = [
    {
        "order": 1, "title": "Build a Data Quality Framework", "slug": "quality-framework",
        "language": "python",
        "instructions": """<h3>Data Quality Check Framework</h3>
<p>Build a reusable quality check framework and run it against sample transaction data.</p>
<ol>
<li>Implement a <code>QualityCheck</code> class with name, check function, and severity (error/warning)</li>
<li>Implement a <code>QualitySuite</code> that runs multiple checks and reports results</li>
<li>Add these checks: not_null, unique, value_range, row_count_min</li>
<li>Run the suite and print a formatted report showing PASS/FAIL for each check</li>
</ol>
<p>The suite should FAIL overall if any "error" severity check fails.</p>""",
        "starter_code": """# Data Quality Framework

class QualityCheck:
    def __init__(self, name, check_func, severity="error"):
        self.name = name
        self.check_func = check_func
        self.severity = severity

    def run(self, data):
        passed, detail = self.check_func(data)
        return {"check": self.name, "passed": passed, "severity": self.severity, "detail": detail}

class QualitySuite:
    def __init__(self, name):
        self.name = name
        self.checks = []

    def add_check(self, check):
        self.checks.append(check)

    def run_all(self, data):
        # Run all checks and determine overall pass/fail
        # Overall fails if any "error" severity check fails
        pass

# Sample data
transactions = [
    {"txn_id": "T001", "account_id": "A100", "amount": 250.00, "status": "completed"},
    {"txn_id": "T002", "account_id": "A100", "amount": -50.00, "status": "completed"},
    {"txn_id": "T003", "account_id": "A101", "amount": 1500.00, "status": "completed"},
    {"txn_id": "T004", "account_id": "A101", "amount": -200.00, "status": "completed"},
    {"txn_id": "T005", "account_id": "A102", "amount": 75.00, "status": "completed"},
    {"txn_id": "T006", "account_id": "A100", "amount": -30.00, "status": "pending"},
    {"txn_id": "T007", "account_id": "A103", "amount": 3000.00, "status": "completed"},
    {"txn_id": "T008", "account_id": "A102", "amount": -500.00, "status": "failed"},
    {"txn_id": "T009", "account_id": None, "amount": -80.00, "status": "completed"},
    {"txn_id": "T010", "account_id": "A100", "amount": 100.00, "status": "completed"},
    {"txn_id": "T010", "account_id": "A100", "amount": 100.00, "status": "completed"},
    {"txn_id": "T011", "account_id": "A103", "amount": -999999.00, "status": "completed"},
]

# Define checks
def check_not_null(column):
    def _check(data):
        nulls = sum(1 for r in data if r.get(column) is None or r[column] == "")
        return nulls == 0, f"{nulls} null values in '{column}'"
    return _check

def check_unique(column):
    def _check(data):
        # Return (passed, detail_message)
        pass
    return _check

def check_value_range(column, min_val, max_val):
    def _check(data):
        # Return (passed, detail_message)
        pass
    return _check

def check_row_count(min_rows):
    def _check(data):
        # Return (passed, detail_message)
        pass
    return _check

# Build and run suite
suite = QualitySuite("Transaction Quality Checks")
suite.add_check(QualityCheck("txn_id_not_null", check_not_null("txn_id")))
suite.add_check(QualityCheck("account_id_not_null", check_not_null("account_id")))
suite.add_check(QualityCheck("txn_id_unique", check_unique("txn_id")))
suite.add_check(QualityCheck("amount_in_range", check_value_range("amount", -100000, 100000), severity="warning"))
suite.add_check(QualityCheck("min_10_rows", check_row_count(10)))

results = suite.run_all(transactions)

# Print report
print(f"Suite: {suite.name}")
print(f"Overall: {'PASS' if results['passed'] else 'FAIL'}")
print("-" * 50)
for r in results["results"]:
    status = "PASS" if r["passed"] else "FAIL"
    print(f"  [{status}] ({r['severity']}) {r['check']}: {r['detail']}")
""",
        "solution_code": """class QualityCheck:
    def __init__(self, name, check_func, severity="error"):
        self.name = name
        self.check_func = check_func
        self.severity = severity

    def run(self, data):
        passed, detail = self.check_func(data)
        return {"check": self.name, "passed": passed, "severity": self.severity, "detail": detail}

class QualitySuite:
    def __init__(self, name):
        self.name = name
        self.checks = []

    def add_check(self, check):
        self.checks.append(check)

    def run_all(self, data):
        results = [c.run(data) for c in self.checks]
        passed = all(r["passed"] for r in results if r["severity"] == "error")
        return {"passed": passed, "results": results}

transactions = [
    {"txn_id": "T001", "account_id": "A100", "amount": 250.00, "status": "completed"},
    {"txn_id": "T002", "account_id": "A100", "amount": -50.00, "status": "completed"},
    {"txn_id": "T003", "account_id": "A101", "amount": 1500.00, "status": "completed"},
    {"txn_id": "T004", "account_id": "A101", "amount": -200.00, "status": "completed"},
    {"txn_id": "T005", "account_id": "A102", "amount": 75.00, "status": "completed"},
    {"txn_id": "T006", "account_id": "A100", "amount": -30.00, "status": "pending"},
    {"txn_id": "T007", "account_id": "A103", "amount": 3000.00, "status": "completed"},
    {"txn_id": "T008", "account_id": "A102", "amount": -500.00, "status": "failed"},
    {"txn_id": "T009", "account_id": None, "amount": -80.00, "status": "completed"},
    {"txn_id": "T010", "account_id": "A100", "amount": 100.00, "status": "completed"},
    {"txn_id": "T010", "account_id": "A100", "amount": 100.00, "status": "completed"},
    {"txn_id": "T011", "account_id": "A103", "amount": -999999.00, "status": "completed"},
]

def check_not_null(column):
    def _check(data):
        nulls = sum(1 for r in data if r.get(column) is None or r[column] == "")
        return nulls == 0, f"{nulls} null values in '{column}'"
    return _check

def check_unique(column):
    def _check(data):
        values = [r[column] for r in data if r.get(column) is not None]
        dupes = len(values) - len(set(values))
        return dupes == 0, f"{dupes} duplicate values in '{column}'"
    return _check

def check_value_range(column, min_val, max_val):
    def _check(data):
        out = sum(1 for r in data if r.get(column) is not None and (r[column] < min_val or r[column] > max_val))
        return out == 0, f"{out} values outside [{min_val}, {max_val}] in '{column}'"
    return _check

def check_row_count(min_rows):
    def _check(data):
        count = len(data)
        return count >= min_rows, f"Expected >= {min_rows} rows, got {count}"
    return _check

suite = QualitySuite("Transaction Quality Checks")
suite.add_check(QualityCheck("txn_id_not_null", check_not_null("txn_id")))
suite.add_check(QualityCheck("account_id_not_null", check_not_null("account_id")))
suite.add_check(QualityCheck("txn_id_unique", check_unique("txn_id")))
suite.add_check(QualityCheck("amount_in_range", check_value_range("amount", -100000, 100000), severity="warning"))
suite.add_check(QualityCheck("min_10_rows", check_row_count(10)))

results = suite.run_all(transactions)

print(f"Suite: {suite.name}")
print(f"Overall: {'PASS' if results['passed'] else 'FAIL'}")
print("-" * 50)
for r in results["results"]:
    status = "PASS" if r["passed"] else "FAIL"
    print(f"  [{status}] ({r['severity']}) {r['check']}: {r['detail']}")
""",
        "dataset_file": None, "test_query": None, "expected_output": None,
        "hints": json.dumps([
            "QualitySuite.run_all: use a list comprehension to run all checks, then check if all 'error' severity checks passed",
            "check_unique: collect all values for the column, compare len(values) vs len(set(values))",
            "check_value_range: count values where r[column] < min_val or r[column] > max_val"
        ]),
        "xp": 35,
    },
    {
        "order": 2, "title": "SQL Anomaly Detection", "slug": "sql-anomaly-detection",
        "language": "sql",
        "instructions": """<h3>Anomaly Detection with SQL</h3>
<p>Using the <code>transactions</code> table, build queries to detect data quality anomalies.</p>
<p>Write a single query (using CTEs) that produces an anomaly report with:</p>
<ol>
<li>Calculate the <strong>mean</strong> and <strong>standard deviation</strong> of transaction amounts</li>
<li>Compute a <strong>z-score</strong> for each transaction: (amount - mean) / stddev</li>
<li>Flag transactions where <code>ABS(z_score) > 2</code> as anomalies</li>
<li>Show: txn_id, account_id, amount, z_score (rounded to 2 decimals), and is_anomaly (true/false)</li>
</ol>
<p><strong>Order by:</strong> ABS(z_score) DESC</p>""",
        "starter_code": "-- Anomaly detection using z-scores on transactions table\n-- transactions columns: txn_id, account_id, amount, txn_type, txn_date, status, category\n\n-- Your query here\n",
        "solution_code": "WITH stats AS (\n    SELECT\n        AVG(amount) as mean_amt,\n        STDDEV(amount) as std_amt\n    FROM transactions\n),\nscored AS (\n    SELECT\n        t.txn_id,\n        t.account_id,\n        t.amount,\n        ROUND((t.amount - s.mean_amt) / NULLIF(s.std_amt, 0), 2) as z_score\n    FROM transactions t, stats s\n)\nSELECT\n    txn_id,\n    account_id,\n    amount,\n    z_score,\n    CASE WHEN ABS(z_score) > 2 THEN true ELSE false END as is_anomaly\nFROM scored\nORDER BY ABS(z_score) DESC;",
        "dataset_file": "transactions.csv",
        "test_query": None, "expected_output": None,
        "hints": json.dumps([
            "First CTE: SELECT AVG(amount) as mean_amt, STDDEV(amount) as std_amt FROM transactions",
            "Z-score formula: (amount - mean) / stddev. Use NULLIF(std_amt, 0) to avoid division by zero",
            "Final SELECT: use CASE WHEN ABS(z_score) > 2 THEN true ELSE false END"
        ]),
        "xp": 30,
    },
]

QUIZ_MOD6 = {
    "order": 1, "title": "Data Quality Quiz", "slug": "data-quality-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "Which data quality dimension measures whether all expected data is present?",
            "options": ["Accuracy", "Completeness", "Consistency", "Timeliness"],
            "correct_answer": "Completeness",
            "explanation": "Completeness checks if all expected data is present — no missing rows, no NULL values in required fields. It answers: 'Do we have everything we should have?'"
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "What is a data contract?",
            "options": ["A legal document about data ownership", "A formal agreement between producers and consumers about data schema and quality expectations", "A database constraint like NOT NULL", "An API rate limit agreement"],
            "correct_answer": "A formal agreement between producers and consumers about data schema and quality expectations",
            "explanation": "Data contracts define the expected schema, types, constraints, and quality SLAs between teams. They prevent upstream changes from silently breaking downstream consumers."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "What does a z-score measure in anomaly detection?",
            "options": ["The percentage of null values", "How many standard deviations a value is from the mean", "The data compression ratio", "The query execution time"],
            "correct_answer": "How many standard deviations a value is from the mean",
            "explanation": "Z-score = (value - mean) / stddev. A z-score of 3 means the value is 3 standard deviations from the mean — very unusual. Values with |z-score| > 2-3 are typically flagged as anomalies."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "What is data reconciliation?",
            "options": ["Deleting duplicate records", "Verifying data matches across different systems (source vs. warehouse)", "Converting data between formats", "Backing up data to a secondary location"],
            "correct_answer": "Verifying data matches across different systems (source vs. warehouse)",
            "explanation": "Reconciliation compares data between systems — typically source vs. warehouse. Row counts, sums, and distinct counts should match. Discrepancies indicate data loss or duplication in the pipeline."
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "In the data testing pyramid, which tests form the base (most numerous)?",
            "options": ["Production monitors", "Integration tests", "Unit tests for individual transform functions", "Manual spot checks"],
            "correct_answer": "Unit tests for individual transform functions",
            "explanation": "Like software testing, unit tests are the foundation — fast, numerous, testing individual functions (parsing, cleaning, aggregation). Integration tests are fewer, and production monitors are fewest but catch unknown issues."
        },
    ]
}


# ============================================================
# SEED FUNCTION
# ============================================================

def _seed_module(mod, lessons, projects, quiz_data):
    for l in lessons:
        db.session.add(Lesson(module_id=mod.id, **l))
    for p in projects:
        db.session.add(Project(module_id=mod.id, **p))
    quiz = Quiz(module_id=mod.id, order=quiz_data["order"], title=quiz_data["title"],
                slug=quiz_data["slug"], xp=quiz_data["xp"])
    db.session.add(quiz)
    db.session.flush()
    for q in quiz_data["questions"]:
        db.session.add(QuizQuestion(
            quiz_id=quiz.id, order=q["order"], question_text=q["question_text"],
            question_type=q["question_type"], options=json.dumps(q["options"]),
            correct_answer=q["correct_answer"], explanation=q["explanation"],
        ))


def seed():
    with app.app_context():
        if Lesson.query.filter_by(slug="python-generators").first():
            print("Modules 2/3/4/6 content already seeded.")
            return

        mod2 = Module.query.filter_by(number=2).first()
        mod3 = Module.query.filter_by(number=3).first()
        mod4 = Module.query.filter_by(number=4).first()
        mod6 = Module.query.filter_by(number=6).first()

        if not all([mod2, mod3, mod4, mod6]):
            print("Error: Modules 2, 3, 4, 6 must exist. Run seed_data.py first.")
            return

        _seed_module(mod2, LESSONS_MOD2, PROJECTS_MOD2, QUIZ_MOD2)
        _seed_module(mod3, LESSONS_MOD3, PROJECTS_MOD3, QUIZ_MOD3)
        _seed_module(mod4, LESSONS_MOD4, PROJECTS_MOD4, QUIZ_MOD4)
        _seed_module(mod6, LESSONS_MOD6, PROJECTS_MOD6, QUIZ_MOD6)

        db.session.commit()
        print("Modules 2, 3, 4, 6 content seeded successfully!")
        print(f"  Module 2: {len(LESSONS_MOD2)} lessons, {len(PROJECTS_MOD2)} projects, 1 quiz")
        print(f"  Module 3: {len(LESSONS_MOD3)} lessons, {len(PROJECTS_MOD3)} projects, 1 quiz")
        print(f"  Module 4: {len(LESSONS_MOD4)} lessons, {len(PROJECTS_MOD4)} projects, 1 quiz")
        print(f"  Module 6: {len(LESSONS_MOD6)} lessons, {len(PROJECTS_MOD6)} projects, 1 quiz")


if __name__ == "__main__":
    seed()
