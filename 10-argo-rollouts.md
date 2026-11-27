# 10 · Argo Rollouts

## What is it?

Argo Rollouts is a Kubernetes controller + CRD that provides **advanced deployment strategies**. A **`Rollout`** is a drop-in replacement for a Kubernetes `Deployment` when you need **progressive delivery**.

## Why not just a Deployment?

A normal Deployment only does a **rolling update** (gradually replaces pods, with little control). A Rollout adds:

- **Blue/Green** deployments
- **Canary** deployments with step-by-step traffic shifting
- Integration with **ingress controllers and service meshes** (NGINX, ALB, Istio, Linkerd) for traffic routing
- **Automated analysis** using metrics (Prometheus, Datadog, etc.)
- **Automatic promotion or rollback** based on those metrics

---

## Architecture

| Piece | Role |
|---|---|
| **Rollouts Controller** | Watches Rollout objects and runs the canary/blue-green steps |
| **AnalysisRun** | Optional metric checks that decide pass/fail |
| **Services / Ingress** | Route traffic between stable and new versions |
| **`kubectl argo rollouts` plugin** | CLI + dashboard to watch and control rollouts |

---

## The two strategies

### Blue/Green
Two full environments run side by side.

```
Blue  (stable, live)   ◄── active service (users)
Green (new version)    ◄── preview service (testing)
              ── validate ── then switch all traffic at once ──
```

1. Deploy the new version (green) alongside the old (blue).
2. Test it through the **preview** service. Users still hit the **active** service on the old version.
3. **Promote** → the active service switches to green in one go.
4. **Rollback** = switch back to blue.

**Trade-off:** instant switch and instant rollback, but you run **double the resources** during the rollout.

### Canary
Shift traffic **gradually** to the new version.

1. Send ~10% to the new version → watch metrics.
2. Raise to 50% → watch.
3. If healthy, go to 100%.
4. If something fails, roll back immediately.

**Trade-off:** limits the blast radius (only a few users see a bad version), but takes longer. Steps can pause for manual approval or run automated analysis.

### Quick comparison

| | Blue/Green | Canary |
|---|---|---|
| Traffic shift | All at once | Gradual, in steps |
| Risk exposure | Low before switch, then 100% | Small % first |
| Extra resources | High (two full copies) | Lower |
| Rollback | Switch back instantly | Stop and shift back |

---

## Practical flow (what the demo does)

A `Rollout` object replaces the usual `Deployment` (same pod template, plus a `strategy` section: `canary` with steps, or `blueGreen` with `activeService`/`previewService`).

- **Simulate a new version** by changing the image (nginx → httpd/Apache) with `kubectl argo rollouts set image`.
- **Watch** with `kubectl argo rollouts get rollout <name> --watch` or the dashboard.
- **Promote** a paused rollout with `kubectl argo rollouts promote <name>`.
- **Rollback** with `kubectl argo rollouts undo <name>`.

---

## Summary

Rollouts = Deployment replacement for **safe, progressive releases**. Choose **Blue/Green** for instant switch, **Canary** for gradual, metrics-guarded release.
