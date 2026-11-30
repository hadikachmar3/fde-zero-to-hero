"""Create or change the database structure: run each numbered SQL file once.
Run from backend/:  python -m app.migrate"""

# * Python standard library: Path finds the SQL files in the migrations folder.
from pathlib import Path

# Local modules: the .env settings and the shared connection.
from app.config import get_settings
from app.db import connect

# backend/migrations, next to the app folder.
MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"


def main() -> None:
    # Sorted by name, so 001_… runs before 002_….
    files = sorted(MIGRATIONS.glob("*.sql"))

    # One transaction: if a file fails, nothing from this run is kept.
    with connect(get_settings()) as connection:
        # The history table remembers which files already ran.
        connection.execute("CREATE TABLE IF NOT EXISTS schema_migrations (filename text PRIMARY KEY)")
        applied = {row[0] for row in connection.execute("SELECT filename FROM schema_migrations")}

        for path in files:
            if path.name in applied:
                print(f"Already applied: {path.name}")
                continue
            connection.execute(path.read_text(encoding="utf-8"))
            connection.execute("INSERT INTO schema_migrations (filename) VALUES (%s)", (path.name,))
            print(f"Applied: {path.name}")


if __name__ == "__main__":
    main()
