"""Describe the JSON fields and allowed types in the public API.
Pydantic checks these response objects and FastAPI documents them in Swagger."""

# Python Literal restricts a field to the listed strings.
from typing import Literal

# Pydantic BaseModel validates response fields.
from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Report the connection check; the route supplies both values."""

    # Overall result: "ok" when the query succeeds; "not_ready" when it fails.
    status: Literal["ok", "not_ready"]

    # Database result shown in the page's PostgreSQL card.
    database: Literal["connected", "unavailable"]
