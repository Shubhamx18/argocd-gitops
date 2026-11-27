# 13 · Interview Questions & Answers

Short, clear answers to the most common ArgoCD / GitOps questions.

---

### Basics

**What is ArgoCD and how does it implement GitOps?**
A Kubernetes-native continuous delivery tool. It watches Git repos containing declarative manifests and makes sure the live cluster matches them, with automatic sync and self-healing.

**How is ArgoCD different from Jenkins?**
Jenkins is mainly a **CI** tool that *pushes* deployments. ArgoCD is a **CD** tool that uses a **pull-based** GitOps model with Git as the single source of truth, plus automatic drift detection and reconciliation.

**What's the difference between manual and automatic sync? When do you use each?**
- **Manual:** a person triggers each sync. Use in **production** for controlled releases.
- **Automatic:** applies changes as soon as Git changes. Use in **dev/test** for fast feedback.

**How does self-healing work?**
ArgoCD constantly compares the live cluster to Git. If something is changed or deleted by hand (e.g. a pod), it re-applies the manifests to restore the desired state.

---

### Troubleshooting scenarios

**An app shows `OutOfSync`. How do you troubleshoot?**
1. Confirm the Git change was committed and pushed.
2. Check ArgoCD can access both the repo and the cluster.
3. Read the sync logs for errors.
4. Validate the manifests (errors or Kubernetes API incompatibility).
5. Try a manual sync to confirm.

**A new version caused degraded pods. How do you roll back?**
Use the UI or CLI to roll back to a previous healthy revision, or **revert the Git commit**. ArgoCD reconciles the cluster to that version.

**All apps show `Unknown` health. What do you check?**
ArgoCD's permissions to query resources, any custom health checks, controller logs, cluster API connectivity, and CRD/version compatibility.

---

### Features

**What are Sync Waves?**
They set the **order** resources are deployed. Lower-numbered waves sync first, so namespaces/CRDs/databases come before the apps that depend on them.

**How do you do multi-cluster management?**
Register clusters with ArgoCD, then use **ApplicationSets with the cluster generator** to create and manage one app per cluster from a single template.

**How do you manage environment-specific config?**
Use **Helm** (per-environment values), **Kustomize** (overlays), or **Jsonnet**, all stored in Git, so config stays DRY across dev/staging/prod.

**How can Argo Rollouts help?**
It adds **canary** and **blue/green** deployments with traffic shifting, metric-based analysis (e.g. Prometheus) and automatic rollback.

**How do you automate container image updates?**
Use **ArgoCD Image Updater**. It watches the registry for new tags and commits the updated tag to Git. ArgoCD then syncs it.

---

### Operations & security

**How do you get alerted when an app becomes degraded?**
Deploy the **Notifications controller**, set a trigger on the health-degraded condition, and subscribe an email/Slack/Teams channel through the Application's annotations.

**How does ArgoCD handle secrets securely?**
It never stores plaintext secrets in Git. Integrate **Sealed Secrets, SOPS or HashiCorp Vault** so secrets are encrypted in Git and decrypted in the cluster at sync time.

**Security best practices for enterprise use?**
- **RBAC** with least privilege
- **SSO** via OAuth2/OIDC
- Encrypted secrets
- **HTTPS** everywhere
- **HA** deployment
- Regular permission audits and component updates
