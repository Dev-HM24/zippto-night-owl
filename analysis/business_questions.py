
import duckdb
import pandas as pd
import re
from pathlib import Path

REPORT = Path("reports")
REPORT.mkdir(exist_ok=True)

con = duckdb.connect(":memory:")

print("=" * 65)
print("M3 - 12 BUSINESS QUESTIONS")
print("=" * 65)

# 1. Load all required datasets

tables = {
    "cleaned_orders":
        "data/cleaned/cleaned_orders.csv",

    "economics":
        "data/cleaned/orders_with_economics.csv",

    "experiment":
        "data/raw/experiment_assignment.csv",

    "refunds":
        "data/cleaned/cleaned_refunds.csv",

    "audit":
        "reports/data_quality_audit.csv",

    "city_economics":
        "reports/unit_economics_by_city.csv",

    "store_nights":
        "data/cleaned/store_night_calendar.csv"
}

for table, path in tables.items():

    con.execute(f"""
        CREATE TABLE {table} AS
        SELECT *
        FROM read_csv_auto('{path}')
    """)

    count = con.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count:,} rows")

# 2. Validate experiment assignments

assignment_check = con.execute("""
    SELECT
        COUNT(*) AS total_rows,
        COUNT(DISTINCT customer_id) AS unique_users,
        COUNT(DISTINCT experiment_group) AS groups
    FROM experiment
""").fetchone()

assert assignment_check[0] == assignment_check[1], \
    "Duplicate experiment assignments detected"

assert assignment_check[2] == 2, \
    "Unexpected experiment groups"

unassigned_orders = con.execute("""
    SELECT COUNT(*)
    FROM economics o
    LEFT JOIN experiment e
        ON o.customer_id = e.customer_id
    WHERE e.customer_id IS NULL
""").fetchone()[0]

assert unassigned_orders == 0, \
    "Orders with missing experiment assignments"

print("\nExperiment assignment validation passed")

# 3. Official business questions

questions = {
    1: "How many delivered orders are there "
       "after cleaning (all 16 weeks)?",

    2: "What is the net GMV by city since "
       "launch? Rank the cities.",

    3: "What share of orders since launch "
       "are night orders (%)?",

    4: "What is the average order value "
       "(GMV) of night and day orders?",

    5: "What is the on-time delivery "
       "percentage for night and day orders?",

    6: "What is the contribution margin "
       "per order for night and day orders?",

    7: "Which city has the most negative "
       "contribution margin per night order?",

    8: "What is the night repeat rate?",

    9: "What is the refund rate for "
       "night and day orders?",

    10: "How many duplicate order rows "
        "were removed?",

    11: "How many raw rows have "
        "timestamps stamped in UTC?",

    12: "How many night orders per assigned "
        "user did each experiment group place, "
        "and what is the percentage lift?"
}

# 4. Read SQL file

sql_text = Path(
    "sql/business_questions.sql"
).read_text(encoding="utf-8")

# Split SQL using question headings

parts = re.split(
    r"(?m)^-- Q(\d+)\s*$",
    sql_text
)

queries = {}

for i in range(1, len(parts), 2):

    question_number = int(parts[i])

    query = parts[i + 1].strip()

    queries[question_number] = query

assert set(queries.keys()) == set(range(1, 13)), \
    "SQL file must contain questions Q1 to Q12"

# 5. Execute all queries

answers = []
results = {}

markdown = [
    "# M3 - Business Questions and SQL Answers",
    "",
    "All financial amounts are in INR.",
    "",
    "Post-launch analysis starts on "
    "28 September 2026, 00:00 IST.",
    "",
    "Refunds are attributed to their original "
    "delivered orders.",
    ""
]

for number in range(1, 13):

    query = queries[number]

    result = con.execute(query).df()

    results[number] = result

    print("\n" + "=" * 65)
    print(f"Q{number}: {questions[number]}")
    print("=" * 65)

    print(result.to_string(index=False))

    answer_text = result.to_json(
        orient="records",
        double_precision=10,
        force_ascii=False
    )

    answers.append({
        "question_number": number,
        "question": questions[number],
        "answer": answer_text,
        "sql_query": query
    })

    # Create readable Markdown report

    markdown.append(
        f"## Q{number}. {questions[number]}"
    )

    markdown.append("")
    markdown.append("### Answer")
    markdown.append("")

    columns = result.columns.tolist()

    markdown.append(
        "| " + " | ".join(columns) + " |"
    )

    markdown.append(
        "| " + " | ".join(
            ["---"] * len(columns)
        ) + " |"
    )

    for row in result.itertuples(
        index=False,
        name=None
    ):

        markdown.append(
            "| " +
            " | ".join(str(value) for value in row)
            + " |"
        )

    markdown.append("")
    markdown.append("### SQL Query")
    markdown.append("")
    markdown.append("```sql")
    markdown.append(query)
    markdown.append("```")
    markdown.append("")

# 6. Cross-check key answers

assert results[1].iloc[0][
    "total_delivered_orders"
] == 316981

assert results[10].iloc[0][
    "duplicates_removed"
] == 3702

assert results[11].iloc[0][
    "raw_utc_rows"
] == 102224

assert results[12][
    "assigned_users"
].sum() == assignment_check[0]

assert results[12][
    "total_night_orders"
].sum() == results[3].iloc[0]["night_orders"]

# Verify SQL economics against M2

m2 = con.execute("""
    SELECT
        hour_band,
        SUM(total_contribution_margin) AS margin,
        SUM(orders) AS total_orders
    FROM city_economics
    GROUP BY hour_band
""").df()

for _, row in results[6].iterrows():

    expected = m2.loc[
        m2["hour_band"] == row["hour_band"]
    ].iloc[0]

    assert abs(
        row["total_contribution_margin"]
        - expected["margin"]
    ) < 0.1, "M2 and M3 margin mismatch"

    assert row["total_orders"] == \
        expected["total_orders"]

print("\nAll cross-validation checks passed")

# 7. Export answer table

answer_table = pd.DataFrame(answers)

answer_table.to_csv(
    REPORT / "business_questions_answers.csv",
    index=False
)

# 8. Export readable report

Path(
    REPORT / "M3_business_questions.md"
).write_text(
    "\n".join(markdown),
    encoding="utf-8"
)

con.close()

print("\n" + "=" * 65)
print("ALL 12 BUSINESS QUESTIONS ANSWERED")
print("=" * 65)

print("\nGenerated files:")

print("reports/business_questions_answers.csv")
print("reports/M3_business_questions.md")

print("\nM3 COMPLETED SUCCESSFULLY")
