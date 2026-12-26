// Purpose: describe a chat reply and a saved conversation.
// * Added in 06.09: mirrors ChatAnswer and ChatResponse in backend/app/chatbot_schemas.py.
import type { InvestigationResponse } from "./orders";
import type { ProcedureSource } from "./explanation";


export interface ChatAnswer {
  can_answer: boolean;
  summary: string;
  next_steps: string[];
}
export interface ChatResponse {
  // * Added in 06.11: send it back with the next question.
  conversation_id: string;
  answer: ChatAnswer;
  sources: ProcedureSource[];
  retrieval_question: string;
  finding: InvestigationResponse;
  model: string;
  // * Added in 07.03: the transfer the AI proposed, if there is one.
  proposal_id?: string | null;
}
// One question and its reply, as the panel shows them.
export interface ChatTurn {
  question: string;
  reply: ChatResponse;
}

// * Added in 06.11: mirrors ConversationResponse. null: this line has no conversation yet.
export interface ConversationResponse {
  conversation_id: string | null;
  turns: ChatTurn[];
}
