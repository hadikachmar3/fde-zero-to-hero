"""Create the FastAPI application that Uvicorn runs.
Register its routes and configure shared application behavior such as logging."""

# Python standard library: logging writes application messages to the terminal.
import logging

# FastAPI: FastAPI creates the web app.
from fastapi import FastAPI

# Local routes.py: import the route groups that main.py attaches to the FastAPI application.
from app.routes import router
# Local docs.py: the dark Swagger page.
from app.docs import add_dark_docs

# * Configure Python's built-in logger once, at the application entry point.
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

app = FastAPI(
    title="Northstar API",
    version="02.11",
    description="List open order lines and investigate the stock behind each one.",
    # Turn off FastAPI's light /docs page; add_dark_docs serves a dark one instead.
    docs_url=None,
)
app.include_router(router)
add_dark_docs(app)
