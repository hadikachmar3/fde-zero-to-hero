"""Read Northstar's three CSV exports, validate them, and publish one complete snapshot.
Run this command from the terminal to prepare data; the API reads that published data.

Run from backend/:  python -m app.importer data"""

# Python standard library: csv.DictReader reads CSV rows as dictionaries keyed by column name.
import csv

# Python standard library: sys provides command-line arguments, stderr, and process exit handling.
import sys

# Python standard library: dataclass generates the initializer for a typed data container.
from dataclasses import dataclass

# Python datetime represents timestamps; UTC labels the import time.
from datetime import UTC, datetime

# Python standard library: Path builds file and folder paths across operating systems.
from pathlib import Path

# Local config.py: get_settings() loads and reuses validated configuration.
from app.config import get_settings

# Local db.py: connect opens the configured PostgreSQL connection.
from app.db import connect

# backend/data, used when no folder is given. Built-in csv is enough for these small files.
DEFAULT_FOLDER = Path(__file__).resolve().parents[1] / "data"
ORDER_COLUMNS = {"order_id", "status", "order_as_of"}
LINE_COLUMNS = {"order_id", "line_no", "sku", "warehouse_id", "requested_qty"}
STOCK_COLUMNS = {"sku", "warehouse_id", "on_hand", "reserved", "stock_as_of"}


class ImportRejected(Exception):
    """Raised when a file is unusable; carries every problem found, not just the first."""

    def __init__(self, errors: list[str]):
        super().__init__(f"{len(errors)} problem(s) found")
        self.errors = errors


@dataclass
class Snapshot:
    """The validated rows of all three files, ready to save together."""

    orders: list[tuple]
    lines: list[tuple]
    stock: list[tuple]


def read_rows(path: Path, required: set[str], errors: list[str]) -> list[dict]:
    """Read one CSV file into a list of dictionaries, one per row."""
    if not path.exists():
        errors.append(f"{path.name}: file not found")
        return []
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        missing = required - set(reader.fieldnames or [])
        if missing:
            errors.append(f"{path.name}: missing columns {sorted(missing)}")
            return []
        rows = list(reader)
        # DictReader uses a None key for extra cells that have no column name.
        if any(None in row for row in rows):
            errors.append(f"{path.name}: a row has more values than column names")
            return []
        return [{key: (value or "").strip() for key, value in row.items()} for row in rows]


def positive_int(value: str) -> int | None:
    """Return a whole number above zero, or None."""
    try:
        number = int(value)
    except ValueError:
        return None
    return number if number > 0 else None


def timestamp(value: str) -> datetime | None:
    """Return a date and time with a timezone, or None."""
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    # A time without a timezone is ambiguous, so we treat it as invalid.
    return parsed if parsed.tzinfo else None


def quantity(row: dict, name: str, issues: list[str]) -> int | None:
    """Read a stock quantity; record a problem instead of guessing."""
    # ! A missing quantity stays missing. It never becomes zero.
    if row[name] == "":
        issues.append(f"{name}_missing")
        return None
    try:
        number = int(row[name])
    except ValueError:
        issues.append(f"{name}_invalid")
        return None
    if number < 0:
        issues.append(f"{name}_invalid")
        return None
    return number


def validate_orders(rows: list[dict], errors: list[str]) -> list[tuple]:
    """Check every order row; collect errors for rows we cannot use."""
    orders, seen = [], set()
    for row_no, row in enumerate(rows, start=2):
        where = f"orders.csv row {row_no}"
        as_of = timestamp(row["order_as_of"])
        if not row["order_id"]:
            errors.append(f"{where}: order_id is empty")
        elif row["order_id"] in seen:
            errors.append(f"{where}: duplicate order_id {row['order_id']}")
        elif row["status"] not in ("open", "closed"):
            errors.append(f"{where}: status must be open or closed")
        elif as_of is None:
            errors.append(f"{where}: order_as_of needs a date, time, and timezone")
        else:
            seen.add(row["order_id"])
            orders.append((row["order_id"], row["status"], as_of))
    return orders


