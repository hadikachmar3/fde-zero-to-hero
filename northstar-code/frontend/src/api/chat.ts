// Purpose: send one message and the recent history to FastAPI. API keys stay on the backend.
// * Added in 06.09.
import type { ChatMessage, ChatResponse } from "../types/chat";

export async function sendChat(
  orderId: string, lineNo: number, question: string, history: ChatMessage[], signal: AbortSignal,
): Promise<ChatResponse> {
  const response = await fetch(`/api/v1/orders/${encodeURIComponent(orderId)}/lines/${lineNo}/chat`, {
    method: "POST", signal, headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, history }),
  });
  if (!response.ok) throw new Error(response.status === 503
    ? "Chat is unavailable. Check the API, the database and the model."
    : `Cannot answer this message (HTTP ${response.status}).`);
  return response.json();
}
