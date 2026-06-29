# Scheduled tasks

These two files are the **source of truth** for the coach's weekly automation:

- `friday-options.md` — Fridays 6 PM: proposes two exercises, asks which + when.
- `sunday-critique.md` — Sundays 8 PM: pulls your photo, critiques it, updates progress.

## Why these aren't installed by `install.sh`
They run inside the **Claude/Cowork app**, not on your Mac. They're registered with
Cowork's scheduler, which a shell script can't touch. So this is the one setup step
that stays manual — but it's a single sentence.

## How to register them
In Claude/Cowork, say:

> **"Set up my watercolor coach scheduled tasks from tools/scheduled-tasks/."**

Claude will read each file, substitute `<REPO_DIR>` with this repo's real path, and
create the two scheduled jobs (using the `taskId`, `schedule`, and prompt body in each
file's frontmatter). To change a cadence later, edit the `schedule:` cron line here and
ask Claude to update the task.

## Notes
- `<REPO_DIR>` is a placeholder so no personal path is committed to this public repo.
- All personal values (name, email, Drive folder) are read from `.env` at run time —
  never stored in these files.
