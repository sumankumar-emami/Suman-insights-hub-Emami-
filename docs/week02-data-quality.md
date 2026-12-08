# Week 2: Data Quality Report

The source is the synthetic `Raw Data` sheet in
`datasets/week02/week02_secondary_sales_raw.xlsx`; no raw data was edited by
hand. It contains 5,564 rows and 12 columns.

## Cleaning results

| Rule | Rows affected | Action |
|---|---:|---|
| Duplicate invoice numbers | 60 duplicate rows | Kept the first remaining row per invoice number. |
| Test distributor `D999` | 6 | Removed test rows. |
| Non-canonical region labels | 1,408 | Normalized case, whitespace, and one-letter codes to North, South, East, or West. |
| Mixed invoice-date formats | All 5,564 raw dates use supported formats | Converted retained rows to ISO dates; no parse failures. |
| Currency and identifier formatting | 244 rupee-formatted values; 206 SKU codes; 142 distributor names | Parsed amounts, upper-cased/trimmed SKU codes, and trimmed/title-cased distributor names. |
| Credit notes | 78 | Kept CN invoices, including their negative quantity and net value; marked `is_return=true`. |
| Blank quantity | 35 rejected | Rejected with reason `blank_qty`. |
| Blank net value | 25 rejected | Rejected with reason `blank_net_value`. |
| Negative quantity on non-CN invoice | 12 rejected | Rejected with reason `negative_qty_not_credit_note`. |
| Quantity above 1,000 | 8 rejected | Rejected with reason `qty_over_1000`. |

After removing test rows and duplicate invoices, 80 distinct rows were rejected
and 5,418 rows were retained. No row matched more than one reject rule.

Region, date-format, and text-normalization counts describe the raw workbook
before filtering; the rejection counts describe rows remaining after test-row
removal and deduplication. These issue counts should not be added together.

## Validation and judgement calls

- The clean file has 5,418 unique invoices, no `D999` rows, and 78 credit notes.
- Clean totals are 60,984,552.24 INR net value and 568,254 quantity.
- Test rows are removed before deduplication so a test row cannot cause a valid
  row with the same invoice number to be discarded.
- When assigning a reject reason, the code checks blank quantity, blank net
  value, negative non-CN quantity, then quantity over 1,000. The rules did not
  overlap in this dataset, so this order did not change the reason counts.
