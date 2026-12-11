# Week 6 beginner guide: Sales dashboard

This guide explains the Week 6 work in order, using simple language. It is
about the project's sales data and learning full-stack development; it does not
require you to know programming already.

## The big idea

A manager has questions such as "How much did we sell?", "Which region sold the
most?", and "Which products are doing well?". A **dashboard** is one page that
shows short answers to those questions. The browser asks the backend for the
numbers, then turns the numbers into readable tiles and charts.

## Step 1: Teach the backend to return KPI totals

**Definition — API:** An API is a messenger between two parts of a program. The
frontend asks a question; the backend looks up the data and sends an answer.

**Definition — endpoint:** An endpoint is one named API address. `GET /kpis`
means "please send me the filtered key numbers."

The endpoint returns:

- **Net sales:** all sale values added together, including negative returns.
- **Quantity:** item quantities added together; returned quantities reduce
  this total.
- **Gross sales:** the value of non-return sales only.
- **Returns value:** the value of returns shown as a positive number.
- **Return percentage:** returns divided by gross sales, multiplied by 100 and
  rounded to two decimal places.
- **Active distributors / active SKUs:** how many different distributors and
  products appear in the filtered records.

**How it works:** The endpoint accepts the same region, brand, channel, and date
filters as the sales endpoint. The repository applies those filters once and
calculates the totals from the matching records.

**Why it is needed:** Without this endpoint, the browser would have to download
all 5,418 sales rows and calculate totals itself. A backend summary is smaller,
faster, and uses the same calculation rules everywhere.

**Critical point:** Returns affect net sales, but the return-value tile is
positive so a manager can see the size of returns clearly. Do not mix up those
two meanings.

## Step 2: Let the summary endpoint return chart-ready groups

**Definition — grouping:** Grouping puts similar records into named piles. For
example, grouping by month makes one total for April, one for May, and so on.

The summary endpoint now accepts `order=desc` and `limit=10`. The dashboard uses
these options to ask for the 10 highest-selling SKUs. These options only make
sense when a `group_by` value is also supplied.

**How it works:** The backend groups matching rows, calculates each group's net
value, sorts the groups from largest to smallest, and returns only the
requested number.

**Why it is needed:** The browser receives exactly the information the chart
needs instead of every individual sale row.

**Critical point:** The SKU's code is useful to the computer, while its name is
easier for a person to recognize. The summary includes both so the chart can
show the name without making a sixth API request.

## Step 3: Keep the API contract and TypeScript types in sync

**Definition — OpenAPI:** OpenAPI is a machine-readable description of API
addresses, inputs, and answers.

**Definition — TypeScript type:** A type is a description of what shape a value
must have. For example, a KPI response has a number named `net_sales`.

**How it works:** `docs/openapi.json` is updated from the backend API. The
frontend uses `openapi-typescript` to make TypeScript types from that file.
`lib/api.ts` uses those types when requesting KPIs and summaries.

**Why it is needed:** If the backend changes a response, the type checker can
help find frontend code that still expects the old response.

**Critical point:** Generated types should come from the OpenAPI file. Do not
hand-edit the generated file or use the TypeScript escape hatch `any`.

## Step 4: Make one filter choice update the whole dashboard

The dashboard has shared region, brand, channel, and date filters. The current
choices are written into the URL, for example:

```text
/dashboard?region=South&page=1
```

**Definition — URL query string:** The part of a URL after `?`. It can carry
small settings such as the selected region.

**How it works:** When a filter changes, the page updates its state and URL,
then asks the backend for the KPI totals and four grouped summaries. The five
requests run in parallel. If a newer filter is chosen before an older response
arrives, the old request is cancelled so its answer cannot overwrite the new
view.

**Why it is needed:** A shared URL can restore the same view after a reload.
Using one filter state also prevents a chart from accidentally showing a
different region than the KPI tiles.

**Critical point:** Each of the five requests must receive the same filters.
The dashboard should make five requests on its initial load: one KPI request
and four summary requests.

## Step 5: Show four useful KPI tiles

**Definition — KPI:** A key performance indicator is a number that quickly
summarizes something important to a business.

The page shows Net sales, Quantity, Return %, and Active distributors.
Large rupee totals use lakh/crore shorthand. For example, `₹6.10 Cr` is easier
to scan than a long number; hovering over it reveals the exact rupee value.

