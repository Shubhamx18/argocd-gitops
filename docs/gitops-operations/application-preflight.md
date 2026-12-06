# Argo CD application preflight

Use this checklist before approving manual sync or changing a Git revision.

## Inspect existing desired state

```bash
argocd app get APP_NAME
argocd app diff APP_NAME
argocd app history APP_NAME
kubectl get applications.argoproj.io APP_NAME -n argocd -o yaml
```

Check the configured repository URL, target revision, and manifest directory. Make sure the destination cluster and namespace are correct. Inspect both removed and added resources in the diff, particularly Secrets, storage, ingress, service selectors, and namespace-scoped RBAC.

## Decide whether to sync

- `Synced`: desired and observed configurations match; no sync is necessary solely to clear the label.
- `OutOfSync`: compare before syncing, because drift can be intentional or unexpected.
- Check whether automatic prune and self-heal are enabled: the application may reconcile without a manual action.
- Confirm that image tags or digests resolve to the intended release.
- Coordinate with the service owner for changes to database and persistent storage.

## Record evidence

Record revision, intended target environment, summary of diff, approval, and any rollback reference. Do **not** copy credential values into the review record.
