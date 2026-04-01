"""Seed all 7 Data Science modules with lessons, projects, and quizzes."""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models.database import db, Module, Lesson, Project, Quiz, QuizQuestion

app = create_app()

DS_MODULES = [
    {"number": 1, "module_type": "ds", "title": "Statistics & Exploratory Analysis", "icon": "📊",
     "description": "Descriptive statistics, distributions, and exploratory data analysis"},
    {"number": 2, "module_type": "ds", "title": "Probability & Inference", "icon": "🎲",
     "description": "Probability fundamentals, conditional probability, and hypothesis testing"},
    {"number": 3, "module_type": "ds", "title": "Data Analysis with SQL", "icon": "🔍",
     "description": "Cohort analysis, funnel metrics, and retention analysis with SQL"},
    {"number": 4, "module_type": "ds", "title": "Linear Models", "icon": "📈",
     "description": "Linear regression from scratch, gradient descent, and model evaluation"},
    {"number": 5, "module_type": "ds", "title": "Classification", "icon": "🏷️",
     "description": "k-NN and logistic regression from scratch for binary classification"},
    {"number": 6, "module_type": "ds", "title": "Model Evaluation & Selection", "icon": "⚖️",
     "description": "Confusion matrices, precision/recall/F1, and cross-validation"},
    {"number": 7, "module_type": "ds", "title": "End-to-End Data Science", "icon": "🚀",
     "description": "Full DS workflow: question to data to model to insight"},
]

# ============================================================
# DS MODULE 1: Statistics & Exploratory Analysis
# ============================================================

LESSONS_DS1 = [
    {
        "order": 1, "title": "Descriptive Statistics", "slug": "ds-descriptive-stats", "xp": 15,
        "content_markdown": """
## Descriptive Statistics: Summarizing Data

Before building any model, you need to **understand your data**. Descriptive statistics give you a numerical summary of what the data looks like.

### Measures of Central Tendency

- **Mean**: The arithmetic average. `mean = sum(values) / n`. Sensitive to outliers.
- **Median**: The middle value when sorted. Robust to outliers. For even n, average the two middle values.
- **Mode**: The most frequent value. Useful for categorical data.

### Measures of Spread

- **Range**: `max - min`. Simple but sensitive to outliers.
- **Variance**: Average of squared deviations from the mean: `var = sum((xi - mean)^2) / n`
- **Standard Deviation**: `std = sqrt(variance)`. Same units as the data.
- **IQR** (Interquartile Range): `Q3 - Q1`. The range of the middle 50%.

### Why Standard Deviation Matters

If a dataset has mean=100 and std=5, most values fall between 85-115. If std=50, values are much more spread out. The **empirical rule** says ~68% of data falls within 1 std, ~95% within 2 stds.

### Computing in Python (from scratch)

```python
values = [10, 20, 30, 40, 50]
n = len(values)
mean = sum(values) / n
variance = sum((x - mean) ** 2 for x in values) / n
std_dev = variance ** 0.5
```
"""
    },
    {
        "order": 2, "title": "Distributions and Shape", "slug": "ds-distributions", "xp": 15,
        "content_markdown": """
## Understanding Data Distributions

A **distribution** describes how values are spread across a range. Understanding the shape of your data is critical before choosing analysis methods.

### Normal Distribution (Bell Curve)

Many natural phenomena follow a normal distribution: symmetric, bell-shaped, centered on the mean. Properties:
- Mean = Median = Mode
- 68% of data within 1 standard deviation
- 95% within 2 standard deviations
- 99.7% within 3 standard deviations

### Skewness

- **Right-skewed** (positive): Long tail to the right. Mean > Median. Example: income distribution.
- **Left-skewed** (negative): Long tail to the left. Mean < Median. Example: exam scores (most score high).
- **Symmetric**: Mean ≈ Median. Example: heights.

### Detecting Skew

```python
# Simple skewness check
if mean > median:
    print("Right-skewed")
elif mean < median:
    print("Left-skewed")
else:
    print("Approximately symmetric")
```

### Outliers

Values far from the center. Common detection methods:
- **Z-score**: If `|value - mean| / std > 3`, it's an outlier
- **IQR method**: If value < Q1 - 1.5*IQR or value > Q3 + 1.5*IQR

Outliers can dramatically affect mean and standard deviation but not median and IQR. Always check for outliers before modeling.
"""
    },
    {
        "order": 3, "title": "Exploratory Data Analysis Workflow", "slug": "ds-eda-workflow", "xp": 15,
        "content_markdown": """
## The EDA Workflow

Exploratory Data Analysis (EDA) is the process of examining data before formal modeling. It helps you find patterns, spot anomalies, and form hypotheses.

### Step 1: Data Overview

First, understand the shape and types of your data:
- How many rows and columns?
- What are the column types (numeric, categorical)?
- Are there missing values?

### Step 2: Univariate Analysis

Examine each variable individually:
- **Numeric**: mean, median, std, min, max, distribution shape
- **Categorical**: unique values, frequency counts, most common value

### Step 3: Bivariate Analysis

Look at relationships between pairs of variables:
- **Numeric vs Numeric**: correlation coefficient. Values near +1 or -1 indicate strong linear relationships.
- **Numeric vs Categorical**: compare means/medians across groups
- **Categorical vs Categorical**: cross-tabulation / contingency tables

### Correlation

The Pearson correlation coefficient measures linear relationship strength:

```
r = sum((xi - mean_x)(yi - mean_y)) / sqrt(sum((xi - mean_x)^2) * sum((yi - mean_y)^2))
```

- r = +1: perfect positive linear relationship
- r = -1: perfect negative linear relationship
- r = 0: no linear relationship (but could have non-linear!)

### Step 4: Formulate Hypotheses

Based on what you observe, form testable hypotheses for further analysis.
"""
    },
    {
        "order": 4, "title": "Working with Groups and Aggregations", "slug": "ds-groups-aggregations", "xp": 15,
        "content_markdown": """
## Group-Based Analysis

Real datasets often contain categories (neighborhoods, contract types, product lines). Comparing statistics across groups reveals patterns that overall averages hide.

### Split-Apply-Combine

The fundamental pattern:
1. **Split** data into groups based on a categorical variable
2. **Apply** a function (mean, count, sum) to each group
3. **Combine** results into a summary

### Example: Housing by Neighborhood

```python
# Group homes by neighborhood, compute average price
groups = {}
for home in data:
    nbhd = home['neighborhood']
    if nbhd not in groups:
        groups[nbhd] = []
    groups[nbhd].append(home['price'])

for nbhd, prices in sorted(groups.items()):
    avg = sum(prices) / len(prices)
    print(f"{nbhd}: ${avg:,.0f} (n={len(prices)})")
```

### SQL Equivalent

```sql
SELECT neighborhood,
       COUNT(*) as count,
       ROUND(AVG(price), 0) as avg_price,
       MIN(price) as min_price,
       MAX(price) as max_price
FROM housing
GROUP BY neighborhood
ORDER BY avg_price DESC;
```

### Key Insight

Always report the **count** alongside the average. An average of $500,000 from 1 house is very different from an average of $500,000 from 100 houses. Small groups produce unreliable statistics.
"""
    },
]

PROJECTS_DS1 = [
    {
        "order": 1, "title": "Housing Descriptive Statistics", "slug": "ds-housing-stats",
        "language": "sql",
        "instructions": """<h3>Compute Housing Statistics with SQL</h3>
<p>Using the <code>housing</code> table, write a query that calculates:</p>
<ol>
<li><strong>count</strong> of houses</li>
<li><strong>avg_price</strong> rounded to 0 decimals</li>
<li><strong>min_price</strong> and <strong>max_price</strong></li>
<li><strong>avg_sqft</strong> rounded to 0 decimals</li>
<li><strong>avg_age</strong> rounded to 1 decimal</li>
</ol>
<p>Return a single row with these 6 columns in this exact order.</p>""",
        "starter_code": "-- Calculate descriptive statistics for the housing dataset\nSELECT\n    -- count of houses\n    -- average price (rounded to 0)\n    -- min and max price\n    -- average sqft (rounded to 0)\n    -- average age (rounded to 1)\nFROM housing;",
        "solution_code": "SELECT\n    COUNT(*) as count,\n    ROUND(AVG(price), 0) as avg_price,\n    MIN(price) as min_price,\n    MAX(price) as max_price,\n    ROUND(AVG(sqft), 0) as avg_sqft,\n    ROUND(AVG(age_years), 1) as avg_age\nFROM housing;",
        "dataset_file": "housing.csv",
        "expected_output": "count\tavg_price\tmin_price\tmax_price\tavg_sqft\tavg_age\n25\t317200.0\t125000\t620000\t1782.0\t20.5",
        "test_query": None,
        "hints": json.dumps([
            "Use COUNT(*) for the count, AVG() for averages, MIN() and MAX() for range",
            "ROUND(AVG(price), 0) rounds to zero decimal places",
            "All functions go in a single SELECT with no GROUP BY (one row for the whole table)"
        ]),
        "skills_summary": json.dumps([
            "Computing descriptive statistics with SQL aggregate functions",
            "Using COUNT, AVG, MIN, MAX for data summarization",
            "Rounding results for clean presentation"
        ]),
        "xp": 25,
    },
    {
        "order": 2, "title": "Neighborhood Comparison", "slug": "ds-neighborhood-compare",
        "language": "sql",
        "instructions": """<h3>Compare Neighborhoods</h3>
<p>Write a query that shows statistics <strong>per neighborhood</strong>:</p>
<ol>
<li><strong>neighborhood</strong> name</li>
<li><strong>num_houses</strong> count</li>
<li><strong>avg_price</strong> rounded to 0</li>
<li><strong>avg_sqft</strong> rounded to 0</li>
<li><strong>price_range</strong> = max_price - min_price</li>
</ol>
<p><strong>Order by</strong> avg_price descending.</p>""",
        "starter_code": "-- Compare neighborhoods by price and size\nSELECT\n    neighborhood,\n    -- count of houses\n    -- average price rounded to 0\n    -- average sqft rounded to 0\n    -- price range (max - min)\nFROM housing\nGROUP BY neighborhood\nORDER BY avg_price DESC;",
        "solution_code": "SELECT\n    neighborhood,\n    COUNT(*) as num_houses,\n    ROUND(AVG(price), 0) as avg_price,\n    ROUND(AVG(sqft), 0) as avg_sqft,\n    MAX(price) - MIN(price) as price_range\nFROM housing\nGROUP BY neighborhood\nORDER BY avg_price DESC;",
        "dataset_file": "housing.csv",
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "GROUP BY neighborhood to get per-neighborhood stats",
            "Use COUNT(*) as num_houses for the count in each group",
            "Price range is MAX(price) - MIN(price)"
        ]),
        "skills_summary": json.dumps([
            "Using GROUP BY for segmented analysis",
            "Comparing distributions across categorical groups",
            "Computing derived metrics (range) from aggregates"
        ]),
        "xp": 25,
    },
    {
        "order": 3, "title": "Correlation Calculator", "slug": "ds-correlation-calc",
        "language": "python",
        "instructions": """<h3>Pearson Correlation from Scratch</h3>
<p>Implement the <strong>Pearson correlation coefficient</strong> in pure Python to measure the linear relationship between square footage and price.</p>
<ol>
<li>Calculate means of both variables</li>
<li>Compute the numerator: sum of (xi - mean_x)(yi - mean_y)</li>
<li>Compute the denominator: sqrt(sum((xi-mean_x)^2) * sum((yi-mean_y)^2))</li>
<li>r = numerator / denominator</li>
</ol>
<p>Also compute correlation between age_years and price. Print both values rounded to 4 decimal places.</p>""",
        "starter_code": "# Pearson Correlation from Scratch\n\nsqft = [1200, 1850, 950, 2400, 1600, 1100, 3200, 1400, 2000, 800,\n        1750, 2200, 1300, 2800, 1050, 1900, 1500, 2600, 1150, 2100,\n        3500, 1650, 900, 2300, 1350]\nprice = [185000, 320000, 210000, 425000, 275000, 165000, 550000, 295000, 385000, 125000,\n         305000, 395000, 255000, 510000, 155000, 350000, 265000, 475000, 170000, 370000,\n         620000, 280000, 195000, 410000, 240000]\nage = [35, 12, 50, 5, 22, 40, 3, 18, 8, 55,\n       15, 10, 28, 2, 45, 7, 20, 6, 33, 9,\n       1, 25, 48, 11, 30]\n\ndef pearson_r(x, y):\n    n = len(x)\n    mean_x = 0  # TODO\n    mean_y = 0  # TODO\n    # TODO: compute numerator, denominator, return r\n    return 0\n\nprint(f\"Correlation (sqft vs price): {round(pearson_r(sqft, price), 4)}\")\nprint(f\"Correlation (age vs price): {round(pearson_r(age, price), 4)}\")",
        "solution_code": "# Pearson Correlation from Scratch\n\nsqft = [1200, 1850, 950, 2400, 1600, 1100, 3200, 1400, 2000, 800,\n        1750, 2200, 1300, 2800, 1050, 1900, 1500, 2600, 1150, 2100,\n        3500, 1650, 900, 2300, 1350]\nprice = [185000, 320000, 210000, 425000, 275000, 165000, 550000, 295000, 385000, 125000,\n         305000, 395000, 255000, 510000, 155000, 350000, 265000, 475000, 170000, 370000,\n         620000, 280000, 195000, 410000, 240000]\nage = [35, 12, 50, 5, 22, 40, 3, 18, 8, 55,\n       15, 10, 28, 2, 45, 7, 20, 6, 33, 9,\n       1, 25, 48, 11, 30]\n\ndef pearson_r(x, y):\n    n = len(x)\n    mean_x = sum(x) / n\n    mean_y = sum(y) / n\n    num = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n))\n    den_x = sum((x[i] - mean_x) ** 2 for i in range(n))\n    den_y = sum((y[i] - mean_y) ** 2 for i in range(n))\n    return num / (den_x * den_y) ** 0.5\n\nprint(f\"Correlation (sqft vs price): {round(pearson_r(sqft, price), 4)}\")\nprint(f\"Correlation (age vs price): {round(pearson_r(age, price), 4)}\")",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "Mean is sum(values) / len(values)",
            "Numerator: sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n))",
            "Denominator: (sum_sq_x * sum_sq_y) ** 0.5 where sum_sq is sum of squared deviations"
        ]),
        "skills_summary": json.dumps([
            "Implementing Pearson correlation coefficient from scratch",
            "Understanding linear relationship strength and direction",
            "Comparing correlations across different variable pairs"
        ]),
        "xp": 25,
    },
]

