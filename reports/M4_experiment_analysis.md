# M4 — Randomised Free-Delivery Experiment

## 1. Objective

Determine whether free night delivery increases customer adoption, order frequency and sustainable contribution profitability.

## 2. Experiment design

- Total assigned customers: 42,000
- Control group: 20,902
- Free-delivery group: 21,098
- Experiment duration: 8 weeks
- Analysis period: 28 September to 22 November 2026
- Analysis approach: Intention-to-treat
- Significance threshold: 5%
- Confidence level: 95%

All assigned customers are included in user-level calculations, including customers who placed no night orders.

## 3. Randomisation validation

| Validation | p-value | Interpretation |
|---|---:|---|
| Sample ratio mismatch | 0.3389 | No significant mismatch detected |
| City distribution balance | 0.4925 | No significant imbalance detected |
| Pre-launch order frequency | 0.8257 | No significant difference detected |
| Pre-launch GMV | 0.5337 | No significant difference detected |

The observed balance checks support the validity of the randomised assignment, although they cannot establish balance on every unobserved characteristic.

## 4. Experiment performance

| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Converted users | 4,426 | 4,542 |
| Night orders | 13,589 | 15,754 |
| Conversion rate | 21.18% | 21.53% |
| Orders per assigned user | 0.6501 | 0.7467 |
| Orders per converted user | 3.07 | 3.47 |
| Average order value | ₹474.54 | ₹475.54 |
| Repeat rate among converted users | 83.26% | 88.11% |
| Delivery fee revenue | ₹3,39,725 | ₹0 |
| Total contribution margin | −₹1,51,791.18 | −₹5,63,101.87 |
| Margin per order | −₹11.17 | −₹35.74 |
| Margin per assigned user | −₹7.26 | −₹26.69 |

Relative lift in night orders per assigned user: 14.85%.

95% confidence interval for relative lift: 10.09% to 19.83%.

## 5. Statistical significance

| Metric | Treatment difference | 95% confidence interval | p-value | Significant |
|---|---:|---|---:|---|
| Conversion rate | +0.353 percentage points | −0.431 to +1.137 | 0.3773 | No |
| Orders per assigned user | +0.0966 | +0.0670 to +0.1262 | <0.000001 | Yes |
| Average order value | +₹0.99 | −₹4.04 to +₹6.28 | 0.7136 | No |
| Margin per assigned user | −₹19.43 | −₹20.81 to −₹18.05 | <0.000001 | Yes |
| Margin per order | −₹24.57 | −₹26.15 to −₹22.96 | 0.0005 | Yes |

Statistical methods:

- Two-proportion z-test for conversion.
- Welch's t-test for orders and contribution margin per assigned user.
- Customer-level bootstrap for average order value and contribution margin per order.
- Bootstrap iterations: 2,000.
- Random seed: 42.

Reported significance tests are not adjusted for multiple comparisons.

## 6. Weekly novelty effect

| Week | Relative frequency lift |
|---|---:|
| 1 | 36.57% |
| 2 | 27.19% |
| 3 | 12.05% |
| 4 | 14.42% |
| 5 | 10.19% |
| 6 | 12.51% |
| 7 | 7.47% |
| 8 | −0.03% |

The observed promotional lift declined substantially over the experiment period. By week eight, the treatment and control groups generated almost identical order frequency per assigned user.

This pattern is consistent with a novelty effect but is descriptive rather than a formal statistical test of treatment-effect decay.

## 7. Incremental economics

- Estimated incremental night orders: 2,038
- Estimated incremental contribution margin: −₹4,09,887.32
- Contribution margin difference per assigned user: −₹19.43

Incremental estimates compare treatment performance against the control group's per-user performance, scaled to the treatment population.

The free-delivery promotion generated additional order volume but substantially reduced contribution profitability.

## 8. Financial reconciliation

- Control contribution margin: −₹1,51,791.18
- Treatment contribution margin: −₹5,63,101.87
- Combined night contribution margin: −₹7,14,893.05

Combined experiment contribution reconciles with the corrected M2 unit economics analysis.

The corrected operating calendar contains 896 store-nights, with total operating costs of ₹20,60,800 and no zero-order store-nights.

## 9. Limitations

- The eight-week experiment cannot establish long-term customer retention.
- Weekly lift patterns are descriptive.
- Repeat rates among converted users are conditional metrics and should not be interpreted as causal treatment effects.
- Statistical significance does not imply financial viability.
- Allocated store costs do not necessarily represent immediately avoidable expenses.

## 10. Recommendation

Discontinue blanket free night delivery.

Evaluate targeted promotions and operational improvements that can increase order frequency without sacrificing contribution profitability.

## 11. Reproducibility

Analysis script: `analysis/experiment_analysis.py`

Supporting outputs:

- `reports/experiment_summary.csv`
- `reports/experiment_significance.csv`
- `reports/experiment_balance.csv`
- `reports/experiment_city_balance.csv`
- `reports/experiment_weekly_lift.csv`
- `reports/experiment_incremental_economics.csv`
- `reports/experiment_randomisation.csv`

## 12. Conclusion

The experiment provides statistically significant evidence that free delivery increases night order frequency. However, the promotion reduces contribution profitability, and its observed frequency advantage declines over time.

The current evidence does not justify continuing blanket free night delivery.