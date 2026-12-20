"""Describe the JSON fields and allowed types in the public API.
Pydantic checks these response objects and FastAPI documents them in Swagger."""

# Python Literal restricts a field to the listed strings.
from datetime import datetime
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


class OrderLineListResponse(BaseModel):
    """One page of findings, plus what a client needs for Next and Previous."""

    # Each item has the same fields as the single-line investigation.
    items: list[InvestigationResponse]
    total: int  # All open lines, including those on other pages.
    limit: int  # The most items this page can hold.
    offset: int  # How many lines were skipped before this page.
    evaluated_at: datetime  # One clock for the whole page.


class AiExplanationResponse(BaseModel):
    """The model's suggestion for one order line."""

    explanation: str  # The model's text.
    sources: list[str]  # The procedure chunks we gave the model.
    model: str  # Which model wrote it.