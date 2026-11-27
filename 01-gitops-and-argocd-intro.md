# 01 · GitOps & ArgoCD Intro

## What is GitOps?

GitOps is a way of doing **continuous delivery** where **Git is the single source of truth** for what should be running.

Everything (apps, infra, policies) is written as **declarative YAML** and stored in Git. A GitOps tool inside the cluster (ArgoCD) keeps checking that the cluster matches Git, and fixes it if it doesn't.

> **Analogy:** Git is the recipe book, ArgoCD is the chef, the cluster is the kitchen. The chef always cooks exactly what the latest recipe says.

---

## The 4 Principles

| Principle | Meaning |
|---|---|
| **Declarative** | You describe the *desired end state* (e.g. 3 replicas of image X), not the steps to get there. |
| **Versioned & Immutable** | Desired state lives in Git, so every change is tracked, reviewable and reversible. |
| **Automated** | A controller continuously pulls from Git and applies changes. No human runs `kubectl apply`. |
| **Observable** | You can always see health and sync status. Git history + dashboards + alerts. |

---

## GitOps vs Traditional CI/CD

| | Traditional CI/CD (Jenkins, GitLab CI) | GitOps (ArgoCD, Flux) |
|---|---|---|
| **Direction** | Pipeline **pushes** changes into the cluster | Cluster **pulls** changes from Git |
| **Source of truth** | Pipeline definition | Git repo (manifests, Helm, Kustomize) |
| **Security** | Pipeline needs cluster credentials (leak risk) | Tool runs *inside* the cluster, no external credentials |
| **Rollback** | Re-run pipeline with old commit | Revert the Git commit, cluster follows |
| **Drift detection** | Manual, often missed | Continuous, with auto-healing |
| **Audit** | Logs on the CI server | Git history |

### Key idea to remember
**Push model** = someone sends changes to the cluster.
**Pull model** = the cluster fetches what it should look like. This is safer (no credentials leave the cluster) and self-correcting (drift gets fixed).

**Drift** = when the live cluster differs from Git (e.g. someone manually deleted a pod or changed replicas).
