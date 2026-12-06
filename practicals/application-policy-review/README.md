# Argo CD Application policy preflight

This read-only lab checks **Application manifest configuration** before a GitOps promotion. It complements the existing `practicals/kustomize-environment-promotion` lab and does not apply, synchronize, prune, or change any Kubernetes resource.

## Setup and run

From the repository root:

```bash
python3 -m pip install -r practicals/application-policy-review/requirements.txt
bash practicals/application-policy-review/scripts/run-review.sh
python3 -m unittest discover -s practicals/application-policy-review/tests -v
```

`run-review.sh` checks the real `promotion-dev` and `promotion-prod` manifests from this repository, including a rule that production must remain manually synced. It reads files only. **No cluster credentials or Argo CD instance are required.**

To check another Application:

```bash
python3 practicals/application-policy-review/scripts/audit_applications.py --manual-namespace YOUR_PROD_NAMESPACE path/to/application.yaml
```

This is a small preflight, not a complete admission policy or proof of security. Review rendered Kubernetes resources and Argo CD diffs before any deployment.

## What gets checked

- Kind is `Application`; metadata name and namespace are present.
- Source repository, revision, and manifest path are present.
- Destination cluster selector and namespace are present.
- Explicitly protected production namespaces must not use automated sync.
- An automated Application with `prune: true` gets a warning because deletion needs review.
- Namespace auto-creation is called out for manual review.

The tool reports configuration findings only and **never prints environment variables or Secret values**.
