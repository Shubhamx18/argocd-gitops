#!/usr/bin/env bash
set -euo pipefail
case "${1:-}" in dev|prod) env="$1";; *) echo "Usage: bash scripts/verify-rollout.sh dev|prod" >&2; exit 2;; esac
ns="promotion-$env"
argocd app wait "$ns" --sync --health --timeout 180
kubectl -n "$ns" rollout status deployment/promotion-demo --timeout=180s
kubectl -n "$ns" get deployment,pods,service -l app=promotion-demo
kubectl -n "$ns" get deployment promotion-demo -o jsonpath='{.spec.template.spec.containers[0].image}'
printf '\n'
