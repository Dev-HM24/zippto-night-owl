# M5 — Interactive Business Intelligence Dashboard

## 1. Objective

Develop an interactive dashboard that enables business stakeholders to evaluate night delivery performance, contribution profitability, customer behaviour and experimental outcomes.

## 2. Technology stack

- Python
- Streamlit
- Plotly
- Pandas
- Precomputed aggregate datasets

## 3. Dashboard architecture

The dashboard consists of six analytical sections:

| Section | Purpose |
|---|---|
| Executive Overview | Core business KPIs and executive findings |
| Unit Economics | Revenue, costs and contribution profitability |
| City Performance | Geographic comparisons and city-level drill-down |
| Experiment Analysis | Treatment effects, statistical significance and weekly lift |
| Customer Behaviour | Repeat purchasing, order value and delivery performance |
| Data Quality | Cleaning audit and transaction reconciliation |

## 4. Key performance indicators

| KPI | Post-launch night performance |
|---|---:|
| Delivered orders | 29,343 |
| Gross GMV | ₹1,39,40,154.26 |
| Average order value | ₹475.08 |
| Contribution margin per order | −₹24.36 |
| Repeat customer rate | 85.72% |
| On-time delivery rate | 80.31% |
| Total contribution margin | −₹7,14,893.05 |

## 5. Interactive filters

The dashboard supports filtering by:

- City
- Day or night operating period
- Week since launch
- Experiment assignment group

Financial and customer behaviour visualisations respond to the selected filters. Full-study experiment results and data quality audit sections retain their original analytical scope.

## 6. Public data protection

The dashboard uses aggregate-only public datasets.

- Financial aggregate records: 128
- Precomputed repeat-rate combinations: 405
- Customer identifiers: None in the public dashboard tables

Repeat rates are calculated before aggregation to avoid double-counting customers across reporting dimensions.

## 7. Validation

Dashboard metrics were reconciled against the corrected unit economics, business questions and experiment analysis outputs.

The aggregate preparation process includes checks for order counts, contribution margin, operating costs and repeat-customer totals.

## 8. Implementation

Application entry point: `app.py`

Data preparation: `analysis/prepare_public_dashboard.py`

Public datasets:

- `dashboard_data/public_metrics.csv`
- `dashboard_data/public_repeat_rates.csv`

Deployment platform: Streamlit Community Cloud (planned; public URL pending verification).

## 9. Conclusion

The dashboard provides an interactive decision-support interface for evaluating the financial sustainability and customer performance of Zippto's night delivery operations.