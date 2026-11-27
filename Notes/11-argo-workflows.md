# 11 · Argo Workflows

## What is it?

A **container-native workflow engine** for Kubernetes. It runs multi-step jobs where **each step is a Pod**. It's implemented as a CRD that adds a new Kubernetes kind: **`Workflow`**.

> ArgoCD = *deploys* things (CD). Argo Workflows = *runs* things (jobs, pipelines, CI).

## Why use it?

- **Kubernetes-native**: no extra servers, uses CRDs, K8s RBAC, scheduling and scaling.
- **Each task is a Pod**: natural isolation and scaling.
- **Cloud agnostic**: runs on any cluster.
- Production features: retries, backoff, timeouts, artifacts, hooks.

### Real-world uses
| Use | Example |
|---|---|
| **Data / ML pipelines** | Preprocess → train → evaluate → push model |
| **CI/CD** | Test → build image → push → deploy (alternative to Jenkins) |
| **Batch / parallel jobs** | Fan out thousands of pods, then collect results |
| **Event-driven automation** | Triggered by Git commits, uploads, schedules (see chapter 12) |

---

## The Workflow resource

A `Workflow` plays **two roles**:
1. It **defines** what to run.
2. It **stores the state** of that run.

So treat it as a **live object**, both a definition and an *instance* of one.

### Key spec fields
| Field | Meaning |
|---|---|
| `entrypoint` | Which template to start with |
| `templates` | The list of tasks/steps available |
| `arguments` | Input parameters and artifacts |

### Template types
| Type | What it does |
|---|---|
| `container` | Run a container image |
| `script` | Run inline code (Python, Bash) |
| `resource` | Create/delete/apply Kubernetes resources |
| `steps` | Run stages **in sequence** |
| `dag` | Run tasks with **dependencies** (graph) |
| `suspend` | Pause until manually resumed |
| `http` | Make an HTTP request |
| `containerSet` | Several containers in one pod |
| `plugin` | Use an executor plugin |

### Steps vs DAG
- **Steps**: simple ordered stages (step 1, then step 2…).
- **DAG** (Directed Acyclic Graph): tasks declare what they **depend on**, so independent tasks run in parallel. "Acyclic" = no loops.

---

## Reusability and scheduling

| Resource | Purpose |
|---|---|
| **WorkflowTemplate** | Reusable workflow definition saved in the cluster. Submit new runs that *reference* it with different parameters. |
| **ClusterWorkflowTemplate** | Same, but available in **every namespace** |
| **CronWorkflow** | Runs a workflow on a **schedule** (like cron) |

Data passing: steps can pass **parameters** (small values, e.g. stdout) and **artifacts** (files stored in S3/MinIO) to each other.

---

## Architecture (main pieces)

| Component | Role |
|---|---|
| **Workflow Controller** | Core. Watches Workflow resources and drives execution |
| **Executor** | Runs each step inside its Pod |
| **Argo Server (UI)** | Web interface + API |
| **argo CLI** | Command line control |
| **Artifact repository** | Stores files passed between steps (S3-compatible) |
| **Database (optional)** | Persistence and archive for large setups |

---

## Hands-on summary

| Example | Shows |
|---|---|
| Hello World | Basic steps; output of one step passed to another |
| DAG | Task dependencies and parameter passing |
| WorkflowTemplate | Reusable template submitted by reference |
| CronWorkflow | Scheduled runs (e.g. every minute) |
| Simple CI/CD | Build → test → deploy as steps |

**Handy CLI:** `argo submit`, `argo list`, `argo get`, `argo logs`, `argo watch`, `argo stop/suspend/resume/retry/delete`.

The UI (`argo-server`) is served on port **2746 over HTTPS**.

---

## Best practices
- Use **WorkflowTemplates** for reusable steps.
- Prefer **parameters** over environment variables.
- Use **small containers** that do one job and exit.
- Add **timeouts, retries and backoff**.
- Use **Kubernetes Secrets** for credentials.
- In production: configure persistence (Postgres) and HA.
