"""Keep PostgreSQL connections and SQL in one place.
Routes and services ask this module for data instead of opening connections themselves."""

# Psycopg 3 is the Python driver for PostgreSQL: it opens connections, executes SQL, and reports
# database errors.
import psycopg

# Local config.py: Settings defines the typed configuration object.
from app.config import Settings


def connect(settings: Settings) -> psycopg.Connection:
    """Open a connection with the .env settings; use it in a `with` block so it always closes."""
    return psycopg.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
        connect_timeout=3,
    )


def check_database(settings: Settings) -> None:
    """Verify a real authenticated query without creating application tables."""
    # The context manager closes the connection even if the query raises an error.
    with connect(settings) as connection:
        # A successful SELECT confirms that the API can query PostgreSQL.
        connection.execute("SELECT 1")
