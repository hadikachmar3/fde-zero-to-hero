// Purpose: display the current page and report which row the employee selects.
// Local type and component: the API provides the numbers and the badge displays its finding.
import type { InvestigationResponse } from "../types/orders";
import { FindingBadge } from "./FindingBadge";

interface Props {
  items: InvestigationResponse[];
  selected: InvestigationResponse | null;
  onSelect: (line: InvestigationResponse) => void;
}

export function OrderLinesTable({ items, selected, onSelect }: Props) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <caption className="sr-only">Open order lines and their stock findings</caption>
        <thead className="bg-slate-100 dark:bg-slate-800/70 text-slate-700 dark:text-slate-300">
          <tr>{["Order / line", "SKU", "Warehouse", "Requested", "Available", "Short", "Finding", "Action"].map((label) => <th scope="col" key={label} className="px-4 py-4 font-medium">{label}</th>)}</tr>
        </thead>
        <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
          {items.map((line) => {
            const active = selected?.order_id === line.order_id && selected?.line_no === line.line_no;
            return (
              <tr key={`${line.order_id}/${line.line_no}`} className={active ? "bg-sky-400/10" : "hover:bg-slate-100 dark:hover:bg-slate-800/40"}>
                <th scope="row" className="whitespace-nowrap px-4 py-5 font-semibold text-slate-900 dark:text-white">{line.order_id} / {line.line_no}</th>
                <td className="px-4 py-5 font-mono">{line.sku}</td>
                <td className="px-4 py-5">{line.warehouse_id}</td>
                <td className="px-4 py-5 tabular-nums">{line.requested_qty}</td>
                {/* * Show unknown evidence as Unknown. A real zero remains 0. */}
                <td className="px-4 py-5 tabular-nums">{line.available_qty ?? "Unknown"}</td>
                <td className="px-4 py-5 tabular-nums">{line.shortage_qty ?? "Unknown"}</td>
                <td className="px-4 py-5"><FindingBadge state={line.state} /></td>
                <td className="px-4 py-5"><button type="button" aria-pressed={active} aria-label={`View evidence for order ${line.order_id}, line ${line.line_no}`} onClick={() => onSelect(line)} className="whitespace-nowrap rounded-lg border border-sky-400/40 px-3 py-2 font-medium text-sky-800 dark:text-sky-200 hover:bg-sky-400/10 focus-visible:outline-2 focus-visible:outline-sky-600 dark:focus-visible:outline-sky-300">View evidence</button></td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
