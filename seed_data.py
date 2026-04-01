"""Populate the database with curriculum content."""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models.database import db, Module, Lesson, Project, Quiz, QuizQuestion

app = create_app()

MODULES = [
    {"number": 1, "module_type": "de", "title": "SQL Foundations", "icon": "🗄️",
     "description": "Window functions, CTEs, subqueries, and query optimization with DuckDB"},
    {"number": 2, "module_type": "de", "title": "Python for Data Engineering", "icon": "🐍",
     "description": "Generators, classes, decorators, and memory-efficient data processing"},
    {"number": 3, "module_type": "de", "title": "ETL/ELT Fundamentals", "icon": "🔄",
     "description": "Build extraction pipelines, handle dirty data, incremental loads"},
    {"number": 4, "module_type": "de", "title": "Data Modeling & Warehousing", "icon": "🏗️",
     "description": "Star schemas, slowly changing dimensions, data marts with DuckDB"},
    {"number": 5, "module_type": "de", "title": "Data Pipelines & Orchestration", "icon": "⚙️",
     "description": "Dependencies, retries, DAG scheduling, pipeline patterns"},
    {"number": 6, "module_type": "de", "title": "Data Quality & Testing", "icon": "✅",
     "description": "Quality frameworks, data contracts, reconciliation, anomaly detection"},
    {"number": 7, "module_type": "de", "title": "Cloud Concepts & Production", "icon": "☁️",
     "description": "End-to-end pipelines, streaming patterns, deployment strategies"},
]

# --- Module 1 Lessons ---

LESSON_1_1 = """
## Why SQL Still Matters in Data Engineering

SQL is the **lingua franca** of data. Every data warehouse, every analytics tool, and most data pipelines use SQL at their core. As a data engineer, you'll write SQL daily.

### What You'll Learn in This Module

- **Window functions** -- perform calculations across sets of rows without collapsing them
- **CTEs** (Common Table Expressions) -- break complex queries into readable steps
- **Subqueries** -- nest queries for powerful filtering and transformations
- **Query optimization** -- write queries that perform well at scale

### DuckDB: Your SQL Sandbox

We use **DuckDB** as our SQL engine. It's an in-process analytical database that supports:

- Full SQL with window functions, CTEs, and advanced analytics
- Direct querying of CSV and Parquet files
- Columnar storage optimized for analytical queries

Think of it as "SQLite for analytics" -- perfect for learning and prototyping.

### The Sales Dataset

Throughout this module, you'll work with a `sales` table containing 25 orders:

| Column | Type | Description |
|--------|------|-------------|
| order_id | INTEGER | Unique order identifier |
| customer_id | VARCHAR | Customer identifier (C001-C010) |
| product | VARCHAR | Product name |
| category | VARCHAR | Product category |
| amount | DECIMAL | Price per unit |
| quantity | INTEGER | Units ordered |
| order_date | DATE | When the order was placed |
| region | VARCHAR | Sales region (North/South/East/West) |

Try writing `SELECT * FROM sales LIMIT 5;` in the project editor to explore the data!
"""

LESSON_1_2 = """
## Window Functions: The Power Tool of SQL

Window functions let you perform calculations **across a set of rows** related to the current row, without collapsing rows like `GROUP BY` does.

### Syntax

```sql
function_name() OVER (
    PARTITION BY column    -- optional: groups rows
    ORDER BY column        -- optional: orders within groups
    ROWS/RANGE frame       -- optional: defines the window frame
)
```

### Key Window Functions

**Ranking functions:**
- `ROW_NUMBER()` -- assigns 1, 2, 3... (no ties)
- `RANK()` -- assigns 1, 2, 2, 4... (gaps after ties)
- `DENSE_RANK()` -- assigns 1, 2, 2, 3... (no gaps)

**Aggregate functions as windows:**
- `SUM() OVER (...)` -- running or partitioned sums
- `AVG() OVER (...)` -- running or partitioned averages
- `COUNT() OVER (...)` -- running or partitioned counts

**Offset functions:**
- `LAG(column, n)` -- value from n rows before
- `LEAD(column, n)` -- value from n rows after
- `FIRST_VALUE(column)` -- first value in the window
- `LAST_VALUE(column)` -- last value in the window

### Example: Ranking Products by Sales

```sql
SELECT
    product,
    amount,
    ROW_NUMBER() OVER (ORDER BY amount DESC) as rank
FROM sales;
```

This ranks every row by amount -- the highest-priced product gets rank 1.

### Example: Running Total

```sql
SELECT
    order_date,
    amount,
    SUM(amount) OVER (ORDER BY order_date) as running_total
FROM sales;
```

Each row shows the cumulative sum of all amounts up to that date.

### PARTITION BY: Windows Within Groups

```sql
SELECT
    region,
    product,
    amount,
    RANK() OVER (PARTITION BY region ORDER BY amount DESC) as region_rank
FROM sales;
```

This ranks products **within each region** separately. The top product in North gets rank 1, the top in South gets rank 1, etc.
"""

