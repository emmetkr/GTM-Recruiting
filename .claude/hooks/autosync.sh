#!/bin/bash
# Stop hook: commit and push job-search changes to the private repo after each Claude turn.
# Pushes ONLY to emmetkr/GTM-Recruiting (CLAUDE.md non-negotiable 7). Never to any other remote.
# Cloud scheduled tasks run on a fresh checkout: never commit or push from there.
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] && exit 0
cd "$(dirname "$0")/../.." || exit 0

expected="https://github.com/emmetkr/GTM-Recruiting.git"
[ "$(git remote get-url origin 2>/dev/null)" = "$expected" ] || exit 0
[ "$(git remote | wc -l | tr -d ' ')" = "1" ] || exit 0

if [ -n "$(git status --porcelain)" ]; then
  git add -A
  # Skills or the integrations registry changed: re-render docs/integrations.md (warns, never blocks).
  if git diff --cached --name-only | grep -qE '^\.claude/skills/.*/SKILL\.md$|^docs/integrations\.json$'; then
    python3 scripts/integrations.py hook
    git add docs/integrations.md
    # Same trigger: rebuild the skills catalog and push it to the Notion "Skills" page.
    # Runs in the background so the hook stays fast; a failure only leaves a log line.
    python3 scripts/skills_catalog.py render >/dev/null 2>&1
    git add docs/skills.md
    (python3 scripts/skills_catalog.py push >/tmp/skills_catalog_push.log 2>&1 \
      || echo "$(date '+%F %T') push failed" >>/tmp/skills_catalog_push.log) &
  fi
  # Secret guard: never auto-commit key or credential files, even if .gitignore misses them.
  bad=$(git diff --cached --name-only | grep -E '(^|/)\.env|\.pem$|\.key$|id_rsa|credentials|secret' || true)
  if [ -n "$bad" ]; then
    git reset -q
    echo "{\"systemMessage\": \"autosync skipped: possible secret file staged ($bad). Commit by hand.\"}"
    exit 0
  fi
  n=$(git diff --cached --name-only | wc -l | tr -d ' ')
  files=$(git diff --cached --name-only | head -4 | sed 's#.*/##' | paste -sd ',' - | sed 's/,/, /g')
  [ "$n" -gt 4 ] && files="$files, +$((n - 4)) more"
  git commit -q -m "auto $(date '+%Y-%m-%d %H:%M'): $files" || exit 0
fi

# Push anything not yet on GitHub.
if [ -n "$(git rev-list '@{u}..HEAD' 2>/dev/null)" ]; then
  git push -q origin HEAD 2>/dev/null || echo '{"systemMessage": "autosync: push to GTM-Recruiting failed. Run git push by hand."}'
fi
exit 0
