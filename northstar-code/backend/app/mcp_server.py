"""Share Northstar's order findings with any MCP client: Claude Desktop, an editor, or our own agent.
Run it from the backend folder with `python -m app.mcp_server`; the client starts it for us."""

# MCP Python SDK: FastMCP turns typed Python functions into MCP tools.
from mcp.server.fastmcp import FastMCP

# * The same functions the API routes call: same rules, same numbers as the dashboard.
from app import services
from app.schemas import InvestigationResponse, OrderLineListResponse

mcp = FastMCP("Northstar")

@mcp.tool()
def list_open_order_lines(limit: int = 10) -> OrderLineListResponse:
    """List Northstar's open order lines with their finding: shortage, covered, or needs_review."""
    return services.list_open_order_lines(limit=limit, offset=0)


@mcp.tool()
def investigate_order_line(order_id: str, line_no: int) -> InvestigationResponse | None:
    """Explain one open order line: requested quantity, stock on hand, reserved, available,
    shortage, and the reason when the stock evidence is not reliable. Returns null if the line is not open."""
    return services.investigate_order_line(order_id, line_no)

if __name__ == "__main__":
    # * stdio: the client starts this file as a small program and talks through its input and output.
    mcp.run(transport="stdio")
