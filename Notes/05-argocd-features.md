# 05 · ArgoCD Features (Intermediate)

These features take ArgoCD from "deploy one app" to **production-grade, multi-team, multi-cluster GitOps**.

1. Projects
2. App of Apps
3. Multi-cluster
4. ApplicationSets
5. Config management (Helm / Kustomize / Jsonnet)

---

## 1. Projects (multi-team isolation + RBAC)

A **Project** is a logical group of applications. Think of it as a **namespace for apps** inside ArgoCD.

Without projects, every app shares the same global permissions. A project lets you restrict:

| Restriction | Example |
|---|---|
| **What** can be deployed | Only trusted Git repos |
| **Where** it can go | Only certain clusters and namespaces |
| **Which kinds** of resources | Block RBAC objects, CRDs, NetworkPolicy, etc. |
| **Who** can do what | Project roles bound to SSO groups or tokens |
| **When** it can sync | Sync windows |

### The `default` project
Every app belongs to a project. If you don't pick one, it goes into `default`, which allows **any repo, any cluster, any resource**. It can be edited but not deleted. Fine for testing, but create dedicated projects for real work.

### Project roles
Roles define what a user or system can do within a project. For example, give a CI pipeline permission to **sync one app** but not change its source or destination.

### Example idea
A `frontend-team` project that only allows deploying from one repo, into the `frontend` namespace of one cluster. An app in that project that tries to go elsewhere is rejected.

---

## 2. App of Apps pattern

**Problem:** with dozens of apps, creating one Application per app by hand doesn't scale.

**Solution:** create **one root Application** whose Git path contains **other Application manifests**. Syncing the root creates all the child apps automatically.

```
root-app  ──►  Git folder "apps/"
                 ├── nginx-child.yml      (an Application)
                 ├── apache-child.yml     (an Application)
                 └── online-shop-child.yml(an Application)
```

**Benefits:** one entry point, reusable structure, easy onboarding for new teams.

**Best practice:** keep the root app in a separate **platform repo**, while child apps live in team repos.

> Change a child manifest in Git → sync root → change flows to the child.

---

## 3. Multi-cluster management

By default ArgoCD manages only the cluster it's installed in (`in-cluster`). Register more with `argocd cluster add`, and a **single ArgoCD** can deploy to many.

The target is chosen per app with **`spec.destination.server`**.

### Demo layout
| Environment | Cluster | App |
|---|---|---|
| Dev | `in-cluster` | nginx |
| Staging | `argocd-cluster` | apache |
| Prod | `prod-cluster` | online-shop |

The ArgoCD control plane sits in one cluster, and everything is managed from a single UI.

**Real-world note:** ArgoCD is usually installed in a **management cluster** and connects to remote clusters over VPN/peering.

---

## 4. ApplicationSets

**Problem:** even with App of Apps, you still write one Application per app.

**Solution:** an **ApplicationSet** = a **template + a generator**. The generator produces a list of parameters, and ArgoCD stamps out one Application per item.

| Generator | How it works | Use when |
|---|---|---|
| **List** | You write a fixed list of items (name, path) | Known set of apps |
| **Cluster** | One app per cluster registered in ArgoCD | Same app on Dev / Stg / Prod clusters |
| **Git** | Scans a repo and makes one app per folder | Monorepo, one folder = one microservice |

**Why it matters:** less YAML, easy multi-cluster and multi-env, truly DRY.

> **Gotcha seen in demos:** deploying the same resources through two different apps (e.g. `in-cluster` and another cluster pointing at the same namespace objects) shows a `SharedResourceWarning` / `OutOfSync`. It's a warning from overlap, not a real failure.

### App of Apps vs ApplicationSet
- **App of Apps**: you write each child Application yourself, grouped under a root.
- **ApplicationSet**: you write one template, and apps are *generated*.

---

## 5. Config management tools

Plain YAML repeats a lot between environments. These tools let you keep one base and vary it per environment:

| Tool | Idea |
|---|---|
| **Helm** | Charts with a `values.yaml` per environment |
| **Kustomize** | A base plus **overlays** that patch per environment |
| **Jsonnet** | Programmatic templating for advanced cases |

ArgoCD's Repo Server renders these for you, so you just point the Application at a folder or chart. (The source repo only links to the official docs for this part.)

---

## Summary

| Feature | One-line purpose |
|---|---|
| Projects | Isolation + access control per team |
| App of Apps | One root manages many child apps |
| Multi-cluster | One ArgoCD, many clusters |
| ApplicationSets | One template generates many apps |
| Helm/Kustomize/Jsonnet | Environment-specific config without duplication |
