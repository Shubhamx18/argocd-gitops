#!/usr/bin/env bash
set -euo pipefail
case "${1:-}" in dev|prod) env="$1";; *) echo "Usage: bash scripts/check-drift.sh dev|prod" >&2; exit 2;; esac
app="promotion-$env"
argocd app get "$app" --refresh >/dev/null
if argocd app diff "$app"; then
  echo "No drift detected"
else
  rc=$?
  echo "Diff detected or comparison failed (exit $rc)" >&2
  exit "$rc"
fi
