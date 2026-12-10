import { describe, expect, it } from "vitest";

import { buildSalesSearch, readSalesSearch } from "./sales-search";

describe("sales search parameters", () => {
  it("round-trips filters and the page number", () => {
    const query = buildSalesSearch({
      filters: {
        region: "West",
        brand: "Navratna",
        channel: "General Trade",
        date_from: "2030-01-01",
        date_to: "2030-01-31",
        is_return: false,
      },
      page: 3,
    });

    expect(readSalesSearch(query)).toEqual({
      filters: {
        region: "West",
        brand: "Navratna",
        channel: "General Trade",
        date_from: "2030-01-01",
        date_to: "2030-01-31",
        is_return: false,
      },
      page: 3,
    });
  });

  it("falls back to page one for invalid page values", () => {
    expect(readSalesSearch("?page=-4").page).toBe(1);
    expect(readSalesSearch("?page=not-a-number").page).toBe(1);
  });
});
