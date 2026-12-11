"use client";

import { useState, type ReactNode } from "react";

import { formatInr } from "../warmup/formatInr";

export type DashboardChartRow = {
  label: string;
  value: number;
  code?: string;
  share?: number;
};

type DashboardChartCardProps = {
  title: string;
  rows: DashboardChartRow[];
  loading: boolean;
  error: boolean;
  chart: ReactNode;
  showCode?: boolean;
  showShare?: boolean;
};

export function DashboardChartCard({
  title,
  rows,
  loading,
  error,
  chart,
  showCode = false,
  showShare = false,
}: DashboardChartCardProps) {
  const [tableVisible, setTableVisible] = useState(false);
  const columnCount = 2 + Number(showCode) + Number(showShare);

  return (
    <section className="min-w-0 rounded-xl border border-slate-200 bg-white p-4 shadow-sm md:p-5">
      <div className="mb-3 flex min-h-14 items-start justify-between gap-3">
        <h2 className="text-base font-semibold leading-6 text-emami-ink">
          {title}
        </h2>
        <button
          type="button"
          aria-pressed={tableVisible}
          onClick={() => setTableVisible((visible) => !visible)}
          className="shrink-0 rounded-md px-2 py-1 text-sm font-semibold text-emami-green underline-offset-4 hover:underline"
        >
          {tableVisible ? "View chart" : "View as table"}
        </button>
      </div>

      <div
        aria-busy={loading}
        className="min-h-[320px]"
        data-testid="dashboard-chart-content"
      >
        {loading ? (
          <div
            role="status"
            aria-label={`Loading ${title}`}
            className="space-y-4 rounded-lg bg-slate-50 p-5"
          >
            <span className="sr-only">Loading chart data</span>
            <div className="h-5 w-2/5 animate-pulse rounded bg-slate-200" />
            <div className="h-56 animate-pulse rounded bg-slate-200" />
          </div>
        ) : error ? (
          <p role="alert" className="rounded-lg bg-rose-50 p-5 text-rose-900">
            This chart could not be loaded. Please retry.
          </p>
        ) : rows.length === 0 ? (
          tableVisible ? (
            <ChartTable
              title={title}
              rows={rows}
              columnCount={columnCount}
              showCode={showCode}
              showShare={showShare}
            />
          ) : (
            <p
              role="status"
              className="flex min-h-[280px] items-center justify-center rounded-lg bg-slate-50 p-5 text-center text-slate-600"
            >
              No chart data matches these filters.
            </p>
          )
        ) : tableVisible ? (
          <ChartTable
            title={title}
            rows={rows}
            columnCount={columnCount}
            showCode={showCode}
            showShare={showShare}
          />
        ) : (
          <div className="h-[300px] w-full">{chart}</div>
        )}
      </div>
    </section>
  );
}

function ChartTable({
  title,
  rows,
  columnCount,
  showCode,
  showShare,
}: {
  title: string;
  rows: DashboardChartRow[];
  columnCount: number;
  showCode: boolean;
  showShare: boolean;
}) {
  return (
    <div className="max-w-full overflow-x-auto">
      <table className="w-full border-collapse text-left text-sm">
        <caption className="sr-only">{title} data</caption>
        <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-600">
          <tr>
            <th scope="col" className="px-3 py-3">
              Name
            </th>
            {showCode && (
              <th scope="col" className="px-3 py-3">
                SKU code
              </th>
            )}
            <th scope="col" className="px-3 py-3 text-right">
              Net sales
            </th>
            {showShare && (
              <th scope="col" className="px-3 py-3 text-right">
                Share
              </th>
            )}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {rows.length === 0 ? (
            <tr>
              <td
                colSpan={columnCount}
                className="px-3 py-6 text-center text-slate-600"
              >
                No chart data matches these filters.
              </td>
            </tr>
          ) : (
            rows.map((row) => (
              <tr key={`${row.code ?? ""}-${row.label}`}>
                <th scope="row" className="px-3 py-3 font-medium">
                  {row.label}
                </th>
                {showCode && (
                  <td className="px-3 py-3 text-slate-600">{row.code}</td>
                )}
                <td className="whitespace-nowrap px-3 py-3 text-right tabular-nums">
                  {formatInr(row.value)}
                </td>
                {showShare && (
                  <td className="whitespace-nowrap px-3 py-3 text-right tabular-nums">
                    {row.share?.toFixed(2)}%
                  </td>
                )}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
