# CLAUDE.md — rules for working on this repo

Notes for any Claude/Cowork session that edits this project.

## 🔒 Keep the setup self-updating (most important rule)
`COWORK-SETUP.md` is the single source of truth for how this system gets installed
and wired up. **Whenever you make a change that affects setup, update
`COWORK-SETUP.md` in the same change — never leave it stale.**

This applies whenever you:
- add, remove, or rename a **connector** the system depends on;
- add or change a **scheduled job** (new task, new cron time, new `tools/scheduled-tasks/` file);
- add or change a **config key** (anything in `.env` / `.env.example`);
- change the **Drive folder**, calendar usage, or any external resource that must be created;
- change the **git / auto-push** install flow (`install.sh`, the launchd plist, `SETUP-GITHUB.md`);
- add any **new manual step** the user must perform.

When you touch setup, check whether these also need updating to stay consistent:
`.env.example`, `tools/install.sh`, `tools/scheduled-tasks/*`, `tools/SETUP-GITHUB.md`,
and the file map in `README.md`. After updating, re-run the verification in
`COWORK-SETUP.md` Step 6 so the docs match reality.

A good test: *could a brand-new user, on a fresh clone, get fully set up using only
`COWORK-SETUP.md`?* If your change breaks that, the change isn't done until the setup
file is fixed.

## 🙈 Privacy
This repo is **public**. Personal data (name, email, Drive folder ID, home paths) lives
only in `.env` and the generated launchd plist — both gitignored. Never write PII into
any committed file. Use `<REPO_DIR>` / `.env` placeholders instead. Run a PII scan
before considering any change complete.

## 🧩 How the pieces fit
- `COACH.md` / `CURRICULUM.md` / `PROGRESS.md` — the coach's brain and state.
- `tools/scheduled-tasks/*.md` — source of truth for the weekly Cowork jobs.
- `tools/make_example.py` — generates each lesson's `example.png`.
- `tools/install.sh` + launchd plist — host-side git auto-push (daily).
- Scheduled jobs only *write files*; the launchd agent pushes them to GitHub.