LESSON_1_3 = """
## Common Table Expressions (CTEs)

CTEs let you define **named temporary result sets** that you can reference in your main query. They make complex queries readable and maintainable.

### Syntax

```sql
WITH cte_name AS (
    SELECT ...
)
SELECT * FROM cte_name;
```

### Why CTEs Beat Subqueries

Consider finding customers whose total spending is above average:

**Without CTEs (nested subqueries):**
```sql
SELECT customer_id, total
FROM (
    SELECT customer_id, SUM(amount * quantity) as total
    FROM sales GROUP BY customer_id
) sub
WHERE total > (
    SELECT AVG(total) FROM (
        SELECT SUM(amount * quantity) as total
        FROM sales GROUP BY customer_id
    ) sub2
);
```

**With CTEs (clean and readable):**
```sql
WITH customer_totals AS (
    SELECT customer_id, SUM(amount * quantity) as total
    FROM sales
    GROUP BY customer_id
),
avg_total AS (
    SELECT AVG(total) as avg_spend FROM customer_totals
)
SELECT ct.customer_id, ct.total
FROM customer_totals ct, avg_total at
WHERE ct.total > at.avg_spend;
```

### Chaining CTEs

You can define multiple CTEs and each one can reference the ones defined before it:

```sql
WITH
step1 AS (SELECT ... FROM sales),
step2 AS (SELECT ... FROM step1),
step3 AS (SELECT ... FROM step2)
SELECT * FROM step3;
```

This is like building a pipeline in SQL -- each step transforms the data for the next.

### Recursive CTEs

DuckDB supports recursive CTEs for hierarchical data:

```sql
WITH RECURSIVE numbers AS (
    SELECT 1 as n
    UNION ALL
    SELECT n + 1 FROM numbers WHERE n < 10
)
SELECT * FROM numbers;
```

This generates numbers 1 through 10. Recursive CTEs are powerful for tree structures, graph traversal, and generating series.
"""

LESSON_1_4 = """
## Query Optimization Basics

Writing correct SQL is step one. Writing **fast** SQL is step two. Here are patterns that matter at scale.

### 1. Filter Early, Join Late

```sql
-- Bad: Join everything, then filter
SELECT s.*, c.name
FROM sales s
JOIN customers c ON s.customer_id = c.id
WHERE s.order_date > '2024-01-15';

-- Better: Filter first, then join
WITH recent_sales AS (
    SELECT * FROM sales WHERE order_date > '2024-01-15'
)
SELECT rs.*, c.name
FROM recent_sales rs
JOIN customers c ON rs.customer_id = c.id;
```

### 2. Avoid SELECT *

Only select columns you actually need. This reduces I/O and memory:

```sql
-- Bad
SELECT * FROM sales;

-- Better
SELECT order_id, product, amount FROM sales;
```

### 3. Use Appropriate Aggregation

```sql
-- Bad: COUNT(*) when you just need existence
SELECT customer_id FROM sales
GROUP BY customer_id HAVING COUNT(*) > 0;

-- Better: EXISTS or DISTINCT
SELECT DISTINCT customer_id FROM sales;
```

### 4. Understanding EXPLAIN

Use `EXPLAIN` to see how the database executes your query:

```sql
EXPLAIN SELECT * FROM sales WHERE region = 'North';
```

DuckDB will show you the query plan -- which operations it performs and in what order.

### Key Takeaways

- **Filter early** to reduce data volume before complex operations
- **Select only needed columns** to minimize data movement
- **Use CTEs** to make optimization visible and testable
- **Profile with EXPLAIN** when queries are slow
"""

