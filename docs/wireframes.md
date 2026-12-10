# Week 5 wireframes

These sketches show the intended layout before the frontend components are
built. They are simple boxes, not final visual designs.

## App shell — desktop (1280 px)

```text
+----------------------------------------------------------------------------------+
| Emami Insights Hub                                      Sales insights | Profile |
+----------------------+-----------------------------------------------------------+
| HOME                 | Sales                                                     |
| Sales                | Explore cleaned sales records and filter the results.     |
| Dashboard (soon)     |                                                           |
| Login (soon)         | [Region v] [Brand v] [Channel v] [Return v]                |
|                      | [Date from] [Date to] [Clear filters]                     |
|                      |                                                           |
|                      | 5,418 rows                                                 |
|                      | +-------------------------------------------------------+ |
|                      | | Date | Distributor | SKU | Brand | Channel | Qty | INR | |
|                      | |------|-------------|-----|-------|---------|-----|-----| |
|                      | | ...  | ...         | ... | ...   | ...     | ... | ... | |
|                      | +-------------------------------------------------------+ |
|                      | Showing 1–50 of 5,418        [Previous] [Next]           |
+----------------------+-----------------------------------------------------------+
```

## Sales screen — narrow mobile (375 px)

```text
+-------------------------------------+
| Emami Insights Hub             [Menu]|
+-------------------------------------+
| Sales                               |
| Cleaned sales records               |
| [Region v]          [Brand v]       |
| [Channel v]         [Return v]      |
| [Date from]                        |
| [Date to]                           |
| [Clear filters]                     |
| 5,418 rows                          |
| +---------------------------------+ |
| | Date | Distributor | SKU | ...  | |  Table scrolls inside this box;
| | ...  | ...         | ... | ...  | |  the whole page stays within 375 px.
| +---------------------------------+ |
| Showing 1–50 of 5,418               |
| [Previous]               [Next]     |
+-------------------------------------+
```

On narrow screens the navigation becomes a menu button and the table gets its
own horizontal scroll area. The page itself should not scroll sideways.

## Loading state

```text
Sales
[filters remain usable]
5,418 rows
+----------------------------------------------------+
| [██████] [██████████] [████] [████] [████] [███]  |
| [██████] [██████████] [████] [████] [████] [███]  |
| [██████] [██████████] [████] [████] [████] [███]  |
+----------------------------------------------------+
```

The skeleton rows keep the table's shape visible while the browser waits for
the API.

## Error state

```text
Sales
[filters remain visible]
+----------------------------------------------------+
| We couldn't load sales right now.                  |
| Check that the API is running, then try again.      |
| [Retry]                                             |
+----------------------------------------------------+
```

An error is different from an empty result: Retry repeats the request using the
current filters.

## Empty state

```text
Sales
[filters remain visible]
+----------------------------------------------------+
| No sales match these filters.                      |
| [Clear filters]                                    |
+----------------------------------------------------+
```

The empty state appears after a successful API response with zero matching
rows. Clearing filters returns to the unfiltered first page.
