import type { AiExplanationResponse } from "../types/explanation";
import { callApi } from "./client";

export async function explainLine(orderId: string, lineNo: number, signal: AbortSignal): Promise<AiExplanationResponse> {
  // * Added in 06.02: POST asks for a new answer. No stock is changed.
  const response = await callApi(`/api/v1/orders/${encodeURIComponent(orderId)}/lines/${lineNo}/explanation`, {
    method: "POST",
    signal,
  });
  if (!response.ok) {
        throw new Error(response.status === 503
      ? "AI is unavailable. Check the model and the API, then try again."
      // * Added in 06.04: the backend's message for an answer in the wrong format.
      : response.status === 502
        ? "AI returned an invalid answer. Try again."
        : `Cannot explain this line (HTTP ${response.status}).`);

  }
  return response.json();
}
