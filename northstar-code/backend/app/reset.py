"""Start over: drop the pilot tables, create them again, and load the CSV files.
Use it when the tables themselves are broken, for example a table was dropped or changed.
If you only deleted or edited rows, `python -m app.importer data` is enough.

Run from backend/:  python -m app.reset"""

# Python standard library: sys returns the exit code to the terminal.
import sys

# Local modules: the two commands we already have, and the shared connection.
from app import importer, migrate
from app.config import get_settings
from app.db import connect


def main() -> int:
    # 1. Drop the three tables and the migration history.
    # ! This deletes all pilot data. It is safe here: the CSV files are the source, and step 3 reloads them.
    with connect(get_settings()) as connection:
        connection.execute("DROP TABLE IF EXISTS order_lines, orders, inventory_records, schema_migrations")
    print("Dropped the pilot tables and the migration history.")

    # 2. With no history, migrate runs every SQL file again: the tables come back, empty.
    migrate.main()

    # 3. Fill them from the CSV files, exactly like 02.09.
    return importer.main(["importer", str(importer.DEFAULT_FOLDER)])


if __name__ == "__main__":
    sys.exit(main())
