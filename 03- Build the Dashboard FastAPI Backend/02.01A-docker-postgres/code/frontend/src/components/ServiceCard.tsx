// Display one service's name and connection state using the props it receives.
// The page can reuse this component for the frontend, API, and database.
// Local TypeScript interface: ServiceCheck describes the data the hook and card share; import type
// adds no runtime value.
import type { ServiceCheck } from "../types/environment";

interface ServiceCardProps {
  number: string;
  name: string;
  detail: string;
  check: ServiceCheck;
}

export default function ServiceCard({
  number,
  name,
  detail,
  check,
}: ServiceCardProps) {
  // Use complete class names so Tailwind can find each state's color.
  const appearance = {
    checking: { label: "Checking", color: "text-slate-500" },
    healthy: { label: "Ready", color: "text-emerald-700" },
    unavailable: { label: "Unavailable", color: "text-red-700" },
  }[check.state];
  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-6">
      <div className="flex items-center justify-between gap-3">
        <span className="grid size-9 place-items-center rounded-lg bg-blue-50 font-bold text-blue-800">
          {number}
        </span>
        <span
          className={`inline-flex items-center gap-2 text-xs font-bold ${appearance.color}`}
        >
          <span aria-hidden="true" className="size-2 rounded-full bg-current" />
          {appearance.label}
        </span>
      </div>
      <h2 className="mt-6 mb-2 text-xl font-bold">{name}</h2>
      <p className="mb-5 text-sm text-slate-500">{detail}</p>
      <p className="text-sm leading-relaxed text-slate-600">
        {check.description}
      </p>
    </article>
  );
}
