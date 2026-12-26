"""Keep PostgreSQL connections and SQL in one place.
Routes and services ask this module for data instead of opening connections themselves."""

# Psycopg 3 is the Python driver for PostgreSQL: it opens connections, executes SQL, and reports
# database errors.
from uuid import UUID

import psycopg
from psycopg.rows import dict_row

# Local config.py: Settings defines the typed configuration object.
from app.config import Settings
from app.schemas import InvestigationResponse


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

def fetch_order_line(settings: Settings, order_id: str, line_no: int) -> dict | None:
    """Read one open line and its stock; return None if there's no such open line."""
    query = """
        SELECT
            l.order_id, l.line_no, l.sku, l.warehouse_id, l.requested_qty,
            o.order_as_of,
            i.sku AS stock_sku, i.on_hand, i.reserved, i.stock_as_of, i.data_issues
        FROM order_lines AS l
        JOIN orders AS o
            ON o.order_id = l.order_id
        -- LEFT JOIN keeps the line even when no stock record matches.
        LEFT JOIN inventory_records AS i
            ON i.sku = l.sku
            AND i.warehouse_id = l.warehouse_id
        WHERE o.status = 'open'
            AND l.order_id = %s
            AND l.line_no = %s
    """
    # Open the connection, then its cursor; both close when leaving the block.
    with (
        connect(settings) as connection,
        connection.cursor(row_factory=dict_row) as cursor,
    ):
        # The values go separately from the SQL (%s), never pasted into it.
        cursor.execute(query, (order_id, line_no))
        return cursor.fetchone()


def fetch_open_order_lines(settings: Settings) -> list[dict]:
    """Read every open line and its stock, in a stable order (same columns as fetch_order_line)."""
    query = """
        SELECT
            l.order_id, l.line_no, l.sku, l.warehouse_id, l.requested_qty,
            o.order_as_of,
            i.sku AS stock_sku, i.on_hand, i.reserved, i.stock_as_of, i.data_issues
        FROM order_lines AS l
        JOIN orders AS o
            ON o.order_id = l.order_id
        LEFT JOIN inventory_records AS i
            ON i.sku = l.sku
            AND i.warehouse_id = l.warehouse_id
        WHERE o.status = 'open'
        ORDER BY l.order_id, l.line_no
    """
    with (
        connect(settings) as connection,
        connection.cursor(row_factory=dict_row) as cursor,
    ):
        cursor.execute(query)
        # fetchall reads every row; fetch_order_line used fetchone for just one.
        return cursor.fetchall()

# * Added in 06.01: read one section of the procedures that 05.11B saved in PostgreSQL.
# def fetch_procedure(settings: Settings, section: str) -> list[dict]:
#     """Return the chunks of one procedure section, for example "Shortage handling"."""
#     query = """
#         SELECT source, content
#         FROM procedure_chunks
#         WHERE source LIKE %s
#         ORDER BY source
#     """
#     with (
#         connect(settings) as connection,
#         connection.cursor(row_factory=dict_row) as cursor,
#     ):
#         # "Shortage handling (1)", "Shortage handling (2)"... all start with the section name.
#         cursor.execute(query, (section + " (%",))
#         return cursor.fetchall()

# * Added in 06.05: the search from 05.11A, now inside the app.
def search_procedure_chunks(settings: Settings, question_vector: list[float]) -> list[dict]:
    """Return the three chunks closest to the question. <=> is the cosine distance."""
    query = """
        SELECT source, content, embedding <=> %s::vector AS distance
        FROM procedure_chunks
        ORDER BY distance
        LIMIT 3
    """
    with (
        connect(settings) as connection,
        connection.cursor(row_factory=dict_row) as cursor,
    ):
        cursor.execute(query, (str(question_vector),))
        return cursor.fetchall()


# * Added in 06.07: replace every saved procedure chunk with the new ones.
def replace_procedure_chunks(settings: Settings, rows: list[tuple[str, str, str]]) -> None:
    """Save (source, content, vector) rows. One transaction: if a row fails, the old chunks stay."""
    with connect(settings) as connection, connection.cursor() as cursor:
        cursor.execute("DELETE FROM procedure_chunks")
        cursor.executemany(
            "INSERT INTO procedure_chunks (source, content, embedding) VALUES (%s, %s, %s::vector)",
            rows,
        )
        

