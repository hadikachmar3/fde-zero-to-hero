# 02.01A · PostgreSQL in a Docker container

Two files:

| File | Purpose |
|---|---|
| `compose.yaml` | The PostgreSQL container: pinned image, port `127.0.0.1:55432`, data volume, health check |
| `.env.example` | Database name, user and password. Copy it to `.env` (kept out of Git). |

From this folder:

```sh
cp .env.example .env
docker compose up -d --wait
docker compose ps
docker compose exec db psql -U northstar -d northstar -c "SELECT version();"
```

Stop it (data is kept) and start it again:

```sh
docker compose stop db
docker compose up -d --wait
```
