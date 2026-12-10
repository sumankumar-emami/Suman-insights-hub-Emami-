"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import {
  fetchKpis,
  fetchSalesSummary,
  type AggregatedSummary,
  type DashboardFilters,
  type DashboardGroupBy,
  type KpiSummary,
} from "@/lib/api";
import { formatInr } from "@/warmup/formatInr";
import {
  formatInrCompact,
  formatPercent,
  formatQuantity,
} from "@/lib/dashboard-format";
import {
  BRANDS,
  buildSalesSearch,
  readSalesSearch,
  type SalesFilters,
} from "@/lib/sales-search";

import {
  BrandShareChart,
  MonthlyTrendChart,
  RegionSalesChart,
  TopSkuChart,
} from "./DashboardCharts";
import type { DashboardChartRow } from "./DashboardChartCard";
import { FilterBar } from "./FilterBar";
import { KpiTile } from "./KpiTile";

type DashboardStatus = "loading" | "error" | "success";
type DashboardData = {
  kpis: KpiSummary;
  monthly: DashboardChartRow[];
  regions: DashboardChartRow[];
  skus: DashboardChartRow[];
  brands: DashboardChartRow[];
};

function dashboardFiltersFromSearch(search: string): DashboardFilters {
  const filters = readSalesSearch(search).filters;
  return {
    region: filters.region,
    brand: filters.brand,
    channel: filters.channel,
    date_from: filters.date_from,
    date_to: filters.date_to,
  };
}

function currentDashboardFilters(): DashboardFilters {
  return dashboardFiltersFromSearch(
    typeof window === "undefined" ? "" : window.location.search,
  );
}

function writeDashboardFilters(filters: DashboardFilters) {
  const query = buildSalesSearch({
    filters: { ...filters, is_return: undefined },
    page: 1,
  });
  window.history.pushState(
    null,
    "",
    `${window.location.pathname}${query ? `?${query}` : ""}`,
  );
}

function formatMonth(month: string): string {
  const [year, monthNumber] = month.split("-").map(Number);
  if (!year || !monthNumber || monthNumber > 12) return month;
  return new Date(year, monthNumber - 1, 1).toLocaleDateString("en-IN", {
    month: "short",
    year: "numeric",
  });
}

function groupRows(summary: AggregatedSummary, groupBy: DashboardGroupBy) {
  const groups = summary.groups ?? [];
  const total = groups.reduce((sum, group) => sum + group.net_value, 0);

  return groups.map((group) => ({
    label:
      groupBy === "month"
        ? formatMonth(group.name)
        : (group.label ?? group.name),
    code: groupBy === "sku" ? group.name : undefined,
    value: group.net_value,
    share:
      groupBy === "brand" && total !== 0
        ? (group.net_value / total) * 100
        : undefined,
  }));
}

async function loadDashboard(
  filters: DashboardFilters,
  signal: AbortSignal,
): Promise<DashboardData> {
  const [kpis, monthly, regions, skus, brands] = await Promise.all([
    fetchKpis(filters, signal),
    fetchSalesSummary(filters, "month", {}, signal),
    fetchSalesSummary(filters, "region", { order: "desc" }, signal),
    fetchSalesSummary(filters, "sku", { order: "desc", limit: 10 }, signal),
    fetchSalesSummary(filters, "brand", { order: "desc" }, signal),
  ]);

  return {
    kpis,
    monthly: groupRows(monthly, "month"),
    regions: groupRows(regions, "region"),
    skus: groupRows(skus, "sku"),
    brands: groupRows(brands, "brand"),
  };
}

