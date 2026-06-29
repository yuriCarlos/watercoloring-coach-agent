# COWORK-SETUP.md — setup playbook for Claude (Cowork)

**You are Claude, running in Cowork. The user has opened this repo and asked you to
set it up.** Follow the steps below in order. Do the work yourself with your tools;
only ask the user for things you genuinely can't do (their name/email, clicking
Connect buttons, GitHub auth). Keep them informed but don't make them do busywork.

This repo is a self-running watercolor coaching system. By the end of setup it should:
connect Google Drive + Google Calendar, have a Drive inbox folder, a filled-in `.env`,
two weekly scheduled jobs, and (optionally) a public GitHub repo with daily auto-push.

> **Privacy rule:** this repo is PUBLIC. All personal data lives only in `.env`
> (gitignored). Never write the user's name, email, or folder IDs into any other file.
>
> **Keep this file current:** if you ever change the system in a way that adds or alters
> a setup step (new connector, job, config key, resource, or manual step), update this
> file in the same change. See `CLAUDE.md` for the full maintenance rule.

---

## Step 0 — Orient
- Make sure you have file access to this repo folder. If not, request directory access.
- Skim `COACH.md`, `CURRICULUM.md`, and `PROGRESS.md` so you understand the system.
- Confirm the repo's absolute path; you'll need it (call it `<REPO_DIR>`).

## Step 1 — Connect the required connectors
The coach needs two Google connectors:
- **Google Drive** — to read the user's painting photos.
- **Google Calendar** — to book painting sessions.

Search the connector registry and, for any not already connected, show the user
Connect buttons (suggest_connectors). Wait until both are connected before continuing.
If only some are connected, continue with what you can and note what's pending.

## Step 2 — Create / fill `.env`
- If `.env` does not exist, copy `.env.example` to `.env`.
- Ask the user (use a multiple-choice question where natural, free text otherwise) for:
  - `STUDENT_NAME` — what the coach should call them.
  - `COACH_EMAIL` — the Google Calendar (email) to book sessions on.
- Leave `DRIVE_INBOX_FOLDER_ID` / `_URL` for Step 3.
- `SYNC_HOUR` / `SYNC_MINUTE` default to 22:00 — fine unless the user wants another time.
- Write these into `.env` only. Never commit `.env`.

## Step 3 — Create the Google Drive inbox folder
Using the Google Drive connector:
- Check whether a folder named `Watercolor-Coach-Inbox` already exists
  (`search_files` with `mimeType = 'application/vnd.google-apps.folder'`).
- If not, create it (`create_file`, mimeType `application/vnd.google-apps.folder`).
- Write its real folder ID and view URL into `.env` as `DRIVE_INBOX_FOLDER_ID` and
  `DRIVE_INBOX_FOLDER_URL`.
- Tell the user: this is where they drop painting photos from their phone.

## Step 4 — Register the two weekly scheduled jobs
The job definitions live in `tools/scheduled-tasks/`. For each file
(`friday-options.md`, `sunday-critique.md`):
- Read its frontmatter: `taskId`, `schedule` (a cron expression, local time), and
  `description`. The prompt body is everything after the frontmatter.
- Substitute every `<REPO_DIR>` placeholder in the body with this repo's real
  absolute path.
- Create a scheduled task with that `taskId`, the cron `schedule`, the `description`,
  and the substituted body as the prompt.
- If a task with that `taskId` already exists, update it instead of duplicating.

After creating both, recommend the user click **"Run now"** once on each task so the
Google Drive / Calendar permissions get pre-approved (otherwise the first real run
will pause on a permission prompt).

## Step 5 — Git + GitHub (optional)
Ask the user whether they want version history / a public GitHub repo. If **no**,
skip this — the system works fine on local files alone.

If **yes**, explain that git and GitHub auth must run on their Mac (you can't
authenticate as them), then guide them:
- Create the GitHub repo themselves and add the remote:
  `git remote add origin <url>` (then a first `git push -u origin main`).
- Set up non-interactive auth (SSH key or token in keychain) per
  `tools/SETUP-GITHUB.md` — required so the background agent can push without a prompt.
- Run `./tools/install.sh` — it wires up git, generates the launchd plist, and
  installs the daily auto-push agent (`tools/git-sync.sh`, default 22:00). It uses the
  existing `origin` remote; `GIT_REMOTE` in `.env` is optional (only set it if you want
  the script to configure the remote for them).
- Remind them: the scheduled jobs only *write files*; the launchd agent is what pushes
  them to GitHub once a day, running as their macOS user with their credentials.

## Step 6 — Verify and summarize
- Confirm `.env` has `STUDENT_NAME`, `COACH_EMAIL`, and `DRIVE_INBOX_FOLDER_ID` filled.
- List scheduled tasks and confirm both `watercolor-friday-options` and
  `watercolor-sunday-critique` exist with the right cron times.
- Make one cheap call to Drive and Calendar to confirm they respond.
- Give the user a short summary of what's live and what (if anything) still needs them:
  clicking Connect, clicking "Run now", or finishing GitHub auth.

## What you cannot automate (tell the user plainly)
- Clicking **Connect** on connectors and **Run now** on tasks — these are their clicks.
- **GitHub account + auth** — repo creation and credentials live on their machine.
Everything else, do for them.
