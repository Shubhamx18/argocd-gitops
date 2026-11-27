# 04 · First App Deployment

There are **three ways** to deploy an app with ArgoCD. They all end up creating the same thing: an **Application** resource. The difference is *where that definition lives*.

| Approach | How you create the app | Where the definition lives | GitOps? |
|---|---|---|---|
| **UI** (NGINX demo) | Click **New App** in the dashboard | Cluster only | No |
| **CLI** (Apache demo) | `argocd app create ...` | Cluster only | No |
| **Declarative** (Online Shop demo) | Write an **Application YAML** and apply it | **Git** + cluster | **Yes** |

**Key takeaway:**
- UI → fast and visual, good for learning. Not reproducible.
- CLI → scriptable, but still *imperative* (you tell it what to do, and nothing is saved in Git).
- **Declarative → the real GitOps way.** Version-controlled, reproducible, auditable. Use this in production.

---

## What is the Application CRD?

When you create an app from the UI or CLI, ArgoCD quietly generates an **Application** custom resource inside the cluster. The declarative approach simply means **you write that resource yourself and keep it in Git.**

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: online-shop-app
  namespace: argocd          # Applications must live in the argocd namespace
spec:
  project: default           # which Project this app belongs to
  source:
    repoURL: https://github.com/<you>/argocd-demos.git   # WHERE the manifests are
    targetRevision: main     # branch / tag
    path: declarative_approach/online_shop               # folder inside the repo
  destination:
    server: <cluster-url>    # WHICH cluster to deploy to
    namespace: default       # WHICH namespace
  syncPolicy:
    automated:
      prune: true            # delete what was removed from Git
      selfHeal: true         # undo manual changes
```

Read it as three questions: **source** (what to deploy), **destination** (where to deploy), **syncPolicy** (how to keep it in sync).

### Why declarative wins
- **Version-controlled**: changes are tracked in Git history.
- **Reproducible**: anyone can recreate the app by applying the YAML.
- **Auditable**: clear record of who changed what and when.
- **Git is the source of truth**, not the cluster.

---

## How each approach works

### UI approach
1. Connect your Git repo (Settings → Repositories).
2. Register the cluster (`argocd cluster add`).
3. New App → fill in repo, path, cluster, namespace → leave sync policy **Manual**.
4. App shows **OutOfSync** → click **Sync**.

With manual sync, every Git change needs another click on Sync.

### CLI approach
One command defines everything with flags: `--repo`, `--path`, `--dest-server`, `--dest-namespace`, `--sync-policy automated`, `--self-heal`, `--auto-prune`.

Flags map directly to the YAML fields above.

### Declarative approach
Write the Application YAML → `kubectl apply -f app.yml -n argocd`. ArgoCD takes it from there.

---

## What the demos prove

**1. Git change → cluster change.** Edit replicas in Git and push. With automated sync, ArgoCD detects it and updates the cluster. (With manual sync, it goes OutOfSync and waits for you.)

**2. Self-heal.**
- Delete a pod manually → recreated.
- `kubectl scale` to a different replica count → ArgoCD detects drift and scales back to what Git says.

> **The lesson:** the cluster can't drift from Git for long. Git always wins.

---

## Cluster registration
ArgoCD can only deploy to clusters it knows about. `argocd cluster add <kube-context>` registers one. The default cluster ArgoCD is installed in is called **`in-cluster`** (`https://kubernetes.default.svc`).

A newly added cluster shows status **Unknown** until its first application is deployed. This is normal.

---

## Handy CLI commands

| Command | Purpose |
|---|---|
| `argocd app list` | List apps |
| `argocd app get <app>` | Status, sync, health |
| `argocd app sync <app>` | Deploy / sync now |
| `argocd app rollback <app> <rev>` | Go back to a previous revision |
| `argocd app delete <app>` | Remove app |
| `argocd cluster add / list` | Manage clusters |
| `argocd repo add / list` | Manage repos |
