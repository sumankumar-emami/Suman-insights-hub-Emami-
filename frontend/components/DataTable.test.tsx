import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { DataTable } from "./DataTable";
import type { SaleItem } from "@/lib/api";

const sampleSale: SaleItem = {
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
};

describe("DataTable", () => {
  it("shows loading skeleton rows", () => {
    render(
      <DataTable
        status="loading"
        sales={[]}
        onRetry={vi.fn()}
        onClearFilters={vi.fn()}
      />,
    );

    expect(screen.getByRole("status", { name: "Loading sales" })).toBeVisible();
  });

  it("offers a working retry action after an error", () => {
    const onRetry = vi.fn();

    render(
      <DataTable
        status="error"
        sales={[]}
        onRetry={onRetry}
        onClearFilters={vi.fn()}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: "Retry" }));

    expect(onRetry).toHaveBeenCalledOnce();
  });

  it("offers to clear filters when there are no matching rows", () => {
    const onClearFilters = vi.fn();

    render(
      <DataTable
        status="empty"
        sales={[]}
        onRetry={vi.fn()}
        onClearFilters={onClearFilters}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: "Clear filters" }));

    expect(screen.getByText("No sales match these filters")).toBeVisible();
    expect(onClearFilters).toHaveBeenCalledOnce();
  });

  it("renders sale values as rupees and labels table columns", () => {
    render(
      <DataTable
        status="success"
        sales={[sampleSale]}
        onRetry={vi.fn()}
        onClearFilters={vi.fn()}
      />,
    );

    expect(screen.getByRole("cell", { name: "₹1,234.50" })).toBeVisible();
    expect(screen.getByRole("columnheader", { name: "Date" })).toHaveAttribute(
      "scope",
      "col",
    );
    expect(screen.getByText("Herbal Oil")).toBeVisible();
  });
});