QUIZ_DS1 = {
    "order": 1, "title": "Statistics & EDA Quiz", "slug": "ds-stats-eda-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "Which measure of central tendency is most robust to outliers?",
            "options": ["Mean", "Median", "Standard deviation", "Range"],
            "correct_answer": "Median",
            "explanation": "The median is the middle value of sorted data, so a single extreme outlier doesn't change it. The mean, however, is pulled toward outliers."
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "A dataset has mean=50 and std=10. Approximately what percentage of values fall between 30 and 70?",
            "options": ["50%", "68%", "95%", "99.7%"],
            "correct_answer": "95%",
            "explanation": "30 to 70 is mean ± 2 standard deviations (50±20). By the empirical rule, about 95% of normally distributed data falls within 2 standard deviations of the mean."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "A Pearson correlation of r = -0.85 indicates:",
            "options": ["A weak positive relationship", "A strong negative linear relationship", "No relationship", "A strong non-linear relationship"],
            "correct_answer": "A strong negative linear relationship",
            "explanation": "The magnitude (0.85) indicates a strong relationship, and the negative sign means as one variable increases, the other decreases. Values near -1 or +1 are strong; near 0 are weak."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "If mean > median for a dataset, the distribution is likely:",
            "options": ["Left-skewed (negative skew)", "Right-skewed (positive skew)", "Perfectly symmetric", "Bimodal"],
            "correct_answer": "Right-skewed (positive skew)",
            "explanation": "In a right-skewed distribution, the long tail of high values pulls the mean above the median. Income distribution is a classic example: most people earn moderate amounts, but a few very high earners pull the mean up."
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "When using the IQR method, a value is considered an outlier if it is:",
            "options": ["More than 1 standard deviation from the mean", "Below Q1 - 1.5*IQR or above Q3 + 1.5*IQR", "Below the 5th percentile or above the 95th percentile", "More than 2x the median"],
            "correct_answer": "Below Q1 - 1.5*IQR or above Q3 + 1.5*IQR",
            "explanation": "The IQR method defines outliers as values falling more than 1.5 times the IQR below Q1 or above Q3. This is the method used in box plots and is robust because IQR itself is resistant to outliers."
        },
    ]
}

# ============================================================
# DS MODULE 2: Probability & Inference
# ============================================================

LESSONS_DS2 = [
    {
        "order": 1, "title": "Probability Fundamentals", "slug": "ds-probability-basics", "xp": 15,
        "content_markdown": """
## Probability: The Language of Uncertainty

Data science is fundamentally about making decisions under uncertainty. Probability gives us the mathematical framework to quantify that uncertainty.

### Basic Definitions

- **Experiment**: A process that produces an outcome (e.g., rolling a die)
- **Sample Space**: All possible outcomes (e.g., {1, 2, 3, 4, 5, 6})
- **Event**: A subset of outcomes (e.g., "rolling an even number" = {2, 4, 6})
- **Probability**: P(event) = favorable outcomes / total outcomes (for equally likely outcomes)

### Rules of Probability

1. **Complement rule**: P(not A) = 1 - P(A)
2. **Addition rule**: P(A or B) = P(A) + P(B) - P(A and B)
3. **Multiplication rule** (independent events): P(A and B) = P(A) × P(B)

### From Data to Probability

In data science, we estimate probabilities from data:

```python
# What fraction of customers churned?
churned = sum(1 for c in customers if c['churned'] == 1)
p_churn = churned / len(customers)
```

This is a **frequentist** estimate: the probability is the long-run frequency of the event.
"""
    },
    {
        "order": 2, "title": "Conditional Probability and Bayes", "slug": "ds-conditional-probability", "xp": 15,
        "content_markdown": """
## Conditional Probability

Conditional probability answers: "What is the probability of A, **given that** B has occurred?"

### Formula

```
P(A | B) = P(A and B) / P(B)
```

### Example: Churn by Contract Type

From our customer data:
- P(churn | month-to-month) = churned month-to-month customers / all month-to-month customers
- P(churn | two_year) = churned two-year customers / all two-year customers

If month-to-month customers churn at 80% but two-year customers at 0%, contract type is a powerful predictor.

### Bayes' Theorem

Bayes' theorem lets us "reverse" conditional probabilities:

```
P(A | B) = P(B | A) × P(A) / P(B)
```

**Example**: If a customer has 5+ support tickets, what's the probability they'll churn?

- P(tickets≥5 | churn) = fraction of churners with 5+ tickets
- P(churn) = overall churn rate
- P(tickets≥5) = overall rate of 5+ tickets

Bayes' theorem converts P(evidence | hypothesis) into P(hypothesis | evidence) -- exactly what we need for prediction.

### Independence

Two events are independent if P(A | B) = P(A). Knowing B tells you nothing about A. In our data, if P(churn | has_partner) ≈ P(churn), then having a partner doesn't affect churn.
"""
    },
    {
        "order": 3, "title": "Hypothesis Testing", "slug": "ds-hypothesis-testing", "xp": 15,
        "content_markdown": """
## Hypothesis Testing: Making Decisions from Data

Hypothesis testing provides a framework for deciding whether observed differences are real or just random noise.

### The Framework

1. **Null hypothesis (H0)**: There is no effect / no difference (the boring explanation)
2. **Alternative hypothesis (H1)**: There IS an effect / difference (what we want to show)
3. **Test statistic**: A number computed from data that measures the evidence
4. **P-value**: Probability of seeing results this extreme IF H0 were true
5. **Decision**: If p-value < significance level (typically 0.05), reject H0

### Example: Do Fiber Customers Churn More?

- H0: Churn rate is the same for fiber and DSL customers
- H1: Churn rate differs between fiber and DSL customers
- Compute churn rates for each group
- Use a statistical test to get a p-value

### The Z-Test for Proportions

When comparing two proportions (e.g., churn rates):

```
z = (p1 - p2) / sqrt(p_combined * (1 - p_combined) * (1/n1 + 1/n2))
```

A |z| > 1.96 corresponds to p < 0.05 (statistically significant at 95% confidence).

### Important Caveats

- Statistical significance ≠ practical significance. A 0.1% difference can be "significant" with enough data.
- P-value is NOT the probability that H0 is true.
- Always report effect sizes alongside p-values.
"""
    },
    {
        "order": 4, "title": "Confidence Intervals", "slug": "ds-confidence-intervals", "xp": 15,
        "content_markdown": """
## Confidence Intervals: Quantifying Uncertainty

A single number (point estimate) hides uncertainty. Confidence intervals give a range that likely contains the true value.

### The Idea

A 95% confidence interval means: if we repeated this experiment many times and computed the interval each time, 95% of those intervals would contain the true population parameter.

### Confidence Interval for a Mean

```
CI = sample_mean ± z * (std_dev / sqrt(n))
```

Where z = 1.96 for 95% confidence.

### Confidence Interval for a Proportion

```
CI = p ± z * sqrt(p * (1 - p) / n)
```

### Example: Churn Rate CI

If we observe 11 churners out of 25 customers (p = 0.44):
```
SE = sqrt(0.44 * 0.56 / 25) = 0.0993
CI = 0.44 ± 1.96 * 0.0993
CI = (0.245, 0.635)
```

The true churn rate is likely between 24.5% and 63.5%. That's a wide interval -- we need more data for precision.

### Key Insight: Sample Size Matters

The width of the CI is proportional to `1/sqrt(n)`. To halve the CI width, you need **4x** the data. This is why sample size planning is crucial in data science.
"""
    },
]

PROJECTS_DS2 = [
    {
        "order": 1, "title": "Churn Probability Analysis", "slug": "ds-churn-probability",
        "language": "python",
        "instructions": """<h3>Compute Churn Probabilities</h3>
<p>Using the customer churn data, calculate:</p>
<ol>
<li><strong>Overall churn rate</strong> P(churn)</li>
<li><strong>Conditional churn rates</strong> by contract type: P(churn | month-to-month), P(churn | one_year), P(churn | two_year)</li>
<li><strong>Conditional churn rates</strong> by internet service: P(churn | fiber), P(churn | dsl)</li>
</ol>
<p>Print all values as percentages rounded to 1 decimal place.</p>""",
        "starter_code": "# Churn Probability Analysis\n# Customer data from customer_churn.csv\ndata = [\n    ('CU001', 12, 65.5, 'month-to-month', 'fiber', 1),\n    ('CU002', 48, 45.0, 'two_year', 'dsl', 0),\n    ('CU003', 6, 80.25, 'month-to-month', 'fiber', 1),\n    ('CU004', 36, 55.0, 'one_year', 'dsl', 0),\n    ('CU005', 2, 90.0, 'month-to-month', 'fiber', 1),\n    ('CU006', 60, 42.0, 'two_year', 'dsl', 0),\n    ('CU007', 8, 75.0, 'month-to-month', 'fiber', 1),\n    ('CU008', 24, 50.0, 'one_year', 'dsl', 0),\n    ('CU009', 3, 85.5, 'month-to-month', 'fiber', 1),\n    ('CU010', 45, 48.0, 'two_year', 'dsl', 0),\n    ('CU011', 15, 70.0, 'month-to-month', 'fiber', 1),\n    ('CU012', 30, 52.5, 'one_year', 'dsl', 0),\n    ('CU013', 1, 95.0, 'month-to-month', 'fiber', 1),\n    ('CU014', 55, 40.0, 'two_year', 'dsl', 0),\n    ('CU015', 10, 72.0, 'month-to-month', 'fiber', 0),\n    ('CU016', 42, 46.0, 'two_year', 'dsl', 0),\n    ('CU017', 4, 88.0, 'month-to-month', 'fiber', 1),\n    ('CU018', 20, 58.0, 'one_year', 'dsl', 0),\n    ('CU019', 7, 78.0, 'month-to-month', 'fiber', 1),\n    ('CU020', 50, 44.0, 'two_year', 'dsl', 0),\n    ('CU021', 18, 62.0, 'one_year', 'dsl', 0),\n    ('CU022', 9, 82.0, 'month-to-month', 'fiber', 1),\n    ('CU023', 35, 47.5, 'one_year', 'dsl', 0),\n    ('CU024', 5, 91.0, 'month-to-month', 'fiber', 1),\n    ('CU025', 28, 54.0, 'one_year', 'dsl', 0),\n]\n# Fields: (id, tenure, monthly_charges, contract, internet, churned)\n\n# TODO: Calculate overall churn rate\n# TODO: Calculate churn rate by contract type\n# TODO: Calculate churn rate by internet service",
        "solution_code": "# Churn Probability Analysis\ndata = [\n    ('CU001', 12, 65.5, 'month-to-month', 'fiber', 1),\n    ('CU002', 48, 45.0, 'two_year', 'dsl', 0),\n    ('CU003', 6, 80.25, 'month-to-month', 'fiber', 1),\n    ('CU004', 36, 55.0, 'one_year', 'dsl', 0),\n    ('CU005', 2, 90.0, 'month-to-month', 'fiber', 1),\n    ('CU006', 60, 42.0, 'two_year', 'dsl', 0),\n    ('CU007', 8, 75.0, 'month-to-month', 'fiber', 1),\n    ('CU008', 24, 50.0, 'one_year', 'dsl', 0),\n    ('CU009', 3, 85.5, 'month-to-month', 'fiber', 1),\n    ('CU010', 45, 48.0, 'two_year', 'dsl', 0),\n    ('CU011', 15, 70.0, 'month-to-month', 'fiber', 1),\n    ('CU012', 30, 52.5, 'one_year', 'dsl', 0),\n    ('CU013', 1, 95.0, 'month-to-month', 'fiber', 1),\n    ('CU014', 55, 40.0, 'two_year', 'dsl', 0),\n    ('CU015', 10, 72.0, 'month-to-month', 'fiber', 0),\n    ('CU016', 42, 46.0, 'two_year', 'dsl', 0),\n    ('CU017', 4, 88.0, 'month-to-month', 'fiber', 1),\n    ('CU018', 20, 58.0, 'one_year', 'dsl', 0),\n    ('CU019', 7, 78.0, 'month-to-month', 'fiber', 1),\n    ('CU020', 50, 44.0, 'two_year', 'dsl', 0),\n    ('CU021', 18, 62.0, 'one_year', 'dsl', 0),\n    ('CU022', 9, 82.0, 'month-to-month', 'fiber', 1),\n    ('CU023', 35, 47.5, 'one_year', 'dsl', 0),\n    ('CU024', 5, 91.0, 'month-to-month', 'fiber', 1),\n    ('CU025', 28, 54.0, 'one_year', 'dsl', 0),\n]\n\nn = len(data)\nchurned = sum(1 for d in data if d[5] == 1)\nprint(f\"Overall churn rate: {round(churned/n*100, 1)}%\")\n\nfor contract in ['month-to-month', 'one_year', 'two_year']:\n    group = [d for d in data if d[3] == contract]\n    c = sum(1 for d in group if d[5] == 1)\n    print(f\"P(churn | {contract}): {round(c/len(group)*100, 1)}%\")\n\nfor svc in ['fiber', 'dsl']:\n    group = [d for d in data if d[4] == svc]\n    c = sum(1 for d in group if d[5] == 1)\n    print(f\"P(churn | {svc}): {round(c/len(group)*100, 1)}%\")",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "Overall churn rate = number with churned==1 / total count",
            "Filter data by contract type first, then count churned within that group",
            "Use list comprehensions: [d for d in data if d[3] == 'month-to-month']"
        ]),
        "skills_summary": json.dumps([
            "Computing marginal and conditional probabilities from data",
            "Segmenting data by categorical variables",
            "Identifying high-risk customer segments through probability analysis"
        ]),
        "xp": 25,
    },
    {
        "order": 2, "title": "Confidence Interval Calculator", "slug": "ds-confidence-interval",
        "language": "python",
        "instructions": """<h3>Build a Confidence Interval Calculator</h3>
<p>Implement a function that computes a 95% confidence interval for a proportion.</p>
<ol>
<li>Calculate the overall churn rate (sample proportion p)</li>
<li>Compute the standard error: SE = sqrt(p * (1-p) / n)</li>
<li>Compute the 95% CI: p ± 1.96 * SE</li>
<li>Also compute CIs for the churn rate of month-to-month and two-year contract customers</li>
</ol>
<p>Print the point estimate and CI bounds rounded to 4 decimal places.</p>""",
        "starter_code": "# Confidence Interval for Proportions\n\nchurned_flags = [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0]\nmtm_churned = [1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1]  # month-to-month customers\ntwo_yr_churned = [0, 0, 0, 0, 0, 0]  # two-year customers\n\ndef confidence_interval_proportion(successes_list):\n    \"\"\"Compute 95% CI for a proportion.\"\"\"\n    n = len(successes_list)\n    p = 0  # TODO: sample proportion\n    se = 0  # TODO: standard error\n    lower = 0  # TODO\n    upper = 0  # TODO\n    return p, lower, upper\n\n# TODO: compute and print CIs for all, month-to-month, and two-year",
        "solution_code": "# Confidence Interval for Proportions\n\nchurned_flags = [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0]\nmtm_churned = [1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1]\ntwo_yr_churned = [0, 0, 0, 0, 0, 0]\n\ndef confidence_interval_proportion(successes_list):\n    n = len(successes_list)\n    p = sum(successes_list) / n\n    se = (p * (1 - p) / n) ** 0.5\n    lower = p - 1.96 * se\n    upper = p + 1.96 * se\n    return p, lower, upper\n\nfor name, data in [('Overall', churned_flags), ('Month-to-month', mtm_churned), ('Two-year', two_yr_churned)]:\n    p, lo, hi = confidence_interval_proportion(data)\n    print(f\"{name}: p={round(p, 4)}, 95% CI=({round(lo, 4)}, {round(hi, 4)})\")",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "Sample proportion p = sum(list) / len(list) since the list contains 0s and 1s",
            "Standard error SE = sqrt(p * (1 - p) / n). Use ** 0.5 for square root",
            "CI bounds: lower = p - 1.96 * SE, upper = p + 1.96 * SE"
        ]),
        "skills_summary": json.dumps([
            "Computing confidence intervals for proportions from scratch",
            "Understanding the relationship between sample size and interval width",
            "Quantifying uncertainty in estimated churn rates"
        ]),
        "xp": 25,
    },
]

