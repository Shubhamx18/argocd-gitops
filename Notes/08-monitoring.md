# 08 · Monitoring ArgoCD

Monitoring is a **health check-up for your GitOps system**: metrics are the heartbeat and blood pressure, dashboards are the report.

**Stack used:** ArgoCD exposes metrics → **Prometheus** scrapes them → **Grafana** shows them.

```
ArgoCD components ──► metrics endpoints ──► Prometheus ──► Grafana dashboards
```

---

## Where ArgoCD exposes metrics

| Component | Service | Port |
|---|---|---|
| Application Controller | `argocd-metrics` | 8082 |
| API Server | `argocd-server-metrics` | 8083 |
| Repo Server | `argocd-repo-server` | 8084 |

> **Gotcha:** these metrics services are created by the **official manifest install**, not by the Helm install. So use the manifest method for this chapter.

---

## The 5 metrics worth knowing first

| Metric | Tells you |
|---|---|
| `argocd_app_sync_total` | How many syncs succeeded or failed |
| `argocd_app_info` | Each app's sync and health status |
| `argocd_app_reconcile` | How long ArgoCD takes to compare Git vs cluster |
| `argocd_git_fetch_fail_total` | Git problems (bad URL, bad credentials) |
| `argocd_login_request_total` | Login/API activity |

---

## How Prometheus finds ArgoCD

Prometheus doesn't know about ArgoCD automatically. You create **ServiceMonitor** resources.

> **ServiceMonitor** = a Kubernetes CRD that tells Prometheus **which services to scrape**.

The **kube-prometheus-stack** Helm chart installs everything in one go: Prometheus, Grafana, Prometheus Operator, Alertmanager, Node Exporter, Kube-State-Metrics.

Grafana comes with Prometheus already added as a data source.

---

## Dashboards

Import ready-made Grafana dashboards by ID:

| ID | Dashboard |
|---|---|
| **14584** | ArgoCD Overview (sync and health) |
| **19993** | ArgoCD Operational Overview (detailed) |

---

## PromQL examples (beginner level)

| Goal | Query |
|---|---|
| All apps and their status | `argocd_app_info` |
| Apps grouped by health | `count by (health_status) (argocd_app_info)` |
| Apps grouped by sync status | `count by (sync_status) (argocd_app_info)` |
| Sync results per app (last 5 min) | `sum by (name, phase) (increase(argocd_app_sync_total[5m]))` |
| Failed syncs for one app | `increase(argocd_app_sync_total{phase="Failed",name="chai-app"}[5m])` |
| Number of healthy apps | `count(argocd_app_info{health_status="Healthy"})` |
| Git fetch failures | `increase(argocd_git_fetch_fail_total[5m])` |

---

## Concepts

| Term | Meaning |
|---|---|
| **Metrics** | Numeric time-series (CPU, counts, durations) |
| **Logs** | Records of individual events |
| **Alerts** | Fire when a metric crosses a threshold |
| **PromQL** | Prometheus' query language to filter and aggregate metrics |
| **Grafana dashboard** | Panels built from PromQL queries |
