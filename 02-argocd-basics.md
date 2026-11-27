# 02 · ArgoCD Basics

## Why ArgoCD?

- **Kubernetes-native**: it is itself a Kubernetes controller.
- **GitOps by design**: Git is the source of truth.
- **Multi-cluster**: one ArgoCD can manage many clusters.
- **UI + CLI + API**: visual dashboard plus automation.
- **Secure**: runs in-cluster, supports RBAC, SSO, audit logs.
- **Part of the Argo Project** (Workflows, Rollouts, Events).

## ArgoCD vs Flux vs Jenkins X

| Tool | Good at | Weak at |
|---|---|---|
| **ArgoCD** | UI, multi-cluster, app-centric model, notifications | Heavier, mainly Kubernetes-only |
| **Flux** | Lightweight, GitOps-first, Helm/Kustomize | No real UI |
| **Jenkins X** | CI + GitOps combined (Tekton) | Complex, heavy, less adopted |

---

## Architecture

Four parts to understand:

| Component | Role |
|---|---|
| **API Server** | Front door for UI, CLI and API calls. Handles authentication and RBAC. |
| **Repo Server** | Talks to Git. Fetches and renders manifests (plain YAML, Helm, Kustomize) and caches them. |
| **Application Controller** | **The brain.** Compares *desired state* (Git) with *live state* (cluster). If different, it syncs. Also tracks health. |
| **UI / CLI** | Dashboard and the `argocd` command line. |

**Flow:** Repo Server reads Git → gives manifests to Controller → Controller compares with cluster → applies changes if out of sync.

---

## Key Concepts

### Application
The core object. It links **Git repo + path → cluster + namespace**. One Application = one deployed app.

### Project
A logical group of Applications. Controls which repos, clusters and namespaces its apps may use. Think of it as a team boundary.

### Health status vs Sync status
These are two different things.

**Sync status:** does the cluster match Git? (`Synced` / `OutOfSync`)

**Health status:** is the app actually working?

| Health | Meaning |
|---|---|
| Healthy | Running fine |
| Progressing | Still rolling out |
| Degraded | Broken (e.g. CrashLoopBackOff) |
| Missing | Expected resource not found |

An app can be `Synced` but `Degraded` (Git applied correctly, but the pods crash).

### Rollback
ArgoCD keeps app history, so you can go back to a previous good revision.

### Auto-healing (self-heal)
If someone changes the cluster by hand (e.g. deletes a pod), ArgoCD notices the drift and restores what Git says.

---

## Sync

**Sync** = making the cluster match Git.

### Sync policy
- **Manual**: a person triggers the sync (UI button or `argocd app sync`). Good for production, where releases are controlled.
- **Automatic**: ArgoCD syncs as soon as Git changes. Good for dev/test.

Two switches on automatic sync:
- **prune**: delete cluster resources that were removed from Git.
- **selfHeal**: undo manual changes made in the cluster.

### Sync waves
Control **order**. Lower wave numbers sync first (e.g. namespace and database before the app).

### Sync hooks
Run jobs at specific moments of a sync:

`PreSync` → `Sync` → `PostSync`, and `SyncFail` if it fails.

### Useful sync options
| Option | What it does |
|---|---|
| Auto-Create Namespace | Creates the target namespace if missing |
| Prune Last | Deletes old resources at the very end (safer) |
| Apply Out of Sync Only | Only applies resources that changed |
| Respect Ignore Differences | Doesn't overwrite fields you told it to ignore |
| Server-Side Apply | Uses Kubernetes server-side merge |
| Skip Schema Validation | Skips Kubernetes schema check |
| `--replace` (flag) | Force re-create instead of patch |

---

## Summary

- GitOps = Git as source of truth.
- ArgoCD = continuous reconciliation between Git and the cluster.
- 3 core pieces: **API Server, Repo Server, Application Controller**.
- Core ideas: Application, Project, Sync, Health, Rollback, Self-heal.
