# Architecture

## Component map

```mermaid
flowchart LR
    U[Telegram user] -->|update| D[aiogram Dispatcher]
    D --> M[Middlewares]
    M -->|session| H[Handlers]
    M -->|settings, llm| H
    M -->|throttle| H
    H --> DB[(SQLite / Postgres)]
    H --> LLM[OpenAI-compatible LLM]
    H --> P[Payment handlers]
    P --> DB
    P --> TG[Telegram Stars]
```

| Module | Responsibility |
|---|---|
| `demo_bot/config.py` | Environment-backed settings |
| `demo_bot/db.py` | Models + persistence functions |
| `demo_bot/llm.py` | OpenAI-compatible chat client |
| `demo_bot/personas.py` | Generic persona definitions |
| `demo_bot/middleware.py` | Session injection, dependencies, throttling |
| `demo_bot/handlers.py` | Start, persona switch, chat, status, reset, admin |
| `demo_bot/payments.py` | Stars invoice, pre-checkout, successful payment |
| `demo_bot/main.py` | Wiring and polling loop |

## Payment flow

```mermaid
sequenceDiagram
    participant U as User
    participant B as Bot
    participant T as Telegram
    participant DB as Database

    U->>B: /subscribe
    B->>U: product keyboard
    U->>B: buy:weekly
    B->>T: createInvoiceLink (XTR, 100 Stars)
    T-->>U: payment sheet
    U->>T: pay
    T->>B: pre_checkout_query
    B->>T: ok
    T->>B: successful_payment
    B->>DB: grant_purchase(charge_id)
    DB-->>B: inserted / duplicate
    B->>U: pass active
```

The charge ID is the idempotency key. A replay returns `False` from `grant_purchase` and does not create a second entitlement.

## Memory flow

1. The user sends a message.
2. The handler loads the last 10 messages for that user.
3. It prepends the active persona's system prompt.
4. It calls the LLM and stores both the user message and the reply.
5. `/reset` deletes the user's message rows.

Production notes: a rolling summary every N turns keeps long-term context without replaying the full transcript; old rows are trimmed to a fixed window.

## Scaling notes

- **SQLite → Postgres**: change `DB_PATH` to a Postgres URL and install `asyncpg`.
- **Throttle**: the demo keeps timestamps in process memory; use Redis for multiple instances.
- **Webhooks**: polling is fine for one process; switch to webhooks behind a reverse proxy for horizontal scaling.
- **Payments**: keep the `charge_id` unique constraint as the final guard, even if you add a queue.
- **Media**: image/video generation belongs in a worker queue, not the update handler.

## Testing strategy

The demo tests the DB invariants (idempotency, quota, ordering) without touching Telegram or the LLM. Handlers are thin enough to test with fake `session`/`llm` objects if needed.
