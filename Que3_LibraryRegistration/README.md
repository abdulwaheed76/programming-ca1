# Question 3 — TCP Library Registration

This project contains a console client and a concurrent TCP server. The client
collects registration details, sends them as length-prefixed JSON over TCP, and
displays the unique registration number returned by the server. The server
validates the request and stores the member in PostgreSQL using parameterized
SQL.

## Files

- `Que3_server.py` — TCP server and PostgreSQL persistence.
- `Que3_client.py` — interactive console client.
- `compose.yaml` — local PostgreSQL database.
- `.env.example` — configuration template without real credentials.
- `screenshots/` — place submission screenshots here.

## Setup

Run these commands from this folder on macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and use the same strong local password in `POSTGRES_PASSWORD` and
`LIBRARY_DATABASE_URL`. Then load the configuration and start PostgreSQL:

```bash
set -a
source .env
set +a
docker compose up -d
```

## Run

Open terminal 1, load the environment, and start the server:

```bash
source .venv/bin/activate
set -a; source .env; set +a
python3 Que3_server.py
```

Open terminal 2, load the environment, and start the client:

```bash
source .venv/bin/activate
set -a; source .env; set +a
python3 Que3_client.py
```

The server automatically creates the `library_members` table.

## Verify the database

After a successful registration, run:

```bash
docker compose exec postgres psql \
  -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" \
  -c "SELECT registration_number, full_name, email_address, membership_duration_months, created_at FROM library_members;"
```

## Required screenshots

Save screenshots in `screenshots/` showing:

1. The server listening and reporting a successful client connection.
2. The client displaying the returned registration number.
3. The PostgreSQL query displaying the stored member record.

Do not include passwords or the `LIBRARY_DATABASE_URL` in screenshots.

Stop the local database when finished:

```bash
docker compose down
```
