import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import {
  fetchKpis,
  fetchSalesSummary,
  type AggregatedSummary,
  type DashboardGroupBy,
  type KpiSummary,
} from "@/lib/api";

import { DashboardChartCard } from "./DashboardChartCard";
import { DashboardScreen } from "./DashboardScreen";

vi.mock("@/lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api")>();
  return {
    ...actual,
    fetchKpis: vi.fn(),
    fetchSalesSummary: vi.fn(),
  };
});

vi.mock("./DashboardCharts", () => ({
  MonthlyTrendChart: ({
    rows,
    loading,
    error,
  }: {
    rows: { label: string }[];
    loading: boolean;
    error: boolean;
  }) => (
    <div data-testid="monthly-chart" data-loading={loading} data-error={error}>
      {rows.map((row) => row.label).join(", ")}
    </div>
  ),
  RegionSalesChart: ({ rows }: { rows: { label: string }[] }) => (
    <div data-testid="region-chart">
      {rows.map((row) => row.label).join(", ")}
    </div>
  ),
  TopSkuChart: ({ rows }: { rows: { label: string }[] }) => (
    <div data-testid="sku-chart">{rows.map((row) => row.label).join(", ")}</div>
  ),
  BrandShareChart: ({ rows }: { rows: { label: string }[] }) => (
    <div data-testid="brand-chart">
      {rows.map((row) => row.label).join(", ")}
    </div>
  ),
}));

const sampleKpis: KpiSummary = {
  net_sales: 60_984_552.24,
  quantity: 568_254,
  gross_sales: 61_173_055.1,
  returns_value: 188_502.86,
  return_pct: 0.31,
  active_distributors: 24,
  active_skus: 23,
  row_count: 5418,
};

const summaries: Record<DashboardGroupBy, AggregatedSummary> = {
  month: {
    net_value: 60_984_552.24,
    quantity: 568_254,
    row_count: 5418,
    groups: [
      {
        name: "2025-04",
        net_value: 2_500_000,
        quantity: 21_000,
        row_count: 200,
      },
    ],
  },
  region: {
    net_value: 60_984_552.24,
    quantity: 568_254,
    row_count: 5418,
    groups: [
      {
        name: "West",
        net_value: 18_726_486.86,
        quantity: 100_000,
        row_count: 1300,
      },
      {
        name: "East",
        net_value: 11_979_450.64,
        quantity: 90_000,
        row_count: 1100,
      },
    ],
  },
  sku: {
    net_value: 60_984_552.24,
    quantity: 568_254,
    row_count: 5418,
    groups: [
      {
        name: "SKU-001",
        label: "Kesh King Ayurvedic Oil 200 ml",
        net_value: 3_956_206.23,
        quantity: 10_000,
        row_count: 300,
      },
    ],
  },
  brand: {
    net_value: 60_984_552.24,
    quantity: 568_254,
    row_count: 5418,
    groups: [
      {
        name: "Navratna",
        net_value: 13_968_000,
        quantity: 100_000,
        row_count: 1200,
      },
    ],
  },
  state: {
    net_value: 0,
    quantity: 0,
    row_count: 0,
    groups: [],
  },
  channel: {
    net_value: 0,
    quantity: 0,
    row_count: 0,
    groups: [],
  },
};

function setSuccessfulApiResponses() {
  vi.mocked(fetchKpis).mockResolvedValue(sampleKpis);
  vi.mocked(fetchSalesSummary).mockImplementation(
    async (_filters, groupBy) => summaries[groupBy],
  );
}

beforeEach(() => {
  window.history.replaceState(null, "", "/dashboard");
  vi.clearAllMocks();
  setSuccessfulApiResponses();
});

afterEach(() => {
  cleanup();
});

