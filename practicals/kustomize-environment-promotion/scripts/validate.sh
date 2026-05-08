#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for env in dev prod; do
  echo "Rendering $env"
  kubectl kustomize "overlays/$env"
done
