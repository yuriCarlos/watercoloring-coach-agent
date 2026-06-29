#!/usr/bin/env bash
#
# install.sh — one-command setup for the Watercolor Coach repo (macOS).
#
# Automates everything that CAN be done from a shell:
#   - creates .env from the template (if missing)
#   - cleans up git, wires the GitHub remote, makes a first commit/push
#   - generates your local launchd plist and installs the daily auto-push agent
#
# It does NOT (and cannot) create the Cowork scheduled jobs — those live in the
# Claude/Cowork app. See tools/scheduled-tasks/README.md for that one step.
#
# Safe to run repeatedly (idempotent).
#
set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO" || exit 1

say()  { printf '\033[1;34m▸ %s\033[0m\n' "$*"; }
ok()   { printf '\033[1;32m✓ %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m! %s\033[0m\n' "$*"; }

# ---------------------------------------------------------------------------
# 0. Prereqs
# ---------------------------------------------------------------------------
[ "$(uname)" = "Darwin" ] || { warn "This installer targets macOS (launchd)."; }
command -v git >/dev/null || { warn "git not found — install Xcode tools first."; exit 1; }

# ---------------------------------------------------------------------------
# 1. Config (.env)
# ---------------------------------------------------------------------------
if [ ! -f .env ]; then
  cp .env.example .env
  warn "Created .env from template. Open it, fill in your details, then re-run:"
  warn "    \$EDITOR \"$REPO/.env\"  &&  ./tools/install.sh"
  exit 0
fi
# Load it (export every var).
set -a; # shellcheck disable=SC1091
source .env; set +a
ok ".env loaded"

# ---------------------------------------------------------------------------
# 2. Git: init, clean up, remote
# ---------------------------------------------------------------------------
[ -d .git ] || { git init -q; ok "git repo initialised"; }
rm -f .git/*.lock 2>/dev/null || true
git rm --cached -q .env 2>/dev/null || true
git rm --cached -q .DS_Store 2>/dev/null || true
git rm --cached -q tools/com.watercolor.coach.sync.plist 2>/dev/null || true

if [ -n "${GIT_REMOTE:-}" ]; then
  # Optional convenience: configure origin from .env.
  if git remote get-url origin >/dev/null 2>&1; then
    git remote set-url origin "$GIT_REMOTE"
  else
    git remote add origin "$GIT_REMOTE"
  fi
  ok "remote 'origin' -> $GIT_REMOTE"
elif git remote get-url origin >/dev/null 2>&1; then
  ok "using your existing 'origin' remote ($(git remote get-url origin))"
else
  warn "No 'origin' remote yet. Create your GitHub repo, then:  git remote add origin <url>"
  warn "(GIT_REMOTE in .env is optional — only needed if you want this script to set it.)"
fi

# ---------------------------------------------------------------------------
# 3. Generate the launchd plist from the template
# ---------------------------------------------------------------------------
SYNC_HOUR="${SYNC_HOUR:-22}"
SYNC_MINUTE="${SYNC_MINUTE:-0}"
chmod +x tools/git-sync.sh
sed -e "s|__REPO_DIR__|$REPO|g" \
    -e "s|__SYNC_HOUR__|$SYNC_HOUR|g" \
    -e "s|__SYNC_MINUTE__|$SYNC_MINUTE|g" \
    tools/com.watercolor.coach.sync.plist.example \
    > tools/com.watercolor.coach.sync.plist
ok "generated tools/com.watercolor.coach.sync.plist (daily at ${SYNC_HOUR}:$(printf '%02d' "$SYNC_MINUTE"))"

# ---------------------------------------------------------------------------
# 4. Install + (re)load the launchd agent
# ---------------------------------------------------------------------------
if [ "$(uname)" = "Darwin" ]; then
  AGENTS="$HOME/Library/LaunchAgents"
  mkdir -p "$AGENTS"
  ln -sf "$REPO/tools/com.watercolor.coach.sync.plist" \
         "$AGENTS/com.watercolor.coach.sync.plist"
  launchctl unload "$AGENTS/com.watercolor.coach.sync.plist" 2>/dev/null || true
  launchctl load   "$AGENTS/com.watercolor.coach.sync.plist"
  ok "auto-push agent loaded (logs: tools/sync.log)"
else
  warn "Not macOS — skipped launchd. On Linux, add a daily cron entry calling tools/git-sync.sh."
fi

# ---------------------------------------------------------------------------
# 5. First commit (push only if auth is ready)
# ---------------------------------------------------------------------------
git add -A
if ! git diff --cached --quiet; then
  git commit -q -m "Watercolor Coach setup via install.sh"
  ok "committed current state"
fi
if git remote get-url origin >/dev/null 2>&1; then
  BRANCH="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo main)"
  git branch -M "$BRANCH"
  if git push -q -u origin "$BRANCH" 2>/dev/null; then
    ok "pushed to origin/$BRANCH"
  else
    warn "Push didn't go through — set up GitHub auth (SSH key or token in keychain),"
    warn "then run: git push -u origin $BRANCH   (see tools/SETUP-GITHUB.md §4)"
  fi
fi

echo
ok "Host setup complete."
echo
say "Remaining manual step (one-time): register the two Cowork scheduled jobs."
echo "   In Claude/Cowork, just say:  \"Set up my watercolor coach scheduled tasks\""
echo "   (definitions live in tools/scheduled-tasks/). That part can't be scripted."
