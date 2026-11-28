# 02.01A · PostgreSQL with Docker

A small connection-check app: React → FastAPI → PostgreSQL in Docker. The app is in `code/`.

```sh
# From code/: create settings once, then start PostgreSQL.
cp .env.example .env
docker compose up -d --wait
```

```sh
# From code/backend/, with the project .venv active.
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open http://127.0.0.1:8000/docs → **GET /api/health** → Execute. Expect `{"status": "ok", "database": "connected"}`.

Stop the database with `docker compose stop db`; the data volume is kept. See [`code/README.md`](code/README.md) for the file tour, and `diagrams/` for the lecture's diagrams.
