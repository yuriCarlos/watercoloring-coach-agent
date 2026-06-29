# One-time setup: public GitHub repo + auto-push

> **Shortcut:** `./tools/install.sh` automates the local git wiring, plist generation,
> and launchd install (steps 1 and 5 below). The only parts that truly need you are
> creating the GitHub repo (step 3) and setting up auth (step 4). This doc is the full
> manual reference.

Run these once, from **Terminal on your Mac** (git works there; it doesn't in the
coach's sandbox). Copy-paste block by block.

```bash
cd ~/Projects/watercoloring-agent
```

## 1. Clear the stale lock + fix tracking
The first commit (made in the sandbox) left a lock behind and accidentally tracked
`.DS_Store`. Clean it up:

```bash
rm -f .git/*.lock .git/t1umlFZ
git rm --cached -q .DS_Store 2>/dev/null || true
git add -A
git commit -m "Coach setup: env-based config, hygiene, auto-push tooling"
```

## 2. Confirm there is NO PII in what you're about to push
`.env` and the generated `.plist` hold your email/Drive folder/name/home-path and are
gitignored. Double-check they won't be pushed, and that nothing else leaks PII:

```bash
git check-ignore .env tools/com.watercolor.coach.sync.plist   # should list both

# Scan tracked files for any of your private values (pulled from .env, not hardcoded):
vals=$(grep -v '^#' .env | cut -d= -f2- | grep -v '^$')
git grep -nIF "$vals" -- . ':!.env' && echo ">>> PII LEAK ABOVE <<<" || echo "clean — no PII tracked"
```
If it prints `clean`, you're good. (`.env` itself is fine — it's local.)

## 3. Create the public repo and push
Pick ONE option.

**Option A — GitHub CLI (easiest):**
```bash
brew install gh        # if you don't have it
gh auth login          # follow prompts (choose SSH or HTTPS)
gh repo create watercolor-coach --public --source=. --remote=origin --push
```

**Option B — manual:** create an empty public repo named `watercolor-coach` at
https://github.com/new (no README), then:
```bash
git branch -M main
git remote add origin git@github.com:YOURUSERNAME/watercolor-coach.git
git push -u origin main
```

## 4. Make pushes work without a password prompt
The background agent can't type a password. Use one of:
- **SSH** (with `git@github.com:...` remote): `ssh-keygen -t ed25519`, then add the
  public key at https://github.com/settings/keys. Test: `ssh -T git@github.com`.
- **HTTPS + keychain:** `git config --global credential.helper osxkeychain`, then do
  one manual `git push` and enter a Personal Access Token once; macOS remembers it.

Optionally record the remote in `.env`:
```bash
echo 'GIT_REMOTE=git@github.com:YOURUSERNAME/watercolor-coach.git' >> .env
```

## 5. Install the auto-push watcher (push on every change)
First generate your local plist from the template (fills in your folder path — this
generated file is gitignored because it contains your home path):
```bash
chmod +x tools/git-sync.sh
sed "s|__REPO_DIR__|$(pwd)|g" \
    tools/com.watercolor.coach.sync.plist.example \
    > tools/com.watercolor.coach.sync.plist
```
Then load it:
```bash
ln -sf "$(pwd)/tools/com.watercolor.coach.sync.plist" \
       ~/Library/LaunchAgents/com.watercolor.coach.sync.plist
launchctl load ~/Library/LaunchAgents/com.watercolor.coach.sync.plist
```
Now any change in the folder (a new exercise the coach writes, your feedback, etc.)
is committed and pushed within seconds. A 3-minute backstop catches anything missed.

## 6. Test it
```bash
date >> tools/sync.log          # make a trivial change
sleep 5
tail -n 3 tools/sync.log        # should show a "pushed" line
```
Check your GitHub repo — the change should be there.

## Managing the watcher later
```bash
# stop it
launchctl unload ~/Library/LaunchAgents/com.watercolor.coach.sync.plist
# start it again
launchctl load ~/Library/LaunchAgents/com.watercolor.coach.sync.plist
# watch what it's doing
tail -f tools/sync.log
```

## How the coach's exercises reach GitHub
The Friday/Sunday scheduled tasks only *write files* into this folder (they can't run
git). This watcher is what commits and pushes them — so a new `brief.md` + `example.png`
shows up in your public repo automatically, ready to read before Sunday.
