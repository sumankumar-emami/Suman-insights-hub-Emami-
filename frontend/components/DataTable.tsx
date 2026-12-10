"use client";

import type { SaleItem } from "@/lib/api";
import { formatInr } from "../warmup/formatInr";

export type TableStatus = "loading" | "error" | "empty" | "success";

type DataTableProps = {
  status: TableStatus;
  sales: SaleItem[];
  onRetry: () => void;
  onClearFilters: () => void;
};

const columnNames = [
  "Date",
  "Distributor",
  "SKU",
  "Brand",
  "Channel",
  "Quantity",
  "Net value",
];

export function DataTable({
  status,
  sales,
  onRetry,
  onClearFilters,
}: DataTableProps) {
  return (
    <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
      {status === "loading" && (
        <div
          role="status"
          aria-label="Loading sales"
          className="space-y-3 p-4 md:p-5"
        >
          <span className="sr-only">Loading sales</span>
          {Array.from({ length: 5 }, (_, index) => (
            <div
              key={index}
              className="grid min-h-12 grid-cols-4 gap-3 md:grid-cols-7"
              aria-hidden="true"
            >
              {columnNames.map((column) => (
                <span
                  key={column}
                  className="my-2 block h-4 animate-pulse rounded bg-slate-200"
                />
              ))}
            </div>
          ))}
        </div>
      )}

      {status === "error" && (
        <div role="alert" className="p-8 text-center">
          <h2 className="text-lg font-semibold text-emami-ink">
            We couldn&apos;t load sales right now.
          </h2>
          <p className="mt-2 text-sm text-slate-600">
            Check that the API is running, then try again.
          </p>
          <button
            type="button"
            onClick={onRetry}
            className="mt-5 min-h-11 rounded-md bg-emami-green px-5 py-2 text-sm font-semibold text-white hover:bg-emerald-800"
          >
            Retry
          </button>
        </div>
      )}

      {status === "empty" && (
        <div role="status" className="p-8 text-center">
          <h2 className="text-lg font-semibold text-emami-ink">
            No sales match these filters
          </h2>
          <button
            type="button"
            onClick={onClearFilters}
            className="mt-4 min-h-11 rounded-md px-4 py-2 text-sm font-semibold text-emami-green underline-offset-4 hover:underline"
          >
            Clear filters
          </button>
        </div>
      )}

      {status === "success" && (
        <div
          className="max-w-full overflow-x-auto"
          role="region"
          aria-label="Scrollable sales table"
          tabIndex={0}
        >
          <table
            aria-label="Sales"
            className="w-full min-w-[820px] border-collapse text-left text-sm"
          >
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-600">
              <tr>
                {columnNames.map((column) => (
                  <th
                    key={column}
                    scope="col"
                    className="whitespace-nowrap px-4 py-3 font-semibold"
                  >
                    {column}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {sales.map((sale) => (
                <tr key={`${sale.invoice_no}-${sale.sku_code}`}>
                  <td className="whitespace-nowrap px-4 py-3">
                    {sale.invoice_date}
                  </td>
                  <td className="px-4 py-3">{sale.distributor_name}</td>
                  <td className="px-4 py-3">
                    <span className="block font-medium text-slate-800">
                      {sale.sku_code}
                    </span>
                    <span className="block text-xs text-slate-500">
                      {sale.sku_name}
                    </span>
                  </td>
                  <td className="whitespace-nowrap px-4 py-3">{sale.brand}</td>
                  <td className="whitespace-nowrap px-4 py-3">
                    {sale.channel}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3">
                    {sale.qty}
                    {sale.is_return && (
                      <span className="ml-2 rounded-full bg-amber-100 px-2 py-1 text-xs text-amber-900">
                        Return
                      </span>
                    )}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-right font-medium tabular-nums">
                    {formatInr(sale.net_value)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
