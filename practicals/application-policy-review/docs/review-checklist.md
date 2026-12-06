# Application policy review checklist

Before a promotion:
- [ ] Confirm the Application manifest points to the intended repository and revision.
- [ ] Check source `path`, destination namespace, and cluster/server selection.
- [ ] Confirm development sync policy and production manual-sync expectations.
- [ ] Inspect `prune` and `selfHeal`; understand what resources may be replaced or deleted.
- [ ] Check namespace auto-creation is intended.
- [ ] Render manifests with Kustomize and review Argo CD diff using the existing practical lab.
- [ ] Record real results; never imply an Application was deployed by running this offline audit.

## Expected findings for the existing promotion lab

`promotion-dev`: automated sync with prune enabled (review warning).
`promotion-prod`: manual sync, destination namespace `promotion-prod` (passes manual rule).

The unsafe fixture is deliberately configured with automated production sync. It should be rejected in the unit tests and must **never** be applied to a real cluster.

## Limitations

Passing this review does not validate CRDs against a live cluster, check RBAC, discover secrets, verify container images, or guarantee successful reconciliation. Cluster-side changes require separate authorization.
