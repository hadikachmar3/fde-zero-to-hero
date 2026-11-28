# Northstar app

The app we build in the course. It grows lecture by lecture in this one folder; each lecture's state is saved as a Git tag (`lecture-02.02`, …).

| Path | Purpose |
|---|---|
| `compose.yaml` | The PostgreSQL container (port `127.0.0.1:55432`, data volume, health check). It restarts by itself with Docker Desktop. |
| `.env` | Local classroom settings, read by Compose and by the backend. |
| `backend/app/` | The FastAPI backend. |
| `postman/` | The Postman collection: **Import** it in Postman to get every request with its checks. |

## Start the database once (from this folder)

```sh
docker compose up -d --wait
docker compose ps
```

It then starts by itself whenever Docker Desktop starts. Stop it (data is kept): `docker compose stop db`. Never use `docker compose down -v`: it deletes the data.

## Run the API (from `backend/`, with `.venv` active)

```sh
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Swagger: http://127.0.0.1:8000/docs. Or debug it in VS Code: **Run and Debug → Northstar: debug the API → F5**.
