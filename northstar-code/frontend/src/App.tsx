// Purpose: arrange the prepared dashboard and connect user actions to the hook.
// Local hook: owns API calls and loading state; components below only display their inputs.
import { useOrdersDashboard } from "./hooks/useOrdersDashboard";
// Local UI components: display list findings and the selected line's evidence.
import { OrderLinesTable } from "./components/OrderLinesTable";
import { EvidencePanel } from "./components/EvidencePanel";
// Local presentation control: switch appearance; not part of the API walkthrough.
import { ThemeSelector } from "./components/ThemeSelector";
import { AiExplanationPanel } from "./components/AiExplanationPanel";
import { ChatPanel } from "./components/ChatPanel";

export default function App() {
  // * Added in 03.01: get the list response and selected-line evidence from our hook.
  const dashboard = useOrdersDashboard();
  const { page, offset, pageSize, loading, error } = dashboard;
  const first = page && page.items.length > 0 ? offset + 1 : 0;
  const last = page && page.items.length > 0 ? offset + page.items.length : 0;
  const buttonStyle = "rounded-lg border border-slate-300 dark:border-slate-600 px-4 py-2 text-sm font-medium hover:bg-slate-100 dark:hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-40 focus-visible:outline-2 focus-visible:outline-sky-600 dark:focus-visible:outline-sky-300";

  // Tailwind: base colors are light; dark: utilities apply the selected dark appearance.
  // Grid stacks on small screens, then places evidence beside the table on wide screens.
  return (
    // * Added in 03.01: render the order dashboard in place of the environment-check screen.
    <main className="min-h-screen bg-slate-50 dark:bg-slate-950 px-5 py-10 text-slate-800 dark:text-slate-200 sm:px-10">
      <div className="mx-auto max-w-7xl">
        <header className="flex flex-wrap items-start justify-between gap-5">
          <div><p className="text-sm font-semibold uppercase tracking-widest text-sky-700 dark:text-sky-300">Northstar · 03.01</p><h1 className="mt-3 text-3xl font-bold tracking-tight text-slate-900 dark:text-white sm:text-4xl">Operations dashboard</h1><p className="mt-3 max-w-2xl text-slate-600 dark:text-slate-400">Check open order lines. Select a line to see the stock facts behind its finding.</p></div>
          <div className="flex flex-wrap items-center gap-4">
            <ThemeSelector />
            <button type="button" onClick={dashboard.refresh} disabled={loading} className={buttonStyle}>Refresh list</button>
          </div>
        </header>
        <div className="mt-7 rounded-xl border border-sky-400/20 bg-sky-400/5 px-5 py-3 text-sm text-sky-900 dark:text-sky-100">Teaching dataset · {page ? <span>Evaluated at {page.evaluated_at.replace("T", " ").replace("Z", " UTC")}</span> : <span>Waiting for the API evaluation time.</span>}</div>
        <div className="mt-7 grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_340px]">
          <section className="min-w-0 overflow-hidden rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900" aria-label="Open order lines" aria-busy={loading}>
            <div className="border-b border-slate-200 dark:border-slate-700 px-6 py-5"><h2 className="text-xl font-semibold text-slate-900 dark:text-white">Open order lines</h2><p className="mt-1 text-sm text-slate-600 dark:text-slate-400">{page ? `${page.total} open lines · ${pageSize} per page` : "Read-only warehouse check"}</p></div>
            {/* * Added in 03.01: pass Python's returned page.items to the table. */}
            <div aria-live="polite">
              {loading ? <p className="p-6 text-slate-700 dark:text-slate-300">Loading open lines…</p>
                : error ? <div role="alert" className="p-6"><p className="text-rose-700 dark:text-rose-200">{error}</p><p className="mt-2 text-sm text-slate-600 dark:text-slate-400">Check the API and database, then choose Refresh list.</p></div>
                : page?.items.length === 0 ? <p className="p-6 text-slate-700 dark:text-slate-300">No open lines on this page.</p>
                : page && <OrderLinesTable items={page.items} selected={dashboard.selected} onSelect={dashboard.select} />}
            </div>
            <footer className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 dark:border-slate-700 px-6 py-4">
              <p className="text-sm text-slate-600 dark:text-slate-400">{page ? `${first}–${last} of ${page.total} open lines` : "List not loaded"}</p>
              <div className="flex gap-2"><button type="button" disabled={loading || offset === 0 || !!error} onClick={dashboard.previous} className={buttonStyle}>Previous</button><button type="button" disabled={loading || !page || offset + pageSize >= page.total || !!error} onClick={dashboard.next} className={buttonStyle}>Next</button></div>
            </footer>
          </section>
          <div className="space-y-6">
            <EvidencePanel line={dashboard.detail} loading={dashboard.detailLoading} error={dashboard.detailError} />
            {/* * Added in 06.02: a new selection mounts a fresh panel, so the old answer disappears. */}
            <AiExplanationPanel
              key={dashboard.detail ? `${dashboard.detail.order_id}/${dashboard.detail.line_no}` : "none"}
              line={dashboard.detailLoading ? null : dashboard.detail}
            />
          {/* * Added in 06.09: a new line starts a new chat, so histories never mix. */}
            <ChatPanel
              key={`chat-${dashboard.detail ? `${dashboard.detail.order_id}/${dashboard.detail.line_no}` : "none"}`}
              line={dashboard.detailLoading ? null : dashboard.detail}
            />

          </div>

          </div>
        <p className="mt-6 text-sm text-slate-600 dark:text-slate-400">SKU = product code · Unknown means the evidence does not support a quantity · Stock age limit: 30 minutes in this course scenario</p>
      </div>
    </main>
  );
}