def validate_lines(rows: list[dict], order_ids: set[str], errors: list[str]) -> list[tuple]:
    """Check every line, including that its order exists."""
    lines, seen = [], set()
    for row_no, row in enumerate(rows, start=2):
        where = f"order_lines.csv row {row_no}"
        line_no = positive_int(row["line_no"])
        requested = positive_int(row["requested_qty"])
        key = (row["order_id"], line_no)
        if row["order_id"] not in order_ids:
            errors.append(f"{where}: unknown order_id {row['order_id']!r}")
        elif line_no is None or requested is None:
            errors.append(f"{where}: line_no and requested_qty must be positive whole numbers")
        elif not row["sku"] or not row["warehouse_id"]:
            errors.append(f"{where}: sku and warehouse_id are required")
        elif key in seen:
            errors.append(f"{where}: duplicate line {row['order_id']}/{line_no}")
        else:
            seen.add(key)
            lines.append((row["order_id"], line_no, row["sku"], row["warehouse_id"], requested))
    return lines


def validate_stock(rows: list[dict], received_at: datetime, errors: list[str]) -> list[tuple]:
    """Check every stock row: broken keys reject the import, broken values are kept and flagged."""
    stock, seen = [], set()
    for row_no, row in enumerate(rows, start=2):
        where = f"inventory.csv row {row_no}"
        key = (row["sku"], row["warehouse_id"])
        # * Broken keys reject the file: we cannot tell which product the row describes.
        if not row["sku"] or not row["warehouse_id"]:
            errors.append(f"{where}: sku and warehouse_id are required")
            continue
        if key in seen:
            errors.append(f"{where}: duplicate stock record for {key[0]} in {key[1]}")
            continue
        seen.add(key)

        # * Broken values keep the row, with an issue, so the order line can show "Needs review".
        issues: list[str] = []
        on_hand = quantity(row, "on_hand", issues)
        reserved = quantity(row, "reserved", issues)
        stock_as_of = None
        if row["stock_as_of"] == "":
            issues.append("stock_as_of_missing")
        else:
            stock_as_of = timestamp(row["stock_as_of"])
            if stock_as_of is None:
                issues.append("stock_as_of_invalid")
        stock.append((*key, on_hand, reserved, stock_as_of, received_at, issues))
    return stock


def load_snapshot(folder: Path, received_at: datetime) -> Snapshot:
    """Read and check all three files. Raise ImportRejected if any file is unusable."""
    errors: list[str] = []
    orders = validate_orders(read_rows(folder / "orders.csv", ORDER_COLUMNS, errors), errors)
    order_ids = {order[0] for order in orders}
    lines = validate_lines(
        read_rows(folder / "order_lines.csv", LINE_COLUMNS, errors), order_ids, errors
    )
    stock = validate_stock(
        read_rows(folder / "inventory.csv", STOCK_COLUMNS, errors), received_at, errors
    )
    if errors:
        raise ImportRejected(errors)
    return Snapshot(orders, lines, stock)


def publish(snapshot: Snapshot) -> None:
    """Replace the stored data with the new snapshot, in one transaction."""
    # * One transaction: readers see the old snapshot or the new one, never half of each.
    with connect(get_settings()) as connection, connection.cursor() as cursor:
        cursor.execute("DELETE FROM order_lines")
        cursor.execute("DELETE FROM orders")
        cursor.execute("DELETE FROM inventory_records")
        cursor.executemany(
            "INSERT INTO orders (order_id, status, order_as_of) VALUES (%s, %s, %s)",
            snapshot.orders,
        )
        cursor.executemany(
            "INSERT INTO order_lines (order_id, line_no, sku, warehouse_id, requested_qty)"
            " VALUES (%s, %s, %s, %s, %s)",
            snapshot.lines,
        )
        cursor.executemany(
            "INSERT INTO inventory_records"
            " (sku, warehouse_id, on_hand, reserved, stock_as_of, received_at, data_issues)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s)",
            snapshot.stock,
        )


def main(argv: list[str]) -> int:
    """Validate the folder, then publish it, or explain why nothing was published."""
    folder = Path(argv[1]) if len(argv) > 1 else DEFAULT_FOLDER
    try:
        snapshot = load_snapshot(folder, received_at=datetime.now(UTC))
    except ImportRejected as rejected:
        print(f"Import rejected: {rejected}", file=sys.stderr)
        for error in rejected.errors:
            print(f"  - {error}", file=sys.stderr)
        print("Nothing was published. The previous data is unchanged.", file=sys.stderr)
        return 1

    publish(snapshot)
    flagged = sum(1 for row in snapshot.stock if row[-1])
    print(
        f"Published {len(snapshot.orders)} orders, {len(snapshot.lines)} order lines, "
        f"and {len(snapshot.stock)} stock records ({flagged} with data issues)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
