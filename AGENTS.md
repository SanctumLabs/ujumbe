# AGENTS.md

Ujumbe is an SMS gateway written in Python. A FastAPI HTTP API accepts send requests and publishes them to Kafka
as protobuf events. Two Kafka consumer workers persist each message in PostgreSQL and send it through Twilio, or
through a stub when Twilio is disabled. There is no gRPC service: buf is only used to generate the protobuf
message classes.

## Layout

- `app/__init__.py`: FastAPI app (`POST /api/v1/sms/`, `GET /healthz`)
- `app/api/`: routes and request DTOs
- `app/domain/`: entities (`Sms`, `SmsResponse`, value objects) and use cases (`SubmitSmsService`,
  `CreateSmsService`, `SendSmsService`)
- `app/services/`: Kafka producers/consumers per event, `UjumbeSmsService` (maps provider responses)
- `app/infra/`: Kafka clients (`broker/kafka`), database client, Twilio wrapper (`sms/sms_client.py`), logging
- `app/database/`: SQLAlchemy models, repositories, mappers
- `app/workers/consumers/{sms_received,sms_submitted}/__main__.py`: worker entry points
- `app/config/di/`: dependency-injector containers; `app/settings.py`: pydantic (v1) settings from env / `.env`
- `app/messages/events/**.proto` and generated `*_pb2.py`; `app/app/` is stray generated output
- `migrations/`: Alembic; `tests/{unit,integration}`; `docker-compose.yml`: Postgres, Kafka, registry, monitoring

## Flow

1. `POST /api/v1/sms/` validates the request and publishes `SmsReceived` to `sms_received_topic`.
2. The sms_received worker stores the `sms` row and publishes `SmsSubmitted`.
3. The sms_submitted worker sends the message with `SmsClient`, stores an `sms_responses` row and publishes
   `SmsSent`.

Nothing consumes `SmsSent`.

## Setup

Python 3.11 has been verified (CI lints on 3.10). Poetry 2.x and `libpq-dev` are needed, because `psycopg2`
builds from source.

```shell
poetry install
cp .env.example .env   # optional; defaults work for local compose
```

## Commands (all verified)

```shell
poetry run make lint                 # pylint app, config in pyproject.toml
poetry run make test-unit
poetry run make test-integration     # needs a running Docker daemon (testcontainers Postgres + Kafka)
COMPOSE_PROFILES=database,kafka docker compose up -d
poetry run alembic upgrade head      # uses DB_* env vars or -x db_url=...
poetry run uvicorn app:app --port 5000
PYTHONPATH=. poetry run python app/workers/consumers/sms_received/__main__.py
PYTHONPATH=. poetry run python app/workers/consumers/sms_submitted/__main__.py
```

`make buf-generate` (protobuf codegen) needs the `buf` CLI. It was not run while writing this file.

Twilio is off by default (`TWILIO_ENABLED=False`). In that mode `SmsClient` returns a stub "sent" response.

## Conventions

- Branch from `develop` and open PRs into `develop`. Releases come from `production` via semantic-release.
- Commits follow Conventional Commits / commitlint: lower-case subject, header at most 100 chars, body lines at
  most 100 chars.

## Known gaps

- No CI job runs the tests; the only workflow is Lint (#82).
- The `sms.delivery_status` row is never updated after sending, and no delivery callbacks are handled (#71, #96).
- The sms_received worker publishes `SmsSubmitted` twice per message (#68, PR #75). A request without `sender`
  is not supported end to end (#67, PR #74).
- A failed message is skipped once a later one is committed; there is no retry/DLQ (#69).
- There is no authentication on the API (#91). Kafka TLS/SASL settings are never applied (#87).
- `Dockerfile` and some Makefile targets (`run-sms-sent-consumer`, celery workers) are stale (#84, #85).
