# 12 · Argo Events

## What is it?

An **event-driven automation framework** for Kubernetes. It turns **external happenings** (a webhook call, a schedule, a file upload, a message in a queue) into **actions in Kubernetes**, like starting an Argo Workflow.

> **In one line:** "When X happens, do Y."

---

## The three core pieces

| Piece | Role | Analogy |
|---|---|---|
| **EventSource** | **Listens** for external events and publishes them | A doorbell |
| **EventBus** | **Transports** events between EventSources and Sensors | The wiring |
| **Sensor** | **Decides** what to do when an event arrives, and runs a **trigger** | The person who answers the door |

**Flow:**

```
External event ──► EventSource ──► EventBus ──► Sensor ──► Trigger (e.g. start a Workflow)
```

### Supported event sources (examples)
Webhooks, schedules, S3, SNS/SQS, GCP Pub/Sub, message queues, registry notifications, and more.

### Supported triggers (examples)
Argo Workflows, any Kubernetes object, serverless workloads, and more.

---

## The demo: webhook → Argo Workflow

**Goal:** send an HTTP POST to a URL and watch a Workflow start automatically.

1. **EventSource (webhook)**: runs an HTTP server on port **12000** with the endpoint `/example`. The controller creates a pod and service for it.
2. **RBAC**: a service account that lets the Sensor create workflows, and lets workflows run.
3. **Sensor**: listens for the webhook event and, when it arrives, **creates an Argo Workflow**.
4. **Expose** the EventSource service (port-forward or Ingress).
5. **Send a request** with `curl -d '{...}' -X POST http://<host>:12000/example`.
6. A **Workflow** appears and completes. You can see it with `kubectl get wf` or in the Argo Workflows UI.

---

## How it fits with the rest of Argo

| Project | Job |
|---|---|
| **ArgoCD** | Keep the cluster in sync with Git |
| **Argo Rollouts** | Safe progressive releases |
| **Argo Workflows** | Run multi-step jobs |
| **Argo Events** | **Trigger** those jobs when something happens |

**Example pipeline:** Git push (event) → Argo Events → Argo Workflow builds and pushes the image → Image Updater / ArgoCD deploys it.

---

## Prerequisites in the demo
Argo Workflows installed (the thing being triggered), then Argo Events installed with an **EventBus** deployed in the `argo-events` namespace.
