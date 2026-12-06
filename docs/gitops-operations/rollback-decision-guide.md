# GitOps rollback decision guide

A GitOps rollback means returning the **desired state in Git** to a known-good revision and allowing reconciliation. It does not automatically roll back persistent data or external services.

## When a release fails

1. Assess impact and whether the change is still being reconciled.
2. Identify the last known-good Git revision and the files that changed.
3. Inspect application history and Kubernetes events.
4. Prepare a revert in a feature branch and review its rendered manifests.
5. Merge the approved revert through the normal review process.
6. Verify sync state, workload health, and service behavior.

## Read-only evidence collection

```bash
argocd app history APP_NAME
argocd app get APP_NAME
argocd app diff APP_NAME
kubectl rollout history deployment/DEPLOYMENT -n NAMESPACE
```

Do not assume `argocd app rollback` is a durable remediation when auto-sync is enabled: Git may reconcile the application forward again. Database migrations, PVC data, and schema compatibility require a separate recovery plan.

## Review questions

- Does the proposed revision contain the exact prior deployment configuration?
- Will reverting prune resources or reintroduce insecure settings?
- Does the workload remain compatible with persistent state?
- Who will verify the service after reconciliation?
