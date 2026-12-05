// Purpose: display the selected line's source evidence and Python's finding.
// Local API type and badge: share the list/detail contract and its state labels.
import type { InvestigationResponse } from "../types/orders";
import { FindingBadge } from "./FindingBadge";

const reasons: Record<string, string> = {
  stock_missing: "No stock record matches this SKU and warehouse.",
  stock_invalid: "A stock quantity is missing or invalid, or reserved exceeds on hand.",
  stock_timestamp_missing: "The warehouse snapshot has no stock timestamp.",
  stock_timestamp_invalid: "The stock timestamp is invalid or later than the evaluation time.",
  stock_stale: "The stock snapshot is more than 30 minutes old at evaluation time.",
};

// Browser built-in: Date formats API timestamps. Keep UTC to match the teaching CSVs.
function utc(value: string | null) {
  return value ? `${new Date(value).toISOString().replace("T", " ").replace(".000Z", " UTC").replace("Z", " UTC")}` : "Unknown";
}

interface Props { line: InvestigationResponse | null; loading: boolean; error: string | null }

export function EvidencePanel({ line, loading, error }: Props) {
  return (
    <aside className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6" aria-label="Selected line evidence" aria-live="polite" aria-busy={loading}>
      <p className="text-sm font-semibold uppercase tracking-wider text-sky-700 dark:text-sky-300">Selected line</p>
      <h2 className="mt-2 text-2xl font-semibold text-slate-900 dark:text-white">Stock evidence</h2>
      {loading ? <p className="mt-6 text-slate-700 dark:text-slate-300">Loading evidence…</p>
        : error ? <p role="alert" className="mt-6 text-rose-700 dark:text-rose-200">{error}</p>
        : !line ? <p className="mt-6 text-slate-600 dark:text-slate-400">Choose View evidence on an order line to inspect its stock and timestamps.</p>
        : <>
          <p className="mt-5 text-lg font-semibold">Order {line.order_id} / line {line.line_no}</p>
          <p className="mt-1 text-slate-600 dark:text-slate-400">{line.sku} · {line.warehouse_id}</p>
          <div className="mt-4"><FindingBadge state={line.state} /></div>
          <p className="mt-4 text-sm leading-6 text-slate-700 dark:text-slate-300">{line.reason ? (reasons[line.reason] ?? "Review the source evidence with the warehouse.") : "The stock evidence passed the checks. Quantities below use this snapshot."}</p>
          <dl className="mt-5 grid grid-cols-2 gap-3">
            {([ ["Requested", line.requested_qty], ["On hand", line.on_hand], ["Reserved", line.reserved], ["Available", line.available_qty], ["Shortage", line.shortage_qty] ] as const).map(([label, value]) => <div key={label} className="rounded-xl bg-slate-100 dark:bg-slate-800 p-3"><dt className="text-sm text-slate-600 dark:text-slate-400">{label}</dt><dd className="mt-1 text-xl font-semibold text-slate-900 dark:text-white">{value ?? "Unknown"}</dd></div>)}
          </dl>
          <dl className="mt-5 space-y-3 border-t border-slate-200 dark:border-slate-700 pt-4 text-sm">
            {([ ["Order snapshot", line.order_as_of], ["Stock snapshot", line.stock_as_of], ["Evaluated at", line.evaluated_at] ] as const).map(([label, value]) => <div key={label}><dt className="text-slate-600 dark:text-slate-400">{label}</dt><dd className="mt-1 break-words text-slate-800 dark:text-slate-200">{utc(value)}</dd></div>)}
          </dl>
          <p className="mt-5 text-xs leading-5 text-slate-600 dark:text-slate-400">This view does not reserve stock or change the warehouse records. Refresh after importing a new snapshot.</p>
        </>}
    </aside>
  );
}
