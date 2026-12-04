# Case Study: Starwig — Telegram AI Companion (Private Beta)

## Summary

Starwig is a bilingual Telegram AI companion product: ten AI-played characters, persistent conversation memory, daily free messages, and Telegram Stars subscriptions. I designed and built the bot end to end — conversation flow, memory, payments, quotas, safety, media generation, and deployment.

The production code and personas are private. This repository is a sanitized reference implementation that demonstrates the architecture and the payment/memory patterns.

## Problem

The target user wants an AI conversation that is always available, works without installing another app, and remembers prior chats. The operator needs to answer four questions on every message:

1. Is this user allowed to send another message?
2. Which persona are they talking to, and what is the context?
3. If they pay, how do we grant access exactly once?
4. How do we keep the conversation safe and the costs bounded?

## What I built

- **Ten personas** with distinct voices, bilingual (zh/en), switchable inline.
- **Memory**: recent turns are replayed to the model; a rolling summary keeps long-term context; old rows are trimmed.
- **Quota**: free messages per day, tracked per user per day.
- **Payments**: Telegram Stars invoices for 7-day and 30-day passes; `charge_id` is the idempotency key; entitlement expiry is stored separately from the purchase.
- **Safety**: moderation hook, user strikes, age confirmation, report and delete-me commands.
- **Media**: local ComfyUI/Z-Image portraits, DashScope video and voice replies.
- **Ops**: systemd service, SQLite backups, expiry reminders, structured logs.
- **Tests**: 127 automated tests across payment, quota, memory, i18n, and media handlers.

## Architecture

```mermaid
flowchart LR
    U[Telegram user] -->|update| D[aiogram Dispatcher]
    D --> M[Middlewares<br/>DB session · deps · throttle]
    M --> H[Handlers<br/>chat · status · admin]
    M --> P[Payments<br/>Stars invoice · pre-checkout · success]
    H --> DB[(SQLite)]
    P --> DB
    H --> LLM[Ollama / OpenAI-compatible]
    H --> MEDIA[ComfyUI · DashScope]
```

## Stack

Python 3.12 · aiogram 3 · SQLAlchemy 2 async · SQLite · Ollama / OpenAI-compatible LLM · ComfyUI / Z-Image · DashScope · Docker / systemd · pytest

## Results

- Shipped the complete product loop: onboarding → persona → chat → free quota → Stars payment → entitlement → admin.
- Payment replay is safe: the unique `charge_id` prevents double grants.
- The production codebase is roughly 7,000 lines with 127 tests; this reference implementation keeps the same invariants in a smaller surface.
- Status: private beta. No revenue or user-count claims are made here.

## What I would do next

- Add an English-language demo persona set for outbound sales.
- Move throttling and quotas to Redis for multi-instance deployment.
- Add a webhook deployment behind a reverse proxy.
- Add funnel analytics: start → first message → quota hit → checkout → paid.

## Note on this repository

This is not the production codebase. Production persona prompts, character assets, user data, growth operations, and deployment secrets are intentionally excluded. The goal is to show how the system is put together, not to redistribute the product.
