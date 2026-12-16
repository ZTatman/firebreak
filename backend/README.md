# Run Django alongside FastAPI

Django currently serves one database health check. FastAPI still handles the owner dashboard and all link operations. The [owner walkthrough and JSON examples](../docs/owner-baseline.md) show what Firebreak does today. Django is a fresh build, so its structure and JSON formats can differ.

Run these commands from the repository root with Docker Compose, uv and Python 3.13 available. The scaffold uses Django 6.1 and PostgreSQL 16.

## Django on port 8001

For a local session, enable debug in this terminal and use the isolated Compose database.

```sh
export DJANGO_DEBUG=1
unset DATABASE_URL
docker compose -p firebreak-django -f backend/compose.yaml up -d --wait db
uv --directory backend sync --locked
uv --directory backend run --locked python manage.py check --database default
uv --directory backend run --locked python manage.py runserver 127.0.0.1:8001
```

Open [the health check](http://127.0.0.1:8001/health/) or run `curl -i http://127.0.0.1:8001/health/`. A successful database query returns HTTP 200 and `{"status": "ok"}`. An unavailable database returns HTTP 503. The root URL has no page yet.

Stop the server with Ctrl+C, then run `docker compose -p firebreak-django -f backend/compose.yaml down` to stop the database and keep its volume.

## Local settings and checks

Debug defaults to off. Set `DJANGO_SECRET_KEY` to a private, stable signing key when debug is off. With `DJANGO_DEBUG=1`, Django shows detailed error pages and uses a fixed, insecure development key if no key is supplied. Use this mode only on your own machine. Keep FastAPI’s token encryption key separate.

Django reads the shell environment and leaves `web/.env` alone. With `DATABASE_URL` unset, Django uses its own Compose volume on port 55432. A supplied URL must point to `firebreak_django` on `127.0.0.1` or `localhost`. An omitted port means 5432. The accepted schemes are `postgres://`, `postgresql://` and `postgresql+asyncpg://`. Django uses Psycopg for all three.

The WSGI and ASGI entry points are `config.wsgi:application` and `config.asgi:application`. Django uses timezone-aware dates in UTC and `BigAutoField` for implicit primary keys. Don't run `migrate` yet. ZAC-29 adds the user model and the first migration together.

Run these checks in the same terminal. The mypy plugin loads Django settings, so it uses the same debug and signing-key rules.

```sh
uv --directory backend lock --check
uv --directory backend run --locked ruff check .
uv --directory backend run --locked ruff format --check .
uv --directory backend run --locked mypy
```

[Django 6.0](https://docs.djangoproject.com/en/6.0/releases/6.0/) requires Python 3.12 or newer and changed the default primary key to `BigAutoField`. [Django 6.1](https://docs.djangoproject.com/en/6.1/releases/6.1/) supports Python 3.12–3.15 as of 6.1.3 and requires PostgreSQL 15 or newer. Revisit the version pin when [Django 6.2 LTS](https://www.djangoproject.com/download/#supported-versions) ships, currently planned for April 2027.

## FastAPI on port 8000

Use a second terminal. The existing development script starts PostgreSQL on port 5432 and Adminer on port 8080. It uses the existing `firebreak_db` database.

```sh
pnpm install --frozen-lockfile
uv --directory web sync --locked
```

Keep the existing `TOKEN_ENCRYPTION_KEY` in `web/.env`. For a fresh setup, choose a new Compose project name with `export COMPOSE_PROJECT_NAME=firebreak-sample`. If you have no key, generate one in `web/` following the [setup instructions](../README.md#2-generate-an-encryption-key).

Run `./web/dev.sh` and open [the existing app](http://localhost:8000/). Use the setup token printed by the server on first boot.

Stop the app with Ctrl+C. If you started the database and Adminer for this session, stop them with `docker compose stop db adminer`.
