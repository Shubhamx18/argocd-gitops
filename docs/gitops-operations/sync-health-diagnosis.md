# Sync status versus application health

An application can be `Synced` but `Degraded`. Git reconciliation is not the same as successful workload startup.

| Observation | First checks |
| --- | --- |
| `OutOfSync`, `Healthy` | Revision, live/desired diff, sync policy, drift |
| `Synced`, `Degraded` | Pod readiness, events, container logs, probes |
| `Progressing` for a long time | Deployment rollout, scheduling, image pulls, readiness |
| Manifest generation error | Source path, Kustomize/Helm rendering, repository access |
| `Unknown` health | Controller access, custom resource health, app controller logs |

## Read-only commands

```bash
argocd app get APP_NAME
argocd app diff APP_NAME
kubectl get pods -n NAMESPACE
kubectl get events -n NAMESPACE --sort-by=.metadata.creationTimestamp
kubectl describe deployment DEPLOYMENT -n NAMESPACE
kubectl rollout status deployment/DEPLOYMENT -n NAMESPACE --timeout=30s
```

The `rollout status` command may return a nonzero status when the rollout has not completed. That is diagnostic information, not a reason to force a sync. Verify RBAC and correct namespace before accessing logs.

## Troubleshooting sequence

1. Capture the revision and sync/health status.
2. Inspect the Argo CD diff.
3. Check deployment, pod conditions, and Kubernetes events.
4. Identify the underlying problem before making a Git change.
5. Re-check both sync and health after a reviewed fix.
