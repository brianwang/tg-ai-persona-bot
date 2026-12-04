# Telegram AI Persona Bot — Reference Implementation

A compact, production-minded Telegram bot that demonstrates:

- persona switching and per-user state
- persistent conversation memory (windowed)
- daily free quota + paid passes
- Telegram Stars checkout with **idempotent** entitlements
- admin tooling (`/grant`, `/status`, `/reset`)
- async SQLAlchemy persistence
- provider-agnostic LLM client (OpenAI-compatible)
- Docker deployment

> This repository is a **sanitized reference implementation** extracted from a private production bot. It demonstrates the architecture, payment, and memory patterns. Production personas, prompts, user data, analytics, and growth operations are intentionally not included.

## Why this exists

Most Telegram bot samples stop at “hello world”. This one shows the parts that matter when real money and real users are involved:

- What happens when Telegram delivers the same payment twice?
- How do you enforce a free quota without race conditions?
- How do you keep conversation context without unbounded history?
- How do you keep handlers testable when they need a DB session and an LLM?

The answer is small, explicit modules: middleware for dependencies, a thin DB layer, idempotent payment grants, and handlers that only orchestrate.

## Features

| Area | What it does |
|---|---|
| Personas | Two generic demo personas (`coach`, `support`), switchable inline |
| Memory | Last 10 messages are replayed to the model; `/reset` clears them |
| Quota | 10 free messages per user per day, tracked in `usage_daily` |
| Payments | Telegram Stars invoice for a 7-day pass (100 Stars) |
| Idempotency | `purchases.charge_id` is unique; duplicate updates are ignored |
| Admin | `/grant <telegram_id> <days>` for support/comp grants |
| Ops | Dockerfile, compose, `.env.example`, structured logging |

## Architecture

```mermaid
flowchart LR
    U[Telegram user] -->|update| D[aiogram Dispatcher]
    D --> M[Middlewares<br/>DB session · deps · throttle]
    M --> H[Handlers<br/>start · chat · status · admin]
    M --> P[Payment handlers<br/>invoice · pre-checkout · successful_payment]
    H --> DB[(SQLite / Postgres)]
    P --> DB
    H --> LLM[OpenAI-compatible LLM]
    P --> TG[Telegram Stars]
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for the payment sequence and design notes.

## Quickstart

```bash
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt

cp .env.example .env
# edit BOT_TOKEN, LLM_BASE_URL, LLM_MODEL, ADMIN_IDS

python -m demo_bot.main
```

The LLM client speaks the OpenAI chat-completions protocol, so it works with Ollama (`/v1`), OpenAI, OpenRouter, or a compatible gateway.

## Docker

```bash
cp .env.example .env
# edit .env
docker compose up --build
```

SQLite lives in `./data`, mounted into the container.

## Tests

```bash
pytest -q
```

The suite covers the parts that are easy to get wrong:

- duplicate `charge_id` does not create a second purchase
- the free quota stops exactly at the limit
- recent messages are returned in chronological order

## Design decisions

**Idempotent payments.** Telegram can retry `successful_payment` updates. The unique `charge_id` and the check in `grant_purchase` make the operation safe to replay.

**Quota as a row, not a counter in memory.** `usage_daily` is auditable and survives restarts. For high concurrency, replace the read-modify-write with an atomic upsert.

**Bounded memory.** Only the last 10 messages are sent to the model. The production bot additionally maintains a rolling summary and trims old rows; the demo keeps the interface small.

**Dependency injection through middleware.** Handlers receive `session`, `settings`, and `llm` from middleware, so they contain no globals and are straightforward to test.

**Provider-agnostic LLM.** One `base_url` + `model` pair; swapping Ollama for a hosted API is a config change.

## What is intentionally omitted

- production persona prompts and character assets
- user data, analytics, and growth/outreach operations
- deployment hostnames, secrets, and production payment configuration
- media pipelines (image/video/voice) from the production bot

## License

MIT. Replace with your preferred license before publishing.
