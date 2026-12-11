import type { components } from "./api-schema";

export type Region = components["schemas"]["RegionEnum"];
export type Channel = components["schemas"]["ChannelEnum"];

export type SalesFilters = {
  region?: Region;
  brand?: string;
  channel?: Channel;
  date_from?: string;
  date_to?: string;
  is_return?: boolean;
};

export type SalesSearchState = {
  filters: SalesFilters;
  page: number;
};

export const REGIONS: readonly Region[] = ["North", "South", "East", "West"];
export const CHANNELS: readonly Channel[] = [
  "Chemist",
  "General Trade",
  "Modern Trade",
];
export const BRANDS: readonly string[] = [
  "BoroPlus",
  "Dermicool",
  "Fair and Handsome",
  "He",
  "Kesh King",
  "Mentho Plus",
  "Navratna",
  "Zandu",
];

export function readSalesSearch(search: string): SalesSearchState {
  const params = new URLSearchParams(
    search.startsWith("?") ? search.slice(1) : search,
  );
  const rawRegion = params.get("region");
  const rawChannel = params.get("channel");
  const rawReturn = params.get("is_return");
  const requestedPage = Number.parseInt(params.get("page") ?? "1", 10);

  return {
    filters: {
      region: REGIONS.find((region) => region === rawRegion),
      brand: params.get("brand") || undefined,
      channel: CHANNELS.find((channel) => channel === rawChannel),
      date_from: params.get("date_from") || undefined,
      date_to: params.get("date_to") || undefined,
      is_return:
        rawReturn === "true" ? true : rawReturn === "false" ? false : undefined,
    },
    page:
      Number.isSafeInteger(requestedPage) && requestedPage > 0
        ? requestedPage
        : 1,
  };
}

export function buildSalesSearch(state: SalesSearchState): string {
  const params = new URLSearchParams();
  const { filters } = state;

  if (filters.region) params.set("region", filters.region);
  if (filters.brand) params.set("brand", filters.brand);
  if (filters.channel) params.set("channel", filters.channel);
  if (filters.date_from) params.set("date_from", filters.date_from);
  if (filters.date_to) params.set("date_to", filters.date_to);
  if (filters.is_return !== undefined) {
    params.set("is_return", String(filters.is_return));
  }
  params.set("page", String(state.page));

  return params.toString();
}