QUIZ_DS2 = {
    "order": 1, "title": "Probability & Inference Quiz", "slug": "ds-probability-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "P(A or B) = P(A) + P(B) - P(A and B). Why do we subtract P(A and B)?",
            "options": ["To account for Bayes' theorem", "To avoid double-counting outcomes in both events", "Because A and B are always independent", "To normalize the probability to 1"],
            "correct_answer": "To avoid double-counting outcomes in both events",
            "explanation": "When events overlap, outcomes in both A and B get counted twice (once in P(A) and once in P(B)). Subtracting P(A and B) corrects for this double-counting."
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "A p-value of 0.03 means:",
            "options": ["There is a 3% chance the null hypothesis is true", "There is a 97% chance the alternative hypothesis is true", "If H0 were true, there's a 3% chance of seeing results this extreme", "The effect size is 3%"],
            "correct_answer": "If H0 were true, there's a 3% chance of seeing results this extreme",
            "explanation": "The p-value is the probability of observing data as extreme as (or more extreme than) what we got, assuming H0 is true. It is NOT the probability that H0 is true or false."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "To halve the width of a 95% confidence interval, you need to:",
            "options": ["Double the sample size", "Quadruple the sample size", "Use 90% confidence instead", "Reduce the standard deviation by half"],
            "correct_answer": "Quadruple the sample size",
            "explanation": "CI width is proportional to 1/sqrt(n). To halve the width, you need sqrt(n_new) = 2*sqrt(n_old), so n_new = 4*n_old. This is why collecting more data has diminishing returns."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "Two events are independent if:",
            "options": ["They cannot both occur", "P(A and B) = P(A) × P(B)", "P(A) + P(B) = 1", "They have the same probability"],
            "correct_answer": "P(A and B) = P(A) × P(B)",
            "explanation": "Independence means knowing one event doesn't change the probability of the other. Mathematically, P(A|B) = P(A), which is equivalent to P(A and B) = P(A) × P(B). Events that cannot both occur are 'mutually exclusive', not independent."
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "Bayes' theorem is most useful when we want to:",
            "options": ["Calculate the probability of independent events", "Reverse a conditional probability (go from P(B|A) to P(A|B))", "Find the sample size needed for a study", "Calculate the variance of a dataset"],
            "correct_answer": "Reverse a conditional probability (go from P(B|A) to P(A|B))",
            "explanation": "Bayes' theorem lets us compute P(hypothesis|evidence) from P(evidence|hypothesis). For example, given the probability of symptoms given a disease, we can find the probability of the disease given the symptoms."
        },
    ]
}

# ============================================================
# DS MODULE 3: Data Analysis with SQL
# ============================================================

LESSONS_DS3 = [
    {
        "order": 1, "title": "Funnel Analysis", "slug": "ds-funnel-analysis", "xp": 15,
        "content_markdown": """
## Funnel Analysis: Tracking User Journeys

A **funnel** represents the stages users go through from first contact to a desired action. At each stage, some users drop off. Understanding where and why users drop off is one of the most valuable analyses in data science.

### Typical SaaS Funnel

1. **Visit** → 2. **Sign up** → 3. **Complete tutorial** → 4. **Create first project** → 5. **Subscribe**

### Key Metrics

- **Conversion rate**: Users who reached stage N / Users who reached stage N-1
- **Overall conversion**: Users who completed final stage / Users who entered first stage
- **Drop-off rate**: 1 - conversion rate at each stage

### SQL Pattern

```sql
SELECT
    COUNT(*) as total_signups,
    COUNT(tutorial_completed) as completed_tutorial,
    COUNT(first_project) as created_project,
    COUNT(subscription_date) as subscribed,
    ROUND(COUNT(tutorial_completed) * 100.0 / COUNT(*), 1) as tutorial_pct,
    ROUND(COUNT(subscription_date) * 100.0 / COUNT(*), 1) as subscribe_pct
FROM web_funnel;
```

### Why Funnels Matter

A 10% improvement at the biggest drop-off point often has more impact than a 50% improvement at a small drop-off. Always optimize the **biggest leak** first.
"""
    },
    {
        "order": 2, "title": "Cohort Analysis", "slug": "ds-cohort-analysis", "xp": 15,
        "content_markdown": """
## Cohort Analysis: Comparing Groups Over Time

A **cohort** is a group of users who share a characteristic (usually signup date). Cohort analysis tracks how different groups behave over time.

### Why Not Just Use Overall Averages?

Overall averages mix old and new users, hiding trends. If your product is improving, newer cohorts should perform better -- but overall averages won't show this.

### Monthly Signup Cohorts

Group users by the month they signed up, then track metrics per cohort:

```sql
SELECT
    DATE_TRUNC('month', signup_date) as cohort_month,
    COUNT(*) as signups,
    COUNT(subscription_date) as subscribers,
    ROUND(COUNT(subscription_date) * 100.0 / COUNT(*), 1) as conversion_pct
FROM web_funnel
GROUP BY cohort_month
ORDER BY cohort_month;
```

### Engagement Decay

Track how engagement changes week by week for each cohort:
- Week 1 sessions (high: excitement)
- Week 2 sessions (typically drops)
- Week 3-4 sessions (stabilizes for retained users)

### Retention Rate

Retention = users still active in week N / users who signed up.

Users who maintain steady engagement in weeks 3-4 are likely long-term retained users. Those whose sessions drop to 0 have effectively churned.
"""
    },
    {
        "order": 3, "title": "Retention and Churn Metrics", "slug": "ds-retention-metrics", "xp": 15,
        "content_markdown": """
## Retention & Churn: Measuring Stickiness

### Churn Rate

```
Churn rate = Customers lost in period / Customers at start of period
```

Monthly churn of 5% means you lose 5% of customers each month. Over a year: 1 - (0.95)^12 = 46% annual churn!

### Retention Rate

```
Retention rate = 1 - Churn rate
```

### Customer Lifetime Value (CLV)

If monthly revenue per customer = $50 and monthly churn = 5%:

```
Average lifetime = 1 / churn_rate = 1 / 0.05 = 20 months
CLV = avg_monthly_revenue × avg_lifetime = $50 × 20 = $1,000
```

### SQL: Identify At-Risk Users

```sql
SELECT user_id, plan,
    sessions_week1 - sessions_week4 as session_decline,
    CASE
        WHEN sessions_week4 = 0 THEN 'inactive'
        WHEN sessions_week4 < sessions_week1 * 0.3 THEN 'at-risk'
        ELSE 'healthy'
    END as status
FROM web_funnel
WHERE subscription_date IS NOT NULL;
```

### Key Insight

It's 5-7x cheaper to retain an existing customer than to acquire a new one. Even small improvements in retention dramatically impact revenue.
"""
    },
    {
        "order": 4, "title": "Advanced Analytical SQL", "slug": "ds-advanced-analytical-sql", "xp": 15,
        "content_markdown": """
## Advanced SQL for Data Science

### Window Functions for Trends

Compute running totals, moving averages, and rankings:

```sql
SELECT user_id, signup_date,
    ROW_NUMBER() OVER (ORDER BY signup_date) as signup_order,
    COUNT(*) OVER (ORDER BY signup_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) as weekly_signups
FROM web_funnel;
```

### CASE Expressions for Segmentation

Create derived categories from continuous variables:

```sql
SELECT user_id,
    sessions_week1,
    CASE
        WHEN sessions_week1 >= 10 THEN 'power_user'
        WHEN sessions_week1 >= 5 THEN 'regular'
        WHEN sessions_week1 >= 1 THEN 'light'
        ELSE 'ghost'
    END as user_segment
FROM web_funnel;
```

### Date Arithmetic in DuckDB

```sql
-- Days between signup and subscription
SELECT user_id,
    subscription_date - signup_date as days_to_convert,
    DATE_TRUNC('month', signup_date) as cohort
FROM web_funnel
WHERE subscription_date IS NOT NULL;
```

### Combining Everything

Real analyses combine these techniques: segment users, compute metrics per segment, track cohorts over time, and identify the highest-impact areas for improvement.
"""
    },
]

PROJECTS_DS3 = [
    {
        "order": 1, "title": "Funnel Drop-Off Analysis", "slug": "ds-funnel-dropoff",
        "language": "sql",
        "instructions": """<h3>Analyze the Signup Funnel</h3>
<p>Using the <code>web_funnel</code> table, compute the conversion funnel:</p>
<ol>
<li><strong>total_signups</strong>: count of all users</li>
<li><strong>completed_tutorial</strong>: count with tutorial_completed not null</li>
<li><strong>created_project</strong>: count with first_project not null</li>
<li><strong>subscribed</strong>: count with subscription_date not null</li>
<li><strong>tutorial_pct</strong>: % who completed tutorial (rounded to 1 decimal)</li>
<li><strong>project_pct</strong>: % who created a project (rounded to 1 decimal)</li>
<li><strong>subscribe_pct</strong>: % who subscribed (rounded to 1 decimal)</li>
</ol>
<p>Return one row with all 7 columns.</p>""",
        "starter_code": "-- Funnel conversion analysis\nSELECT\n    COUNT(*) as total_signups,\n    -- TODO: count tutorial completions\n    -- TODO: count project creations\n    -- TODO: count subscriptions\n    -- TODO: compute percentages\nFROM web_funnel;",
        "solution_code": "SELECT\n    COUNT(*) as total_signups,\n    COUNT(tutorial_completed) as completed_tutorial,\n    COUNT(first_project) as created_project,\n    COUNT(subscription_date) as subscribed,\n    ROUND(COUNT(tutorial_completed) * 100.0 / COUNT(*), 1) as tutorial_pct,\n    ROUND(COUNT(first_project) * 100.0 / COUNT(*), 1) as project_pct,\n    ROUND(COUNT(subscription_date) * 100.0 / COUNT(*), 1) as subscribe_pct\nFROM web_funnel;",
        "dataset_file": "web_funnel.csv",
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "COUNT(column) counts non-null values, COUNT(*) counts all rows",
            "For percentages: COUNT(column) * 100.0 / COUNT(*) -- use 100.0 for decimal division",
            "ROUND(value, 1) rounds to 1 decimal place"
        ]),
        "skills_summary": json.dumps([
            "Building funnel analysis queries with COUNT and NULL handling",
            "Computing stage-by-stage conversion rates",
            "Identifying the biggest drop-off points in a user journey"
        ]),
        "xp": 25,
    },
    {
        "order": 2, "title": "Cohort Engagement Tracking", "slug": "ds-cohort-engagement",
        "language": "sql",
        "instructions": """<h3>Track Engagement by Monthly Cohort</h3>
<p>Group users by their signup month and analyze engagement decay:</p>
<ol>
<li><strong>cohort_month</strong>: the month of signup (DATE_TRUNC)</li>
<li><strong>num_users</strong>: count of users in cohort</li>
<li><strong>avg_sessions_w1</strong>: average sessions in week 1 (rounded to 1)</li>
<li><strong>avg_sessions_w4</strong>: average sessions in week 4 (rounded to 1)</li>
<li><strong>retention_pct</strong>: percentage of users with sessions_week4 > 0 (rounded to 1)</li>
</ol>
<p>Order by cohort_month.</p>""",
        "starter_code": "-- Cohort engagement analysis\nSELECT\n    DATE_TRUNC('month', signup_date) as cohort_month,\n    -- TODO: count users\n    -- TODO: average sessions week 1 and week 4\n    -- TODO: retention percentage (users with week4 sessions > 0)\nFROM web_funnel\nGROUP BY cohort_month\nORDER BY cohort_month;",
        "solution_code": "SELECT\n    DATE_TRUNC('month', signup_date) as cohort_month,\n    COUNT(*) as num_users,\n    ROUND(AVG(sessions_week1), 1) as avg_sessions_w1,\n    ROUND(AVG(sessions_week4), 1) as avg_sessions_w4,\n    ROUND(COUNT(CASE WHEN sessions_week4 > 0 THEN 1 END) * 100.0 / COUNT(*), 1) as retention_pct\nFROM web_funnel\nGROUP BY cohort_month\nORDER BY cohort_month;",
        "dataset_file": "web_funnel.csv",
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "DATE_TRUNC('month', signup_date) groups dates by month",
            "Use CASE WHEN sessions_week4 > 0 THEN 1 END inside COUNT() to count retained users",
            "Retention % = users with week4 > 0 / total users * 100"
        ]),
        "skills_summary": json.dumps([
            "Building cohort analysis queries with DATE_TRUNC and GROUP BY",
            "Measuring engagement decay across weekly intervals",
            "Computing retention rates with conditional COUNT"
        ]),
        "xp": 25,
    },
    {
        "order": 3, "title": "User Segmentation Analysis", "slug": "ds-user-segmentation",
        "language": "sql",
        "instructions": """<h3>Segment Users by Behavior</h3>
<p>Create user segments based on week-1 activity and analyze each segment:</p>
<ol>
<li>Classify users into segments using CASE: <strong>power</strong> (sessions_week1 >= 10), <strong>regular</strong> (5-9), <strong>light</strong> (1-4), <strong>ghost</strong> (0)</li>
<li>For each segment, show: <strong>segment</strong>, <strong>num_users</strong>, <strong>avg_sessions_w4</strong> (rounded to 1), <strong>subscribe_pct</strong> (% who subscribed, rounded to 1)</li>
</ol>
<p>Order by num_users descending.</p>""",
        "starter_code": "-- User segmentation by week-1 activity\nSELECT\n    -- TODO: CASE expression for segment\n    -- TODO: count, avg week4 sessions, subscription rate\nFROM web_funnel\n-- TODO: GROUP BY and ORDER BY",
        "solution_code": "SELECT\n    CASE\n        WHEN sessions_week1 >= 10 THEN 'power'\n        WHEN sessions_week1 >= 5 THEN 'regular'\n        WHEN sessions_week1 >= 1 THEN 'light'\n        ELSE 'ghost'\n    END as segment,\n    COUNT(*) as num_users,\n    ROUND(AVG(sessions_week4), 1) as avg_sessions_w4,\n    ROUND(COUNT(subscription_date) * 100.0 / COUNT(*), 1) as subscribe_pct\nFROM web_funnel\nGROUP BY segment\nORDER BY num_users DESC;",
        "dataset_file": "web_funnel.csv",
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "Use CASE WHEN sessions_week1 >= 10 THEN 'power' WHEN >= 5 THEN 'regular' etc.",
            "GROUP BY the CASE expression (or use the alias 'segment')",
            "Subscription rate: COUNT(subscription_date) / COUNT(*) -- COUNT ignores NULLs"
        ]),
        "skills_summary": json.dumps([
            "Creating behavioral segments with SQL CASE expressions",
            "Analyzing conversion rates across user segments",
            "Combining segmentation with aggregation for actionable insights"
        ]),
        "xp": 25,
    },
]

