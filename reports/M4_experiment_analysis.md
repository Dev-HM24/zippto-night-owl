# M4 – Free-Delivery Experiment Analysis

## Objective

Evaluate whether free delivery generates sustainable customer demand and improves the financial performance of Zippto's Night Owl service.

## Experiment Design

- Total assigned customers: 42,000
- Control group: 20,902
- Free-delivery group: 21,098
- Analysis: Intention-to-treat, including customers with zero orders.
- Statistical significance threshold: 5%.
- Confidence level: 95%.

## Randomisation Validation

| Test | P-value |
|---|---:|
| Sample ratio mismatch | 0.338879 |
| City balance | 0.492489 |
| Pre-launch order balance | 0.825681 |
| Pre-launch GMV balance | 0.533723 |

No statistically significant imbalance was detected in the measured characteristics.

## Experiment Results

| Metric | Control | Free delivery |
|---|---:|---:|
| Conversion rate | 21.18% | 21.53% |
| Night orders | 13,589 | 15,754 |
| Orders per assigned user | 0.650129 | 0.746706 |
| AOV | ₹474.54 | ₹475.54 |
| Repeat rate | 83.26% | 88.11% |
| Margin per order | -₹12.52 | -₹36.92 |
| Margin per assigned user | -₹8.14 | -₹27.57 |

## Statistical Significance

| Metric | Treatment effect | 95% confidence interval | P-value |
|---|---:|---|---:|
| Conversion rate | +0.353 percentage points | -0.431 to 1.137 | 0.377279 |
| Orders per assigned user | +0.096577 | 0.066960 to 0.126193 | Below 0.000001 |
| AOV | +₹0.99 | -₹4.04 to ₹6.28 | 0.713643 |
| Margin per assigned user | -₹19.43 | -₹20.81 to -₹18.05 | Below 0.000001 |
| Margin per order | -₹24.40 | -₹25.97 to -₹22.80 | 0.000500 |

The relative increase in night orders per assigned user was 14.85%, with a 95% confidence interval of 10.09% to 19.83%.

## Weekly Novelty Effect

| Week | Order lift |
|---|---:|
| 1 | 36.57% |
| 2 | 27.19% |
| 3 | 12.05% |
| 4 | 14.42% |
| 5 | 10.19% |
| 6 | 12.51% |
| 7 | 7.47% |
| 8 | -0.03% |

The weekly pattern is consistent with a fading novelty effect rather than sustained incremental demand. Long-term habit formation is not established.

## Incremental Economics

- Estimated incremental night orders: 2,037.57
- Estimated incremental contribution margin: -₹409,887.32

The free-delivery experiment generated additional order volume but materially worsened contribution profitability under the current cost allocation methodology.

## Methodology and Limitations

- Customers were used as the independent statistical observation unit.
- Conversion was evaluated using a two-proportion z-test.
- Order frequency and margin per user were evaluated using Welch's t-test.
- Ratio metrics were evaluated using 2,000 customer-level bootstrap iterations.
- P-values are unadjusted for multiple comparisons.
- Zero-order store-night costs were allocated proportionally to assigned users.
- Allocated contribution margins do not necessarily represent avoidable incremental cash costs.
- Refund accounting and the final operating-night boundary remain documented assumptions requiring verification.
- Weekly novelty analysis is descriptive.

## Conclusion

Free delivery significantly increases order frequency but does not demonstrate a significant improvement in customer conversion or average order value. It significantly worsens contribution margin, and its weekly order lift declines to approximately zero by week eight.

The evidence does not support continuing blanket free delivery under the current operating model.