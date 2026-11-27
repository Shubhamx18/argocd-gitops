# 06 · ArgoCD Notifications

ArgoCD Notifications sends **alerts about application events** (sync succeeded, sync failed, app degraded) to **Slack, Email, Teams, webhooks**, etc. It's built into ArgoCD, so GitOps becomes observable.

---

## The 4 building blocks

| Piece | Answers the question | Example |
|---|---|---|
| **Notification Controller** | Who's watching apps? | Runs in the cluster, watches Applications |
| **Trigger** | **WHEN** to send? | App health becomes Degraded |
| **Template** | **WHAT** to send? | Subject + body of the message |
| **Subscription** | **WHERE / to WHOM**? | An email address or Slack channel |

**Flow:** Controller watches app → a **trigger** condition becomes true → renders a **template** → sends to the **subscribed** destination.

---

## Where configuration lives

Three places, each with its own job:

| Where | Holds |
|---|---|
| **Secret** (`argocd-notifications-secret`) | Sensitive values, e.g. SMTP username/password |
| **ConfigMap** (`argocd-notifications-cm`) | Notifier setup, triggers, templates |
| **Application annotations** | The subscription (who gets notified for this app) |

### How Secret and ConfigMap work together
The ConfigMap references secret values with variables like `$email-username` and `$email-password`. The controller substitutes them from the Secret at runtime.

**Why split them?**
- Credentials stay **out of Git** (in the Secret).
- Notification logic stays **declarative** (in the ConfigMap).
- You can rotate credentials by changing only the Secret.

> Without the `$variable` references, you'd have to hardcode credentials, which is a bad idea.

---

## Setup order (email example)

1. Install the **default triggers and templates catalog** (`notifications_catalog/install.yaml`).
2. Create the **Secret** with SMTP credentials. For Gmail, use an **App Password** (needs 2-Step Verification on).
3. Configure the **ConfigMap** (email notifier, trigger, template).
4. **Annotate the Application** to subscribe a recipient to a trigger.

### The subscription annotation pattern
```
notifications.argoproj.io/subscribe.<trigger>.<notifier>: <recipient>
```
For example: subscribe `me@example.com` to the `on-health-degraded` trigger via `email`.

---

## Common triggers

| Trigger | Fires when | Typical use |
|---|---|---|
| `on-sync-failed` | Sync fails | **Most common**, alert the team immediately |
| `on-health-degraded` | App becomes Degraded | Crashing pods |
| `on-deployed` | Sync done + app Healthy | "Deployment finished" message |
| `on-sync-succeeded` | Sync succeeded | Audit trail |
| `on-sync-running` | Sync started | Notify on big deployments |
| `on-created` / `on-deleted` | App created / deleted | Track onboarding and removals |
| `on-sync-status-unknown` | Sync status Unknown | Debugging |

---

## The demo

- Deploy `chai-app` with the annotation → you get a **deployed** email when it goes healthy.
- Break it on purpose (set a **non-existent image tag**, push to Git) → pods fail → app goes **Degraded** → you get an email with subject `[ArgoCD] chai-app health is Degraded`.
- Debug by following the controller's logs (`argocd-notifications-controller`). The trigger condition flips to `true` when it fires.

> Degraded status takes a little while to appear after pushing a bad change. This is normal.

---

## Summary

Notifications need **Secret + ConfigMap + Application annotation**. Trigger = when, Template = what, Subscription = who.
