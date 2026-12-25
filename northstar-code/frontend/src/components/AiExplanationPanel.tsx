// * Purpose: show the model's suggestion beside the stock evidence.
import { useExplanation } from "../hooks/useExplanation";
import type { InvestigationResponse } from "../types/orders";

export function AiExplanationPanel({
  line,
}: {
  line: InvestigationResponse | null;
}) {
  const { answer, loading, error, explain } = useExplanation(
    line?.order_id ?? null,
    line?.line_no ?? null,
  );

  return (
    <section
      className="rounded-2xl border border-teal-300 dark:border-teal-800 bg-white dark:bg-slate-900 p-6"
      aria-label="AI explanation"
      aria-busy={loading}
    >
      <p className="text-sm font-semibold uppercase tracking-wider text-teal-700 dark:text-teal-300">
        AI assistance{line ? ` · ${line.order_id} / ${line.line_no}` : ""}
      </p>
      <h2 className="mt-2 text-2xl font-semibold text-slate-900 dark:text-white">
        Suggested next steps
      </h2>
      {!line && (
        <p className="mt-3 text-sm text-slate-600 dark:text-slate-400">
          Choose View evidence on an order line first.
        </p>
      )}
      {/* * Added in 06.02: the button asks the backend; the table and evidence stay as they are. */}
      <button
        type="button"
        onClick={explain}
        disabled={!line || loading}
        className="mt-4 rounded-lg bg-teal-700 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal-500"
      >
        {loading ? "Thinking…" : "Explain next steps"}
      </button>
      <div aria-live="polite">
        {error && (
          <p
            role="alert"
            className="mt-4 text-sm text-rose-700 dark:text-rose-200"
          >
            {error}
          </p>
        )}
        {answer && (
          <>
            <p className="mt-5 text-sm leading-7 text-slate-800 dark:text-slate-200">
              {answer.explanation.summary}
            </p>
            <ol className="mt-3 list-decimal space-y-2 pl-5 text-sm leading-7 text-slate-800 dark:text-slate-200">
              {answer.explanation.next_steps.map((step, index) => (
                <li key={index}>{step}</li>
              ))}
            </ol>

            {/* * Changed in 06.06: each source with its distance; open it to read the text. */}
            <div className="mt-5 space-y-2">
              {answer.sources.map((source) => (
                <details
                  key={source.source}
                  className="rounded-lg bg-slate-100 dark:bg-slate-800 px-3 py-2 text-xs"
                >
                  <summary className="cursor-pointer font-medium text-slate-800 dark:text-slate-200">
                    {source.source} · distance {source.distance.toFixed(3)}
                  </summary>
                  <p className="mt-2 leading-5 text-slate-600 dark:text-slate-400">
                    {source.content}
                  </p>
                </details>
              ))}
            </div>
            <p className="mt-3 text-xs text-slate-600 dark:text-slate-400">
              Model: {answer.model}
            </p>
          </>
        )}
      </div>
      <p className="mt-5 text-xs leading-5 text-slate-600 dark:text-slate-400">
        AI suggestion. Check it against the procedure before acting. It doesn't
        reserve stock or move anything.
      </p>
    </section>
  );
}
