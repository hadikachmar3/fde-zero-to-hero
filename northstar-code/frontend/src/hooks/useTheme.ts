// Purpose: follow the system appearance or remember the user's Light/Dark choice.
// UI convenience for recording; this hook is outside the API lesson walkthrough.
// React: useState stores preferences, useEffect observes the OS, useLayoutEffect applies colors before paint.
import { useEffect, useLayoutEffect, useState } from "react";

export type ThemePreference = "system" | "light" | "dark";
const storageKey = "northstar-theme";

function readPreference(): ThemePreference {
  // Browser storage may be blocked; System remains a usable default in that case.
  try {
    const saved = localStorage.getItem(storageKey);
    return saved === "light" || saved === "dark" ? saved : "system";
  } catch {
    return "system";
  }
}

export function useTheme() {
  const [preference, setPreference] = useState<ThemePreference>(readPreference);
  // Browser matchMedia reads the operating system's appearance preference.
  const [systemDark, setSystemDark] = useState(() => window.matchMedia("(prefers-color-scheme: dark)").matches);

  useEffect(() => {
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    const update = () => setSystemDark(media.matches);
    update();
    media.addEventListener("change", update);
    return () => media.removeEventListener("change", update);
  }, []);

  useLayoutEffect(() => {
    const dark = preference === "dark" || (preference === "system" && systemDark);
    document.documentElement.classList.toggle("dark", dark);
    document.documentElement.style.colorScheme = dark ? "dark" : "light";
    try {
      // Removing an override restores automatic system appearance on future visits.
      if (preference === "system") localStorage.removeItem(storageKey);
      else localStorage.setItem(storageKey, preference);
    } catch {
      // Keep the current choice for this visit if the browser blocks persistence.
    }
  }, [preference, systemDark]);

  return { preference, setPreference };
}