QUIZ_DS3 = {
    "order": 1, "title": "Data Analysis with SQL Quiz", "slug": "ds-sql-analysis-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "In a funnel with 1000 visitors, 200 signups, and 50 purchases, what is the overall conversion rate?",
            "options": ["20%", "25%", "5%", "50%"],
            "correct_answer": "5%",
            "explanation": "Overall conversion = final stage / first stage = 50 / 1000 = 5%. The signup-to-purchase rate is 50/200 = 25%, but the overall funnel conversion is measured from the top."
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "Why is cohort analysis better than looking at overall averages?",
            "options": ["It uses less data so it's faster", "It separates the behavior of different user groups over time", "It automatically removes outliers", "It provides exact predictions of future behavior"],
            "correct_answer": "It separates the behavior of different user groups over time",
            "explanation": "Overall averages mix all users together, hiding trends. Cohort analysis groups users by when they joined, so you can see if newer cohorts behave differently (better onboarding?) or if engagement patterns change over time."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "COUNT(column_name) vs COUNT(*) -- what's the difference?",
            "options": ["No difference, they're identical", "COUNT(*) is faster", "COUNT(column) skips NULL values, COUNT(*) counts all rows", "COUNT(column) counts distinct values only"],
            "correct_answer": "COUNT(column) skips NULL values, COUNT(*) counts all rows",
            "explanation": "COUNT(*) counts every row regardless of values. COUNT(column_name) only counts rows where that column is NOT NULL. This is extremely useful for funnel analysis: COUNT(subscription_date) counts only users who subscribed."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "If monthly churn rate is 10%, approximately how many months does the average customer stay?",
            "options": ["1 month", "5 months", "10 months", "100 months"],
            "correct_answer": "10 months",
            "explanation": "Average customer lifetime = 1 / churn_rate = 1 / 0.10 = 10 months. This is an approximation based on the geometric distribution. CLV = monthly_revenue × average_lifetime."
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "What does DATE_TRUNC('month', '2024-01-15') return?",
            "options": ["2024-01-15", "2024-01-01", "January", "2024-01"],
            "correct_answer": "2024-01-01",
            "explanation": "DATE_TRUNC truncates a date to the specified precision. 'month' truncation sets the day to 1, giving 2024-01-01. This is the standard way to group dates by month in SQL."
        },
    ]
}

# ============================================================
# DS MODULE 4: Linear Models
# ============================================================

LESSONS_DS4 = [
    {
        "order": 1, "title": "Introduction to Linear Regression", "slug": "ds-linear-regression-intro", "xp": 15,
        "content_markdown": """
## Linear Regression: Predicting Continuous Values

Linear regression models the relationship between a dependent variable (target) and one or more independent variables (features).

### Simple Linear Regression

For a single feature: `y = slope * x + intercept`

- **slope (m)**: how much y changes per unit increase in x
- **intercept (b)**: predicted y when x = 0

### Ordinary Least Squares (OLS)

We find the best line by minimizing the **sum of squared residuals**:

```
residual_i = actual_y_i - predicted_y_i
cost = sum(residual_i^2)
```

The closed-form OLS formulas:

```
slope = sum((xi - mean_x)(yi - mean_y)) / sum((xi - mean_x)^2)
intercept = mean_y - slope * mean_x
```

### R-squared: How Good Is the Fit?

R-squared measures the proportion of variance in y explained by x:

```
R^2 = 1 - SS_res / SS_tot
```

Where SS_res = sum of squared residuals, SS_tot = sum of squared deviations from the mean.

- R² = 1.0: perfect fit
- R² = 0.0: model no better than predicting the mean
- R² < 0: model is worse than predicting the mean (bad model!)
"""
    },
    {
        "order": 2, "title": "Gradient Descent", "slug": "ds-gradient-descent", "xp": 15,
        "content_markdown": """
## Gradient Descent: Learning by Iteration

While OLS gives an exact solution for linear regression, **gradient descent** is a general optimization algorithm that works for any differentiable model.

### The Idea

1. Start with random (or zero) parameters
2. Compute the cost (error) with current parameters
3. Compute the **gradient** (direction of steepest increase)
4. Move parameters in the **opposite** direction of the gradient
5. Repeat until convergence

### The Math

For simple linear regression with weight w and bias b:

```
prediction = w * x + b
cost = (1/n) * sum((actual - prediction)^2)

dw = (-2/n) * sum((actual - prediction) * x)
db = (-2/n) * sum(actual - prediction)

w = w - learning_rate * dw
b = b - learning_rate * db
```

### Learning Rate

- Too large: overshoots, may diverge
- Too small: takes forever to converge
- Just right: steady decrease in cost

### Feature Scaling

Gradient descent works much better when features are on the same scale. **Min-max scaling**: `x_scaled = (x - min) / (max - min)` maps everything to [0, 1].

Without scaling, a feature like sqft (range 800-3500) would dominate over bedrooms (range 1-5), causing uneven gradient updates.
"""
    },
    {
        "order": 3, "title": "Multiple Linear Regression", "slug": "ds-multiple-regression", "xp": 15,
        "content_markdown": """
## Multiple Linear Regression

Real-world prediction uses multiple features:

```
y = w1*x1 + w2*x2 + ... + wn*xn + b
```

### More Features = Better?

Not always. Adding features that aren't related to the target adds noise. Adding correlated features (multicollinearity) makes individual weights unreliable.

### Interpreting Weights

Each weight tells you: "holding all other features constant, a 1-unit increase in this feature is associated with a weight-sized change in y."

Example: if w_sqft = 150 and w_bedrooms = 5000, then an extra square foot adds ~$150 to price, and an extra bedroom adds ~$5000 (holding sqft constant).

### Evaluating Multiple Regression

- **RMSE** (Root Mean Squared Error): sqrt(mean of squared errors). Same units as y.
- **R-squared**: Still works -- compare to single-feature R² to see if extra features help.

```python
rmse = (sum((actual[i] - predicted[i])**2 for i in range(n)) / n) ** 0.5
```

### Overfitting Warning

With enough features, you can perfectly fit your training data but fail on new data. Always evaluate on held-out data.
"""
    },
    {
        "order": 4, "title": "Model Evaluation Basics", "slug": "ds-model-eval-basics", "xp": 15,
        "content_markdown": """
## Evaluating Regression Models

### Train/Test Split

Never evaluate on the data you trained on. Split data into:
- **Training set** (~80%): used to learn parameters
- **Test set** (~20%): used to evaluate performance

### Common Metrics

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| MSE | mean((actual - predicted)²) | Average squared error |
| RMSE | sqrt(MSE) | Error in original units |
| MAE | mean(abs(actual - predicted)) | Average absolute error |
| R² | 1 - SS_res/SS_tot | Variance explained |

### Residual Analysis

Plot residuals (actual - predicted) to check model assumptions:
- **Random scatter**: good, model captured the pattern
- **Curved pattern**: non-linear relationship, linear model isn't enough
- **Fan shape**: variance increases with y (heteroscedasticity)

### Baseline Comparison

Always compare your model to a simple baseline:
- **Mean baseline**: always predict the mean of y
- If your model doesn't beat the mean baseline, something is wrong

```python
mean_baseline_rmse = (sum((y[i] - mean_y)**2 for i in range(n)) / n) ** 0.5
```
"""
    },
]

PROJECTS_DS4 = [
    {
        "order": 1, "title": "Simple Linear Regression from Scratch", "slug": "ds-simple-linear-regression",
        "language": "python",
        "instructions": """<h3>Implement OLS Linear Regression</h3>
<p>Predict house prices from square footage using the <strong>Ordinary Least Squares</strong> method:</p>
<ol>
<li>Calculate means of sqft and price</li>
<li>Calculate the slope: sum((xi - mean_x)(yi - mean_y)) / sum((xi - mean_x)²)</li>
<li>Calculate the intercept: mean_y - slope * mean_x</li>
<li>Calculate R-squared</li>
<li>Predict prices for 1500 and 2500 sqft houses</li>
</ol>
<p><strong>Pure Python only -- no imports!</strong></p>""",
        "starter_code": "# Simple Linear Regression from Scratch\n\nsqft = [1200, 1850, 950, 2400, 1600, 1100, 3200, 1400, 2000, 800,\n        1750, 2200, 1300, 2800, 1050, 1900, 1500, 2600, 1150, 2100,\n        3500, 1650, 900, 2300, 1350]\nprice = [185000, 320000, 210000, 425000, 275000, 165000, 550000, 295000, 385000, 125000,\n         305000, 395000, 255000, 510000, 155000, 350000, 265000, 475000, 170000, 370000,\n         620000, 280000, 195000, 410000, 240000]\n\nn = len(sqft)\n\n# Step 1: Calculate means\nmean_x = 0  # TODO\nmean_y = 0  # TODO\n\n# Step 2: Calculate slope\nnumerator = 0  # TODO: sum((xi - mean_x) * (yi - mean_y))\ndenominator = 0  # TODO: sum((xi - mean_x)^2)\nslope = 0  # TODO\n\n# Step 3: Calculate intercept\nintercept = 0  # TODO\n\n# Step 4: Calculate R-squared\nr_squared = 0  # TODO\n\n# Step 5: Predictions\npred_1500 = 0  # TODO\npred_2500 = 0  # TODO\n\nprint(f\"Slope: {round(slope, 4)}\")\nprint(f\"Intercept: {round(intercept, 4)}\")\nprint(f\"R-squared: {round(r_squared, 4)}\")\nprint(f\"Prediction for 1500 sqft: ${round(pred_1500, 2)}\")\nprint(f\"Prediction for 2500 sqft: ${round(pred_2500, 2)}\")",
        "solution_code": "# Simple Linear Regression from Scratch\n\nsqft = [1200, 1850, 950, 2400, 1600, 1100, 3200, 1400, 2000, 800,\n        1750, 2200, 1300, 2800, 1050, 1900, 1500, 2600, 1150, 2100,\n        3500, 1650, 900, 2300, 1350]\nprice = [185000, 320000, 210000, 425000, 275000, 165000, 550000, 295000, 385000, 125000,\n         305000, 395000, 255000, 510000, 155000, 350000, 265000, 475000, 170000, 370000,\n         620000, 280000, 195000, 410000, 240000]\n\nn = len(sqft)\nmean_x = sum(sqft) / n\nmean_y = sum(price) / n\n\nnumerator = sum((sqft[i] - mean_x) * (price[i] - mean_y) for i in range(n))\ndenominator = sum((sqft[i] - mean_x) ** 2 for i in range(n))\nslope = numerator / denominator\n\nintercept = mean_y - slope * mean_x\n\npredictions = [slope * sqft[i] + intercept for i in range(n)]\nss_res = sum((price[i] - predictions[i]) ** 2 for i in range(n))\nss_tot = sum((price[i] - mean_y) ** 2 for i in range(n))\nr_squared = 1 - (ss_res / ss_tot)\n\npred_1500 = slope * 1500 + intercept\npred_2500 = slope * 2500 + intercept\n\nprint(f\"Slope: {round(slope, 4)}\")\nprint(f\"Intercept: {round(intercept, 4)}\")\nprint(f\"R-squared: {round(r_squared, 4)}\")\nprint(f\"Prediction for 1500 sqft: ${round(pred_1500, 2)}\")\nprint(f\"Prediction for 2500 sqft: ${round(pred_2500, 2)}\")",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "Mean: sum(values) / len(values). Loop through all 25 data points for slope formula.",
            "Intercept = mean_y - slope * mean_x. Predictions = slope * x + intercept.",
            "R²: SS_res = sum((actual - predicted)²), SS_tot = sum((actual - mean_y)²), R² = 1 - SS_res/SS_tot"
        ]),
        "skills_summary": json.dumps([
            "Implementing OLS linear regression from scratch in Python",
            "Calculating slope and intercept using closed-form formulas",
            "Evaluating model quality with R-squared",
            "Making predictions with a trained linear model"
        ]),
        "xp": 25,
    },
    {
        "order": 2, "title": "Gradient Descent Regression", "slug": "ds-gradient-descent-regression",
        "language": "python",
        "instructions": """<h3>Gradient Descent from Scratch</h3>
<p>Implement linear regression using <strong>gradient descent</strong> instead of OLS:</p>
<ol>
<li>Min-max scale sqft and price to [0, 1]</li>
<li>Initialize weight=0, bias=0</li>
<li>Run 1000 epochs with learning_rate=0.1</li>
<li>Print the final MSE on scaled data</li>
<li>Unscale and predict for 1500 sqft</li>
</ol>""",
        "starter_code": "# Gradient Descent Linear Regression\n\nsqft = [1200, 1850, 950, 2400, 1600, 1100, 3200, 1400, 2000, 800,\n        1750, 2200, 1300, 2800, 1050, 1900, 1500, 2600, 1150, 2100,\n        3500, 1650, 900, 2300, 1350]\nprice = [185000, 320000, 210000, 425000, 275000, 165000, 550000, 295000, 385000, 125000,\n         305000, 395000, 255000, 510000, 155000, 350000, 265000, 475000, 170000, 370000,\n         620000, 280000, 195000, 410000, 240000]\n\nn = len(sqft)\n\n# Step 1: Min-max scale to [0, 1]\n# x_scaled = (x - min) / (max - min)\nmin_x, max_x = min(sqft), max(sqft)\nmin_y, max_y = min(price), max(price)\nsqft_s = []  # TODO: scale sqft\nprice_s = []  # TODO: scale price\n\n# Step 2: Initialize\nw = 0.0\nb = 0.0\nlr = 0.1\nepochs = 1000\n\n# Step 3: Gradient descent loop\nfor epoch in range(epochs):\n    # TODO: compute predictions, gradients, update w and b\n    pass\n\n# Step 4: Report results\n# TODO: compute MSE on scaled data\n# TODO: predict for 1500 sqft (scale input, predict, unscale output)",
        "solution_code": "# Gradient Descent Linear Regression\n\nsqft = [1200, 1850, 950, 2400, 1600, 1100, 3200, 1400, 2000, 800,\n        1750, 2200, 1300, 2800, 1050, 1900, 1500, 2600, 1150, 2100,\n        3500, 1650, 900, 2300, 1350]\nprice = [185000, 320000, 210000, 425000, 275000, 165000, 550000, 295000, 385000, 125000,\n         305000, 395000, 255000, 510000, 155000, 350000, 265000, 475000, 170000, 370000,\n         620000, 280000, 195000, 410000, 240000]\n\nn = len(sqft)\nmin_x, max_x = min(sqft), max(sqft)\nmin_y, max_y = min(price), max(price)\nsqft_s = [(x - min_x) / (max_x - min_x) for x in sqft]\nprice_s = [(y - min_y) / (max_y - min_y) for y in price]\n\nw = 0.0\nb = 0.0\nlr = 0.1\n\nfor epoch in range(1000):\n    preds = [w * sqft_s[i] + b for i in range(n)]\n    dw = (-2/n) * sum((price_s[i] - preds[i]) * sqft_s[i] for i in range(n))\n    db = (-2/n) * sum(price_s[i] - preds[i] for i in range(n))\n    w -= lr * dw\n    b -= lr * db\n\npreds = [w * sqft_s[i] + b for i in range(n)]\nmse = sum((price_s[i] - preds[i]) ** 2 for i in range(n)) / n\nprint(f\"Final MSE (scaled): {round(mse, 6)}\")\nprint(f\"Weight: {round(w, 4)}, Bias: {round(b, 4)}\")\n\nx_new = (1500 - min_x) / (max_x - min_x)\ny_scaled = w * x_new + b\ny_pred = y_scaled * (max_y - min_y) + min_y\nprint(f\"Prediction for 1500 sqft: ${round(y_pred, 2)}\")",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "Min-max: x_scaled = (x - min) / (max - min). Apply to both sqft and price.",
            "Gradients: dw = (-2/n) * sum((actual - pred) * x), db = (-2/n) * sum(actual - pred). Then w -= lr * dw.",
            "Unscale: y_original = y_scaled * (max_y - min_y) + min_y"
        ]),
        "skills_summary": json.dumps([
            "Implementing gradient descent optimization from scratch",
            "Applying min-max feature scaling for convergence",
            "Understanding learning rate and epoch tuning",
            "Converting between scaled and original value spaces"
        ]),
        "xp": 30,
    },
]

