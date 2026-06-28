# Watercolor Coach

A self-running watercolor coaching system. Claude acts as the coach: it plans the
learning path, sends weekly exercises, and critiques photos of your paintings.

## How it works
1. **Friday** — coach proposes 2 exercise options for Sunday and asks which you want
   (and when you'll paint, to book your calendar).
2. **Sunday ~6am** — chosen exercise is written to `lessons/NN-slug/brief.md`.
3. **You paint** (~30–40 min), photograph it, drop the photo in the Google Drive
   folder `Watercolor-Coach-Inbox`.
4. **Sunday evening** — coach pulls the photo, critiques it against the brief,
   writes `feedback.md`, and updates your progress.

## Files
- `COACH.md` — the coach's instructions (its brain). Read first every run.
- `CURRICULUM.md` — full scratch→advanced learning path.
- `PROGRESS.md` — where you are right now. Updated weekly.
- `lessons/NN-slug/` — one folder per exercise: `brief.md`, `attempt.jpg`, `feedback.md`.

## Integrations
- **Google Drive** — ferries your painting photo off your phone.
- **Google Calendar** — books your Sunday painting session.
- Messaging channel for the Friday back-and-forth: TBD (see chat).
