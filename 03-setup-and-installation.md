# 03 · Setup & Installation

## What you need

| Tool | Why |
|---|---|
| **Docker** | Kind runs cluster nodes as Docker containers |
| **Kind** (Kubernetes in Docker) | Creates a local Kubernetes cluster |
| **kubectl** | Talks to the cluster |
| **Helm** | Only needed for the Helm install method |

---

## Step 1: Create the cluster (Kind)

The demo cluster has **1 control-plane + 2 workers**.

One config detail worth understanding: the Kind config sets a fixed **`apiServerAddress`** and **`apiServerPort`**.

> **Why?** By default Kind picks a random localhost port. A fixed address and port make the cluster's API server reachable from ArgoCD pods, and keep multiple Kind clusters from clashing (each gets its own port).

---

## Step 2: Install ArgoCD (two methods)

Both install into a **dedicated `argocd` namespace** (never `default`).

| | Helm | Manifests (`kubectl apply`) |
|---|---|---|
| **Flexibility** | High (override `values.yaml`) | Low (default config) |
| **Needs** | Helm | Only kubectl |
| **Best for** | Production, customization | Quick demos, labs |

> **Rule of thumb:** local demo → manifests. Production → Helm.

> **Gotcha:** some later chapters need the **manifest** install. Monitoring needs it because the metrics services are only created by the official manifests, and the HA setup also needs it.

---

## Step 3: Access the UI

ArgoCD's server runs inside the cluster, so you reach it with a **port-forward** to the `argocd-server` service (443 → 8080).

**Login:**
- Username: `admin`
- Password: stored in the Kubernetes secret **`argocd-initial-admin-secret`** (base64-encoded, so you decode it).

---

## Step 4: Install the ArgoCD CLI

The CLI is **separate from the server**. It's just a client that talks to the server's API, like `kubectl` talks to the Kubernetes API.

> If the ArgoCD server isn't running, the CLI can't do anything.

Login with `argocd login <host>:<port> --username admin --password <pw> --insecure`.

`--insecure` is needed because a port-forward uses a **self-signed TLS certificate**. In production you configure proper certificates and drop it.

---

## Best practices

- Always use a **separate namespace** for ArgoCD.
- Store **Application definitions in Git** (this is the GitOps way, see chapter 04).
- Use `kubectl apply` for demos, **Helm for production**.
