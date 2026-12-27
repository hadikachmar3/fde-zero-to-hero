// Purpose: send one message and the conversation id to FastAPI, and load a saved chat. API keys stay on the backend.
// * Added in 06.09.
import type { ChatResponse, ConversationResponse } from "../types/chat";
import { callApi } from "./client";

export async function sendChat(
  orderId: string, lineNo: number, question: string, conversationId: string | null, signal: AbortSignal,
): Promise<ChatResponse> {
  const response = await callApi(`/api/v1/orders/${encodeURIComponent(orderId)}/lines/${lineNo}/chat`, {
    method: "POST", signal, headers: { "Content-Type": "application/json" },
    // * Changed in 06.11: only the id. Python reads the history itself.
    body: JSON.stringify({ question, conversation_id: conversationId }),
  });
  if (response.status === 404) throw new Error("This conversation no longer exists. Click New chat.");
  if (!response.ok) throw new Error(response.status === 503
    ? "Chat is unavailable. Check the API, the database and the model."
    : `Cannot answer this message (HTTP ${response.status}).`);
  return response.json();
}


// * Added in 06.11: the newest saved conversation about this line.
export async function loadChat(orderId: string, lineNo: number, signal: AbortSignal): Promise<ConversationResponse> {
  const response = await callApi(`/api/v1/orders/${encodeURIComponent(orderId)}/lines/${lineNo}/chat`, { signal });
  if (!response.ok) throw new Error(`Cannot load the saved chat (HTTP ${response.status}).`);
  return response.json();
}
