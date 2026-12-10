"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import { fetchBrands, fetchSales, type PaginatedSales } from "@/lib/api";
import {
  buildSalesSearch,
  readSalesSearch,
  type SalesFilters,
  type SalesSearchState,
} from "@/lib/sales-search";

import { DataTable, type TableStatus } from "./DataTable";
import { FilterBar } from "./FilterBar";
import { Pagination } from "./Pagination";

const PAGE_SIZE = 50;

function currentSearch(): SalesSearchState {
  return readSalesSearch(
    typeof window === "undefined" ? "" : window.location.search,
  );
}

function writeSearch(state: SalesSearchState) {
  const query = buildSalesSearch(state);
  window.history.pushState(null, "", `${window.location.pathname}?${query}`);
}

export function SalesScreen() {
  const [searchState, setSearchState] = useState(currentSearch);
  const searchStateRef = useRef(searchState);
  const [sales, setSales] = useState<PaginatedSales | null>(null);
  const [brands, setBrands] = useState<string[]>([]);
  const [status, setStatus] = useState<TableStatus>("loading");
  const [retryCount, setRetryCount] = useState(0);

  useEffect(() => {
    function restoreSearch() {
      const restored = currentSearch();
      searchStateRef.current = restored;
      setStatus("loading");
      setSearchState(restored);
    }

    window.addEventListener("popstate", restoreSearch);
    return () => window.removeEventListener("popstate", restoreSearch);
  }, []);

  const updateFilters = useCallback((changed: Partial<SalesFilters>) => {
    const next = {
      filters: { ...searchStateRef.current.filters, ...changed },
      page: 1,
    };
    searchStateRef.current = next;
    writeSearch(next);
    setStatus("loading");
    setSearchState(next);
  }, []);

  const updatePage = useCallback((page: number) => {
    const next = { ...searchStateRef.current, page };
    searchStateRef.current = next;
    writeSearch(next);
    setStatus("loading");
    setSearchState(next);
  }, []);

  const clearFilters = useCallback(() => {
    updateFilters({
      region: undefined,
      brand: undefined,
      channel: undefined,
      date_from: undefined,
      date_to: undefined,
      is_return: undefined,
    });
  }, [updateFilters]);

  useEffect(() => {
    const controller = new AbortController();

    Promise.all([
      fetchSales(searchState.filters, searchState.page, controller.signal),
      fetchBrands(controller.signal),
    ])
      .then(([salesResult, brandResult]) => {
        if (controller.signal.aborted) return;
        setSales(salesResult);
        setBrands(brandResult);
        setStatus(salesResult.items.length === 0 ? "empty" : "success");
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) return;
        console.error("Could not load sales and filter options.", error);
        setStatus("error");
      });

    return () => controller.abort();
  }, [searchState, retryCount]);

  const total = sales?.total ?? 0;
  const rowCount =
    status === "loading"
      ? "Loading sales…"
      : status === "error"
        ? "Sales could not be loaded"
        : `${total.toLocaleString("en-IN")} rows`;
  const retry = useCallback(() => {
    setStatus("loading");
    setRetryCount((count) => count + 1);
  }, []);

  return (
    <section className="mx-auto w-full max-w-6xl space-y-6">
      <div>
        <p className="text-sm font-semibold uppercase tracking-wide text-emami-green">
          Sales insights
        </p>
        <h1 className="mt-1 text-3xl font-bold tracking-tight text-emami-ink">
          Sales
        </h1>
        <p className="mt-2 text-slate-600">
          Explore cleaned sales records and filter the results.
        </p>
      </div>

      <FilterBar
        filters={searchState.filters}
        brands={brands}
        onChange={updateFilters}
        onClear={clearFilters}
      />

      <div aria-live="polite" className="text-sm font-semibold text-slate-700">
        {rowCount}
      </div>

      <DataTable
        status={status}
        sales={sales?.items ?? []}
        onRetry={retry}
        onClearFilters={clearFilters}
      />

      {(status === "success" || status === "empty") && (
        <Pagination
          page={searchState.page}
          pageSize={PAGE_SIZE}
          total={total}
          onPageChange={updatePage}
        />
      )}
    </section>
  );
}
