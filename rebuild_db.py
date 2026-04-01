"""Rebuild database from scratch: seeds all DE content, then applies skills summaries."""
import json
import sys
import os
import subprocess

sys.path.insert(0, os.path.dirname(__file__))

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "app.db")

# Delete existing DB
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
    print("Deleted old database.")

# Run all seed scripts in order
scripts = ["seed_data.py", "seed_kafka_spark.py", "seed_modules_2_3_4_6.py", "seed_ds_modules.py", "seed_de_extras.py"]
for script in scripts:
    path = os.path.join(os.path.dirname(__file__), script)
    result = subprocess.run([sys.executable, path], capture_output=True, text=True)
    print(result.stdout.strip())
    if result.returncode != 0:
        print(f"ERROR in {script}: {result.stderr}")
        sys.exit(1)

# Now apply skills summaries to all projects
from app import create_app
from models.database import db, Project

app = create_app()

SKILLS = {
    # Module 1: SQL Foundations
    "sales-ranking": [
        "Using SUM() with GROUP BY for revenue aggregation",
        "Applying RANK() window function to order results",
        "Combining aggregation with window functions in one query",
    ],
    "customer-cte-analysis": [
        "Writing multi-step CTEs (Common Table Expressions)",
        "Calculating per-customer aggregations",
        "Filtering with subquery-derived thresholds (above-average analysis)",
    ],
    "regional-dashboard": [
        "Building multi-metric dashboard queries",
        "Using ROW_NUMBER() with PARTITION BY to find top-N per group",
        "Combining CTEs, joins, and aggregation in complex analytical queries",
    ],
    # Module 2: Python for DE
    "generator-pipeline": [
        "Building memory-efficient data pipelines with Python generators",
        "Chaining generator functions for multi-step data transformation",
        "Aggregating streamed data with constant memory usage",
    ],
    "retry-decorator": [
        "Writing Python decorators with parameters",
        "Implementing retry logic for fault-tolerant API calls",
        "Using functools.wraps to preserve function metadata",
    ],
    # Module 3: ETL/ELT
    "api-data-ingester": [
        "Implementing paginated API fetching with error handling",
        "Building incremental ingestion with checkpoint-based state tracking",
        "Designing fault-tolerant data collection with automatic retry on failure",
    ],
    "clean-dirty-data": [
        "Normalizing inconsistent text casing in raw data",
        "Handling missing values with sensible defaults",
        "Deduplicating records by primary key",
        "Converting invalid values (negatives) to valid ranges",
    ],
    "incremental-loader": [
        "Implementing watermark-based incremental loading",
        "Building idempotent load operations that skip already-processed data",
        "Designing extract-load pipelines that scale with data growth",
    ],
    # Module 4: Data Modeling
    "build-star-schema": [
        "Designing fact and dimension tables from raw transactional data",
        "Creating surrogate keys with ROW_NUMBER()",
        "Joining dimension tables for human-readable analytical queries",
        "Understanding the star schema pattern used in data warehouses",
    ],
    "generate-date-dim": [
        "Generating date dimension tables with generate_series()",
        "Pre-computing date attributes (month name, is_weekend, quarter)",
        "Joining date dimensions for cleaner time-based analytics",
    ],
    # Module 5: Kafka & Spark
    "kafka-event-simulator": [
        "Implementing key-based message partitioning with consistent hashing",
        "Building topic/partition data structures for event streaming",
        "Understanding Kafka's message anatomy: key, value, offset, timestamp",
    ],
    "consumer-group-sim": [
        "Implementing round-robin partition assignment across consumers",
        "Tracking consumer offsets for exactly-once processing",
        "Understanding consumer group rebalancing mechanics",
    ],
    "spark-dataframe-sim": [
        "Writing Spark-style analytical pipelines in SQL",
        "Calculating moving averages with window frames (ROWS BETWEEN)",
        "Using CASE expressions for conditional trend classification",
    ],
    # Module 5 extras: DAG Orchestration
    "dag-scheduler": [
        "Implementing topological sort (Kahn's algorithm) for dependency resolution",
        "Building retry logic with exponential backoff for fault-tolerant task execution",
        "Designing a DAG execution engine that skips tasks with failed dependencies",
    ],
    # Module 6: Data Quality
    "quality-framework": [
        "Building reusable data quality check frameworks in Python",
        "Implementing not-null, uniqueness, range, and count validations",
        "Classifying check severity (error vs warning) for pipeline gating",
    ],
    "sql-anomaly-detection": [
        "Computing z-scores for statistical anomaly detection",
        "Using CTEs to layer statistical calculations (mean, stddev, scoring)",
        "Flagging outliers using standard deviation thresholds",
    ],
    # Module 6 extras: Data Validation
    "schema-validator": [
        "Building schema validation with column presence, type, and constraint checks",
        "Implementing uniqueness tracking across records for duplicate detection",
        "Designing validation report generation with per-record error tracking",
    ],
    # Module 7: Production
    "stream-processing-pipeline": [
        "Implementing lazy evaluation (transformations vs actions) like Spark",
        "Building windowed aggregation over time-series event streams",
        "Chaining filter, map, and aggregate transformations in a pipeline",
    ],
    "data-quality-pipeline": [
        "Writing SQL-based data quality reports with UNION ALL",
        "Implementing completeness, validity, and uniqueness checks in SQL",
        "Building production-ready quality gates for pipeline output",
    ],
}

with app.app_context():
    for slug, skills in SKILLS.items():
        project = Project.query.filter_by(slug=slug).first()
        if project:
            project.skills_summary = json.dumps(skills)
    db.session.commit()
    print(f"\nApplied skills summaries to {len(SKILLS)} DE projects.")
    # DS projects already have skills_summary set inline in seed_ds_modules.py
    ds_count = Project.query.join(Project.module).filter(
        db.text("modules.module_type = 'ds'")
    ).count()
    print(f"DS projects with inline skills: {ds_count}")
    print("Full rebuild complete!")
