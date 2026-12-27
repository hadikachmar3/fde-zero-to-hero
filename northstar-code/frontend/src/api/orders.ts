// Purpose: request order data from our FastAPI backend and report HTTP failures.
// Local TypeScript types describe the responses; Pydantic validates them on the API.
import type { InvestigationResponse, OrderLineListResponse } from "../types/orders";
import { callApi } from "./client";

// Browser built-ins: fetch sends HTTP; AbortSignal lets the hook cancel an old request.
// Browser built-ins: fetch sends HTTP; AbortSignal lets the hook cancel an old request.
async function readJson(url: string, signal: AbortSignal) {
  // * Added in 03.01: send the request, check its status, then read the JSON.
  const response = await callApi(url, { signal });
  if (!response.ok) throw new Error(`Request failed (HTTP ${response.status}).`);
  return response.json();
}


export function listOpenLines(limit: number, offset: number, signal: AbortSignal): Promise<OrderLineListResponse> {
  // * Added in 03.01: ask the list endpoint for one page. Vite forwards /api to Python.
  return readJson(`/api/v1/order-lines?limit=${limit}&offset=${offset}`, signal);
}

export function getInvestigation(orderId: string, lineNo: number, signal: AbortSignal): Promise<InvestigationResponse> {
  // * Added in 03.01: View evidence reuses the detail endpoint from 02.10.
  return readJson(`/api/v1/orders/${encodeURIComponent(orderId)}/lines/${lineNo}/investigation`, signal);
}
