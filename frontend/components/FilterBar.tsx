"use client";

import { useState } from "react";

import { CHANNELS, REGIONS, type SalesFilters } from "@/lib/sales-search";

import { DebouncedDateInput } from "./DebouncedDateInput";

type FilterBarProps = {
  filters: SalesFilters;
  brands: string[];
  includeReturn?: boolean;
  onChange: (filters: Partial<SalesFilters>) => void;
  onClear: () => void;
};

export function FilterBar({
  filters,
  brands,
  includeReturn = true,
  onChange,
  onClear,
}: FilterBarProps) {
  const [dateResetKey, setDateResetKey] = useState(0);

  return (
    <section
      aria-label="Sales filters"
      className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm md:p-5"
    >
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <label className="text-sm font-medium text-slate-700">
          Region
          <select
            className="mt-1 block min-h-11 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm"
            value={filters.region ?? ""}
            onChange={(event) =>
              onChange({
                region:
                  REGIONS.find((region) => region === event.target.value) ||
                  undefined,
              })
            }
          >
            <option value="">All regions</option>
            {REGIONS.map((region) => (
              <option key={region} value={region}>
                {region}
              </option>
            ))}
          </select>
        </label>

        <label className="text-sm font-medium text-slate-700">
          Brand
          <select
            className="mt-1 block min-h-11 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm"
            value={filters.brand ?? ""}
            onChange={(event) =>
              onChange({ brand: event.target.value || undefined })
            }
          >
            <option value="">All brands</option>
            {brands.map((brand) => (
              <option key={brand} value={brand}>
                {brand}
              </option>
            ))}
          </select>
        </label>

        <label className="text-sm font-medium text-slate-700">
          Channel
          <select
            className="mt-1 block min-h-11 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm"
            value={filters.channel ?? ""}
            onChange={(event) =>
              onChange({
                channel:
                  CHANNELS.find((channel) => channel === event.target.value) ||
                  undefined,
              })
            }
          >
            <option value="">All channels</option>
            {CHANNELS.map((channel) => (
              <option key={channel} value={channel}>
                {channel}
              </option>
            ))}
          </select>
        </label>

        {includeReturn && (
          <label className="text-sm font-medium text-slate-700">
            Return
            <select
              className="mt-1 block min-h-11 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm"
              value={
                filters.is_return === undefined ? "" : String(filters.is_return)
              }
              onChange={(event) =>
                onChange({
                  is_return:
                    event.target.value === ""
                      ? undefined
                      : event.target.value === "true",
                })
              }
            >
              <option value="">All sales</option>
              <option value="false">No returns</option>
              <option value="true">Returns only</option>
            </select>
          </label>
        )}

        <DebouncedDateInput
          key={`from-${dateResetKey}-${filters.date_from ?? ""}`}
          label="Date from"
          value={filters.date_from ?? ""}
          onChange={(date_from) => onChange({ date_from })}
        />
        <DebouncedDateInput
          key={`to-${dateResetKey}-${filters.date_to ?? ""}`}
          label="Date to"
          value={filters.date_to ?? ""}
          onChange={(date_to) => onChange({ date_to })}
        />
      </div>

      <div className="mt-4 flex justify-end">
        <button
          type="button"
          onClick={() => {
            setDateResetKey((key) => key + 1);
            onClear();
          }}
          className="min-h-11 rounded-md px-3 text-sm font-semibold text-emami-green underline-offset-4 hover:underline"
        >
          Clear filters
        </button>
      </div>
    </section>
  );
}