QUIZ_DS4 = {
    "order": 1, "title": "Linear Models Quiz", "slug": "ds-linear-models-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "In OLS linear regression, what does 'least squares' refer to?",
            "options": ["Minimizing the sum of absolute residuals", "Minimizing the sum of squared residuals", "Minimizing the number of data points used", "Minimizing the number of features"],
            "correct_answer": "Minimizing the sum of squared residuals",
            "explanation": "OLS minimizes the sum of (actual - predicted)² across all data points. Squaring penalizes large errors more than small ones and ensures the math works out to a clean closed-form solution."
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "An R-squared value of 0.85 means:",
            "options": ["85% of predictions are correct", "The model explains 85% of the variance in y", "The correlation is 0.85", "85% of data points are on the regression line"],
            "correct_answer": "The model explains 85% of the variance in y",
            "explanation": "R² = 1 - SS_res/SS_tot. A value of 0.85 means 85% of the total variance in y is captured by the model. The remaining 15% is unexplained (noise, missing features, non-linear relationships)."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "Why is feature scaling important for gradient descent?",
            "options": ["It makes the model more accurate", "It prevents overfitting", "It ensures features contribute equally to gradient updates, improving convergence", "It reduces the number of required features"],
            "correct_answer": "It ensures features contribute equally to gradient updates, improving convergence",
            "explanation": "Without scaling, features with large ranges (e.g., sqft: 800-3500) dominate the gradient, while features with small ranges (bedrooms: 1-5) barely influence it. Scaling puts all features on the same scale, allowing a single learning rate to work for all."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "If the learning rate in gradient descent is too large, what happens?",
            "options": ["Training is slower but more accurate", "The model converges faster", "The cost may oscillate or diverge instead of decreasing", "The model automatically switches to OLS"],
            "correct_answer": "The cost may oscillate or diverge instead of decreasing",
            "explanation": "A learning rate that's too large causes the parameters to overshoot the minimum, bouncing back and forth or spiraling outward. The cost function increases instead of decreasing. You need to reduce the learning rate."
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "RMSE of $15,000 for a house price model means:",
            "options": ["The model is 15,000% accurate", "On average, predictions are about $15,000 off from actual prices", "The model uses $15,000 as its baseline", "15,000 data points were used"],
            "correct_answer": "On average, predictions are about $15,000 off from actual prices",
            "explanation": "RMSE (Root Mean Squared Error) is in the same units as the target variable. An RMSE of $15,000 means typical prediction errors are around $15,000. Whether that's good depends on the price range -- great for luxury homes, poor for $50k homes."
        },
    ]
}

# ============================================================
# DS MODULE 5: Classification
# ============================================================

LESSONS_DS5 = [
    {
        "order": 1, "title": "Classification vs Regression", "slug": "ds-classification-intro", "xp": 15,
        "content_markdown": """
## Classification: Predicting Categories

While regression predicts continuous values (price, temperature), **classification** predicts categories (churn/no-churn, spam/not-spam).

### Binary Classification

The simplest case: two classes. Will this customer churn? Is this email spam? Will this loan default?

### Key Differences from Regression

| Aspect | Regression | Classification |
|--------|-----------|----------------|
| Output | Continuous number | Category (0 or 1) |
| Metric | RMSE, R² | Accuracy, Precision, Recall |
| Loss | Squared error | Cross-entropy / log loss |

### Decision Boundary

A classifier creates a **decision boundary** that separates classes. For example, if customers with tenure < 10 months AND monthly_charges > $70 tend to churn, the boundary is defined by those thresholds.

### The Classification Workflow

1. **Prepare features**: select relevant columns, scale if needed
2. **Split data**: training set and test set
3. **Train**: learn the decision boundary from training data
4. **Predict**: classify test data
5. **Evaluate**: compare predictions to actual labels
"""
    },
    {
        "order": 2, "title": "k-Nearest Neighbors", "slug": "ds-knn-algorithm", "xp": 15,
        "content_markdown": """
## k-Nearest Neighbors (k-NN)

k-NN is the simplest classification algorithm: to classify a new point, find the k closest training points and take a majority vote.

### The Algorithm

1. Calculate the **distance** from the new point to every training point
2. Select the **k nearest** neighbors
3. **Majority vote**: the most common class among neighbors is the prediction

### Distance Metric

**Euclidean distance** between two points:

```
d = sqrt((x1 - x2)² + (y1 - y2)²)
```

For multiple features:
```
d = sqrt(sum((ai - bi)² for each feature))
```

### Choosing k

- **k=1**: very sensitive to noise (overfitting)
- **k=n**: always predicts the majority class (underfitting)
- **Typical**: try k=3, 5, 7 and compare accuracy
- Use **odd k** for binary classification to avoid ties

### Feature Scaling is Critical

If tenure ranges 1-60 but charges range 40-95, distance is dominated by tenure. **Always scale features** before k-NN so each feature contributes equally.

### Pros and Cons

- **Pro**: Simple, no training phase, works well with enough data
- **Con**: Slow for large datasets (must compute all distances), sensitive to irrelevant features
"""
    },
    {
        "order": 3, "title": "Logistic Regression", "slug": "ds-logistic-regression", "xp": 15,
        "content_markdown": """
## Logistic Regression: Linear Model for Classification

Despite its name, logistic regression is a **classification** algorithm. It uses a linear model but passes the output through the **sigmoid function** to produce a probability.

### The Sigmoid Function

```
sigmoid(z) = 1 / (1 + exp(-z))
```

Properties:
- Input: any real number (-∞ to +∞)
- Output: always between 0 and 1 (a probability!)
- sigmoid(0) = 0.5
- Large positive z → output near 1
- Large negative z → output near 0

### The Model

```
z = w1*x1 + w2*x2 + ... + b
probability = sigmoid(z)
prediction = 1 if probability >= 0.5 else 0
```

### Training with Gradient Descent

The gradient update for logistic regression:

```
error = predicted_probability - actual_label
dw = (1/n) * sum(error * x)
db = (1/n) * sum(error)
w = w - learning_rate * dw
b = b - learning_rate * db
```

This looks similar to linear regression gradient descent! The difference is that `predicted` now goes through the sigmoid function.

### Why Not Just Use Linear Regression?

Linear regression can output values like -0.3 or 1.5, which don't make sense as probabilities. Sigmoid constrains the output to [0, 1].
"""
    },
    {
        "order": 4, "title": "Train/Test Split and Accuracy", "slug": "ds-train-test-split", "xp": 15,
        "content_markdown": """
## Properly Evaluating Classification Models

### Why Split Data?

A model that memorizes training data gets 100% training accuracy but fails on new data. Splitting ensures we measure **generalization**.

### Simple Train/Test Split

```python
# Use first 80% for training, last 20% for testing
split = int(0.8 * len(data))
train = data[:split]
test = data[split:]
```

### Accuracy

```
accuracy = correct_predictions / total_predictions
```

### When Accuracy Misleads

If 90% of customers don't churn, a model that always predicts "no churn" gets 90% accuracy but is useless! This is the **class imbalance** problem.

For imbalanced classes, use:
- **Precision**: Of predicted positives, how many are truly positive?
- **Recall**: Of actual positives, how many did we catch?
- **F1**: Harmonic mean of precision and recall

### Shuffling Matters

If data is sorted (all churners first, then non-churners), a simple split gives training data with only churners. **Shuffle** before splitting, or use stratified sampling to maintain class proportions.

```python
# Simple deterministic shuffle using index
indices = list(range(n))
# Stride-based pseudo-shuffle
shuffled = indices[::2] + indices[1::2]
```
"""
    },
]

