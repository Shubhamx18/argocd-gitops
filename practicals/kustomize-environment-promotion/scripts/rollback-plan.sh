#!/usr/bin/env bash
set -euo pipefail
root=$(git rev-parse --show-toplevel)
cd "$root"
path=practicals/kustomize-environment-promotion/overlays/prod/kustomization.yaml
[[ $# -eq 1 ]] || { echo "Usage: bash scripts/rollback-plan.sh KNOWN_GOOD_REVISION" >&2; exit 2; }
rev=$(git rev-parse --verify --end-of-options "$1^{commit}")
git show "$rev:$path" >/dev/null
echo "Review proposed rollback (working tree to known-good revision):"
git diff -R "$rev" -- "$path"
printf 'After review, restore only the production overlay:\n  git restore --source=%s -- %s\n' "$rev" "$path"
echo "Render, review, commit and push the change, then manually sync promotion-prod."
