# Sanitization Notes

The production Starwig repository stays private. This `showcase/` directory is a separate, publishable reference implementation.

## Removed from the public copy

- production persona prompts, character names, and `characters.yaml`
- character artwork and generated portraits
- `data/starwig.db` and any user records
- growth/outreach documents, channel targets, and pricing experiments
- `.superpowers/` planning notes and internal task briefs
- `.env`, bot tokens, API keys, Telegram user session files
- production hostnames, analytics IDs, and payment configuration

## Kept

- the architecture and module boundaries
- idempotent payment/entitlement pattern
- quota and bounded-memory patterns
- generic demo personas (`coach`, `support`)
- tests for the invariants that matter
- Docker and deployment example

## Before publishing

1. Create a new public repo (do not flip the production repo to public).
2. Copy `showcase/` to the new repo root.
3. Add a license (MIT is a reasonable default; change if needed).
4. Add screenshots or a GIF to the README.
5. Add repo topics: `telegram-bot`, `aiogram`, `llm`, `telegram-stars`, `python`.
6. Pin the repo on GitHub and add it to LinkedIn/Upwork.
7. Record the 90-second demo described in `DEMO_SCRIPT.md`.

## Review checklist

- [ ] No `.env`, tokens, or session files
- [ ] No real user data
- [ ] No production persona prompts
- [ ] No internal growth/outreach docs
- [ ] README quickstart actually runs
- [ ] `pytest -q` passes
- [ ] Docker build succeeds
