# 🎨 Watercolor Coach

A self-running watercolor coaching system. An AI coach plans your learning path,
sends you one exercise a week, and critiques photos of your paintings — taking you
from absolute beginner to advanced, one Sunday at a time.

It runs on [Claude Cowork](https://claude.com/product/cowork). The coach lives in a
few markdown files; Cowork does the weekly work for you.

## ⚡ Setup — let Cowork do it

**Open this folder in Claude Cowork and say:**

> **"Read `COWORK-SETUP.md` and set everything up for me."**

Cowork will connect the tools, create your Drive inbox folder, fill in your config,
and schedule the weekly jobs — asking you only for the few things it can't do itself
(your name and calendar email, clicking *Connect*, and GitHub auth if you want it).

That's it. Everything below is just context.

## How it works

1. **Friday** — the coach proposes 2 exercise options for Sunday and asks which you
   want (and when you'll paint, to book your calendar).
2. **You pick** — the chosen exercise is written to `lessons/NN-slug/brief.md` with an
   `example.png` showing the target, and pushed to the repo so you can read it beforehand.
3. **You paint** (~30–40 min), photograph it, and drop the photo in your Google Drive inbox.
4. **Sunday evening** — the coach pulls the photo, critiques it against the brief,
   writes `feedback.md`, and updates your progress.

## What's in here

| Path | What it is |
|------|------------|
| `COWORK-SETUP.md` | The setup playbook Cowork follows to wire everything up. |
| `COACH.md` | The coach's instructions — its brain. |
| `CURRICULUM.md` | Full scratch→advanced path (18 stages, 4 phases). |
| `PROGRESS.md` | Where you are right now. Updated weekly. |
| `lessons/NN-slug/` | One folder per exercise: `brief.md`, `example.png`, `attempt.jpg`, `feedback.md`. |
| `tools/` | Example-image generator, scheduled-job definitions, and the GitHub auto-push installer. |
| `.env.example` | Config template — copy to `.env` and fill in (Cowork does this for you). |

## What it connects to

- **Google Drive** — ferries your painting photo off your phone for critique.
- **Google Calendar** — books your Sunday painting session.
- **GitHub** (optional) — version history + a daily auto-push of new exercises and feedback.

## Privacy

This repo is public. All personal data (your name, email, Google Drive folder) lives
only in `.env`, which is gitignored. **No PII is ever committed.**

## Manual setup (if you'd rather not use Cowork for it)

- Host-side (git + auto-push): run `./tools/install.sh`, see `tools/SETUP-GITHUB.md`.
- Weekly jobs: see `tools/scheduled-tasks/README.md`.