**How it works:** A formatting helper turns numbers into Indian number
formats. The short form is for quick reading, and the exact form is kept as a
tooltip and accessible label.

**Why it is needed:** Managers can quickly compare the important measures
without reading a long list of individual sales.

## Step 6: Choose a chart for each business question

1. **Monthly net sales trend — line chart.** A line makes it easy to see how
   sales rise and fall over time.
2. **Net sales by region — bar chart.** Bars make it easy to compare regions.
3. **Top 10 SKUs — horizontal bar chart.** Product names are long, so horizontal
   bars give those names more room.
4. **Brand share — donut chart.** The slices show each brand's part of total
   net sales; the legend and table provide the names and exact numbers.

**Definition — axis:** An axis is a labelled measuring line on a chart. The
dashboard labels time, category, and rupee amounts so the viewer knows what is
being measured.

**Why it is needed:** Different chart shapes make different comparisons easier
to understand. A chart title is written as a question so its purpose is clear.

**Critical point:** Colour is only a helper. Each chart also has a "View as
table" button, and the colours use a colour-blind-aware palette.

## Step 7: Make loading, error, and empty states understandable

- **Loading state:** Skeleton shapes appear while the API is working. They keep
  the page layout steady instead of making it jump.
- **Error state:** A friendly message and Retry button appear when the API
  cannot answer. Retry sends the requests again.
- **Empty state:** A clear message appears when filters match no records. The
  Clear filters button returns to the full dataset.

**Why it is needed:** A blank chart does not explain whether the data is still
loading, unavailable, or simply absent.

## Step 8: Make the dashboard usable by more people

**Definition — accessibility:** Accessibility means designing a page so people
with different abilities and tools can use it.

The filter inputs have labels, buttons work from the keyboard, focus is visible,
chart areas have readable names, and table headers identify their columns. The
table toggle provides the underlying numbers without requiring someone to
interpret a chart.

## Step 9: Test the behavior

**Definition — test:** A test is a small automatic check that repeats a task and
reports whether the result is correct.

The frontend tests check KPI formatting, that the five requests are made, URL
filter restoration and updates, retries, chart tables, and empty chart states.
The backend tests check the KPI formulas and grouped-summary ordering/limits.

The file-backed dashboard was also checked in a browser against the real CSV
data at 375 px, 768 px, and 1280 px. No horizontal page scroll appeared at those
widths.

## Expected results to remember

- Net sales: `60,984,552.24` (`₹6.10 Cr`)
- Quantity: `568,254`
- Return percentage: `0.31%`
- Active distributors: `24`
- Monthly trend: 18 months, April 2025 through September 2026
- Highest month: June 2026, `4,111,652.01`
- Highest region: West, `18,726,486.86`
- Lowest region: East, `11,979,450.64`
- Highest-selling SKU: Kesh King Ayurvedic Oil 200 ml, `3,956,206.23`
- Largest brand share: Navratna, about `22.9%`

## Ten-minute demo plan

This is a practice outline, not proof that the live demo has happened.

1. **Minute 0–1:** Explain that the page answers manager questions about sales.
2. **Minute 1–2:** Point out the shared filters and show that the URL stores a
   selected region.
3. **Minute 2–4:** Explain the KPI tiles and hover over Net sales to show the
   exact value.
4. **Minute 4–6:** Walk through the monthly, regional, top-SKU, and brand
   charts. Ask the audience what question each chart answers.
5. **Minute 6–7:** Switch one chart to its table and explain why it helps
   accessibility.
6. **Minute 7–8:** Try a date range in 2030 to show the empty state, then clear
   the filters.
7. **Minute 8–9:** Explain the loading and API error states, including Retry.
8. **Minute 9–10:** Take questions. Be ready to explain what happens when
   filters change and why the browser makes five API calls.

## Short glossary

- **Backend:** The part that reads data and calculates answers.
- **Frontend:** The part people see and interact with in the browser.
- **Repository:** The code that reads and summarizes the sales records.
- **Parallel requests:** Several independent questions sent at the same time
  instead of waiting for each one in turn.
- **Skeleton:** A temporary shape that shows where content will appear.
- **Responsive layout:** A layout that rearranges itself to fit phone, tablet,
  and computer screens.
- **Retry:** Ask the API for the data again after a temporary problem.