PROJECTS_DS5 = [
    {
        "order": 1, "title": "k-NN Churn Classifier", "slug": "ds-knn-classifier",
        "language": "python",
        "instructions": """<h3>Build k-NN from Scratch</h3>
<p>Implement a k-nearest neighbors classifier to predict customer churn:</p>
<ol>
<li>Use <strong>tenure_months</strong> and <strong>monthly_charges</strong> as features</li>
<li><strong>Min-max scale</strong> both features to [0, 1]</li>
<li>Split: first 20 customers for training, last 5 for testing</li>
<li>Implement k-NN with <strong>k=3</strong></li>
<li>Print predictions and accuracy</li>
</ol>""",
        "starter_code": "# k-NN Churn Classifier from Scratch\n\n# Data: (tenure_months, monthly_charges, churned)\ndata = [\n    (12, 65.5, 1), (48, 45.0, 0), (6, 80.25, 1), (36, 55.0, 0),\n    (2, 90.0, 1), (60, 42.0, 0), (8, 75.0, 1), (24, 50.0, 0),\n    (3, 85.5, 1), (45, 48.0, 0), (15, 70.0, 1), (30, 52.5, 0),\n    (1, 95.0, 1), (55, 40.0, 0), (10, 72.0, 0), (42, 46.0, 0),\n    (4, 88.0, 1), (20, 58.0, 0), (7, 78.0, 1), (50, 44.0, 0),\n    (18, 62.0, 0), (9, 82.0, 1), (35, 47.5, 0), (5, 91.0, 1), (28, 54.0, 0),\n]\n\ntrain = data[:20]\ntest = data[20:]\n\n# Step 1: Find min/max for scaling\n# TODO\n\n# Step 2: Scale features\n# TODO\n\n# Step 3: Implement k-NN prediction\ndef predict_knn(train_scaled, test_point, k=3):\n    # TODO: compute distances, find k nearest, majority vote\n    return 0\n\n# Step 4: Predict and evaluate\n# TODO",
        "solution_code": "# k-NN Churn Classifier from Scratch\n\ndata = [\n    (12, 65.5, 1), (48, 45.0, 0), (6, 80.25, 1), (36, 55.0, 0),\n    (2, 90.0, 1), (60, 42.0, 0), (8, 75.0, 1), (24, 50.0, 0),\n    (3, 85.5, 1), (45, 48.0, 0), (15, 70.0, 1), (30, 52.5, 0),\n    (1, 95.0, 1), (55, 40.0, 0), (10, 72.0, 0), (42, 46.0, 0),\n    (4, 88.0, 1), (20, 58.0, 0), (7, 78.0, 1), (50, 44.0, 0),\n    (18, 62.0, 0), (9, 82.0, 1), (35, 47.5, 0), (5, 91.0, 1), (28, 54.0, 0),\n]\n\ntrain = data[:20]\ntest = data[20:]\n\n# Min-max scaling\nall_tenure = [d[0] for d in data]\nall_charges = [d[1] for d in data]\nmin_t, max_t = min(all_tenure), max(all_tenure)\nmin_c, max_c = min(all_charges), max(all_charges)\n\ndef scale(tenure, charges):\n    return ((tenure - min_t) / (max_t - min_t), (charges - min_c) / (max_c - min_c))\n\ntrain_scaled = [(scale(d[0], d[1]), d[2]) for d in train]\n\ndef predict_knn(train_scaled, test_point, k=3):\n    dists = []\n    for (features, label) in train_scaled:\n        d = ((features[0] - test_point[0])**2 + (features[1] - test_point[1])**2) ** 0.5\n        dists.append((d, label))\n    dists.sort()\n    neighbors = [label for _, label in dists[:k]]\n    return 1 if sum(neighbors) > k / 2 else 0\n\ncorrect = 0\nfor d in test:\n    point = scale(d[0], d[1])\n    pred = predict_knn(train_scaled, point, k=3)\n    actual = d[2]\n    print(f\"Tenure={d[0]}, Charges={d[1]} -> Predicted={pred}, Actual={actual}, {'OK' if pred == actual else 'WRONG'}\")\n    if pred == actual:\n        correct += 1\n\nprint(f\"\\nAccuracy: {correct}/{len(test)} = {round(correct/len(test)*100, 1)}%\")",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "Scale features first: (value - min) / (max - min). Use ALL data to find min/max.",
            "Distance: sqrt((t1-t2)² + (c1-c2)²). Sort distances, take k smallest.",
            "Majority vote: sum the labels of k neighbors. If sum > k/2, predict 1."
        ]),
        "skills_summary": json.dumps([
            "Implementing k-nearest neighbors classification from scratch",
            "Computing Euclidean distances for similarity measurement",
            "Applying feature scaling for distance-based algorithms",
            "Evaluating classifier accuracy on held-out test data"
        ]),
        "xp": 30,
    },
    {
        "order": 2, "title": "Logistic Regression Classifier", "slug": "ds-logistic-regression-classifier",
        "language": "python",
        "instructions": """<h3>Logistic Regression from Scratch</h3>
<p>Implement logistic regression with gradient descent for churn prediction:</p>
<ol>
<li>Use tenure and monthly_charges as features, min-max scaled</li>
<li>Implement the <strong>sigmoid function</strong></li>
<li>Train with <strong>gradient descent</strong> (1000 epochs, lr=0.5)</li>
<li>Split: first 20 training, last 5 testing</li>
<li>Print final weights, bias, and test accuracy</li>
</ol>""",
        "starter_code": "# Logistic Regression from Scratch\nimport math\n\ndata = [\n    (12, 65.5, 1), (48, 45.0, 0), (6, 80.25, 1), (36, 55.0, 0),\n    (2, 90.0, 1), (60, 42.0, 0), (8, 75.0, 1), (24, 50.0, 0),\n    (3, 85.5, 1), (45, 48.0, 0), (15, 70.0, 1), (30, 52.5, 0),\n    (1, 95.0, 1), (55, 40.0, 0), (10, 72.0, 0), (42, 46.0, 0),\n    (4, 88.0, 1), (20, 58.0, 0), (7, 78.0, 1), (50, 44.0, 0),\n    (18, 62.0, 0), (9, 82.0, 1), (35, 47.5, 0), (5, 91.0, 1), (28, 54.0, 0),\n]\n\ndef sigmoid(z):\n    # TODO: 1 / (1 + exp(-z))\n    return 0\n\n# TODO: scale features, train with gradient descent, evaluate",
        "solution_code": "# Logistic Regression from Scratch\nimport math\n\ndata = [\n    (12, 65.5, 1), (48, 45.0, 0), (6, 80.25, 1), (36, 55.0, 0),\n    (2, 90.0, 1), (60, 42.0, 0), (8, 75.0, 1), (24, 50.0, 0),\n    (3, 85.5, 1), (45, 48.0, 0), (15, 70.0, 1), (30, 52.5, 0),\n    (1, 95.0, 1), (55, 40.0, 0), (10, 72.0, 0), (42, 46.0, 0),\n    (4, 88.0, 1), (20, 58.0, 0), (7, 78.0, 1), (50, 44.0, 0),\n    (18, 62.0, 0), (9, 82.0, 1), (35, 47.5, 0), (5, 91.0, 1), (28, 54.0, 0),\n]\n\ndef sigmoid(z):\n    z = max(-500, min(500, z))\n    return 1 / (1 + math.exp(-z))\n\n# Scale features\nall_t = [d[0] for d in data]\nall_c = [d[1] for d in data]\nmin_t, max_t = min(all_t), max(all_t)\nmin_c, max_c = min(all_c), max(all_c)\n\ntrain = data[:20]\ntest = data[20:]\n\nX_train = [((d[0]-min_t)/(max_t-min_t), (d[1]-min_c)/(max_c-min_c)) for d in train]\ny_train = [d[2] for d in train]\n\nw1, w2, b = 0.0, 0.0, 0.0\nlr = 0.5\nn = len(X_train)\n\nfor epoch in range(1000):\n    dw1, dw2, db = 0.0, 0.0, 0.0\n    for i in range(n):\n        z = w1 * X_train[i][0] + w2 * X_train[i][1] + b\n        pred = sigmoid(z)\n        error = pred - y_train[i]\n        dw1 += error * X_train[i][0]\n        dw2 += error * X_train[i][1]\n        db += error\n    w1 -= lr * dw1 / n\n    w2 -= lr * dw2 / n\n    b -= lr * db / n\n\nprint(f\"Weights: w_tenure={round(w1, 4)}, w_charges={round(w2, 4)}, bias={round(b, 4)}\")\n\ncorrect = 0\nfor d in test:\n    x = ((d[0]-min_t)/(max_t-min_t), (d[1]-min_c)/(max_c-min_c))\n    prob = sigmoid(w1 * x[0] + w2 * x[1] + b)\n    pred = 1 if prob >= 0.5 else 0\n    print(f\"Tenure={d[0]}, Charges={d[1]} -> P(churn)={round(prob, 3)}, Pred={pred}, Actual={d[2]}\")\n    if pred == d[2]:\n        correct += 1\n\nprint(f\"\\nTest Accuracy: {correct}/{len(test)} = {round(correct/len(test)*100, 1)}%\")",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "Sigmoid: 1 / (1 + math.exp(-z)). Clamp z to avoid overflow: z = max(-500, min(500, z)).",
            "Gradient: error = sigmoid(z) - actual_label. Then dw += error * x, db += error.",
            "After training, predict: prob = sigmoid(w1*x1 + w2*x2 + b), class = 1 if prob >= 0.5"
        ]),
        "skills_summary": json.dumps([
            "Implementing logistic regression with gradient descent from scratch",
            "Using the sigmoid function to output probabilities",
            "Training a binary classifier with iterative optimization",
            "Interpreting model weights for feature importance"
        ]),
        "xp": 30,
    },
]

QUIZ_DS5 = {
    "order": 1, "title": "Classification Quiz", "slug": "ds-classification-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "What does the sigmoid function do in logistic regression?",
            "options": ["Scales features to [0, 1]", "Maps any real number to a probability between 0 and 1", "Computes the distance between points", "Selects the best features"],
            "correct_answer": "Maps any real number to a probability between 0 and 1",
            "explanation": "sigmoid(z) = 1/(1+exp(-z)) takes any real number and outputs a value in (0, 1), which we interpret as the probability of belonging to the positive class."
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "In k-NN, what happens when you increase k from 1 to a large value?",
            "options": ["The model becomes more complex", "The decision boundary becomes smoother, potentially underfitting", "Training becomes slower", "Accuracy always improves"],
            "correct_answer": "The decision boundary becomes smoother, potentially underfitting",
            "explanation": "Larger k means more neighbors vote, smoothing out noise but also blurring real patterns. At k=1 the model is very sensitive to noise (overfit); at k=n it always predicts the majority class (underfit)."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "Why is feature scaling critical for k-NN but not for decision trees?",
            "options": ["k-NN is based on distances which are affected by scale; trees split on thresholds within each feature independently", "Feature scaling makes k-NN faster", "Trees don't use features", "Scaling is always necessary for all algorithms"],
            "correct_answer": "k-NN is based on distances which are affected by scale; trees split on thresholds within each feature independently",
            "explanation": "k-NN computes distances across features, so a feature with range 0-1000 dominates one with range 0-1. Trees compare values within a single feature at each split, so the absolute scale doesn't matter."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "A model always predicts 'no churn' on a dataset where 90% of customers don't churn. Its accuracy is:",
            "options": ["0%", "50%", "90%", "100%"],
            "correct_answer": "90%",
            "explanation": "The model gets all 90% of non-churners correct and all 10% of churners wrong, giving 90% accuracy. This shows why accuracy alone is misleading for imbalanced classes -- this useless model looks great!"
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "In logistic regression, a negative weight for 'tenure' means:",
            "options": ["Tenure is not important", "Higher tenure increases churn probability", "Higher tenure decreases churn probability", "The feature should be removed"],
            "correct_answer": "Higher tenure decreases churn probability",
            "explanation": "A negative weight means as tenure increases, the linear combination z decreases, which decreases sigmoid(z), which decreases the predicted probability of churn. This makes sense: longer-tenured customers are less likely to leave."
        },
    ]
}

# ============================================================
# DS MODULE 6: Model Evaluation & Selection
# ============================================================

LESSONS_DS6 = [
    {
        "order": 1, "title": "Confusion Matrix", "slug": "ds-confusion-matrix", "xp": 15,
        "content_markdown": """
## The Confusion Matrix

A confusion matrix is a 2x2 table that breaks down all predictions into four categories:

```
                    Predicted Positive    Predicted Negative
Actual Positive     True Positive (TP)    False Negative (FN)
Actual Negative     False Positive (FP)   True Negative (TN)
```

### Example: Churn Prediction

- **TP**: Predicted churn, actually churned (correctly caught!)
- **FP**: Predicted churn, didn't churn (false alarm)
- **FN**: Predicted no churn, actually churned (missed!)
- **TN**: Predicted no churn, didn't churn (correctly identified loyal)

### Computing from Lists

```python
def confusion_matrix(actual, predicted):
    tp = sum(1 for a, p in zip(actual, predicted) if a == 1 and p == 1)
    fp = sum(1 for a, p in zip(actual, predicted) if a == 0 and p == 1)
    fn = sum(1 for a, p in zip(actual, predicted) if a == 1 and p == 0)
    tn = sum(1 for a, p in zip(actual, predicted) if a == 0 and p == 0)
    return tp, fp, fn, tn
```

### Why It Matters

Accuracy = (TP + TN) / total, but this hides the **type** of errors. In medical testing, a false negative (missing a disease) is much worse than a false positive (unnecessary followup test).
"""
    },
    {
        "order": 2, "title": "Precision, Recall, and F1", "slug": "ds-precision-recall-f1", "xp": 15,
        "content_markdown": """
## Beyond Accuracy: Precision, Recall, F1

### Precision

Of all items we **predicted positive**, how many are truly positive?

```
Precision = TP / (TP + FP)
```

High precision = few false alarms. Important when false positives are costly (spam filter: don't put real emails in spam).

### Recall (Sensitivity)

Of all **actual positives**, how many did we catch?

```
Recall = TP / (TP + FN)
```

High recall = catches most positives. Important when false negatives are costly (disease screening: don't miss sick patients).

### The Precision-Recall Tradeoff

You can't maximize both. A model that predicts "positive" for everything gets perfect recall (catches all positives) but terrible precision (tons of false positives).

### F1 Score

The harmonic mean of precision and recall:

```
F1 = 2 * (precision * recall) / (precision + recall)
```

F1 balances both metrics. It's high only when BOTH precision and recall are reasonably high. F1 = 1.0 is perfect; F1 = 0.0 is worst.

### When to Use What

- **Balanced classes**: Accuracy is fine
- **Imbalanced, FP costly**: Optimize precision
- **Imbalanced, FN costly**: Optimize recall
- **General imbalanced**: Use F1 as a balanced metric
"""
    },
    {
        "order": 3, "title": "Cross-Validation", "slug": "ds-cross-validation", "xp": 15,
        "content_markdown": """
## Cross-Validation: Reliable Model Evaluation

A single train/test split is noisy. The test results depend on which data points happen to be in the test set. **Cross-validation** averages over multiple splits.

### k-Fold Cross-Validation

1. Divide data into k equal **folds** (e.g., k=5)
2. For each fold i:
   - Use fold i as the test set
   - Use remaining k-1 folds as the training set
   - Train model, evaluate on fold i
3. Average the k evaluation scores

### Example: 5-Fold CV

```
Fold 1: [TEST] [train] [train] [train] [train]
Fold 2: [train] [TEST] [train] [train] [train]
Fold 3: [train] [train] [TEST] [train] [train]
Fold 4: [train] [train] [train] [TEST] [train]
Fold 5: [train] [train] [train] [train] [TEST]
```

### Benefits

- Every data point is used for both training and testing
- The average score is more reliable than a single split
- The standard deviation across folds indicates stability

### Implementing from Scratch

```python
fold_size = len(data) // k
for i in range(k):
    test = data[i * fold_size : (i + 1) * fold_size]
    train = data[:i * fold_size] + data[(i + 1) * fold_size:]
    # train model, evaluate, collect score
```
"""
    },
    {
        "order": 4, "title": "Bias-Variance Tradeoff", "slug": "ds-bias-variance", "xp": 15,
        "content_markdown": """
## The Bias-Variance Tradeoff

Every model error can be decomposed into three parts:

```
Total Error = Bias² + Variance + Irreducible Noise
```

### Bias

Error from **oversimplified** assumptions. A linear model fitting curved data has high bias -- it systematically misses the pattern. This is **underfitting**.

### Variance

Error from **sensitivity to training data**. A very flexible model that changes dramatically with different training sets has high variance. This is **overfitting**.

### The Tradeoff

| Model Complexity | Bias | Variance | Training Error | Test Error |
|-----------------|------|----------|---------------|------------|
| Too simple | High | Low | High | High |
| Just right | Medium | Medium | Medium | Low |
| Too complex | Low | High | Very low | High |

### Detecting the Problem

- **High bias**: Training AND test error are both high → model is too simple
- **High variance**: Training error is low but test error is high → model is too complex

### Solutions

- **High bias**: Add more features, use a more complex model
- **High variance**: Reduce features, get more data, use regularization, simplify model

### Practical Tip

Start simple. If training error is too high, add complexity. If test error diverges from training error, reduce complexity.
"""
    },
]