export function DashboardScreen() {
  const [filters, setFilters] = useState(currentDashboardFilters);
  const filtersRef = useRef(filters);
  const [data, setData] = useState<DashboardData | null>(null);
  const [status, setStatus] = useState<DashboardStatus>("loading");
  const [retryCount, setRetryCount] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    let active = true;

    queueMicrotask(() => {
      if (!active) return;
      loadDashboard(filters, controller.signal)
        .then((result) => {
          if (!active) return;
          setData(result);
          setStatus("success");
        })
        .catch((error: unknown) => {
          if (!active || controller.signal.aborted) return;
          console.error("Could not load dashboard data.", error);
          setStatus("error");
        });
    });

    return () => {
      active = false;
      controller.abort();
    };
  }, [filters, retryCount]);

  useEffect(() => {
    function restoreFromUrl() {
      const restored = currentDashboardFilters();
      filtersRef.current = restored;
      setData(null);
      setStatus("loading");
      setFilters(restored);
    }

    window.addEventListener("popstate", restoreFromUrl);
    return () => window.removeEventListener("popstate", restoreFromUrl);
  }, []);

  const updateFilters = useCallback((changed: Partial<SalesFilters>) => {
    const next: DashboardFilters = { ...filtersRef.current };
    if ("region" in changed) next.region = changed.region;
    if ("brand" in changed) next.brand = changed.brand;
    if ("channel" in changed) next.channel = changed.channel;
    if ("date_from" in changed) next.date_from = changed.date_from;
    if ("date_to" in changed) next.date_to = changed.date_to;
    filtersRef.current = next;
    writeDashboardFilters(next);
    setData(null);
    setStatus("loading");
    setFilters(next);
  }, []);

  const clearFilters = useCallback(() => {
    updateFilters({
      region: undefined,
      brand: undefined,
      channel: undefined,
      date_from: undefined,
      date_to: undefined,
    });
  }, [updateFilters]);

  const retry = useCallback(() => {
    setData(null);
    setStatus("loading");
    setRetryCount((count) => count + 1);
  }, []);

  const loading = status === "loading";
  const error = status === "error";
  const kpis = data?.kpis;
  const kpiTiles = [
    {
      label: "Net sales",
      value: kpis ? formatInrCompact(kpis.net_sales) : "—",
      exactValue: kpis ? formatInr(kpis.net_sales) : "—",
    },
    {
      label: "Quantity",
      value: kpis ? formatQuantity(kpis.quantity) : "—",
      exactValue: kpis ? formatQuantity(kpis.quantity) : "—",
    },
    {
      label: "Return %",
      value: kpis ? formatPercent(kpis.return_pct) : "—",
      exactValue: kpis ? formatPercent(kpis.return_pct) : "—",
    },
    {
      label: "Active distributors",
      value: kpis ? formatQuantity(kpis.active_distributors) : "—",
      exactValue: kpis ? formatQuantity(kpis.active_distributors) : "—",
    },
  ];

  return (
    <section className="mx-auto w-full max-w-7xl space-y-6">
      <header>
        <p className="text-sm font-semibold uppercase tracking-wide text-emami-green">
          Sales insights
        </p>
        <h1 className="mt-1 text-3xl font-bold tracking-tight text-emami-ink">
          Sales dashboard
        </h1>
        <p className="mt-2 text-slate-600">
          See sales performance, returns, and product trends in one place.
        </p>
      </header>

      <FilterBar
        filters={filters}
        brands={[...BRANDS]}
        includeReturn={false}
        onChange={updateFilters}
        onClear={clearFilters}
      />

      {error ? (
        <div
          role="alert"
          className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-rose-200 bg-rose-50 p-4 text-rose-900"
        >
          <p>
            We couldn&apos;t load the dashboard. Check that the API is running.
          </p>
          <button
            type="button"
            onClick={retry}
            className="min-h-11 rounded-md bg-emami-green px-4 py-2 font-semibold text-white hover:bg-emerald-800"
          >
            Retry
          </button>
        </div>
      ) : (
        <p aria-live="polite" className="sr-only">
          {loading
            ? "Loading dashboard data"
            : `${formatQuantity(kpis?.row_count ?? 0)} matching sales rows`}
        </p>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {kpiTiles.map((tile) => (
          <KpiTile key={tile.label} {...tile} loading={loading} error={error} />
        ))}
      </div>

      {status === "success" && kpis?.row_count === 0 && (
        <p
          role="status"
          className="rounded-lg border border-slate-200 bg-white p-4 text-slate-700"
        >
          No sales match these filters. Choose different filters or clear them.
        </p>
      )}

      <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
        <MonthlyTrendChart
          rows={data?.monthly ?? []}
          loading={loading}
          error={error}
        />
        <RegionSalesChart
          rows={data?.regions ?? []}
          loading={loading}
          error={error}
        />
        <TopSkuChart rows={data?.skus ?? []} loading={loading} error={error} />
        <BrandShareChart
          rows={data?.brands ?? []}
          loading={loading}
          error={error}
        />
      </div>
    </section>
  );
}
