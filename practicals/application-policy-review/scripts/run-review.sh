#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

python3 "$script_dir/audit_applications.py" \
  --manual-namespace promotion-prod \
  "$root/practicals/kustomize-environment-promotion/applications/dev.yaml" \
  "$root/practicals/kustomize-environment-promotion/applications/prod.yaml"
