// Purpose: keep the turns and the request state together.
// * Added in 06.09.
import { useEffect, useRef, useState } from "react";
import { loadChat, sendChat } from "../api/chat";
import type { ChatTurn } from "../types/chat";


interface ChatState {
  // * Added in 06.11: null means the next message starts a new conversation.
  conversationId: string | null;
  turns: ChatTurn[];
  pending: string | null;
  loading: boolean;
  error: string | null;
}
// * Added in 06.11: one empty chat, used everywhere below.
const emptyChat: ChatState = { conversationId: null, turns: [], pending: null, loading: false, error: null };

export function useChat(orderId: string | null, lineNo: number | null) {
  const [state, setState] = useState<ChatState>(emptyChat);
  const controller = useRef<AbortController | null>(null);
  // * Added in 06.11: show the saved conversation when a line opens, also after a refresh.
  useEffect(() => {
    if (!orderId || lineNo === null) return;
    const request = new AbortController();
    controller.current = request;
    setState({ ...emptyChat, loading: true });
    loadChat(orderId, lineNo, request.signal)
      .then((saved) => {
        if (!request.signal.aborted) setState({ ...emptyChat, conversationId: saved.conversation_id, turns: saved.turns });
      })
      .catch((error: unknown) => {
        if (!request.signal.aborted) setState({ ...emptyChat,
          error: error instanceof Error ? error.message : "Cannot load the saved chat." });
      });
    return () => controller.current?.abort();
  }, [orderId, lineNo]);

  async function send(question: string): Promise<boolean> {
    if (!orderId || lineNo === null || state.loading) return false;
    controller.current?.abort();
    const request = new AbortController();
    controller.current = request;
    setState((current) => ({ ...current, loading: true, pending: question, error: null }));
    try {
      const reply = await sendChat(orderId, lineNo, question, state.conversationId, request.signal);
      if (request.signal.aborted) return false;
      setState((current) => ({ conversationId: reply.conversation_id, turns: [...current.turns, { question, reply }],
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
    setState(emptyChat); // The old conversation stays saved in PostgreSQL.
  }
  return { ...state, send, reset };
}