PROJECTS_DS6 = [
    {
        "order": 1, "title": "Confusion Matrix & Metrics Calculator", "slug": "ds-confusion-matrix-calc",
        "language": "python",
        "instructions": """<h3>Build a Classification Metrics Calculator</h3>
<p>Given lists of actual and predicted labels, compute:</p>
<ol>
<li>The <strong>confusion matrix</strong> (TP, FP, FN, TN)</li>
<li><strong>Accuracy</strong>, <strong>Precision</strong>, <strong>Recall</strong>, <strong>F1 Score</strong></li>
</ol>
<p>Test with two scenarios: a balanced model and a model that always predicts 0.</p>""",
        "starter_code": "# Classification Metrics Calculator\n\n# Scenario 1: A reasonable model\nactual_1    = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1]\npredicted_1 = [1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1, 1, 1, 0, 0, 1]\n\n# Scenario 2: Always predicts 0 (no churn)\nactual_2    = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1]\npredicted_2 = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]\n\ndef compute_metrics(actual, predicted):\n    # TODO: Compute TP, FP, FN, TN\n    # TODO: Compute accuracy, precision, recall, F1\n    pass\n\n# TODO: Print metrics for both scenarios",
        "solution_code": "# Classification Metrics Calculator\n\nactual_1    = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1]\npredicted_1 = [1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1, 1, 1, 0, 0, 1]\n\nactual_2    = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1]\npredicted_2 = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]\n\ndef compute_metrics(actual, predicted):\n    tp = sum(1 for a, p in zip(actual, predicted) if a == 1 and p == 1)\n    fp = sum(1 for a, p in zip(actual, predicted) if a == 0 and p == 1)\n    fn = sum(1 for a, p in zip(actual, predicted) if a == 1 and p == 0)\n    tn = sum(1 for a, p in zip(actual, predicted) if a == 0 and p == 0)\n    \n    accuracy = (tp + tn) / (tp + fp + fn + tn)\n    precision = tp / (tp + fp) if (tp + fp) > 0 else 0\n    recall = tp / (tp + fn) if (tp + fn) > 0 else 0\n    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0\n    \n    print(f\"  TP={tp}, FP={fp}, FN={fn}, TN={tn}\")\n    print(f\"  Accuracy:  {round(accuracy, 4)}\")\n    print(f\"  Precision: {round(precision, 4)}\")\n    print(f\"  Recall:    {round(recall, 4)}\")\n    print(f\"  F1 Score:  {round(f1, 4)}\")\n\nprint(\"Scenario 1: Reasonable model\")\ncompute_metrics(actual_1, predicted_1)\nprint(\"\\nScenario 2: Always predicts 0\")\ncompute_metrics(actual_2, predicted_2)",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "TP: both actual and predicted are 1. Use zip() to iterate both lists together.",
            "Precision = TP / (TP + FP). Guard against division by zero.",
            "F1 = 2 * precision * recall / (precision + recall). Also guard against zero."
        ]),
        "skills_summary": json.dumps([
            "Computing confusion matrix from predictions and actuals",
            "Calculating precision, recall, and F1 score from scratch",
            "Understanding why accuracy is misleading for imbalanced classes",
            "Comparing model quality across different scenarios"
        ]),
        "xp": 25,
    },
    {
        "order": 2, "title": "k-Fold Cross-Validation", "slug": "ds-kfold-cv",
        "language": "python",
        "instructions": """<h3>Implement k-Fold Cross-Validation</h3>
<p>Build k-fold CV from scratch and use it to evaluate a simple threshold classifier on the churn data:</p>
<ol>
<li>Implement a function that splits data into k folds</li>
<li>For each fold, train a simple rule (predict churn if tenure < threshold) and evaluate accuracy</li>
<li>Report mean and std of accuracy across 5 folds</li>
<li>Compare thresholds of 10, 15, and 20 months</li>
</ol>""",
        "starter_code": "# k-Fold Cross-Validation from Scratch\n\ndata = [\n    (12, 1), (48, 0), (6, 1), (36, 0), (2, 1),\n    (60, 0), (8, 1), (24, 0), (3, 1), (45, 0),\n    (15, 1), (30, 0), (1, 1), (55, 0), (10, 0),\n    (42, 0), (4, 1), (20, 0), (7, 1), (50, 0),\n    (18, 0), (9, 1), (35, 0), (5, 1), (28, 0),\n]\n# (tenure_months, churned)\n\ndef kfold_split(data, k=5):\n    \"\"\"Yield (train, test) tuples for k folds.\"\"\"\n    # TODO\n    pass\n\ndef evaluate_threshold(train, test, threshold):\n    \"\"\"Predict churn if tenure < threshold. Return accuracy.\"\"\"\n    # TODO\n    return 0\n\n# TODO: Run 5-fold CV for thresholds 10, 15, 20",
        "solution_code": "# k-Fold Cross-Validation from Scratch\n\ndata = [\n    (12, 1), (48, 0), (6, 1), (36, 0), (2, 1),\n    (60, 0), (8, 1), (24, 0), (3, 1), (45, 0),\n    (15, 1), (30, 0), (1, 1), (55, 0), (10, 0),\n    (42, 0), (4, 1), (20, 0), (7, 1), (50, 0),\n    (18, 0), (9, 1), (35, 0), (5, 1), (28, 0),\n]\n\ndef kfold_split(data, k=5):\n    fold_size = len(data) // k\n    for i in range(k):\n        test = data[i * fold_size : (i + 1) * fold_size]\n        train = data[:i * fold_size] + data[(i + 1) * fold_size:]\n        yield train, test\n\ndef evaluate_threshold(train, test, threshold):\n    correct = 0\n    for tenure, actual in test:\n        pred = 1 if tenure < threshold else 0\n        if pred == actual:\n            correct += 1\n    return correct / len(test)\n\nfor threshold in [10, 15, 20]:\n    scores = []\n    for train, test in kfold_split(data, k=5):\n        acc = evaluate_threshold(train, test, threshold)\n        scores.append(acc)\n    mean_acc = sum(scores) / len(scores)\n    std_acc = (sum((s - mean_acc)**2 for s in scores) / len(scores)) ** 0.5\n    print(f\"Threshold={threshold}: Mean Accuracy={round(mean_acc, 4)}, Std={round(std_acc, 4)}\")\n    print(f\"  Fold scores: {[round(s, 2) for s in scores]}\")",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "fold_size = len(data) // k. Fold i uses indices i*fold_size to (i+1)*fold_size.",
            "For each fold: test = data[start:end], train = data[:start] + data[end:]",
            "Standard deviation: sqrt(mean of squared deviations from the mean)"
        ]),
        "skills_summary": json.dumps([
            "Implementing k-fold cross-validation from scratch",
            "Evaluating model stability across multiple data splits",
            "Comparing hyperparameters (thresholds) with cross-validation",
            "Computing mean and standard deviation of model performance"
        ]),
        "xp": 30,
    },
]

QUIZ_DS6 = {
    "order": 1, "title": "Model Evaluation Quiz", "slug": "ds-model-eval-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "A model has TP=80, FP=20, FN=10, TN=90. What is its precision?",
            "options": ["0.80", "0.89", "0.90", "0.85"],
            "correct_answer": "0.80",
            "explanation": "Precision = TP / (TP + FP) = 80 / (80 + 20) = 0.80. Of the 100 positive predictions the model made, 80 were actually positive."
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "When is recall more important than precision?",
            "options": ["When false positives are costly (e.g., spam filter)", "When false negatives are costly (e.g., disease screening)", "When classes are perfectly balanced", "When you have lots of training data"],
            "correct_answer": "When false negatives are costly (e.g., disease screening)",
            "explanation": "Recall = TP / (TP + FN). High recall means catching most actual positives. In disease screening, missing a sick patient (FN) is far worse than a false alarm (FP), so recall is prioritized."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "In 5-fold cross-validation, how many times is each data point used for testing?",
            "options": ["0 times", "1 time", "4 times", "5 times"],
            "correct_answer": "1 time",
            "explanation": "Each data point appears in exactly one fold as test data, and in the other 4 folds as training data. This ensures every point is tested on a model that never saw it during training."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "A model has low training error but high test error. This indicates:",
            "options": ["High bias (underfitting)", "High variance (overfitting)", "The data is too noisy", "The test set is too small"],
            "correct_answer": "High variance (overfitting)",
            "explanation": "Low training error + high test error is the classic sign of overfitting. The model has memorized the training data (including its noise) rather than learning generalizable patterns."
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "The F1 score is the harmonic mean of precision and recall. If precision=0.9 and recall=0.1, F1 is approximately:",
            "options": ["0.50", "0.18", "0.45", "0.90"],
            "correct_answer": "0.18",
            "explanation": "F1 = 2 * (0.9 * 0.1) / (0.9 + 0.1) = 2 * 0.09 / 1.0 = 0.18. The harmonic mean is pulled toward the lower value, so even though precision is great, the poor recall drags F1 down. Both need to be good for high F1."
        },
    ]
}

# ============================================================
# DS MODULE 7: End-to-End Data Science
# ============================================================

LESSONS_DS7 = [
    {
        "order": 1, "title": "The Data Science Workflow", "slug": "ds-workflow", "xp": 15,
        "content_markdown": """
## The Full Data Science Workflow

Real data science follows an iterative process:

### 1. Define the Question

Bad: "Analyze our data." Good: "Which user behaviors in week 1 predict subscription within 30 days?"

A clear question drives every subsequent step. Without it, you'll generate charts nobody acts on.

### 2. Collect and Understand Data

- What data is available?
- How was it collected? (Sampling bias?)
- What do the columns mean? (Talk to domain experts)
- How much data do you have? (Enough for the analysis?)

### 3. Clean and Prepare

- Handle missing values
- Fix data types
- Remove or investigate outliers
- Create derived features (feature engineering)

### 4. Explore (EDA)

- Summary statistics
- Distributions
- Correlations
- Group comparisons

### 5. Model (if needed)

Not every question needs ML. Often SQL analysis or simple statistics suffice.

### 6. Evaluate

- Does the model generalize? (Cross-validation)
- Is the effect practically significant? (Effect size)
- What are the failure modes? (Error analysis)

### 7. Communicate

The best analysis is useless if stakeholders don't understand it. Lead with the insight, support with evidence, suggest actions.
"""
    },
    {
        "order": 2, "title": "A/B Testing", "slug": "ds-ab-testing", "xp": 15,
        "content_markdown": """
## A/B Testing: Causal Inference

Correlation isn't causation. A/B tests (randomized experiments) establish causal effects.

### How A/B Tests Work

1. Randomly split users into **Control** (A) and **Treatment** (B) groups
2. Show control the old experience, treatment the new experience
3. Measure the metric of interest (conversion rate, revenue, etc.)
4. Use a statistical test to determine if the difference is significant

### The Z-Test for Proportions

Comparing two conversion rates:

```python
p1 = conversions_A / n_A  # control rate
p2 = conversions_B / n_B  # treatment rate
p_pool = (conversions_A + conversions_B) / (n_A + n_B)

se = (p_pool * (1 - p_pool) * (1/n_A + 1/n_B)) ** 0.5
z = (p2 - p1) / se
```

If |z| > 1.96, the difference is significant at the 95% level.

### Common Pitfalls

- **Peeking**: checking results too early inflates false positives
- **Multiple comparisons**: testing many metrics without correction
- **Underpowered tests**: not enough users to detect small effects
- **Selection bias**: non-random group assignment

### Sample Size Calculation

Minimum sample size per group for a two-proportion test:

```
n = (z_alpha + z_beta)^2 * (p1(1-p1) + p2(1-p2)) / (p2 - p1)^2
```

For detecting a 5% lift from a 10% baseline with 80% power: ~1,600 per group.
"""
    },
    {
        "order": 3, "title": "Feature Engineering", "slug": "ds-feature-engineering", "xp": 15,
        "content_markdown": """
## Feature Engineering: Creating Better Inputs

Feature engineering is often the difference between a mediocre model and a great one. Raw data rarely has the ideal features for prediction.

### Types of Feature Engineering

**Numeric transformations:**
- Log transform: `log(price)` -- reduces skew
- Binning: continuous → categorical (age groups)
- Interactions: `sqft * bedrooms` captures the combined effect
- Ratios: `price / sqft` = price per square foot

**Categorical encoding:**
- Binary: has_garage → 0 or 1
- One-hot: neighborhood → is_downtown, is_westside, etc.
- Target encoding: replace category with its average target value

**Time-based features:**
- Day of week, month, quarter
- Time since event (days since signup)
- Rolling averages (avg sessions over last 7 days)

### From Our Datasets

```python
# Housing: price per sqft
price_per_sqft = price / sqft

# Web funnel: engagement decay rate
decay_rate = (sessions_week1 - sessions_week4) / sessions_week1

# Customer: support intensity
support_rate = num_tickets / tenure_months
```

### The Golden Rule

Feature engineering encodes **domain knowledge** into data. The more you understand the problem domain, the better features you'll create.
"""
    },
    {
        "order": 4, "title": "Communicating Results", "slug": "ds-communicating-results", "xp": 15,
        "content_markdown": """
## Communicating Data Science Results

### The Pyramid Principle

Lead with the conclusion, then support with evidence:

1. **So what?** -- The headline insight and recommended action
2. **Key evidence** -- 2-3 supporting data points
3. **Methodology** -- How you got there (for those who want details)

Bad: "I ran a logistic regression on 25 features with 5-fold CV..."
Good: "Month-to-month fiber customers churn at 11x the rate of long-term DSL customers. Offering annual contract discounts to this segment could reduce churn by 30%."

### Effective Data Communication

- **Know your audience**: Executives want actions, engineers want details
- **One chart, one point**: Don't overload visualizations
- **Use comparisons**: "2x higher" is clearer than "increased from 0.044 to 0.088"
- **Quantify uncertainty**: "Between 25% and 64% with 95% confidence"
- **Show limitations**: What the analysis can't tell you

### Common Mistakes

- Presenting correlation as causation
- Cherry-picking favorable results
- Ignoring sample size in comparisons
- Using overly complex visualizations
- Burying the lead in methodology details

### The Data Scientist's Job

Your job isn't to build models -- it's to help the organization make better decisions with data. The model is just one tool.
"""
    },
]

