"""The objects of the chatbot: what the browser sends, what the model returns, what we send back."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas import InvestigationResponse, ProcedureSource


# * Added in 06.08: one earlier message. Only "user" and "assistant": the browser can't send system rules.
class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)

# * Added in 06.08: the new question and the conversation so far. Never stock numbers.
class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=500)
    # At most the last 4 exchanges (T19: a sliding window keeps the prompt small).
    history: list[ChatMessage] = Field(default_factory=list, max_length=8)

    @field_validator("history")
    @classmethod
    def complete_exchanges(cls, history: list[ChatMessage]) -> list[ChatMessage]:
        """Keep whole exchanges: user, assistant, user, assistant..."""
        for index, message in enumerate(history):
            expected = "user" if index % 2 == 0 else "assistant"
            if message.role != expected:
                raise ValueError("History must alternate user then assistant.")
        if len(history) % 2:
            raise ValueError("History must end with an assistant message.")
        return history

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
    answer: ChatAnswer
    sources: list[ProcedureSource]
    retrieval_question: str  # What we searched for, after the rewrite.
    finding: InvestigationResponse  # The stock facts read again for this reply.
    model: str
