#!/usr/bin/env bash
#
# git-sync.sh — commit any changes in the repo and push to GitHub.
# Runs on YOUR Mac (where git works), triggered by the launchd watch agent.
# Safe to run anytime: it does nothing if there are no changes.
#
set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO" || exit 1

LOG="$REPO/tools/sync.log"
log() { echo "$(date '+%Y-%m-%d %H:%M:%S')  $*" >> "$LOG"; }

# Clear any stale lock files left behind by other git processes.
rm -f .git/*.lock 2>/dev/null || true

# Make sure .env is never tracked, even if it slipped in somehow.
git rm --cached -q .env 2>/dev/null || true
git rm --cached -q .DS_Store 2>/dev/null || true

# Nothing changed? Exit quietly.
if [ -z "$(git status --porcelain)" ]; then
  exit 0
fi

git add -A
git commit -q -m "coach: auto-sync $(date '+%Y-%m-%d %H:%M')" || { log "commit failed"; exit 1; }

# Push to the current branch's upstream; set it up on first push.
BRANCH="$(git rev-parse --abbrev-ref HEAD)"
if git push -q 2>>"$LOG"; then
  log "pushed $BRANCH"
elif git push -q --set-upstream origin "$BRANCH" 2>>"$LOG"; then
  log "pushed + set upstream $BRANCH"
else
  log "push FAILED (check remote/auth — see SETUP-GITHUB.md)"
  exit 1
fi
