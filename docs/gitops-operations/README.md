# GitOps operational review notes

These read-only checklists extend the existing Argo CD practicals without changing manifests, synchronization policies, or application behavior. They are intended for lab reviews and manual troubleshooting.

## Suggested review order

1. [Application preflight](application-preflight.md) — check revision, path, destination, and diff before a sync.
2. [Sync and health diagnosis](sync-health-diagnosis.md) — distinguish desired-state differences from workload failure.
3. [Rollback decision guide](rollback-decision-guide.md) — choose a Git revert rather than undocumented live edits.
4. [Environment review template](environment-review-template.md) — capture evidence and observations for dev/prod.

## Scope and safety

Commands containing placeholders such as `APP_NAME`, `NAMESPACE`, and `DEPLOYMENT` must be adapted to the user's test cluster. The examples inspect state only. No command in these notes applies or deletes resources. Avoid putting credentials or sensitive diffs into public issue threads.
