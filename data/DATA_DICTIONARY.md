# Data Dictionary

## Files

| File | Rows | Columns | Content |
|------|------|---------|---------|
| `raw/WaterPumps.csv` | 59,400 | 40 | One row per waterpoint: `id` and 39 possible predictors |
| `raw/DataLabels.csv` | 59,400 | 2 | `id` and the target `status_group` |
| `prepared/water_pumps_prepared.csv` | 59,400 | 24 | The data after the row-level preparation steps in `notebooks/Project_Analysis.ipynb`, Section c |
| `Data Description.pdf` | | | The source descriptions of the columns |

The two raw files join on `id`. Both `id` columns are unique and in the same row order.
`notebooks/Project_Analysis.ipynb` writes the prepared file. Do not edit it by hand.

**Source key.** *Raw*: a column of `raw/WaterPumps.csv` (meaning from `Data Description.pdf`, pages 2-3).
*Derived*: a new column that the notebook computes from raw columns.

## Target variable

| Column | Type | Description | Values (count, share) |
|--------|------|-------------|-----------------------|
| **`status_group`** (TARGET) | nominal, 3 classes | The operating status of the waterpoint (source: `raw/DataLabels.csv`, PDF pages 5-6) | `functional`: 32,259 (54.31%)<br>`non functional`: 22,824 (38.42%)<br>`functional needs repair`: 4,317 (7.27%) |

The target has no missing values. The classes are not balanced: `functional needs repair` is only 7.27% of the rows.

## Columns used in the prepared data

The preparation options in the notebook (`PREP_OPTIONS`) control the rules in the "Preparation" column.
The rules below are the current settings.

| Column | Type | Source | Description | Preparation |
|--------|------|--------|-------------|-------------|
| `id` | nominal identifier | Raw | Unique waterpoint identifier | Join key only; not a predictor |
| `amount_tsh` | continuous | Raw | Total static head (amount of water available) | 70.10% zeros; the PDF does not say if zero means missing. Kept as is |
| `gps_height` | continuous | Raw | Altitude of the well | Many zeros and some negative values. Kept as is |
| `longitude` | continuous | Raw | GPS coordinate | 1,812 rows have 0: set to missing (placeholder) |
| `latitude` | continuous | Raw | GPS coordinate | The same 1,812 rows (-0.00000002): set to missing |
| `construction_year` | year | Raw | The year the waterpoint was built | 34.86% zeros: set to missing |
| `population` | count | Raw | Population around the well | 35.99% zeros. Kept as is |
| `basin` | nominal | Raw | Geographic water basin | 9 categories |
| `region` | nominal | Raw | Geographic region | 21 categories |
| `lga` | nominal | Raw | Local government area | 125 categories |
| `public_meeting` | binary | Raw | True/False | 5.61% missing; stored as text `True`/`False`; missing becomes its own category in the model |
| `permit` | binary | Raw | If the waterpoint has a permit | 5.14% missing; same rule as `public_meeting` |
| `scheme_management` | nominal | Raw | Who operates the waterpoint | 6.53% missing; missing becomes its own category in the model |
| `extraction_type_group` | nominal | Raw | The kind of extraction | 13 categories |
| `management` | nominal | Raw | How the waterpoint is managed | 12 categories |
| `payment_type` | nominal | Raw | What the water costs | 7 categories; 13.73% `unknown`, kept as a category |
| `water_quality` | nominal | Raw | The quality of the water | 8 categories |
| `quantity` | nominal | Raw | The quantity of water | 5 categories |
| `source` | nominal | Raw | The source of the water | 10 categories |
| `waterpoint_type` | nominal | Raw | The kind of waterpoint | 7 categories |
| `recorded_year` | discrete | Derived | Year of `date_recorded` | Replaces `date_recorded` |
| `recorded_month` | discrete | Derived | Month of `date_recorded` | Replaces `date_recorded` |
| `pump_age` | continuous (years) | Derived | `recorded_year` minus `construction_year` | Missing when `construction_year` is missing, or when the build year is after the recorded year |
| **`status_group`** (TARGET) | nominal, 3 classes | `raw/DataLabels.csv` | The operating status of the waterpoint | Not changed |

The model pipeline (not the saved file) fills the missing numeric values with the training-set median
and adds a missing-value flag. It one-hot encodes the nominal columns.

## Columns dropped

| Column | Reason |
|--------|--------|
| `id` | Identifier, not a predictor (join key only) |
| `recorded_by` | One constant value |
| `quantity_group` | Exact duplicate of `quantity` |
| `extraction_type`, `extraction_type_class`, `management_group`, `payment`, `quality_group`, `source_type`, `source_class`, `waterpoint_type_group` | Finer or coarser copies of a column we keep |
| `region_code`, `district_code` | Codes that do not map consistently to region names |
| `funder`, `installer`, `wpt_name`, `subvillage`, `ward`, `scheme_name` | Too many categories (1,896 to 37,399 distinct values) |
| `num_private` | The PDF gives no definition |
