# Publish Checklist

The production Starwig repository stays private. Publish this `showcase/` directory as a **new public repository**.

## 1. Review before publishing

- Read `SANITIZATION.md` and confirm nothing private is included.
- Run `pytest -q` (should be 3 passed).
- Run `docker compose build` if Docker is available.
- Add 2–4 screenshots or a short GIF to `assets/` and reference them in `README.md`.

## 2. Create the public repo

```bash
cd /home/brian/projects/starwig.online/showcase

git init
git add .
git commit -m "Initial commit: Telegram AI persona bot reference implementation"
git branch -M main

gh repo create brianwang/tg-ai-persona-bot \
  --public \
  --description "Sanitized Telegram AI persona bot: aiogram 3, async SQLAlchemy, Telegram Stars payments, bounded memory, Docker" \
  --source=. \
  --remote=origin \
  --push
```

If `gh` is not authenticated, create the repo in the GitHub UI and push manually.

## 3. GitHub settings

```bash
gh repo edit brianwang/tg-ai-persona-bot \
  --add-topic telegram-bot \
  --add-topic aiogram \
  --add-topic llm \
  --add-topic telegram-stars \
  --add-topic python \
  --add-topic sqlalchemy
```

- Pin the repo on your profile.
- Add the repo link to LinkedIn, Upwork, and your resume.
- Add a `LICENSE` file (MIT is included as a starting point).

## 4. Demo video

Follow `DEMO_SCRIPT.md`. Record 90 seconds, upload unlisted to YouTube or Loom, and put the link at the top of the README.

## 5. Upwork / LinkedIn

Use `RESUME_BULLETS.md` for the title, overview, and proposal opener. Keep the production repo private; share it only under NDA or a paid trial.

## 6. Do not

- Do not flip the production repo to public.
- Do not commit `.env`, `data/`, or any user records.
- Do not claim user counts or revenue that are not real.
