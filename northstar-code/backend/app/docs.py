"""Serve the Swagger page (/docs) in dark mode.
FastAPI's default page is light; Swagger UI 5 has a dark theme turned on by a class on the page."""

# FastAPI: get_swagger_ui_html builds the same /docs page FastAPI serves by default.
from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse

# One line of JavaScript: Swagger UI styles the whole page dark when <html> has the "dark-mode" class.
DARK_MODE = "<script>document.documentElement.classList.add('dark-mode')</script>"


def add_dark_docs(app: FastAPI) -> None:
    """Register /docs; create the app with docs_url=None so FastAPI doesn't add its own light page."""

    # include_in_schema=False keeps this page out of the API list in Swagger itself.
    @app.get("/docs", include_in_schema=False)
    def docs() -> HTMLResponse:
        page = get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=f"{app.title} - Swagger UI",
            # Dark colours for the JSON examples and responses too.
            swagger_ui_parameters={"syntaxHighlight": {"theme": "obsidian"}},
        )
        # Add the dark-mode line just before </head>, then send the page.
        html = page.body.decode().replace("</head>", DARK_MODE + "</head>")
        return HTMLResponse(html)
