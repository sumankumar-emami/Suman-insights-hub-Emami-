# Week 2: SQL Results

The queries in [`data_pipeline/queries.sql`](../data_pipeline/queries.sql) ran
against `data_pipeline/output/clean_sales.csv` loaded into an in-memory SQLite
database with:

```powershell
.\.venv\Scripts\python.exe data_pipeline\run_queries.py
```

## 1. Total net value and quantity

| Total net value (INR) | Total quantity |
|---:|---:|
| 60,984,552.24 | 568,254 |

Net value includes credit notes, whose values are negative.

## 2. Net value by region

| Region | Net value (INR) | Share of total |
|---|---:|---:|
| West | 18,726,486.86 | 30.71% |
| South | 15,657,120.63 | 25.67% |
| North | 14,621,494.11 | 23.98% |
| East | 11,979,450.64 | 19.64% |

## 3. Top five SKUs by net value

| SKU code | SKU name | Net value (INR) |
|---|---|---:|
| EM-1007 | Kesh King Ayurvedic Oil 200 ml | 3,956,206.23 |
| EM-1018 | Dermicool Prickly Heat Powder 300 g | 3,527,485.97 |
| EM-1009 | BoroPlus Antiseptic Cream 40 ml | 3,280,513.22 |
| EM-1023 | He Deodorant 150 ml | 3,109,241.46 |
| EM-1016 | Zandu Chyawanprash 900 g | 3,014,871.09 |

## 4. Monthly net value trend

| Month | Net value (INR) |
|---|---:|
| 2025-04 | 3,158,293.16 |
| 2025-05 | 2,775,995.85 |
| 2025-06 | 3,523,902.36 |
| 2025-07 | 2,630,840.05 |
| 2025-08 | 3,141,961.13 |
| 2025-09 | 3,396,992.69 |
| 2025-10 | 3,080,862.22 |
| 2025-11 | 3,299,606.54 |
| 2025-12 | 3,292,201.25 |
| 2026-01 | 3,480,115.84 |
| 2026-02 | 4,016,439.79 |
| 2026-03 | 3,964,361.64 |
| 2026-04 | 3,873,734.62 |
| 2026-05 | 3,338,807.19 |
| 2026-06 | 4,111,652.01 |
| 2026-07 | 3,042,097.84 |
| 2026-08 | 3,313,326.08 |
| 2026-09 | 3,543,361.98 |

## 5. Returns as a percentage of gross sales

Gross sales are normal invoices; return value is the positive magnitude of
credit-note net values.

| Region | Gross sales (INR) | Return value (INR) | Return percentage |
|---|---:|---:|---:|
| North | 14,690,670.76 | 69,176.65 | 0.47% |
| South | 15,710,450.67 | 53,330.04 | 0.34% |
| East | 12,009,505.74 | 30,055.10 | 0.25% |
| West | 18,762,427.93 | 35,941.07 | 0.19% |

## 6. Three distributors with the highest return value

| Distributor code | Distributor | Return value (INR) |
|---|---|---:|
| D006 | Amritsar Distributors | 27,752.27 |
| D009 | Chennai Traders | 16,601.31 |
| D003 | Lucknow Enterprises | 13,941.70 |
