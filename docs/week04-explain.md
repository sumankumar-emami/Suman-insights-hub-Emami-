# Week 4: Monthly summary query plan

## What this checks

`EXPLAIN ANALYZE` asks PostgreSQL to run a query and show the actual plan it
used. The plan tells us whether PostgreSQL scanned the table, used an index,
and how long the query took.

The monthly summary reads every sale and groups it by month:

```sql
SELECT
    date_trunc('month', invoice_date)::date AS month,
    SUM(net_value) AS net_value
FROM sales
GROUP BY date_trunc('month', invoice_date)::date
ORDER BY month;
```

## Before adding the Week 4 indexes

The initial schema was migrated, the database was seeded, and PostgreSQL's
planner statistics were updated before capturing this plan:

```powershell
docker compose up -d
alembic upgrade 0001_initial_schema
python scripts/seed_db.py
docker compose exec db psql -U insights -d emami_insights -c "ANALYZE sales; EXPLAIN (ANALYZE, BUFFERS) SELECT date_trunc('month', invoice_date)::date AS month, SUM(net_value) AS net_value FROM sales GROUP BY date_trunc('month', invoice_date)::date ORDER BY month;"
```

Captured plan:

```text
Sort  (cost=219.11..220.39 rows=511 width=36) (actual time=3.705..3.707 rows=18 loops=1)
  Sort Key: ((date_trunc('month'::text, (invoice_date)::timestamp with time zone))::date)
  Sort Method: quicksort  Memory: 25kB
  Buffers: shared hit=64
  ->  HashAggregate  (cost=185.90..196.12 rows=511 width=36) (actual time=3.626..3.632 rows=18 loops=1)
        Group Key: (date_trunc('month'::text, (invoice_date)::timestamp with time zone))::date
        Batches: 1  Memory Usage: 49kB
        Buffers: shared hit=64
        ->  Seq Scan on sales  (cost=0.00..158.81 rows=5418 width=11) (actual time=1.957..2.965 rows=5418 loops=1)
              Buffers: shared hit=64
Planning:
  Buffers: shared hit=40
Planning Time: 0.399 ms
Execution Time: 4.107 ms
```

## After adding the Week 4 indexes

The second migration was applied, then the same query was run again:

```powershell
alembic upgrade head
docker compose exec db psql -U insights -d emami_insights -c "ANALYZE sales; EXPLAIN (ANALYZE, BUFFERS) SELECT date_trunc('month', invoice_date)::date AS month, SUM(net_value) AS net_value FROM sales GROUP BY date_trunc('month', invoice_date)::date ORDER BY month;"
```

Captured plan:

```text
Sort  (cost=219.11..220.39 rows=511 width=36) (actual time=2.885..2.888 rows=18 loops=1)
  Sort Key: ((date_trunc('month'::text, (invoice_date)::timestamp with time zone))::date)
  Sort Method: quicksort  Memory: 25kB
  Buffers: shared hit=64
  ->  HashAggregate  (cost=185.90..196.12 rows=511 width=36) (actual time=2.859..2.871 rows=18 loops=1)
        Group Key: (date_trunc('month'::text, (invoice_date)::timestamp with time zone))::date
        Batches: 1  Memory Usage: 49kB
        Buffers: shared hit=64
        ->  Seq Scan on sales  (cost=0.00..158.81 rows=5418 width=11) (actual time=0.012..1.788 rows=5418 loops=1)
              Buffers: shared hit=64
Planning:
  Buffers: shared hit=39 read=3
Planning Time: 0.473 ms
Execution Time: 2.937 ms
```

## How to read the result honestly

- `Seq Scan` means PostgreSQL read the table rows directly.
- `Index Scan` or `Bitmap Index Scan` means PostgreSQL used an index.
- The new indexes are on `sales(invoice_date)`, `sales(distributor_id)`, and
  `sales(sku_id)`.
- This summary reads all sales rows. Because the training table has only 5,418
  rows, PostgreSQL may decide a sequential scan is cheaper even after the date
  index exists. That is a valid planner decision, not proof the index is broken.
- The recorded plan used `Seq Scan` both before and after the index migration;
  it did not use the invoice-date index for this full-table aggregation.
- The measured times are single-run observations and can vary with caching and
  machine load. The important finding is the actual plan, not a claimed speedup.

## Execution record

Captured against PostgreSQL 16 with 5,418 seeded sales. The database used the
sequential scan in both plans, as described above.