# * Added in 06.10: save one question with its reply.
def save_chat_turn(
    settings: Settings, conversation_id: UUID, order_id: str, line_no: int, question: str, reply_json: str,
) -> None:
    """Save one exchange. The first one also creates its conversation, in the same transaction."""
    with connect(settings) as connection:
        connection.execute(
            "INSERT INTO conversations (id, order_id, line_no) VALUES (%s, %s, %s) ON CONFLICT (id) DO NOTHING",
            (conversation_id, order_id, line_no),
        )
        connection.execute(
            "INSERT INTO chat_turns (conversation_id, question, reply) VALUES (%s, %s, %s::jsonb)",
            (conversation_id, question, reply_json),
        )


# * Added in 06.10: read a conversation's questions and replies.
def fetch_chat_turns(settings: Settings, conversation_id: UUID, order_id: str, line_no: int) -> list[dict]:
    """Return the exchanges in order. Empty if the conversation doesn't belong to this line."""
    query = """
        SELECT t.question, t.reply
        FROM chat_turns AS t
        JOIN conversations AS c ON c.id = t.conversation_id
        WHERE c.id = %s AND c.order_id = %s AND c.line_no = %s
        ORDER BY t.id
    """
    with (
        connect(settings) as connection,
        connection.cursor(row_factory=dict_row) as cursor,
    ):
        cursor.execute(query, (conversation_id, order_id, line_no))
        return cursor.fetchall()

# * Added in 06.10: the newest conversation about one order line, or None.
def fetch_latest_conversation_id(settings: Settings, order_id: str, line_no: int) -> UUID | None:
    query = """
        SELECT id FROM conversations
        WHERE order_id = %s AND line_no = %s
        ORDER BY created_at DESC
        LIMIT 1
    """
    with connect(settings) as connection:
        row = connection.execute(query, (order_id, line_no)).fetchone()
        return row[0] if row else None


# * Added in 07.01: the same line, with the stock of the other warehouses.
def fetch_other_warehouses(settings: Settings, order_id: str, line_no: int) -> list[dict]:
    """Return one row per other warehouse that has this product (same columns as fetch_order_line)."""
    query = """
        SELECT
            l.order_id, l.line_no, l.sku, i.warehouse_id, l.requested_qty,
            o.order_as_of,
            i.sku AS stock_sku, i.on_hand, i.reserved, i.stock_as_of, i.data_issues
        FROM order_lines AS l
        JOIN orders AS o
            ON o.order_id = l.order_id
        JOIN inventory_records AS i
            ON i.sku = l.sku
            AND i.warehouse_id <> l.warehouse_id
        WHERE o.status = 'open'
            AND l.order_id = %s
            AND l.line_no = %s
        ORDER BY i.warehouse_id
    """
    with (
        connect(settings) as connection,
        connection.cursor(row_factory=dict_row) as cursor,
    ):
        cursor.execute(query, (order_id, line_no))
        return cursor.fetchall()


# * Added in 07.01: save a proposal. Its status starts as 'pending'.
def save_transfer(
    settings: Settings, proposal_id: UUID, finding: InvestigationResponse, from_warehouse: str, quantity: int,
) -> None:
    query = """
        INSERT INTO transfers (id, order_id, line_no, sku, from_warehouse, to_warehouse, quantity)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    with connect(settings) as connection:
        connection.execute(
            query,
            (proposal_id, finding.order_id, finding.line_no, finding.sku, from_warehouse, finding.warehouse_id, quantity),
        )


# * Added in 07.01: read one proposal, or None.
def fetch_transfer(settings: Settings, proposal_id: UUID) -> dict | None:
    with (
        connect(settings) as connection,
        connection.cursor(row_factory=dict_row) as cursor,
    ):
        cursor.execute("SELECT * FROM transfers WHERE id = %s", (proposal_id,))
        return cursor.fetchone()


# * Added in 07.02: save the decision, but only if nobody decided before.
def decide_transfer(settings: Settings, proposal_id: UUID, status: str, reason: str | None) -> dict | None:
    """Return the updated proposal, or None if it isn't pending anymore."""
    query = """
        UPDATE transfers
        SET status = %s, reason = %s, decided_at = now()
        WHERE id = %s AND status = 'pending'
        RETURNING *
    """
    with (
        connect(settings) as connection,
        connection.cursor(row_factory=dict_row) as cursor,
    ):
        cursor.execute(query, (status, reason, proposal_id))
        return cursor.fetchone()
