"""Create the FastAPI application that Uvicorn runs.
Register its routes and configure shared application behavior such as logging."""

# Python standard library: logging writes application messages to the terminal.
import logging

# FastAPI: FastAPI creates the web app; Depends runs a function before the endpoints.
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Local access.py: the password of the online app.
# Local access.py: the password of the online app.
from app.access import check_password
from app.config import get_settings

# Local docs.py: the dark Swagger page.
from app.docs import add_dark_docs

# Local routes.py: import the route groups that main.py attaches to the FastAPI application.
from app.routes import router

# * Configure Python's built-in logger once, at the application entry point.
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

app = FastAPI(
    title="Northstar API",
    version="02.11",
    description="List open order lines and investigate the stock behind each one.",
    # Turn off FastAPI's light /docs page; add_dark_docs serves a dark one instead.
    docs_url=None,
    dependencies=[Depends(check_password)],
)

# * Added in 08.04: online, the React page has another address, so the browser asks us first if that's OK.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[get_settings().frontend_url],
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(router)
add_dark_docs(app)
