# Example sorting classifier

Version 0.1 | Demo team

## Intended use

Demonstrate binary sorting metrics on fictional records.

## Out of scope

Production sorting and decisions about people.

## Dataset

Invented binary outcomes in predictions.csv

## Split

Illustrative holdout, 8 rows

## Conditions

Fixed synthetic labels, threshold 0.5, no model trained

## Limitations

- Eight observations are too few to assess generalization.
- Groups A and B are arbitrary.

## License

Synthetic example only

## Evaluation

Positive if score >= 0.5. Undefined ratios are marked n/a.

| Slice | N | TP | FP | TN | FN | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Overall | 8 | 3 | 1 | 3 | 1 | 0.750 | 0.750 | 0.750 | 0.750 |
| Group A | 4 | 1 | 0 | 2 | 1 | 0.750 | 1.000 | 0.500 | 0.667 |
| Group B | 4 | 2 | 1 | 1 | 0 | 0.750 | 0.667 | 1.000 | 0.800 |

Prediction file SHA-256

65803a845850fce1c109710bd2b40e860df90679382d696a2fa95df570b2dbd6
