# M1 – Data Quality and Cleaning

## Objective

Prepare a reliable dataset for evaluating Zippto's Night Owl delivery service and free-delivery experiment.

## Data Cleaning Results

| Metric | Count |
|---|---:|
| Original records | 340,249 |
| Exact duplicates removed | 1,133 |
| Cross-system duplicates removed | 2,569 |
| Total duplicates removed | 3,702 |
| Raw UTC timestamps | 102,224 |
| City names corrected after exact deduplication | 102,281 |
| Unique test orders removed | 900 |
| Final clean transactions | 335,647 |
| Delivered orders | 316,981 |
| Refund records | 10,005 |
| Cancelled orders | 8,661 |

## Cleaning Methodology

1. Removed exact duplicate records.
2. Standardised city names into Bengaluru, Mumbai, Gurugram and Hyderabad.
3. Converted UTC timestamps into IST while preserving existing local timestamps.
4. Removed cross-system duplicate transactions after timestamp and city normalisation.
5. Excluded test orders.
6. Linked negative refund records to their original delivered orders.
7. Calculated net GMV after refunds.
8. Created hour bands, launch-period indicators, weekly indicators and on-time delivery flags.

## Validation

- Invalid timestamps: 0
- Conflicting order IDs: 0
- Unmatched refunds: 0
- Negative net GMV orders: 0
- Unique cities: 4
- Refund matching rate: 100%

Row reconciliation:

340,249 − 3,702 − 900 = 335,647

## AI-Assisted Verification

The initial AI-generated city mapping failed to recognise BLR and Hyd. Manual inspection of the program output identified 20,524 affected records after exact deduplication. The mapping was corrected and the final execution confirmed exactly four standardised cities.

## Conclusion

The cleaned dataset contains 316,981 unique delivered orders and is ready for unit economics, business question analysis and experiment evaluation.