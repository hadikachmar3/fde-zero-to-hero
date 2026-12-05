// Purpose: show the finding returned by Python using a readable label and color.
// Local API type: restrict the component's input to the three supported states.
import type { InvestigationResponse } from "../types/orders";

const labels = { shortage: "Shortage", covered: "Covered", needs_review: "Needs review" };
// Explicit Tailwind classes let Tailwind discover each state color during the build.
const colors = {
  shortage: "border-amber-400/40 bg-amber-400/10 text-amber-800 dark:text-amber-200",
  covered: "border-emerald-400/40 bg-emerald-400/10 text-emerald-800 dark:text-emerald-200",
  needs_review: "border-violet-400/40 bg-violet-400/10 text-violet-800 dark:text-violet-200",
};

export function FindingBadge({ state }: { state: InvestigationResponse["state"] }) {
  return <span className={`inline-flex whitespace-nowrap rounded-full border px-3 py-1 text-sm font-semibold ${colors[state]}`}>{labels[state]}</span>;
}
