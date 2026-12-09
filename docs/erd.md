# Sales database entity-relationship diagram

The Week 4 master workbook at
`datasets/week04/week04_sales_masters.xlsx` contains five sheets: `Regions`,
`States`, `Distributors`, `Brands`, and `SKUs`. The original Week 2 workbook
contained only `README` and `Raw Data`, so these master sheets were prepared
from the cleaned project data using the existing Week 2 cleaning rules. The
seed script reads the five master sheets and then loads transactions from the
clean sales CSV.

```mermaid
erDiagram
    REGIONS ||--o{ STATES : contains
    STATES ||--o{ DISTRIBUTORS : located_in
    BRANDS ||--o{ SKUS : identifies
    DISTRIBUTORS ||--o{ SALES : supplies
    SKUS ||--o{ SALES : sold_as

    REGIONS {
        int id PK
        string name UK
    }
    STATES {
        int id PK
        string name UK
        int region_id FK
    }
    DISTRIBUTORS {
        int id PK
        string distributor_code UK
        string name
        int state_id FK
    }
    BRANDS {
        int id PK
        string name UK
    }
    SKUS {
        int id PK
        string sku_code UK
        string name
        int brand_id FK
    }
    SALES {
        int id PK
        string invoice_no UK
        date invoice_date
        int distributor_id FK
        int sku_id FK
        string channel
        int qty
        numeric net_value
        boolean is_return
    }
```

## What the links mean

- One region can contain several states; each state belongs to one region.
- One state can have several distributors; each distributor belongs to one state.
- One brand can have several products (SKUs); each SKU belongs to one brand.
- One distributor can appear on many sales rows.
- One SKU can appear on many sales rows.
- Each sale must point to a real distributor and a real SKU.

The sales table stores IDs instead of repeating all names. The view
`v_sales_denorm` joins the six tables back together into the row shape expected
by the Week 3 API.

The database also requires each return to have a negative quantity and each
non-return sale to have a positive quantity. Money is stored as exact
`NUMERIC(14, 2)`, not a floating-point number.
