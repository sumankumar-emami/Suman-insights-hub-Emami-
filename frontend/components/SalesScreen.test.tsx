import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { fetchBrands, fetchSales, type PaginatedSales } from "@/lib/api";
import { SalesScreen } from "./SalesScreen";

vi.mock("@/lib/api", () => ({
  fetchBrands: vi.fn(),
  fetchSales: vi.fn(),
}));

const sampleSales: PaginatedSales = {
  items: [
    {
      invoice_no: "INV-001",
      invoice_date: "2025-01-15",
      region: "West",
      state: "Maharashtra",
      dist_code: "D-001",
      distributor_name: "Mumbai Distributor",
      sku_code: "SKU-001",
      sku_name: "Herbal Oil",
      brand: "Navratna",
      channel: "Chemist",
      qty: 2,
      net_value: 1234.5,
      is_return: false,
    },
  ],
  page: 1,
  page_size: 50,
  total: 5418,
};

beforeEach(() => {
  window.history.replaceState(null, "", "/sales?page=1");
  vi.clearAllMocks();
  vi.mocked(fetchSales).mockResolvedValue(sampleSales);
  vi.mocked(fetchBrands).mockResolvedValue(["Navratna"]);
});

afterEach(() => {
  cleanup();
});

describe("SalesScreen", () => {
  it("writes a selected filter to the URL and loads filtered rows", async () => {
    render(<SalesScreen />);
    await screen.findByText("5,418 rows");

    fireEvent.change(screen.getByLabelText("Region"), {
      target: { value: "West" },
    });

    await waitFor(() => {
      expect(window.location.search).toContain("region=West");
      const lastCall = vi.mocked(fetchSales).mock.calls.at(-1);
      expect(lastCall?.[0]).toEqual({ region: "West" });
      expect(lastCall?.[1]).toBe(1);
      expect(lastCall?.[2]).toBeInstanceOf(AbortSignal);
    });
  });

  it("restores filters and page number from a shared URL", async () => {
    window.history.replaceState(null, "", "/sales?region=West&page=2");

    render(<SalesScreen />);

    expect(await screen.findByLabelText("Region")).toHaveValue("West");
    await waitFor(() => {
      const call = vi.mocked(fetchSales).mock.calls.at(-1);
      expect(call?.[0]).toEqual({ region: "West" });
      expect(call?.[1]).toBe(2);
      expect(call?.[2]).toBeInstanceOf(AbortSignal);
    });
    expect(screen.getByText("Page 2 of 109")).toBeVisible();
  });

  it("writes pagination changes to the URL", async () => {
    render(<SalesScreen />);
    await screen.findByText("5,418 rows");

    fireEvent.click(screen.getByRole("button", { name: "Next" }));

    await waitFor(() => {
      expect(window.location.search).toContain("page=2");
      expect(vi.mocked(fetchSales).mock.calls.at(-1)?.[1]).toBe(2);
    });
  });
});
