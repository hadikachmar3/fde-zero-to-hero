"""The objects of the chatbot: what the browser sends, what the model returns, what we send back."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas import InvestigationResponse, ProcedureSource


# * Added in 06.08: one earlier message. Only "user" and "assistant": the browser can't send system rules.
class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)

# * Changed in 06.10: the browser sends an id instead of the history. Python reads the history itself.
class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=500)
    conversation_id: UUID | None = None

# * Added in 06.08: the model also tells us if the procedures answer the question.
class ChatAnswer(BaseModel):
    # * The model writes the fields in this order: first the answer, then it judges it.
    summary: str = Field(description="A direct answer to the latest question, in one or two sentences.")
    next_steps: list[str] = Field(max_length=3, description="At most three steps for this question. Empty if can_answer is false.")
    can_answer: bool = Field(description="True if the finding or the procedures answer the question, "
                             "also when the answer is no, for example 'not until the warehouse confirms'. "
                             "False only if the information isn't there.")


# * Added in 06.08: everything the chat panel shows for one reply.
class ChatResponse(BaseModel):
    conversation_id: UUID
    answer: ChatAnswer
    sources: list[ProcedureSource]
    retrieval_question: str  # What we searched for, after the rewrite.
    finding: InvestigationResponse  # The stock facts read again for this reply.
    model: str
    proposal_id: UUID | None = None
    
    
# * Added in 06.10: one saved exchange, and the conversation it belongs to.
class ChatTurn(BaseModel):
    question: str
    reply: ChatResponse


class ConversationResponse(BaseModel):
    conversation_id: UUID | None  # None: this line has no conversation yet.
    turns: list[ChatTurn]
