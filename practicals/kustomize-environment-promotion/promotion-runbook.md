# Promotion and rollback checklist

1. Render both overlays and inspect the image, namespace and replicas.
2. Review the development change in Git and wait for Healthy/Synced.
3. Verify `kubectl -n promotion-dev rollout status deployment/promotion-demo`.
4. Promote the same tested image reference to production through review.
5. Inspect `argocd app diff promotion-prod` and manually sync.
6. Verify `kubectl -n promotion-prod rollout status deployment/promotion-demo`.
7. If verification fails, revert the promotion change in Git and sync production again. Do not rely on a cluster-only rollback to persist under GitOps.
