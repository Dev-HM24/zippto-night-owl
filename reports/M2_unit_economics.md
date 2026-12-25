# M2 — Unit Economics and Profitability Analysis

## 1. Objective

Evaluate the financial viability of Zippto's night delivery operations and compare contribution margins across cities and operating periods.

## 2. Methodology

- Analysis period: 28 September to 22 November 2026.
- Night hours: 00:00–04:00 IST.
- Delivered orders only, with linked refunds incorporated.
- Gross margin on goods: 22%.
- Packaging cost: ₹7 per order.
- Rider cost: Based on the supplied hourly cost schedule.
- Night store operating cost: ₹2,300 per enabled store per night.

### Financial formulas

- Net GMV = Gross GMV − Refunded GMV
- Net Revenue = 0.22 × (Net GMV − Discount) + Delivery Fee
- Contribution Margin = Net Revenue − Rider Cost − Packaging Cost − Night Store Cost
- Contribution Margin per Order = Total Contribution Margin / Delivered Orders

Refunds are attributed to their original delivered orders. The revenue calculation applies the supplied gross-margin rate to refund-adjusted GMV after discounts.

## 3. Day versus night performance

| Metric | Day | Night |
|---|---:|---:|
| Delivered orders | 144,383 | 29,343 |
| Gross GMV | ₹8,30,63,651.18 | ₹1,39,40,154.26 |
| Net GMV | ₹8,15,59,868.43 | ₹1,35,61,155.98 |
| Net revenue | ₹1,97,36,432.55 | ₹32,53,201.95 |
| Rider cost | ₹50,26,270 | ₹17,01,894 |
| Packaging cost | ₹10,10,681 | ₹2,05,401 |
| Night store cost | ₹0 | ₹20,60,800 |
| Contribution margin | ₹1,36,99,481.55 | −₹7,14,893.05 |
| Margin per order | ₹94.88 | −₹24.36 |

## 4. City-level night profitability

| City | Night orders | Contribution margin | Margin/order |
|---|---:|---:|---:|
| Bengaluru | 10,070 | −₹47,252.86 | −₹4.69 |
| Mumbai | 8,973 | −₹1,10,717.87 | −₹12.34 |
| Gurugram | 5,239 | −₹2,80,221.90 | −₹53.49 |
| Hyderabad | 5,061 | −₹2,76,700.42 | −₹54.67 |

All four cities have negative night contribution margins. Bengaluru is closest to break-even, while Hyderabad has the largest loss per night order.

## 5. Store-night cost reconciliation

- Night-enabled stores: 16
- Operating nights: 56
- Total store-nights: 896
- Zero-order store-nights: 0
- Cost per store-night: ₹2,300
- Expected operating cost: ₹20,60,800
- Actual allocated operating cost: ₹20,60,800
- Zero-order operating cost: ₹0
- Reconciliation difference: ₹0

The operating calendar explicitly includes every eligible store-night, including those with no orders. No zero-order store-nights were observed within the corrected analysis period.

Refund transactions recorded on 23 November were linked to their original orders without extending the operating calendar beyond the defined observation period.

## 6. Key findings

1. Night orders represent 16.89% of post-launch delivered orders.
2. Day operations generate positive contribution margins of ₹94.88 per order.
3. Night operations lose ₹24.36 per order.
4. Bengaluru is the closest city to night contribution break-even.
5. Hyderabad and Gurugram require significant operational improvement.
6. Total night contribution loss is ₹7.15 lakh.
7. Store operating costs reconcile fully with the defined operating calendar.

## 7. Business recommendation

Prioritise financially sustainable night operations in Bengaluru and Mumbai. Review store coverage, operating hours and promotional spending in Hyderabad and Gurugram.

Allocated operating costs should not be interpreted as immediately avoidable costs without further operational assessment.

## 8. Reproducibility

Analysis script: `analysis/unit_economics.py`

Supporting outputs:

- `reports/unit_economics_by_city.csv`
- `reports/day_vs_night_economics.csv`
- `data/cleaned/store_night_calendar.csv`
- `data/cleaned/orders_with_economics.csv`

## 9. Conclusion

Night delivery demonstrates meaningful customer demand but remains contribution-negative under the supplied financial model. Operational efficiency and promotional discipline are necessary before further expansion.