PROJECTS_DS7 = [
    {
        "order": 1, "title": "A/B Test Analyzer", "slug": "ds-ab-test-analyzer",
        "language": "python",
        "instructions": """<h3>Build an A/B Test Analyzer</h3>
<p>Implement a complete A/B test analysis from scratch:</p>
<ol>
<li>Two groups from web funnel: Jan signups (control) vs Feb signups (treatment with new onboarding)</li>
<li>Metric: subscription conversion rate</li>
<li>Compute conversion rates for both groups</li>
<li>Implement the <strong>z-test for proportions</strong></li>
<li>Determine if the difference is statistically significant (p < 0.05)</li>
<li>Compute the 95% confidence interval for the difference</li>
</ol>""",
        "starter_code": "# A/B Test Analyzer\nimport math\n\n# Jan cohort (control): did they subscribe?\ncontrol = [1, 0, 1, 0, 1, 1, 0, 1, 0, 1]  # 10 users\n# Feb cohort (treatment): new onboarding\ntreatment = [1, 0, 1, 0, 1, 1, 0, 1, 0, 1]  # 10 users\n\n# Step 1: Conversion rates\n# TODO\n\n# Step 2: Pooled proportion and standard error\n# TODO\n\n# Step 3: Z-score\n# TODO\n\n# Step 4: Is it significant? (|z| > 1.96)\n# TODO\n\n# Step 5: Confidence interval for the difference\n# TODO",
        "solution_code": "# A/B Test Analyzer\nimport math\n\n# Jan cohort (control): subscribed?\ncontrol = [1, 0, 1, 0, 1, 1, 0, 1, 0, 1]\n# Feb cohort (treatment): new onboarding\ntreatment = [1, 0, 1, 0, 1, 1, 0, 1, 0, 1]\n\n# Step 1: Conversion rates\nn_c, n_t = len(control), len(treatment)\nconv_c = sum(control) / n_c\nconv_t = sum(treatment) / n_t\nprint(f\"Control conversion: {round(conv_c, 4)} ({sum(control)}/{n_c})\")\nprint(f\"Treatment conversion: {round(conv_t, 4)} ({sum(treatment)}/{n_t})\")\nprint(f\"Absolute difference: {round(conv_t - conv_c, 4)}\")\n\n# Step 2: Pooled proportion and SE\np_pool = (sum(control) + sum(treatment)) / (n_c + n_t)\nse = (p_pool * (1 - p_pool) * (1/n_c + 1/n_t)) ** 0.5\nprint(f\"\\nPooled proportion: {round(p_pool, 4)}\")\nprint(f\"Standard error: {round(se, 4)}\")\n\n# Step 3: Z-score\nif se > 0:\n    z = (conv_t - conv_c) / se\nelse:\n    z = 0.0\nprint(f\"Z-score: {round(z, 4)}\")\n\n# Step 4: Significance\nsignificant = abs(z) > 1.96\nprint(f\"Significant at 95%: {significant}\")\n\n# Step 5: CI for the difference\nse_diff = (conv_c*(1-conv_c)/n_c + conv_t*(1-conv_t)/n_t) ** 0.5\ndiff = conv_t - conv_c\nci_low = diff - 1.96 * se_diff\nci_high = diff + 1.96 * se_diff\nprint(f\"\\n95% CI for difference: ({round(ci_low, 4)}, {round(ci_high, 4)})\")\nif ci_low <= 0 <= ci_high:\n    print(\"CI contains 0 -- cannot conclude treatment is better\")\nelse:\n    print(\"CI does not contain 0 -- statistically significant difference\")",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "Conversion rate = sum(list) / len(list). Pooled = total successes / total users.",
            "SE = sqrt(p_pool * (1 - p_pool) * (1/n1 + 1/n2)). Z = (p2 - p1) / SE.",
            "For the CI: SE_diff = sqrt(p1*(1-p1)/n1 + p2*(1-p2)/n2). CI = diff ± 1.96 * SE_diff."
        ]),
        "skills_summary": json.dumps([
            "Implementing a z-test for proportions from scratch",
            "Computing statistical significance for A/B tests",
            "Building confidence intervals for effect sizes",
            "Making data-driven decisions about product changes"
        ]),
        "xp": 30,
    },
    {
        "order": 2, "title": "End-to-End Housing Analysis", "slug": "ds-end-to-end-housing",
        "language": "python",
        "instructions": """<h3>End-to-End Mini DS Pipeline</h3>
<p>Complete the full data science workflow on the housing dataset:</p>
<ol>
<li><strong>EDA</strong>: Compute mean, std, and correlation (sqft vs price)</li>
<li><strong>Feature engineering</strong>: Create price_per_sqft and is_large (sqft > 2000)</li>
<li><strong>Model</strong>: Train OLS linear regression (sqft → price) on first 20 houses</li>
<li><strong>Evaluate</strong>: Compute RMSE and R² on the last 5 houses</li>
<li><strong>Insight</strong>: Print a summary recommendation</li>
</ol>""",
        "starter_code": "# End-to-End Housing Analysis\n\nsqft = [1200, 1850, 950, 2400, 1600, 1100, 3200, 1400, 2000, 800,\n        1750, 2200, 1300, 2800, 1050, 1900, 1500, 2600, 1150, 2100,\n        3500, 1650, 900, 2300, 1350]\nprice = [185000, 320000, 210000, 425000, 275000, 165000, 550000, 295000, 385000, 125000,\n         305000, 395000, 255000, 510000, 155000, 350000, 265000, 475000, 170000, 370000,\n         620000, 280000, 195000, 410000, 240000]\n\n# Step 1: EDA\n# TODO: mean, std, correlation\n\n# Step 2: Feature engineering\n# TODO: price_per_sqft, is_large\n\n# Step 3: Train model on first 20\n# TODO: OLS regression\n\n# Step 4: Evaluate on last 5\n# TODO: RMSE and R-squared on test set\n\n# Step 5: Summary insight\n# TODO: print findings",
        "solution_code": "# End-to-End Housing Analysis\n\nsqft = [1200, 1850, 950, 2400, 1600, 1100, 3200, 1400, 2000, 800,\n        1750, 2200, 1300, 2800, 1050, 1900, 1500, 2600, 1150, 2100,\n        3500, 1650, 900, 2300, 1350]\nprice = [185000, 320000, 210000, 425000, 275000, 165000, 550000, 295000, 385000, 125000,\n         305000, 395000, 255000, 510000, 155000, 350000, 265000, 475000, 170000, 370000,\n         620000, 280000, 195000, 410000, 240000]\n\nn = len(sqft)\nprint(\"=== STEP 1: EDA ===\")\nmean_s = sum(sqft) / n\nmean_p = sum(price) / n\nstd_p = (sum((p - mean_p)**2 for p in price) / n) ** 0.5\nnum = sum((sqft[i]-mean_s)*(price[i]-mean_p) for i in range(n))\nden = (sum((s-mean_s)**2 for s in sqft) * sum((p-mean_p)**2 for p in price)) ** 0.5\ncorr = num / den\nprint(f\"Mean sqft: {round(mean_s, 0)}, Mean price: ${round(mean_p, 0)}\")\nprint(f\"Std price: ${round(std_p, 0)}\")\nprint(f\"Correlation (sqft, price): {round(corr, 4)}\")\n\nprint(\"\\n=== STEP 2: Feature Engineering ===\")\nprice_per_sqft = [round(price[i]/sqft[i], 2) for i in range(n)]\nis_large = [1 if s > 2000 else 0 for s in sqft]\nprint(f\"Avg price/sqft: ${round(sum(price_per_sqft)/n, 2)}\")\nprint(f\"Large houses (>2000 sqft): {sum(is_large)}/{n}\")\n\nprint(\"\\n=== STEP 3: Train Model (first 20) ===\")\ntrain_x, train_y = sqft[:20], price[:20]\nnt = len(train_x)\nmx = sum(train_x) / nt\nmy = sum(train_y) / nt\nslope = sum((train_x[i]-mx)*(train_y[i]-my) for i in range(nt)) / sum((train_x[i]-mx)**2 for i in range(nt))\nintercept = my - slope * mx\nprint(f\"Model: price = {round(slope, 2)} * sqft + {round(intercept, 2)}\")\n\nprint(\"\\n=== STEP 4: Evaluate (last 5) ===\")\ntest_x, test_y = sqft[20:], price[20:]\npreds = [slope * x + intercept for x in test_x]\nrmse = (sum((test_y[i]-preds[i])**2 for i in range(5)) / 5) ** 0.5\nss_res = sum((test_y[i]-preds[i])**2 for i in range(5))\ntest_mean = sum(test_y) / 5\nss_tot = sum((test_y[i]-test_mean)**2 for i in range(5))\nr2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0\nprint(f\"Test RMSE: ${round(rmse, 2)}\")\nprint(f\"Test R-squared: {round(r2, 4)}\")\n\nprint(\"\\n=== STEP 5: Insights ===\")\nprint(f\"Each additional sqft adds ~${round(slope, 0)} to the price.\")\nprint(f\"The model explains {round(r2*100, 1)}% of price variance on test data.\")\nprint(f\"Sqft and price have a strong positive correlation (r={round(corr, 2)}).\")",
        "dataset_file": None,
        "expected_output": None,
        "test_query": None,
        "hints": json.dumps([
            "Correlation: num = sum((xi-mean_x)*(yi-mean_y)), den = sqrt(sum_sq_x * sum_sq_y)",
            "OLS: slope = sum((xi-mx)*(yi-my)) / sum((xi-mx)²), intercept = my - slope * mx",
            "RMSE = sqrt(mean of squared errors). R² = 1 - SS_res / SS_tot on test data."
        ]),
        "skills_summary": json.dumps([
            "Executing the complete data science workflow from EDA to insights",
            "Engineering features that capture domain knowledge",
            "Training and evaluating a predictive model on separate data splits",
            "Communicating findings with clear summary statistics"
        ]),
        "xp": 35,
    },
]

QUIZ_DS7 = {
    "order": 1, "title": "End-to-End Data Science Quiz", "slug": "ds-end-to-end-quiz", "xp": 20,
    "questions": [
        {
            "order": 1, "question_type": "multiple_choice",
            "question_text": "In an A/B test, why is randomization important?",
            "options": ["It makes the test run faster", "It ensures both groups are comparable, isolating the effect of the change", "It increases the sample size", "It reduces the need for statistical tests"],
            "correct_answer": "It ensures both groups are comparable, isolating the effect of the change",
            "explanation": "Randomization distributes known and unknown confounding variables equally between groups. Without it, differences in outcomes could be due to pre-existing group differences rather than the treatment."
        },
        {
            "order": 2, "question_type": "multiple_choice",
            "question_text": "Which feature engineering technique would help capture the idea that 'newer houses in good neighborhoods are more expensive'?",
            "options": ["Log transform of price", "An interaction feature: (1/age) * neighborhood_score", "Standardizing all features", "Removing the age column"],
            "correct_answer": "An interaction feature: (1/age) * neighborhood_score",
            "explanation": "Interaction features capture combined effects. A low-age (new) house in a good neighborhood has a high interaction value, encoding the joint effect that neither feature alone captures."
        },
        {
            "order": 3, "question_type": "multiple_choice",
            "question_text": "You run an A/B test and get z=1.5 (p≈0.13). What should you conclude?",
            "options": ["The treatment definitely doesn't work", "The result is statistically significant", "There's not enough evidence to conclude the treatment has an effect at the 95% confidence level", "You should run the treatment on all users"],
            "correct_answer": "There's not enough evidence to conclude the treatment has an effect at the 95% confidence level",
            "explanation": "p=0.13 > 0.05, so we fail to reject the null hypothesis. This doesn't prove no effect exists -- it means we don't have enough evidence. The effect might be real but too small to detect with this sample size."
        },
        {
            "order": 4, "question_type": "multiple_choice",
            "question_text": "When communicating data science results to executives, you should:",
            "options": ["Start with the methodology and statistical tests", "Lead with the actionable insight, then support with data", "Show all the code you wrote", "Present every chart and table from your analysis"],
            "correct_answer": "Lead with the actionable insight, then support with data",
            "explanation": "Executives care about business impact and decisions. Lead with 'what should we do and why', support with key evidence, and have methodology details available if asked. The pyramid principle: conclusion first, evidence second."
        },
        {
            "order": 5, "question_type": "multiple_choice",
            "question_text": "What is the most common reason data science projects fail to deliver value?",
            "options": ["The model accuracy wasn't high enough", "The wrong algorithm was chosen", "The business question was poorly defined or the results weren't actionable", "Not enough data was available"],
            "correct_answer": "The business question was poorly defined or the results weren't actionable",
            "explanation": "A technically brilliant model answering the wrong question delivers zero value. The most impactful step is clearly defining what decision will change based on the analysis. Start with the decision, work backward to what data and analysis you need."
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
        if Module.query.filter_by(module_type="ds").first():
            print("DS modules already exist. Skipping.")
            return

        # Create DS modules
        ds_mods = {}
        for m in DS_MODULES:
            mod = Module(**m)
            db.session.add(mod)
            db.session.flush()
            ds_mods[m["number"]] = mod

        all_content = [
            (1, LESSONS_DS1, PROJECTS_DS1, QUIZ_DS1),
            (2, LESSONS_DS2, PROJECTS_DS2, QUIZ_DS2),
            (3, LESSONS_DS3, PROJECTS_DS3, QUIZ_DS3),
            (4, LESSONS_DS4, PROJECTS_DS4, QUIZ_DS4),
            (5, LESSONS_DS5, PROJECTS_DS5, QUIZ_DS5),
            (6, LESSONS_DS6, PROJECTS_DS6, QUIZ_DS6),
            (7, LESSONS_DS7, PROJECTS_DS7, QUIZ_DS7),
        ]

        for num, lessons, projects, quiz in all_content:
            _seed_module(ds_mods[num], lessons, projects, quiz)

        db.session.commit()

        total_lessons = sum(len(l) for _, l, _, _ in all_content)
        total_projects = sum(len(p) for _, _, p, _ in all_content)
        print(f"DS modules seeded successfully!")
        print(f"  7 modules, {total_lessons} lessons, {total_projects} projects, 7 quizzes")


if __name__ == "__main__":
    seed()
