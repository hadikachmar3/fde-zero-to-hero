// Purpose: keep the turns and the request state together; send only the recent history.
// * Added in 06.09.
import { useEffect, useRef, useState } from "react";
import { sendChat } from "../api/chat";
import type { ChatMessage, ChatTurn } from "../types/chat";

interface ChatState {
  turns: ChatTurn[];
  pending: string | null;
  loading: boolean;
  error: string | null;
}
export function useChat(orderId: string | null, lineNo: number | null) {
  const [state, setState] = useState<ChatState>({ turns: [], pending: null, loading: false, error: null });
  const controller = useRef<AbortController | null>(null);
  useEffect(() => () => controller.current?.abort(), []);

  async function send(question: string): Promise<boolean> {
    if (!orderId || lineNo === null || state.loading) return false;
    // * The last 4 turns become 8 messages: whole exchanges, never half of one (T19).
    const history: ChatMessage[] = state.turns.slice(-4).flatMap(({ question, reply }) => [
      { role: "user" as const, content: question },
      { role: "assistant" as const,
        content: [reply.answer.summary, ...reply.answer.next_steps].join("\n").slice(0, 2000) },
    ]);
    controller.current?.abort();
    const request = new AbortController();
    controller.current = request;
    setState((current) => ({ ...current, loading: true, pending: question, error: null }));
    try {
      const reply = await sendChat(orderId, lineNo, question, history, request.signal);
      if (request.signal.aborted) return false;
      setState((current) => ({ turns: [...current.turns, { question, reply }],
        loading: false, pending: null, error: null }));
      return true;
    } catch (error: unknown) {
      if (!request.signal.aborted) setState((current) => ({ ...current, loading: false, pending: null,
        error: error instanceof Error ? error.message : "Cannot send this message." }));
      return false;
    }
  }
  function reset() {
    controller.current?.abort();
    setState({ turns: [], pending: null, loading: false, error: null });
  }
  return { ...state, send, reset };
}
