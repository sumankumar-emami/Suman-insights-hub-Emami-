import type { components, paths } from "./api-schema";
import type { SalesFilters } from "./sales-search";

export type SaleItem = components["schemas"]["SaleItem"];
export type PaginatedSales = components["schemas"]["PaginatedSales"];

type SalesQuery = NonNullable<paths["/sales"]["get"]["parameters"]["query"]>;
type BrandList =
  paths["/brands"]["get"]["responses"][200]["content"]["application/json"];

const API_BASE_URL = (
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000"
).replace(/\/+$/, "");

async function getJson<Response>(
  url: URL,
  signal?: AbortSignal,
): Promise<Response> {
  const response = await fetch(url, {
    headers: { Accept: "application/json" },
    cache: "no-store",
    signal,
  });

  if (!response.ok) {
    throw new Error(`The sales API returned ${response.status}.`);
  }

  return (await response.json()) as Response;
}

export async function fetchSales(
  filters: SalesFilters,
  page: number,
  signal?: AbortSignal,
): Promise<PaginatedSales> {
  const query: SalesQuery = { page, page_size: 50 };
  if (filters.region) query.region = filters.region;
  if (filters.brand) query.brand = filters.brand;
  if (filters.channel) query.channel = filters.channel;
  if (filters.date_from) query.date_from = filters.date_from;
  if (filters.date_to) query.date_to = filters.date_to;
  if (filters.is_return !== undefined) query.is_return = filters.is_return;

  const url = new URL("/sales", `${API_BASE_URL}/`);
  if (query.region) url.searchParams.set("region", query.region);
  if (query.brand) url.searchParams.set("brand", query.brand);
  if (query.channel) url.searchParams.set("channel", query.channel);
  if (query.date_from) url.searchParams.set("date_from", query.date_from);
  if (query.date_to) url.searchParams.set("date_to", query.date_to);
  if (query.is_return !== undefined) {
    url.searchParams.set("is_return", String(query.is_return));
  }
  url.searchParams.set("page", String(query.page ?? page));
  url.searchParams.set("page_size", String(query.page_size ?? 50));

  return getJson<PaginatedSales>(url, signal);
}

export function fetchBrands(signal?: AbortSignal): Promise<BrandList> {
  return getJson<BrandList>(new URL("/brands", `${API_BASE_URL}/`), signal);
}
