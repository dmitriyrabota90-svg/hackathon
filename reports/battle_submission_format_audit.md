# Battle submission format audit

Expected battle format: `exam_row_id,factors`.

| file                                                                 | exists   | columns                              |   row_count | row_count_ok   | order_ok   | factor_column           | has_old_column_name   |   empty_values |   nan_values_default_read |   spaces_after_semicolon | subset_assigned_ok   |
|:---------------------------------------------------------------------|:---------|:-------------------------------------|------------:|:---------------|:-----------|:------------------------|:----------------------|---------------:|--------------------------:|-------------------------:|:---------------------|
| C:\Hack_vk\submissions\final\submission_factors_public_candidate.csv | True     | exam_row_id, contraindicated_factors |        6215 | True           | True       | contraindicated_factors | True                  |           5823 |                      5823 |                      144 | True                 |
| C:\Hack_vk\submissions\submission_factors_per_factor_threshold.csv   | True     | exam_row_id, contraindicated_factors |        6215 | True           | True       | contraindicated_factors | True                  |           5823 |                      5823 |                      144 | True                 |

## Conclusion

- Existing factor submissions use the old column name or old empty-value convention.
- New battle submissions must use `factors`, `0` for empty predictions, and no spaces after `;`.
