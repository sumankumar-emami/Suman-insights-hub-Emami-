# Week 6 midpoint reflection

> Draft for the student to review and personalize before submitting.

## Three things I learned

1. A dashboard should answer a manager's questions. KPI tiles summarize the
   important totals, while each chart explains one comparison or trend.
2. The browser can keep filter choices in the URL. This makes a dashboard view
   restorable after a reload and easy to share with another person.
3. Charts need an accessible alternative. Clear titles, labelled axes, and a
   data table let people understand the same information without depending on
   colour or visual shape alone.

## Three things that were hard

1. Return calculations needed careful definitions: returned value is shown as
   a positive number, but returns reduce net sales.
2. Four charts and the KPI tiles all had to use the exact same filters. A
   missed filter on even one request could make the dashboard disagree with
   itself.
3. Charts needed to remain readable on a narrow phone screen. The chart layout,
   table alternative, and loading skeletons all needed to work at different
   widths.

## One thing I would redo

I would plan the chart data shape and accessibility table before drawing the
charts. That would make it easier to test the numbers and the accessible
alternative together from the start.

## Validation note

The file-backed API and frontend checks were run for this implementation.
PostgreSQL-mode validation still needs to be run with Docker Desktop and the
local database available.
