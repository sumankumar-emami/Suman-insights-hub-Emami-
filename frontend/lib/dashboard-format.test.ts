import { describe, expect, it } from "vitest";

import {
  formatInrCompact,
  formatPercent,
  formatQuantity,
} from "./dashboard-format";

describe("dashboard formatting", () => {
  it("uses crore and lakh labels at their exact thresholds", () => {
    expect(formatInrCompact(60_984_552.24)).toBe("₹6.10 Cr");
    expect(formatInrCompact(100_000)).toBe("₹1.00 L");
    expect(formatInrCompact(99_999.99)).toBe("₹99,999.99");
  });

  it("does not round a value just below one crore into crore units", () => {
    expect(formatInrCompact(9_999_999.99)).toBe("₹100.00 L");
  });

  it("formats exact currency, quantity, and percentages for Indian readers", () => {
    expect(formatInrCompact(4_111_652.01)).toBe("₹41.12 L");
    expect(formatQuantity(568254)).toBe("5,68,254");
    expect(formatPercent(0.31)).toBe("0.31%");
  });

  it("keeps the sign when displaying a negative net amount", () => {
    expect(formatInrCompact(-60_984_552.24)).toBe("-₹6.10 Cr");
  });
});