describe("DashboardScreen", () => {
  it("shows all four KPI values and the exact net-sales value on hover", async () => {
    render(<DashboardScreen />);

    expect(await screen.findByText("₹6.10 Cr")).toBeVisible();
    expect(screen.getByText("5,68,254")).toBeVisible();
    expect(screen.getByText("0.31%")).toBeVisible();
    expect(screen.getByText("24")).toBeVisible();
    expect(screen.getByText("₹6.10 Cr")).toHaveAttribute(
      "title",
      "₹6,09,84,552.24",
    );
  });

  it("loads the five dashboard requests in parallel", async () => {
    render(<DashboardScreen />);

    await screen.findByText("₹6.10 Cr");

    expect(fetchKpis).toHaveBeenCalledTimes(1);
    expect(fetchSalesSummary).toHaveBeenCalledTimes(4);
    expect(
      vi.mocked(fetchSalesSummary).mock.calls.map((call) => call[1]),
    ).toEqual(["month", "region", "sku", "brand"]);
    expect(screen.getByTestId("sku-chart")).toHaveTextContent(
      "Kesh King Ayurvedic Oil 200 ml",
    );
  });

  it("restores shared filters from the URL", async () => {
    window.history.replaceState(
      null,
      "",
      "/dashboard?region=West&date_from=2025-04-01&page=1",
    );

    render(<DashboardScreen />);

    expect(await screen.findByLabelText("Region")).toHaveValue("West");
    await waitFor(() => {
      const call = vi.mocked(fetchKpis).mock.calls.at(-1);
      expect(call?.[0]).toEqual({ region: "West", date_from: "2025-04-01" });
      expect(call?.[1]).toBeInstanceOf(AbortSignal);
    });
  });

  it("applies the selected region to every dashboard request and the URL", async () => {
    render(<DashboardScreen />);
    await screen.findByText("₹6.10 Cr");

    fireEvent.change(screen.getByLabelText("Region"), {
      target: { value: "South" },
    });

    await waitFor(() => {
      expect(window.location.search).toContain("region=South");
      const call = vi.mocked(fetchKpis).mock.calls.at(-1);
      expect(call?.[0]).toEqual({ region: "South" });
      expect(call?.[1]).toBeInstanceOf(AbortSignal);
      expect(fetchSalesSummary).toHaveBeenCalledTimes(8);
    });
    expect(
      vi
        .mocked(fetchSalesSummary)
        .mock.calls.slice(-4)
        .every(([filters]) => filters.region === "South"),
    ).toBe(true);
  });

  it("shows an API error and retries the dashboard requests", async () => {
    const errorLog = vi.spyOn(console, "error").mockImplementation(() => {});
    vi.mocked(fetchKpis).mockRejectedValueOnce(new Error("API unavailable"));

    render(<DashboardScreen />);

    fireEvent.click(await screen.findByRole("button", { name: "Retry" }));

    expect(await screen.findByText("₹6.10 Cr")).toBeVisible();
    expect(fetchKpis).toHaveBeenCalledTimes(2);
    expect(errorLog).toHaveBeenCalledOnce();
    errorLog.mockRestore();
  });

  it("shows chart data in an accessible table when requested", () => {
    const rows = [
      { label: "Apr 2025", value: 2_500_000 },
      { label: "May 2025", value: 3_000_000 },
    ];
    render(
      <DashboardChartCard
        title="How has net sales changed month by month?"
        rows={rows}
        loading={false}
        error={false}
        chart={<div>Chart placeholder</div>}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: "View as table" }));

    expect(
      screen.getByRole("table", {
        name: "How has net sales changed month by month? data",
      }),
    ).toBeVisible();
    expect(screen.getByRole("rowheader", { name: "Apr 2025" })).toBeVisible();
    expect(screen.getByRole("button", { name: "View chart" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
  });

  it("shows an empty message for a chart with no matching data", () => {
    render(
      <DashboardChartCard
        title="Empty chart"
        rows={[]}
        loading={false}
        error={false}
        chart={<div>Chart placeholder</div>}
      />,
    );

    expect(
      screen.getByText("No chart data matches these filters."),
    ).toBeVisible();
  });
});
