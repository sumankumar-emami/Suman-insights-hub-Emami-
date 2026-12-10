"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { formatInrCompact } from "@/lib/dashboard-format";
import { BRANDS } from "@/lib/sales-search";
import { formatInr } from "../warmup/formatInr";

import {
  DashboardChartCard,
  type DashboardChartRow,
} from "./DashboardChartCard";

const palette = [
  "#0072B2",
  "#E69F00",
  "#009E73",
  "#D55E00",
  "#CC79A7",
  "#56B4E9",
  "#F0E442",
  "#333333",
];

type ChartProps = {
  rows: DashboardChartRow[];
  loading: boolean;
  error: boolean;
};

function CurrencyTooltip({ value }: { value: number }) {
  return <span>{formatInr(value)}</span>;
}

export function MonthlyTrendChart({ rows, loading, error }: ChartProps) {
  return (
    <DashboardChartCard
      title="How has net sales changed month by month?"
      rows={rows}
      loading={loading}
      error={error}
      chart={
        <div
          role="img"
          aria-label="Monthly net sales line chart, values are in Indian rupees"
          className="h-full w-full"
        >
          <ResponsiveContainer width="100%" height="100%">
            <LineChart
              data={rows}
              accessibilityLayer
              margin={{ top: 10, right: 18, bottom: 20, left: 18 }}
            >
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="label"
                interval="preserveStartEnd"
                tick={{ fontSize: 11 }}
                label={{
                  value: "Month",
                  position: "insideBottom",
                  offset: -12,
                }}
              />
              <YAxis
                width={88}
                tickFormatter={formatInrCompact}
                tick={{ fontSize: 10 }}
                label={{
                  value: "Net sales (₹)",
                  angle: -90,
                  position: "insideLeft",
                }}
              />
              <Tooltip
                formatter={(value) => [
                  <CurrencyTooltip key="value" value={Number(value)} />,
                  "Net sales",
                ]}
              />
              <Line
                type="monotone"
                dataKey="value"
                name="Net sales"
                stroke="#0072B2"
                strokeWidth={3}
                dot={{ r: 3 }}
                activeDot={{ r: 5 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      }
    />
  );
}

export function RegionSalesChart({ rows, loading, error }: ChartProps) {
  const colorByRegion: Record<string, string> = {
    North: palette[0],
    South: palette[1],
    East: palette[2],
    West: palette[3],
  };

  return (
    <DashboardChartCard
      title="Which regions generated the most net sales?"
      rows={rows}
      loading={loading}
      error={error}
      chart={
        <div
          role="img"
          aria-label="Net sales by region bar chart, values are in Indian rupees"
          className="h-full w-full"
        >
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={rows}
              accessibilityLayer
              margin={{ top: 12, right: 16, bottom: 25, left: 15 }}
            >
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis
                dataKey="label"
                tick={{ fontSize: 11 }}
                label={{
                  value: "Region",
                  position: "insideBottom",
                  offset: -15,
                }}
              />
              <YAxis
                width={88}
                tickFormatter={formatInrCompact}
                tick={{ fontSize: 10 }}
                label={{
                  value: "Net sales (₹)",
                  angle: -90,
                  position: "insideLeft",
                }}
              />
              <Tooltip
                formatter={(value) => [
                  <CurrencyTooltip key="value" value={Number(value)} />,
                  "Net sales",
                ]}
              />
              <Bar dataKey="value" name="Net sales" radius={[4, 4, 0, 0]}>
                {rows.map((row) => (
                  <Cell
                    key={row.label}
                    fill={colorByRegion[row.label] ?? palette[0]}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      }
    />
  );
}

export function TopSkuChart({ rows, loading, error }: ChartProps) {
  return (
    <DashboardChartCard
      title="Which 10 SKUs generated the most net sales?"
      rows={rows}
      loading={loading}
      error={error}
      showCode
      chart={
        <div
          role="img"
          aria-label="Top ten SKUs horizontal bar chart, values are in Indian rupees"
          className="h-full w-full"
        >
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={rows}
              layout="vertical"
              accessibilityLayer
              margin={{ top: 6, right: 18, bottom: 20, left: 8 }}
            >
              <CartesianGrid strokeDasharray="3 3" horizontal={false} />
              <XAxis
                type="number"
                tickFormatter={formatInrCompact}
                tick={{ fontSize: 10 }}
                label={{
                  value: "Net sales (₹)",
                  position: "insideBottom",
                  offset: -12,
                }}
              />
              <YAxis
                type="category"
                dataKey="label"
                width={158}
                tick={{ fontSize: 10 }}
                interval={0}
                label={{
                  value: "SKU",
                  angle: -90,
                  position: "insideLeft",
                }}
              />
              <Tooltip
                formatter={(value) => [
                  <CurrencyTooltip key="value" value={Number(value)} />,
                  "Net sales",
                ]}
                labelFormatter={(label) => String(label)}
              />
              <Bar dataKey="value" name="Net sales" fill={palette[0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      }
    />
  );
}

export function BrandShareChart({ rows, loading, error }: ChartProps) {
  const brandColor = (brand: string) => {
    const index = BRANDS.indexOf(brand);
    return palette[index >= 0 ? index % palette.length : 0];
  };

  return (
    <DashboardChartCard
      title="How much net sales did each brand contribute?"
      rows={rows}
      loading={loading}
      error={error}
      showShare
      chart={
        <div
          role="img"
          aria-label="Brand share donut chart. The legend and data table give brand names, rupee sales, and share."
          className="h-full w-full"
        >
          <ResponsiveContainer width="100%" height="100%">
            <PieChart accessibilityLayer>
              <Pie
                data={rows}
                dataKey="value"
                nameKey="label"
                innerRadius={62}
                outerRadius={100}
                paddingAngle={2}
                stroke="#ffffff"
                strokeWidth={2}
              >
                {rows.map((row) => (
                  <Cell key={row.label} fill={brandColor(row.label)} />
                ))}
              </Pie>
              <Tooltip
                formatter={(value, name, item) => [
                  `${formatInr(Number(value))} (${Number(item.payload.share).toFixed(2)}%)`,
                  String(name),
                ]}
              />
              <Legend verticalAlign="bottom" height={48} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      }
    />
  );
}
