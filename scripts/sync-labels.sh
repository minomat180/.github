#!/usr/bin/env bash
# Create or update the shared issue labels in one or more repos, and remove GitHub's default
# labels that this workflow does not use (only when no issue or pull request carries them).
# Usage: sync-labels.sh OWNER/REPO [OWNER/REPO ...]
set -euo pipefail

label() { gh label create "$2" -R "$1" --color "$3" --description "$4" --force >/dev/null; }

UNUSED_DEFAULTS=("bug" "enhancement" "good first issue" "help wanted" "invalid" "question" "documentation" "accessibility")

for repo in "$@"; do
  label "$repo" "P0-critical" b60205 "Data loss, a security hole, or the thing is down: drop everything"
  label "$repo" "P1-high"     d93f0b "Silently wrong or unusable in something that is in use"
  label "$repo" "P2-medium"   fbca04 "Real defect or clearly valuable change, no silent harm"
  label "$repo" "P3-low"      0e8a16 "Cosmetic, rare, or nice to have"
  label "$repo" "needs-owner" 000000 "Waits for the owner's decision before anyone starts"
  label "$repo" "tracking"    0052cc "Parent issue that groups related issues"
  label "$repo" "security"    5319e7 "Exposure of secrets, personal data or access"
  removed=0
  for old in "${UNUSED_DEFAULTS[@]}"; do
    gh label list -R "$repo" --limit 200 --json name --jq '.[].name' | grep -Fxq "$old" || continue
    used=$(gh api -X GET search/issues -f q="repo:$repo label:\"$old\"" --jq .total_count)
    if [ "$used" = "0" ]; then
      gh label delete "$old" -R "$repo" --yes >/dev/null && removed=$((removed + 1))
    else
      echo "  kept '$old' in $repo: $used issue(s) or PR(s) use it"
    fi
    sleep 2  # the search API allows 30 requests a minute
  done
  echo "ok $repo (removed $removed default labels)"
done
