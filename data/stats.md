# Dataset statistics

| Split | Valid examples | Dropped |
|---|---:|---:|
| train | 32 | 0 |
| val | 32 | 0 |
| test | 133 | 0 |

Generated: 197
Valid: 197
Dropped: 0 (0.0%)

## Template coverage

| Template | Valid examples |
|---|---:|
| aggregate_auto_count | 2 |
| aggregate_average | 2 |
| aggregate_content_average | 6 |
| aggregate_total | 2 |
| group_automation | 2 |
| group_category | 2 |
| group_platform | 2 |
| group_visibility_platform | 8 |
| heldout_date_range_average | 3 |
| heldout_date_range_month | 3 |
| heldout_top_category | 1 |
| heldout_top_decisions | 1 |
| heldout_top_platform | 1 |
| heldout_topk_category | 4 |
| heldout_topk_limit | 100 |
| heldout_topk_platform | 20 |
| join_category_filter | 8 |
| join_platform_category | 8 |
| simple_platform_filter | 8 |
| simple_platform_list | 8 |
| simple_visibility_filter | 6 |

## Leakage policy

Training and validation use filter, aggregate, group-by, and join families.
The test split exclusively uses held-out date-range and top-k template families.
