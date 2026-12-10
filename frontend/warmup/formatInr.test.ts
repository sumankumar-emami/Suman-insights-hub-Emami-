import { describe, expect, it } from "vitest";

import { formatInr } from "./formatInr";

describe("formatInr", () => {
  it("uses the rupee symbol, Indian digit grouping, and two decimal places", () => {
    expect(formatInr(6098455224 / 100)).toBe("₹6,09,84,552.24");
  });

  it("formats whole amounts with two decimal places", () => {
    expect(formatInr(100000)).toBe("₹1,00,000.00");
  });

  it("formats negative amounts", () => {
    expect(formatInr(-1234.5)).toBe("-₹1,234.50");
  });
});
