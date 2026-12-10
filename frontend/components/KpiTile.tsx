type KpiTileProps = {
  label: string;
  value: string;
  exactValue: string;
  loading: boolean;
  error?: boolean;
};

export function KpiTile({
  label,
  value,
  exactValue,
  loading,
  error = false,
}: KpiTileProps) {
  return (
    <article
      aria-busy={loading}
      className="min-h-28 rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
    >
      <h2 className="text-sm font-semibold text-slate-600">{label}</h2>
      {loading ? (
        <div
          aria-label={`Loading ${label}`}
          className="mt-4 h-8 w-32 animate-pulse rounded bg-slate-200"
          role="status"
        />
      ) : error ? (
        <p role="status" className="mt-3 text-lg font-semibold text-slate-500">
          Unavailable
        </p>
      ) : (
        <p className="mt-3 text-2xl font-bold tabular-nums text-emami-ink">
          <span
            aria-label={`${label}, exact value ${exactValue}`}
            title={exactValue}
          >
            {value}
          </span>
        </p>
      )}
    </article>
  );
}
