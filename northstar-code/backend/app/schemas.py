"""Describe the JSON fields and allowed types in the public API.
Pydantic checks these response objects and FastAPI documents them in Swagger."""

# Python datetime represents timestamps.
from datetime import datetime

# Python Literal restricts a field to the listed strings.
from typing import Literal

# Pydantic BaseModel validates response fields.
from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Report the connection check; the route supplies both values."""

    # Overall result: "ok" when the query succeeds; "not_ready" when it fails.
    status: Literal["ok", "not_ready"]

    # Database result: whether our SELECT 1 query worked.
    database: Literal["connected", "unavailable"]


class InvestigationResponse(BaseModel):
    """The source facts and one finding for an open order line."""

    # Identify the line and its requested quantity.
    order_id: str
    line_no: int
    sku: str
    warehouse_id: str
    requested_qty: int
    order_as_of: datetime

    # The stock facts. None becomes JSON null: missing stock is not zero stock.
    on_hand: int | None
    reserved: int | None
    stock_as_of: datetime | None

    # Calculated only when the evidence is reliable; otherwise null.
    available_qty: int | None
    shortage_qty: int | None
    evaluated_at: datetime
    state: Literal["shortage", "covered", "needs_review"]
    reason: str | None
