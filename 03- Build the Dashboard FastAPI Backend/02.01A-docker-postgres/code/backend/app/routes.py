"""Connect HTTP methods and URLs to the application's Python functions.
Define request parameters and responses here; delegate application work to services.py."""

# FastAPI: APIRouter groups endpoints.
from fastapi import APIRouter
# FastAPI response helper: JSONResponse sends JSON with an explicit HTTP status and headers.
from fastapi.responses import JSONResponse

# Local application modules: import the actual app/service objects used by this file.
from app import services
# Local schemas.py: import the public response models and their allowed field values.
from app.schemas import HealthResponse

# * The prefix combines with "/health" below to make the full URL /api/health.
router = APIRouter(prefix="/api", tags=["Environment"])


# GET is the request method. response_model documents and checks successful responses.
# The responses entry also documents the shape returned when the database fails.
@router.get(
    "/health",
    response_model=HealthResponse,
    responses={503: {"model": HealthResponse}},
)
def health() -> HealthResponse | JSONResponse:
    """Run the connection check when a client requests GET /api/health."""
    # * The service runs the application task; the route chooses its HTTP result.
    if services.can_query_database():
        return HealthResponse(status="ok", database="connected")

    result = HealthResponse(status="not_ready", database="unavailable")
    # model_dump converts the validated model to a dictionary for JSONResponse.
    return JSONResponse(status_code=503, content=result.model_dump())
