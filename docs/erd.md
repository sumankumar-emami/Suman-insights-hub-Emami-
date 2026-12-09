# Sales database entity-relationship diagram

The Week 4 workbook currently contains only the `README` and `Raw Data` sheets.
It does not contain five separate master sheets. The seed script therefore
derives the five master lists from the cleaned `Raw Data` rows using the
project's existing Week 2 cleaning rules.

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
