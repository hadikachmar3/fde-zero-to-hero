// Purpose: call the connection-check endpoint and return the two card results.
// The API's contract uses 200 for connected and 503 when its database is unavailable.
export interface EnvironmentChecks {
  api: boolean;
  database: boolean;
}

export async function checkEnvironment(signal: AbortSignal): Promise<EnvironmentChecks> {
  try {
    // Browser fetch sends HTTP; the hook's signal cancels an outdated request.
    const response = await fetch("/api/health", { signal });
    return {
      api: response.status === 200 || response.status === 503,
      database: response.status === 200,
    };
  } catch {
    return { api: false, database: false };
  }
}
