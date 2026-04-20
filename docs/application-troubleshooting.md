# ArgoCD Application Troubleshooting

## Application Inspection

argocd app list
argocd app get APP_NAME
argocd app diff APP_NAME
argocd app history APP_NAME

## Common Application States

| State | Meaning |
|---|---|
| Synced | Live resources match desired configuration |
| OutOfSync | Live and desired configurations differ |
| Healthy | Application resources are healthy |
| Degraded | One or more resources are unhealthy |
| Progressing | Resources are still becoming ready |

## Kubernetes Diagnostics

kubectl get pods -A
kubectl get events -A
kubectl get applications -n argocd

## Operational Checklist

- Verify Git repository connectivity.
- Check the configured revision and manifest path.
- Inspect application controller logs.
- Review namespace and RBAC permissions.
- Review resource differences before synchronization.
- Prefer fixing desired configuration in Git.
- Review resource pruning before enabling it.
