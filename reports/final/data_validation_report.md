# Data Validation Report

- mode: `battle`
- row_count: `6215`
- valid: `True`
- exam_row_id_present: `True`
- duplicate_exam_row_id: `0`

## Missing Columns

No missing required columns.

## Missing Share

| Column | Missing share |
|---|---:|
| `exam_row_id` | 0.00% |
| `profpathologist_conclusion` | 28.27% |
| `health_group` | 0.03% |
| `mkb_code` | 1.63% |
| `mkb_description` | 1.63% |
| `assigned_harmful_factors` | 0.00% |
| `specialist_conclusions` | 0.00% |

## assigned_harmful_factors

```json
{
  "checked": true,
  "invalid_rows": 0,
  "empty_rows": 0,
  "avg_factors_per_non_empty_row": 4.529042638777152
}
```

## specialist_conclusions JSON

```json
{
  "checked": true,
  "invalid_json_rows": 0,
  "valid_json_rows": 6215,
  "empty_rows": 0
}
```

## Warnings

No warnings.