LESSONS_MOD1 = [
    {"order": 1, "title": "Introduction to SQL for Data Engineering", "slug": "sql-intro", "content_markdown": LESSON_1_1, "xp": 10},
    {"order": 2, "title": "Window Functions Deep Dive", "slug": "sql-window-functions", "content_markdown": LESSON_1_2, "xp": 15},
    {"order": 3, "title": "CTEs: Building Query Pipelines", "slug": "sql-ctes", "content_markdown": LESSON_1_3, "xp": 15},
    {"order": 4, "title": "Query Optimization Basics", "slug": "sql-optimization", "content_markdown": LESSON_1_4, "xp": 10},
]

PROJECTS_MOD1 = [
    {
        "order": 1,
        "title": "Sales Ranking with Window Functions",
        "slug": "sales-ranking",
        "language": "sql",
        "instructions": """<h3>Sales Ranking Challenge</h3>
<p>Using the <code>sales</code> table, write a query that shows each product with:</p>
<ol>
<li>The <strong>product</strong> name</li>
<li>The <strong>total revenue</strong> (amount &times; quantity) for that product</li>
<li>The <strong>rank</strong> of each product by total revenue (highest first)</li>
</ol>
<p>Use <code>SUM()</code> with <code>GROUP BY</code> for the total, then <code>RANK()</code> window function for ranking.</p>
<p><strong>Expected columns:</strong> product, total_revenue, revenue_rank</p>
<p><strong>Order by:</strong> revenue_rank ascending</p>""",
        "starter_code": "-- Rank products by total revenue\n-- Hint: First aggregate, then rank\nSELECT\n    product,\n    -- calculate total_revenue\n    -- calculate revenue_rank\nFROM sales\nGROUP BY product\nORDER BY revenue_rank;\n",
        "solution_code": "SELECT\n    product,\n    SUM(amount * quantity) as total_revenue,\n    RANK() OVER (ORDER BY SUM(amount * quantity) DESC) as revenue_rank\nFROM sales\nGROUP BY product\nORDER BY revenue_rank;",
        "dataset_file": "sales.csv",
        "expected_output": "product\ttotal_revenue\trevenue_rank\nLaptop\t4800.0\t1\nDesk Chair\t1350.0\t2\nMonitor\t1050.0\t3\nDesk\t1200.0\t4\nTablet\t1500.0\t5\nHeadphones\t425.0\t6\nPrinter\t600.0\t7\nBookshelf\t200.0\t8\nLamp\t240.0\t9\nKeyboard\t225.0\t10\nMouse\t75.0\t11\nWebcam\t60.0\t12",
        "test_query": None,
        "hints": json.dumps([
            "Use SUM(amount * quantity) to calculate total revenue per product",
            "RANK() OVER (ORDER BY ... DESC) will rank from highest to lowest",
            "You need GROUP BY product since you're aggregating, and the window function operates on the grouped result"
        ]),
        "xp": 25,
    },
    {
        "order": 2,
        "title": "Customer Analysis with CTEs",
        "slug": "customer-cte-analysis",
        "language": "sql",
        "instructions": """<h3>Customer Spending Analysis</h3>
<p>Using CTEs, build a query that identifies <strong>high-value customers</strong>:</p>
<ol>
<li>First CTE (<code>customer_totals</code>): Calculate each customer's total spending (amount &times; quantity)</li>
<li>Second CTE (<code>spending_stats</code>): Calculate the average customer spending</li>
<li>Final query: Show customers whose spending is <strong>above average</strong></li>
</ol>
<p><strong>Expected columns:</strong> customer_id, total_spending</p>
<p><strong>Order by:</strong> total_spending DESC</p>""",
        "starter_code": "-- Find high-value customers using CTEs\nWITH customer_totals AS (\n    -- Step 1: total spending per customer\n    SELECT\n        customer_id,\n        SUM(amount * quantity) as total_spending\n    FROM sales\n    GROUP BY customer_id\n),\nspending_stats AS (\n    -- Step 2: average spending\n    SELECT AVG(total_spending) as avg_spending\n    FROM customer_totals\n)\n-- Step 3: filter above average\nSELECT\n    ct.customer_id,\n    ct.total_spending\nFROM customer_totals ct, spending_stats ss\nWHERE ct.total_spending > ss.avg_spending\nORDER BY ct.total_spending DESC;\n",
        "solution_code": "WITH customer_totals AS (\n    SELECT\n        customer_id,\n        SUM(amount * quantity) as total_spending\n    FROM sales\n    GROUP BY customer_id\n),\nspending_stats AS (\n    SELECT AVG(total_spending) as avg_spending\n    FROM customer_totals\n)\nSELECT\n    ct.customer_id,\n    ct.total_spending\nFROM customer_totals ct, spending_stats ss\nWHERE ct.total_spending > ss.avg_spending\nORDER BY ct.total_spending DESC;",
        "dataset_file": "sales.csv",
        "expected_output": "customer_id\ttotal_spending\nC001\t2425.0\nC004\t1205.0\nC003\t1425.0\nC005\t1500.0",
        "test_query": None,
        "hints": json.dumps([
            "The first CTE just needs SUM(amount * quantity) grouped by customer_id",
            "The second CTE calculates AVG(total_spending) from the first CTE",
            "The final SELECT joins both CTEs and filters with WHERE total_spending > avg_spending"
        ]),
        "xp": 30,
    },
    {
        "order": 3,
        "title": "Regional Sales Dashboard Query",
        "slug": "regional-dashboard",
        "language": "sql",
        "instructions": """<h3>Regional Sales Dashboard</h3>
<p>Build a comprehensive query for a regional sales dashboard that shows for <strong>each region</strong>:</p>
<ol>
<li><code>region</code> -- the region name</li>
<li><code>total_orders</code> -- count of orders</li>
<li><code>total_revenue</code> -- sum of (amount &times; quantity)</li>
<li><code>avg_order_value</code> -- average of (amount &times; quantity), rounded to 2 decimal places</li>
<li><code>top_product</code> -- the best-selling product by revenue in that region</li>
</ol>
<p>Use a CTE to first calculate per-region-product revenue, then aggregate.</p>
<p><strong>Order by:</strong> total_revenue DESC</p>""",
        "starter_code": "-- Regional sales dashboard\n-- Your query here\n",
        "solution_code": "WITH region_product AS (\n    SELECT\n        region,\n        product,\n        SUM(amount * quantity) as product_revenue\n    FROM sales\n    GROUP BY region, product\n),\ntop_products AS (\n    SELECT\n        region,\n        product as top_product,\n        ROW_NUMBER() OVER (PARTITION BY region ORDER BY product_revenue DESC) as rn\n    FROM region_product\n)\nSELECT\n    s.region,\n    COUNT(*) as total_orders,\n    SUM(s.amount * s.quantity) as total_revenue,\n    ROUND(AVG(s.amount * s.quantity), 2) as avg_order_value,\n    tp.top_product\nFROM sales s\nJOIN top_products tp ON s.region = tp.region AND tp.rn = 1\nGROUP BY s.region, tp.top_product\nORDER BY total_revenue DESC;",
        "dataset_file": "sales.csv",
        "hints": json.dumps([
            "Start with a CTE that calculates revenue per region per product",
            "Use ROW_NUMBER() OVER (PARTITION BY region ORDER BY revenue DESC) to find the top product per region",
            "Join the top product back to the main aggregation query",
            "ROUND(value, 2) rounds to 2 decimal places"
        ]),
        "xp": 35,
    },
]

