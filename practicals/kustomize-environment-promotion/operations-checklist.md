# Deployment verification and recovery

Run from this lab directory with kubectl configured for the intended cluster and the Argo CD CLI authenticated. Deploy the existing Applications first.

## Verify a promotion

1. Run `bash scripts/verify-rollout.sh dev` before promoting the tested image.
2. Review `bash scripts/check-drift.sh prod` before manually syncing production. A pending Git change can legitimately produce a diff.
3. Run `argocd app sync promotion-prod` after approval.
4. Run `bash scripts/verify-rollout.sh prod` and check the image reference.
5. Inspect application logs and service endpoints if readiness fails.

## Recover a failed promotion

Identify a known-good Git revision using `git log -- overlays/prod/kustomization.yaml`. Run `bash scripts/rollback-plan.sh REVISION` with that revision. This script is read-only and prints the proposed change and restore command. Review the diff; restoring the entire overlay can also change replica counts. Preserve unrelated changes manually if necessary.

After applying the reviewed restore, run `bash scripts/validate.sh`, commit the reviewed change, push and manually sync production. Verify the rollout again. If the failure originated in the shared base, review and revert the relevant base changes as well. Do not rely on a cluster-only rollback as the Git source remains authoritative.

## Expected results

- Both applications report Synced and Healthy after deployment.
- Development has one replica and production has two, unless intentionally changed.
- Drift check exits nonzero for differences or CLI errors.
- Rollback planning does not modify Git or Kubernetes.

These are expected outcomes, not recorded live test results.
