# 14 · Bonus: Hosting ArgoCD with HTTPS (EKS)

## Goal

Expose ArgoCD on a **real domain with a valid HTTPS certificate**, on AWS EKS, instead of using port-forward with self-signed TLS.

---

## The big picture

```
User ──► your domain (DNS CNAME) ──► Load Balancer ──► NGINX Ingress ──► argocd-server
                                                            ▲
                                      cert-manager gets a Let's Encrypt certificate
```

| Piece | Role |
|---|---|
| **EKS cluster** | Where ArgoCD runs (created with `eksctl`) |
| **NGINX Ingress Controller** | Receives external traffic and routes it to services |
| **cert-manager** | Automatically **requests and renews** TLS certificates |
| **Let's Encrypt (ClusterIssuer)** | Free certificate authority cert-manager asks |
| **DNS CNAME** | Points your domain to the load balancer |

---

## Steps (in order, with the reason for each)

1. **Create the EKS cluster** and attach a **managed node group**. This is the infrastructure.
2. **Associate an IAM OIDC provider** with the cluster, so Kubernetes service accounts can use AWS IAM roles.
3. **Install ArgoCD** (manifests) in the `argocd` namespace.
4. **Install the NGINX Ingress Controller** with **SSL passthrough enabled**. ArgoCD's server handles TLS itself, so the ingress must pass the encrypted traffic through.
5. **Install cert-manager** for automatic certificates.
6. **Create a Let's Encrypt issuer** (your email) and an **Ingress** for ArgoCD with your domain. The ingress tells cert-manager which certificate to create (stored in the secret `argocd-server-tls`).
7. **Point DNS**: get the load balancer hostname (`kubectl get svc -n ingress-nginx`) and create a **CNAME** for your domain pointing to it.

---

## Verify the certificate

cert-manager sees the Ingress and **automatically requests** a certificate from Let's Encrypt.

- `kubectl get certificate -n argocd` → should become `Ready: True`.
- It can take **5–10 minutes**. `Pending` meanwhile is normal.

**If it stays pending, check:**
- DNS actually points to the load balancer
- The domain is reachable from the internet (Let's Encrypt must verify it)
- cert-manager pods are running (check its logs)

Then open `https://your-domain` (use incognito if the browser cached the old HTTP version). Login is still `admin` with the initial secret password.

---

## Cleanup
`eksctl delete cluster` removes the cluster, nodes, VPC and networking (10–15 minutes).

> **Cost note:** EKS and load balancers cost money while running, so delete when done.
