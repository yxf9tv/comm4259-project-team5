# Data Dictionary

## Files

| File | Rows | Columns | Content |
|------|------|---------|---------|
| `raw/WaterPumps.csv` | 59,400 | 40 | One row per waterpoint: `id` and 39 possible predictors |
| `raw/DataLabels.csv` | 59,400 | 2 | `id` and the target `status_group` |
| `Data Description.pdf` | | | The source descriptions of the columns |

The two files join on `id`. Both `id` columns are unique and in the same row order.

## Target variable

| Column | Type | Description | Values (count, share) |
|--------|------|-------------|-----------------------|
| `status_group` | nominal, 3 classes | The operating status of the waterpoint | `functional`: 32,259 (54.31%)<br>`non functional`: 22,824 (38.42%)<br>`functional needs repair`: 4,317 (7.27%) |

The target has no missing values. The classes are not balanced: `functional needs repair` is only 7.27% of the rows.

## Columns we plan to use (draft)

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| `amount_tsh` | continuous | Total static head (amount of water available) | 70.10% zeros; the PDF does not say if zero means missing |
| `gps_height` | continuous | Altitude of the well | Many zeros and some negative values |
| `longitude` | continuous | GPS coordinate | 1,812 rows have 0; treat as a placeholder |
| `latitude` | continuous | GPS coordinate | The same 1,812 rows have -0.00000002 |
| `date_recorded` | date | The date the row was entered | Use to compute the waterpoint age |
| `construction_year` | year | The year the waterpoint was built | 34.86% zeros; treat 0 as missing |
| `population` | count | Population around the well | 35.99% zeros |
| `basin` | nominal | Geographic water basin | 9 categories |
| `region` | nominal | Geographic region | 21 categories |
| `lga` | nominal | Local government area | 125 categories |
| `public_meeting` | binary | True/False | 5.61% missing |
| `permit` | binary | If the waterpoint has a permit | 5.14% missing |
| `scheme_management` | nominal | Who operates the waterpoint | 6.53% missing |
| `extraction_type_group` | nominal | The kind of extraction | 13 categories |
| `management` | nominal | How the waterpoint is managed | 12 categories |
| `payment_type` | nominal | What the water costs | 7 categories; 13.73% `unknown` |
| `water_quality` | nominal | The quality of the water | 8 categories |
| `quantity` | nominal | The quantity of water | 5 categories |
| `source` | nominal | The source of the water | 10 categories |
| `waterpoint_type` | nominal | The kind of waterpoint | 7 categories |

## Columns we plan to drop

| Column | Reason |
|--------|--------|
| `id` | Identifier, not a predictor (join key only) |
| `recorded_by` | One constant value |
| `quantity_group` | Exact duplicate of `quantity` |
| `extraction_type`, `extraction_type_class`, `management_group`, `payment`, `quality_group`, `source_type`, `source_class`, `waterpoint_type_group` | Finer or coarser copies of a column we keep |
| `region_code`, `district_code` | Codes that do not map consistently to region names |
| `funder`, `installer`, `wpt_name`, `subvillage`, `ward`, `scheme_name` | Too many categories (1,896 to 37,399 distinct values) |
| `num_private` | The PDF gives no definition |