QUIZ_MOD1 = {
    "order": 1,
    "title": "SQL Foundations Quiz",
    "slug": "sql-foundations-quiz",
    "xp": 20,
    "questions": [
        {
            "order": 1,
            "question_text": "What is the difference between ROW_NUMBER() and RANK()?",
            "question_type": "multiple_choice",
            "options": [
                "ROW_NUMBER() handles NULLs, RANK() doesn't",
                "ROW_NUMBER() assigns unique sequential numbers; RANK() can have gaps after ties",
                "ROW_NUMBER() is faster than RANK()",
                "There is no difference"
            ],
            "correct_answer": "ROW_NUMBER() assigns unique sequential numbers; RANK() can have gaps after ties",
            "explanation": "ROW_NUMBER() always assigns 1, 2, 3, 4... with no ties. RANK() gives tied rows the same rank and then skips: 1, 2, 2, 4..."
        },
        {
            "order": 2,
            "question_text": "What does PARTITION BY do in a window function?",
            "question_type": "multiple_choice",
            "options": [
                "It physically splits the table into separate tables",
                "It divides rows into groups for the window calculation, like GROUP BY but without collapsing rows",
                "It filters out rows that don't match the partition",
                "It creates a new column for each partition"
            ],
            "correct_answer": "It divides rows into groups for the window calculation, like GROUP BY but without collapsing rows",
            "explanation": "PARTITION BY creates groups within the window function. The calculation resets for each partition, but unlike GROUP BY, all original rows are preserved."
        },
        {
            "order": 3,
            "question_text": "Which is the correct CTE syntax?",
            "question_type": "multiple_choice",
            "options": [
                "CTE my_cte AS (SELECT ...)",
                "WITH my_cte AS (SELECT ...) SELECT * FROM my_cte",
                "SELECT WITH my_cte AS (...)",
                "CREATE CTE my_cte AS (SELECT ...)"
            ],
            "correct_answer": "WITH my_cte AS (SELECT ...) SELECT * FROM my_cte",
            "explanation": "CTEs start with the WITH keyword, followed by the CTE name, AS, and the query in parentheses. The main SELECT comes after."
        },
        {
            "order": 4,
            "question_text": "What does LAG(amount, 1) OVER (ORDER BY order_date) return?",
            "question_type": "multiple_choice",
            "options": [
                "The amount from the next row",
                "The amount from the previous row based on order_date ordering",
                "The sum of the current and previous amount",
                "The difference between current and previous amount"
            ],
            "correct_answer": "The amount from the previous row based on order_date ordering",
            "explanation": "LAG(column, n) looks back n rows in the specified order. LAG(amount, 1) gets the amount from 1 row before the current row."
        },
        {
            "order": 5,
            "question_text": "Why is 'Filter Early, Join Late' a good optimization practice?",
            "question_type": "multiple_choice",
            "options": [
                "It makes queries easier to read",
                "It reduces the number of rows processed in expensive join operations",
                "It prevents NULL values",
                "It's required by the SQL standard"
            ],
            "correct_answer": "It reduces the number of rows processed in expensive join operations",
            "explanation": "By filtering data before joining, you reduce the number of rows that need to be compared in the join, which significantly improves performance on large datasets."
        },
    ]
}


