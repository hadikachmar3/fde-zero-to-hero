// Purpose: let the viewer choose System, Light, or Dark without changing application data.
// Local hook: applies appearance and remembers an explicit choice. Skip this file while teaching the API.
import { useTheme } from "../hooks/useTheme";

export function ThemeSelector() {
  const { preference, setPreference } = useTheme();
  return (
    <label className="flex items-center gap-2 text-sm font-medium text-slate-600 dark:text-slate-300">
      Theme
      <span className="relative inline-flex">
        <select
          aria-label="Theme"
          value={preference}
          onChange={(event) => {
            const value = event.currentTarget.value;
            if (value === "system" || value === "light" || value === "dark") setPreference(value);
          }}
          className="appearance-none rounded-lg border border-slate-300 bg-white py-2 pl-3 pr-9 text-slate-900 focus-visible:outline-2 focus-visible:outline-sky-600 dark:border-slate-600 dark:bg-slate-900 dark:text-slate-100 dark:focus-visible:outline-sky-300"
        >
          <option value="system">System</option>
          <option value="light">Light</option>
          <option value="dark">Dark</option>
        </select>
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" className="pointer-events-none absolute right-3 top-1/2 size-4 -translate-y-1/2">
          <path d="m6 9 6 6 6-6" />
        </svg>
      </span>
    </label>
  );
}
