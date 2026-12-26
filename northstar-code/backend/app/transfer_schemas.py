"""The objects of a stock transfer: what the AI proposes and what a person decides."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel


# * Added in 07.01: one proposed transfer, as we save it.
class TransferProposal(BaseModel):
    id: UUID
    order_id: str
    line_no: int
    sku: str
    from_warehouse: str
    to_warehouse: str
    quantity: int
    status: Literal["pending", "approved", "rejected", "blocked"]
    reason: str | None  # Why Python blocked it.
    created_at: datetime
    decided_at: datetime | None  # None: nobody decided yet.

# * Added in 07.02: what a person sends with the button.
class TransferDecision(BaseModel):
    decision: Literal["approve", "reject"]
