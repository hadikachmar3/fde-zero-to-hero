// Lay out the environment page and pass the hook's results into ServiceCard.
// Keep network requests and request state in their dedicated files.
// Local UI component: ServiceCard renders one connection indicator from props.
import ServiceCard from "./components/ServiceCard";
// Local custom hook: useEnvironmentStatus supplies page state and its refresh action.
import { useEnvironmentStatus } from "./hooks/useEnvironmentStatus";

export default function App() {
  const { api, database, checking, refresh } =
    useEnvironmentStatus();

  // These values choose presentation; the hook owns requests and their lifecycle.
  const ready = api.state === "healthy" && database.state === "healthy";
  const title = checking
    ? "Checking the environment"
    : ready
      ? "Your environment is ready"
      : "A connection needs attention";

  return (
    <div className="min-h-screen">
      <header className="flex items-center justify-between gap-5 border-b border-slate-200 bg-white px-5 py-5 md:px-12">
        <div className="flex items-center gap-3 font-bold">
          <span className="grid size-10 place-items-center rounded-xl bg-blue-900 text-xl text-white">
            N
          </span>
          Northstar
          <span className="mx-1 hidden h-6 w-px bg-slate-200 md:block" />
          Operations workspace
        </div>
        <span className="hidden rounded-full bg-slate-100 px-3 py-2 text-xs text-slate-600 md:block">
          Local development
        </span>
      </header>
      {/* md: classes adapt the layout to wider screens; base classes work on mobile. */}
      <main className="mx-auto max-w-6xl px-5 py-10 md:px-8 md:py-14">
        <p className="mb-4 text-xs font-bold tracking-widest text-blue-800">
          CHAPTER 02 · LECTURE 01
        </p>
        <div className="mb-8 flex flex-col items-start justify-between gap-6 md:flex-row md:items-center">
          <div>
            <h1 className="mb-3 text-3xl font-bold tracking-tight md:text-4xl">
              Environment check
            </h1>
            <p className="text-base leading-relaxed text-slate-600">
              Check the connections before we build the order dashboard.
            </p>
          </div>
          <button
            type="button"
            onClick={refresh}
            disabled={checking}
            className="cursor-pointer rounded-lg bg-blue-900 px-5 py-3 font-bold whitespace-nowrap text-white hover:bg-blue-950 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-blue-500 disabled:cursor-wait disabled:opacity-60"
          >
            {checking ? "Checking…" : "Check connections"}
          </button>
        </div>
        <section
          className={`mb-6 flex items-start gap-4 rounded-2xl border p-6 ${ready && !checking ? "border-emerald-200 bg-emerald-50" : "border-blue-200 bg-blue-50"}`}
          aria-live="polite"
        >
          <span
            className={`grid size-11 shrink-0 place-items-center rounded-full text-2xl ${ready && !checking ? "bg-emerald-100 text-emerald-700" : "bg-blue-100 text-blue-800"}`}
          >
            {ready && !checking ? "✓" : "○"}
          </span>
          <div>
            <h2 className="mb-2 text-lg font-bold">{title}</h2>
            <p className="text-sm leading-relaxed text-slate-600">
              {ready && !checking
                ? "The frontend can reach the API, and the API can query PostgreSQL."
                : "Keep the backend and frontend running, and check the database container."}
            </p>
          </div>
        </section>
        {/* Reuse one presentational component for each service. */}
        <section
          className="grid grid-cols-1 gap-5 md:grid-cols-3"
          aria-label="Service connections"
          aria-live="polite"
        >
          {/* This page rendering confirms the frontend; the other cards use API checks. */}
          <ServiceCard
            number="1"
            name="React frontend"
            detail="The browser interface"
            check={{
              state: "healthy",
              description: "This page is running locally",
            }}
          />
          <ServiceCard
            number="2"
            name="FastAPI backend"
            detail="The application API"
            check={api}
          />
          <ServiceCard
            number="3"
            name="PostgreSQL"
            detail="The local application database"
            check={database}
          />
        </section>
      </main>
    </div>
  );
}
