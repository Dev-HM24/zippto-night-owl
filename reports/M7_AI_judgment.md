# ZIPPTO | NIGHT OWL
## M7 — AI Judgment and Verification

### 1. Purpose of AI usage

Generative AI (ChatGPT) was used as an analytical and development assistant throughout the project. Its role was to accelerate implementation, assist with statistical methodology, generate code, support debugging and improve the presentation of business findings.

AI-generated outputs were treated as provisional until verified against the supplied dataset, business definitions and financial reconciliation checks.

### 2. Where AI was used

| Project milestone | AI assistance | Verification method |
|---|---|---|
| M1 — Data quality | Python cleaning scripts, timestamp conversion and duplicate detection | Inspection of raw records, unique values and row-count reconciliation |
| M2 — Unit economics | Financial formulas and operating cost allocation | Cost-sheet comparison and store-night reconciliation |
| M3 — Business questions | DuckDB SQL query generation | Cross-validation against Python-generated summaries |
| M4 — Experiment analysis | Statistical tests, confidence intervals and experiment methodology | Assignment checks, group totals and financial reconciliation |
| M5 — Dashboard | Streamlit implementation, visualisation and aggregate data preparation | KPI comparison, filter testing and data validation |
| M6 — CFO memo | Business interpretation and recommendation drafting | Comparison against corrected financial and statistical results |

### 3. Genuine AI error 1 — Incomplete city-name normalisation

**Problem**

The initial AI-generated city mapping did not include all abbreviated city names present in the dataset.

Specifically, it missed:

- BLR — Bengaluru
- Hyd — Hyderabad

**Detection**

Inspection of unique city values after the initial cleaning stage identified 11,495 BLR records and 9,029 Hyd records that remained unstandardised.

**Correction**

The city mapping was expanded to include the missing aliases. The cleaning process was rerun, producing four standardised city names.

**Impact**

The correction prevented fragmented city-level reporting and inaccurate geographical profitability comparisons.

**Lesson**

AI-generated cleaning rules must be validated against actual categorical values rather than assumed naming conventions.

### 4. Genuine AI error 2 — Incorrect operating-period boundary

**Problem**

The initial AI-generated unit economics script used the latest transaction timestamp to determine the end of the operating period.

The original implementation was:

```python
end_date = (
    transactions["created_at_ist"]
    .max()
    .normalize()
)
```

This incorrectly extended the operating calendar to 23 November 2026.

**Detection**

A manual investigation grouped transaction timestamps by status and inspected zero-order store-nights.

The investigation established that:

- Delivered orders ended on 22 November 2026.
- Cancelled orders ended on 22 November 2026.
- There were 36 refund transactions on 23 November.
- All 16 zero-order store-nights occurred on 23 November.

The late refund transactions did not establish an additional operating day within the defined 16-week observation period.

**Correction**

The operating-period boundary was explicitly defined as:

```python
end_date = pd.Timestamp("2026-11-22")
```

Linked refunds were retained in the financial analysis.

**Financial impact**

| Metric | Before correction | After correction |
|---|---:|---:|
| Operating nights | 57 | 56 |
| Store-nights | 912 | 896 |
| Zero-order store-nights | 16 | 0 |
| Total store cost | ₹20,97,600 | ₹20,60,800 |
| Night contribution margin | −₹7,51,693.05 | −₹7,14,893.05 |
| Night margin per order | −₹25.62 | −₹24.36 |

The incorrect additional operating cost was:

16 stores × ₹2,300 × 1 night = ₹36,800.

After correction, the unit economics, SQL answers, experiment analysis and dashboard data were regenerated. All reconciliation checks passed.

**Lesson**

AI-generated financial logic can execute successfully while still containing incorrect business assumptions. Financial calculations require validation against the observation period and transaction semantics.

### 5. Verification framework

The following controls were applied:

- Raw-to-clean transaction reconciliation.
- Duplicate order identification and removal.
- City-name standardisation checks.
- UTC-to-IST timestamp validation.
- Refund-to-original-order reconciliation.
- Store operating cost reconciliation.
- Independent SQL and Python result comparisons.
- Experiment assignment and sample ratio mismatch checks.
- Statistical significance and confidence interval calculations.
- Dashboard KPI reconciliation against validated analytical outputs.

### 6. Responsible AI and public data protection

The initial dashboard preparation generated pseudonymised customer-level records. Before public deployment, an aggregate-only dataset was prepared to reduce privacy risks.

The public dashboard data contains 128 financial aggregate rows and 405 precomputed filter combinations for repeat-rate analysis. Customer identifiers are not included in these public tables.

AI-assisted interpretations also distinguish statistical significance from business significance and descriptive novelty decay from proven long-term habit formation.

### 7. Human judgment and final accountability

The final business recommendation was based on verified financial results and experimental evidence rather than AI-generated conclusions alone.

Although free delivery increased night order frequency by 14.85%, it generated an estimated incremental contribution loss of ₹4.10 lakh. The observed frequency lift also declined to approximately zero by week eight.

These findings support discontinuing blanket free delivery and evaluating targeted, financially sustainable night operations.

### 8. Conclusion

Generative AI accelerated analytical development, but human verification remained essential.

The identification and correction of two genuine AI-generated errors demonstrate the importance of independent validation, financial reconciliation and responsible analytical judgment.

AI was used as a productivity tool, not as a substitute for evidence or accountability.