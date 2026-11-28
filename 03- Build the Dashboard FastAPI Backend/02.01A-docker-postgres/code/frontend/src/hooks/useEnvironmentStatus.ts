// Purpose: load the connection results and update the cards when the user refreshes.
// React: useState stores screen data; useEffect runs and cleans up the HTTP request.
import { useEffect, useState } from "react";
// Local client sends the health request; ServiceCheck describes each card's display state.
import { checkEnvironment } from "../api/environment";
import type { ServiceCheck } from "../types/environment";

interface EnvironmentStatus {
  api: ServiceCheck;
  database: ServiceCheck;
  checking: boolean;
}

const pending: ServiceCheck = { state: "checking", description: "Checking connection…" };
const initialStatus: EnvironmentStatus = { api: pending, database: pending, checking: true };

function displayCheck(available: boolean): ServiceCheck {
  return available
    ? { state: "healthy", description: "Connected and responding" }
    : { state: "unavailable", description: "Connection unavailable. Check the service and retry." };
}

export function useEnvironmentStatus() {
  const [status, setStatus] = useState<EnvironmentStatus>(initialStatus);
  const [refreshCount, setRefreshCount] = useState(0);

  useEffect(() => {
    // Browser AbortController cancels this request when the effect cleans up.
    const controller = new AbortController();
    setStatus(initialStatus);
    checkEnvironment(controller.signal).then((result) => {
      if (controller.signal.aborted) return;
      setStatus({ api: displayCheck(result.api), database: displayCheck(result.database), checking: false });
    });
    return () => controller.abort();
  }, [refreshCount]);

  // A button click changes the counter; the effect above starts a fresh check.
  return { ...status, refresh: () => setRefreshCount((count) => count + 1) };
}
