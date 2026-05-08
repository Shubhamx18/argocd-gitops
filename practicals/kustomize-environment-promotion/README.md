# Environment promotion with Kustomize and Argo CD

Use one base for two isolated environments. Development reconciles automatically; production requires manual sync. This lab assumes Argo CD is installed in `argocd` and the repository is accessible.

## Validate

Run `bash scripts/validate.sh` from this directory. Requires kubectl with Kustomize support.

## Deploy

Publish these files to the repository's main branch first. Run `kubectl apply -f applications/`. Development syncs automatically. Run `argocd app sync promotion-prod` after reviewing the diff with `argocd app diff promotion-prod`.

## Promote

Change the development overlay image tag to an approved available tag, review and publish it, then verify readiness. Copy the same tag into production through a reviewed Git change. Review the production diff and sync manually. Tags are mutable; use verified digests for real production workloads.

## Cleanup

Delete the two Application objects, then delete the dedicated `promotion-dev` and `promotion-prod` namespaces only if they contain no unrelated workloads.
