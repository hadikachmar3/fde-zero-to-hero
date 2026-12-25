// Purpose: describe one chat request and reply.
// * Added in 06.09: mirrors ChatMessage, ChatAnswer and ChatResponse in backend/app/chatbot_schemas.py.
import type { InvestigationResponse } from "./orders";
import type { ProcedureSource } from "./explanation";

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}
export interface ChatAnswer {
  can_answer: boolean;
  summary: string;
  next_steps: string[];
}
export interface ChatResponse {
  answer: ChatAnswer;
  sources: ProcedureSource[];
  retrieval_question: string;
  finding: InvestigationResponse;
  model: string;
}
// One question and its reply, as the panel shows them.
export interface ChatTurn {
  question: string;
  reply: ChatResponse;
}
