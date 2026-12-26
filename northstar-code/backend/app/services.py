"""Run application tasks: load settings, read data, and return response models."""

# Python logging reports a failed connection without exposing credentials.
import logging
# Python datetime: UTC and the current time; timedelta measures how old the stock is.
from datetime import UTC, datetime, timedelta
# Python Literal lists the allowed states.
from typing import Literal

# Psycopg reports database failures.
import psycopg

# Local modules provide settings, database reads, and the API response models.
from app.config import get_settings
from app.db import check_database, fetch_open_order_lines, fetch_order_line, fetch_other_warehouses
from app.schemas import InvestigationResponse, OrderLineListResponse

logger = logging.getLogger(__name__)

# The customer's rule in our scenario: stock older than 30 minutes needs review.
STALE_AFTER = timedelta(minutes=30)

def can_query_database() -> bool:
    """Return whether PostgreSQL accepts our connection and SELECT 1 query."""
    try:
        check_database(get_settings())
    # Only database errors mean "unavailable". A broken .env is a different problem: let it show.
    except psycopg.Error:
        # Keep connection details out of HTTP responses and logs.
        logger.warning("Database connection check failed")
        return False
    return True


def investigate_order_line(order_id: str, line_no: int) -> InvestigationResponse | None:
    """Read one open line, then evaluate it with the shared rules."""
    settings = get_settings()
    row = fetch_order_line(settings, order_id, line_no)
    if row is None:
        return None

    # The classroom clock from .env, or the real current time.
    evaluated_at = settings.demo_evaluated_at or datetime.now(UTC)
    # * Changed in 02.11: the rules moved to evaluate_order_line, so the list reuses them.
    return evaluate_order_line(row, evaluated_at)


def evaluate_order_line(row: dict, evaluated_at: datetime) -> InvestigationResponse:
    """Check one already-read row and calculate its finding. Same rules as before, moved here."""
    on_hand = row["on_hand"]
    reserved = row["reserved"]
    stock_as_of = row["stock_as_of"]
    reason = None

    # * Check the evidence before calculating: an unknown value never becomes zero.
    if row["stock_sku"] is None:
        reason = "stock_missing"
    elif (
        on_hand is None or reserved is None
        or on_hand < 0 or reserved < 0 or reserved > on_hand
    ):
        reason = "stock_invalid"
    elif "stock_as_of_invalid" in row["data_issues"]:
        reason = "stock_timestamp_invalid"
    elif stock_as_of is None:
        reason = "stock_timestamp_missing"
    elif stock_as_of > evaluated_at:
        reason = "stock_timestamp_invalid"
    elif evaluated_at - stock_as_of > STALE_AFTER:
        reason = "stock_stale"

    available_qty = None
    shortage_qty = None
    state: Literal["shortage", "covered", "needs_review"] = "needs_review"

    # * Only reliable evidence is calculated.
    if reason is None:
        available_qty = on_hand - reserved
        shortage_qty = max(0, row["requested_qty"] - available_qty)
        state = "shortage" if shortage_qty > 0 else "covered"

    # Keep the source facts in the answer, so the operator sees why.
    return InvestigationResponse(
        order_id=row["order_id"],
        line_no=row["line_no"],
        sku=row["sku"],
        warehouse_id=row["warehouse_id"],
        requested_qty=row["requested_qty"],
        order_as_of=row["order_as_of"],
        on_hand=on_hand,
        reserved=reserved,
        stock_as_of=stock_as_of,
        available_qty=available_qty,
        shortage_qty=shortage_qty,
        evaluated_at=evaluated_at,
        state=state,
        reason=reason,
    )


def list_open_order_lines(limit: int, offset: int) -> OrderLineListResponse:
    """Read the open lines once, then evaluate the requested page with one clock."""
    settings = get_settings()
    rows = fetch_open_order_lines(settings)
    evaluated_at = settings.demo_evaluated_at or datetime.now(UTC)

    # Our sample has 9 open lines, so paging in Python is fine.
    # rows[offset:offset + limit] is the page: skip `offset` lines, take up to `limit`.
    items = [evaluate_order_line(row, evaluated_at) for row in rows[offset:offset + limit]]
    return OrderLineListResponse(
        items=items, total=len(rows), limit=limit, offset=offset, evaluated_at=evaluated_at,
    )
    
    
    
# * Added in 07.01: the same rules, with the stock of the other warehouses.
def investigate_other_warehouses(order_id: str, line_no: int) -> list[InvestigationResponse]:
    """Return one finding per other warehouse that has this product."""
    settings = get_settings()
    evaluated_at = settings.demo_evaluated_at or datetime.now(UTC)
    rows = fetch_other_warehouses(settings, order_id, line_no)
    return [evaluate_order_line(row, evaluated_at) for row in rows]
