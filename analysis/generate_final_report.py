
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"

sections = [
    "M1_data_quality.md",
    "M2_unit_economics.md",
    "M3_business_questions.md",
    "M4_experiment_analysis.md",
    "M5_dashboard.md",
    "M6_CFO_memo.md",
    "M7_AI_judgment.md",
]

header = """# ZIPPTO | NIGHT OWL

## Profitability, Customer Behaviour and Experiment Analysis

**Competition:** India AI Open 2026

**Track:** Data Analyst (Gen AI) — Build

**Dataset:** Zippto Night Owl v1.1

**Observation period:** 3 August – 22 November 2026

**Post-launch analysis:** 28 September – 22 November 2026

---

## Executive Summary

This project evaluates the financial sustainability of
Zippto's night delivery operations and the effectiveness
of its randomised free-delivery experiment.

### Key Findings

| Metric | Result |
|---|---:|
| Raw transaction rows | 340,249 |
| Clean delivered orders | 316,981 |
| Post-launch delivered orders | 173,726 |
| Night orders | 29,343 |
| Night order share | 16.89% |
| Night gross GMV | ₹1.39 crore |
| Night contribution margin | −₹7,14,893.05 |
| Night margin per order | −₹24.36 |
| Night repeat rate | 85.72% |
| Night on-time delivery | 80.31% |
| Free-delivery frequency lift | 14.85% |
| Estimated incremental promotion margin | −₹4,09,887.32 |

### Executive Recommendation

Discontinue blanket free night delivery and evaluate
targeted, city-specific operational improvements.

Prioritise sustainable contribution profitability
rather than subsidised order volume.

---

## Table of Contents

1. M1 — Data Quality
2. M2 — Unit Economics
3. M3 — Business Questions and SQL
4. M4 — Experiment Analysis
5. M5 — Interactive Dashboard
6. M6 — CFO Decision Memo
7. M7 — AI Judgment and Verification

---
"""

# Verify that every required report exists
for filename in sections:
    path = REPORTS / filename

    if not path.exists():
        raise FileNotFoundError(
            f"Missing required report: {filename}"
        )

    if not path.read_text(encoding="utf-8").strip():
        raise ValueError(
            f"Empty report: {filename}"
        )

# Combine all seven milestones
parts = [header]

for filename in sections:
    content = (REPORTS / filename).read_text(
        encoding="utf-8"
    )

    parts.append(content.strip())
    parts.append("\n\n---\n\n")

footer = """
## Reproducibility and Supporting Evidence

All analytical scripts, SQL queries and supporting
aggregate outputs are maintained in the project repository.

**GitHub Repository:**
https://github.com/Dev-HM24/zippto-night-owl

**Dashboard:** Public deployment pending.

## Final Conclusion

Night delivery demonstrates meaningful customer demand
and strong delivery performance. However, negative
contribution margins and declining promotional lift
highlight the need for financially sustainable operations.

The recommendation is supported by cleaned transaction
data, reproducible SQL queries, financial reconciliation
and randomised experiment analysis.
"""

parts.append(footer)

output = REPORTS / "FINAL_REPORT.md"

output.write_text(
    "\n\n".join(parts),
    encoding="utf-8"
)

print("=" * 60)
print("FINAL REPORT GENERATED SUCCESSFULLY")
print("=" * 60)

for filename in sections:
    print(f"[OK] {filename}")

print(f"\nOutput: {output}")
print(f"File size: {output.stat().st_size:,} bytes")
print("\nAll seven milestones included.")
