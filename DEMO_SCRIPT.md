# 90-Second Demo Script

Goal: show that the bot is a complete product loop, not a chat demo.

## Shot list

| Time | Screen | Narration |
|---|---|---|
| 0–8s | Landing page / bot profile | “This is Starwig — a Telegram AI companion with ten personas, memory, and subscriptions.” |
| 8–20s | `/start` → persona keyboard → choose a persona | “Users pick a persona inline. No app install, no signup form.” |
| 20–40s | Chat: mention a detail, then ask a follow-up that requires memory | “It remembers the conversation. Here I mention my goal, then ask a follow-up — the reply uses the earlier context.” |
| 40–55s | `/status` → free quota → `/subscribe` → Stars sheet | “Free users get a daily quota. A 7-day pass is 100 Stars, handled entirely inside Telegram.” |
| 55–70s | Successful payment → `/status` shows active pass | “The payment handler is idempotent: the charge ID is the key, so a replay cannot grant twice.” |
| 70–82s | Admin: `/grant`, logs, tests | “Admins can grant passes, and the critical paths are covered by tests.” |
| 82–90s | GitHub repo / architecture diagram | “The sanitized reference implementation and architecture notes are on GitHub. Link below.” |

## Recording tips

- Record at 1440×900 or 1280×720; keep the Telegram window clean.
- Use a demo bot with a test LLM; do not show real user data.
- Pre-seed a short conversation so the memory demo is quick.
- Add captions for the key claims: “idempotent payments”, “bounded memory”, “127 tests”.
- Keep it under 90 seconds; Upwork clients rarely watch longer.

## One-line CTA

“If you need a Telegram bot with real payments and memory, send me the flow — I’ll reply with a fixed-scope plan.”
