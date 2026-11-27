# 09 · Security & Scaling

Covers: **users, RBAC, SSO, high availability (HA)**, and enterprise best practices.

---

## 1. User management

### The built-in `admin`
One built-in user with full access. Use it **only for initial setup**, then create other users and **disable admin**.

### Local users vs SSO

| | Local users | SSO |
|---|---|---|
| **Good for** | API tokens for CI/CD, small teams | Enterprises with an identity provider |
| **Extras** | Simple | Groups, central management, login history |

Local users are defined in the **`argocd-cm`** ConfigMap with capabilities:
- `login`: can log in to the UI
- `apiKey`: can generate API tokens (for automation)

Passwords are set with `argocd account update-password`.

---

## 2. RBAC (Role-Based Access Control)

RBAC answers: **who** can do **what** on **which resource**. It's configured in the **`argocd-rbac-cm`** ConfigMap using **Casbin** syntax.

### Two kinds of lines

**Policy** (what a role may do):
```
p, <role>, <resource>, <action>, <object>, <allow|deny>
```

**Group/role assignment** (who gets that role):
```
g, <user-or-group>, <role>
```

### Example
```
p, role:developer, applications, get,  myproject/*, allow
p, role:developer, applications, sync, myproject/*, allow

g, alice, role:developer
g, my-org:dev-team, role:developer     # an SSO group
```

### Resources and actions
Resources include `applications`, `applicationsets`, `clusters`, `projects`, `repositories`, `logs`, `exec`, and more. Common actions are `get`, `create`, `update`, `delete`, `sync`, `override`, `action`.

### Key settings
- **`policy.default: role:readonly`**: what a logged-in user gets if no rule matches.
- **`scopes`**: which token fields (groups, email) are used to match users.

### Testing RBAC (without logging in as each user)
- `argocd admin settings rbac validate`: check the policy is valid.
- `argocd admin settings rbac can <user> <action> <resource> <object>`: ask "can this user do this?"

### Best practices
- Default to read-only.
- Give **minimum required privileges**.
- Assign roles to **groups**, not individuals.

---

## 3. SSO with Dex / OIDC

**Why SSO:** one corporate login, no separate passwords, better security, group-based access.

### Two options

| Option | When |
|---|---|
| **Bundled Dex** | Providers without direct OIDC (SAML, LDAP), or GitHub via Dex |
| **Direct OIDC** | Existing OIDC provider (Okta, Auth0, Google) |

**Dex** is an identity service bundled with ArgoCD. It sits between ArgoCD and the external login provider.

### GitHub SSO setup, in concept
1. **Register an OAuth app on GitHub.** The callback URL must be `https://<argocd-host>/api/dex/callback`. GitHub requires **HTTPS** callbacks (except localhost).
2. **Create a GitHub Organization** and add yourself (visibility public).
3. In ArgoCD, configure **three things**:
   - **Secret**: GitHub client ID and client secret
   - **`argocd-cm`**: the Dex connector for GitHub and your org
   - **RBAC**: map the GitHub org/team/email to ArgoCD roles
4. Restart `argocd-server`. The login page now shows **"Log in via GitHub"**.

**Best practices:** HTTPS everywhere, map SSO **groups to roles**, review RBAC regularly.

---

## 4. High Availability (HA)

**Key fact:** ArgoCD is **mostly stateless**. State lives as Kubernetes objects (in etcd). **Redis is just a throw-away cache**, and if it's lost it's rebuilt with no service loss.

So HA is mostly about **running more replicas** so nothing is a single point of failure.

| Component | HA approach |
|---|---|
| API Server | Multiple replicas behind a load balancer |
| Repo Server | Scale horizontally (more Git work) |
| Application Controller | Scale with sharding/leader election |
| Redis | HA mode with Sentinel |

**Install:** use the official **HA manifests** (`manifests/ha/install.yaml`). Then scale components with `kubectl scale`, or use Helm values (`replicas`, `autoscaling`, `redis-ha.enabled`).

> **Gotcha:** the HA manifest install is for the **manifest-based** setup. The notes report `CrashLoopBackOff` if you try it on top of a Helm install.

**HA best practices:** node anti-affinity (spread pods across nodes), resource limits, a managed external database for large setups, a proper ingress/load balancer.

---

## 5. Enterprise best practices

**Security**
- SSO only (no local passwords in production)
- TLS everywhere
- Secrets via **Vault, Sealed Secrets or External Secrets**
- RBAC with least privilege
- Audit logging

**Scaling**
- **AppProjects** to isolate teams
- **ApplicationSets** to template across clusters
- **Sync waves** for ordering
- Resource quotas
- Separate **management** and **workload** clusters

**Operations**
- Git as the single source of truth
- **PR-based workflows** (code review)
- Promote **dev → staging → prod**
- Monitoring and alerting
- Backups and tested disaster recovery