def seed():
    with app.app_context():
        # Check if already seeded
        if Module.query.first():
            print("Database already seeded. To re-seed, delete instance/app.db and run again.")
            return

        # Create modules
        for m in MODULES:
            mod = Module(**m)
            db.session.add(mod)
        db.session.flush()

        mod1 = Module.query.filter_by(number=1).first()

        # Add Module 1 lessons
        for l in LESSONS_MOD1:
            lesson = Lesson(module_id=mod1.id, **l)
            db.session.add(lesson)

        # Add Module 1 projects
        for p in PROJECTS_MOD1:
            project = Project(module_id=mod1.id, **p)
            db.session.add(project)

        # Add Module 1 quiz
        quiz = Quiz(
            module_id=mod1.id,
            order=QUIZ_MOD1["order"],
            title=QUIZ_MOD1["title"],
            slug=QUIZ_MOD1["slug"],
            xp=QUIZ_MOD1["xp"],
        )
        db.session.add(quiz)
        db.session.flush()

        for q in QUIZ_MOD1["questions"]:
            question = QuizQuestion(
                quiz_id=quiz.id,
                order=q["order"],
                question_text=q["question_text"],
                question_type=q["question_type"],
                options=json.dumps(q["options"]),
                correct_answer=q["correct_answer"],
                explanation=q["explanation"],
            )
            db.session.add(question)

        db.session.commit()
        print("Database seeded successfully!")
        print(f"  - {len(MODULES)} modules")
        print(f"  - {len(LESSONS_MOD1)} lessons (Module 1)")
        print(f"  - {len(PROJECTS_MOD1)} projects (Module 1)")
        print(f"  - 1 quiz with {len(QUIZ_MOD1['questions'])} questions (Module 1)")


if __name__ == "__main__":
    seed()
