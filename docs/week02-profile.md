# Week 2: Raw Data Profile

## Dataset overview

Source: `datasets/week02/week02_secondary_sales_raw.xlsx`, `Raw Data` sheet.

- Shape: **5,564 rows × 12 columns**
- Invoice date range: **2025-04-01 through 2026-09-28**
- The date column contains four representations: Excel date cells (2,267), `dd/mm/yyyy` text (1,666), `yyyy-mm-dd` text (1,063), and `dd-Mon-yy` text (568). All dates parsed successfully using the README rules.

## Column types and missing values

Types below are pandas-inferred types. `Invoice Date` is mixed because it contains Excel date values and text dates; `Net Value (INR)` mixes numbers and formatted text.

| Column | Type | Nulls |
|---|---:|---:|
| Invoice No | str | 0 |
| Invoice Date | object | 0 |
| Region | str | 0 |
| State | str | 0 |
| Dist Code | str | 0 |
| Distributor Name | str | 0 |
| SKU Code | str | 0 |
| SKU Name | str | 0 |
| Brand | str | 0 |
| Channel | str | 0 |
| Qty | float64 | 35 |
| Net Value (INR) | object | 25 |

## Distinct values

| Column | Distinct values |
|---|---:|
| Region | 24 |
| Channel | 3 |
| Dist Code | 25 |

## Five pre-cleaning problems

1. **Duplicate invoice numbers:** 60 repeated rows beyond the first, across 60 repeated `Invoice No` groups.
2. **Test records:** 6 rows use distributor code `D999`.
3. **Inconsistent regions:** 24 raw labels include case differences, surrounding spaces, and one-letter codes. 1,408 rows are not exactly one of `North`, `South`, `East`, or `West`.
4. **Mixed date representations:** dates appear in four formats, so they need format-aware parsing before use.
5. **Inconsistent numeric and identifier fields:** 35 blank quantities and 25 blank net values; 12 negative quantities on non-`CN` invoices; 14 quantities above 1,000; 244 rupee-formatted text values; 206 SKU codes needing trim/uppercase normalization; and 142 distributor names with surrounding whitespace.

Issue counts can overlap; they should not be added together to estimate the number of rows to reject.
