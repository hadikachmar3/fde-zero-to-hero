"""Propose a stock transfer. The model asks for it, Python checks it, a person decides."""

from typing import Annotated
from uuid import UUID, uuid4

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import InjectedToolArg, tool

from app.assistant import ask_model, chat_model
from app.config import get_settings
from app.db import decide_transfer, fetch_transfer, save_transfer
from app.schemas import InvestigationResponse
from app.services import investigate_order_line, investigate_other_warehouses
from app.transfer_schemas import TransferProposal


def transfer_problem(finding: InvestigationResponse, from_warehouse: str, quantity: int) -> str | None:
    """Check a transfer with the stock we have right now. None: no problem."""
    if finding.state != "shortage":
        return "This order line isn't short."

    others = investigate_other_warehouses(finding.order_id, finding.line_no)
    free = {other.warehouse_id: other.available_qty for other in others}.get(from_warehouse)
    if free is None:
        return f"We have no reliable stock number for {from_warehouse}."
    if quantity > free:
        return f"{from_warehouse} has only {free} free units."
    if quantity < 1 or quantity > finding.shortage_qty:
        return f"The quantity must be between 1 and {finding.shortage_qty}, the units that are short."
    return None


# * The tool. The model fills in the warehouse and the quantity.
# * InjectedToolArg: this argument is hidden from the model. Python adds the order line itself.
@tool
def propose_transfer(
    from_warehouse: str,
    quantity: int,
    finding: Annotated[InvestigationResponse, InjectedToolArg],
) -> dict:
    """Propose moving units from another warehouse to this order line. It only saves a proposal."""
    problem = transfer_problem(finding, from_warehouse, quantity)
    if problem:
        return {"message": f"I can't propose this transfer. {problem}", "proposal_id": None}

    proposal_id = uuid4()
    save_transfer(get_settings(), proposal_id, finding, from_warehouse, quantity)
    return {
        "message": f"I prepared a proposal: move {quantity} units of {finding.sku} from {from_warehouse} "
                   f"to {finding.warehouse_id}. Nothing moves until a person approves it.",
        "proposal_id": proposal_id,
    }


transfer_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You help Northstar's order desk with one order line that is short. "
                "If the employee asks to get units from another warehouse, or asks if another warehouse can help, call propose_transfer. "
                "The quantity is the shortage, unless the employee asks for another quantity. "
                "Don't call it for any other message, for example 'I approve': a person approves with a button, not in this chat. "
                "If you don't call it, answer only: no."
            ),
        ),
        MessagesPlaceholder("history"),
        (
            "human",
            "Current finding from Python:\n{finding}\n\nFree units in other warehouses: {others}\n\nMessage: {question}",
        ),
    ]
)


def use_transfer_tool(finding: InvestigationResponse, question: str, history: list) -> dict | None:
    """Give the model the tool. None: the message isn't about a transfer."""
    others = investigate_other_warehouses(finding.order_id, finding.line_no)
    chain = transfer_prompt | chat_model().bind_tools([propose_transfer])
    reply = ask_model(
        chain,
        {
            "history": history,
            "finding": finding.model_dump_json(),
            "others": {other.warehouse_id: other.available_qty for other in others},
            "question": question,
        },
    )
    if not reply.tool_calls:
        return None

    # * The model only asked. Python runs the tool, and adds the finding.
    call = reply.tool_calls[0]
    return propose_transfer.invoke({**call["args"], "finding": finding})


def get_transfer(proposal_id: UUID) -> TransferProposal | None:
    """Read one saved proposal, with its status right now."""
    row = fetch_transfer(get_settings(), proposal_id)
    return TransferProposal(**row) if row else None


# * Added in 07.02: a person decides. This is not a tool, so the model can't call it.
def decide(proposal: TransferProposal, decision: str) -> TransferProposal | None:
    """Save the decision. None: somebody already decided."""
    status, reason = "rejected", None
    if decision == "approve":
        # * The stock can change after the proposal, so Python checks it again.
        finding = investigate_order_line(proposal.order_id, proposal.line_no)
        if finding is None:
            reason = "This order line isn't open anymore."
        else:
            reason = transfer_problem(finding, proposal.from_warehouse, proposal.quantity)
        status = "blocked" if reason else "approved"

    row = decide_transfer(get_settings(), proposal.id, status, reason)
    return TransferProposal(**row) if row else None
