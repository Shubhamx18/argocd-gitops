# 03 · Setup & Installation

Goal: create a local Kubernetes cluster with **Kind**, install **ArgoCD** (UI + CLI), and log in.

```
Docker ──► Kind cluster (1 control-plane + 2 workers) ──► ArgoCD (Helm or Manifest) ──► UI + CLI login
```

> The repo also ships a script, `setup_argocd.sh`, that does the cluster + ArgoCD install for you (Helm or manifest, your choice). The steps below are what that script automates.

---

## Prerequisites

| Tool | Why it's needed |
|---|---|
| **Docker** | Kind runs each cluster node as a Docker container |
| **Kind** | Creates the local Kubernetes cluster |
| **kubectl** | Talks to the cluster |
| **Helm** | Only for the Helm install method |

### 1. Docker
```bash
sudo apt-get update
sudo apt install docker.io -y
sudo usermod -aG docker $USER && newgrp docker
docker --version
docker ps
```
`usermod -aG docker` lets you run Docker without `sudo`.

### 2. Kind
The repo links the [official install guide](https://kind.sigs.k8s.io/docs/user/quick-start/#installation). Standard Linux install:
```bash
[ $(uname -m) = x86_64 ] && curl -Lo ./kind https://kind.sigs.k8s.io/dl/v0.29.0/kind-linux-amd64
chmod +x ./kind
sudo mv ./kind /usr/local/bin/kind
kind version
```

### 3. kubectl
Official guide: [kubernetes.io install kubectl](https://kubernetes.io/docs/tasks/tools/install-kubectl/). Standard Linux install:
```bash
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
kubectl version --client
```

### 4. Helm (only for Method 1)
Official guide: [helm.sh install](https://helm.sh/docs/intro/install/). Standard install:
```bash
curl -fsSL -o get_helm.sh https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3
chmod 700 get_helm.sh
./get_helm.sh
helm version
```

---

## Step 1: Create the Kind cluster

> **Before you start:** replace `172.31.19.178` below with **your own machine's private IP** (check with `hostname -I`, or your EC2 dashboard). This applies to the guide and to `setup_argocd.sh`.

Save as `kind-config.yaml`:
```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
networking:
  apiServerAddress: "172.31.19.178"   # change to your private IP
  apiServerPort: 33893
nodes:
  - role: control-plane
    image: kindest/node:v1.33.1
  - role: worker
    image: kindest/node:v1.33.1
  - role: worker
    image: kindest/node:v1.33.1
```

**Why `apiServerAddress` and `apiServerPort`?** By default Kind picks a random localhost port. A fixed address and port keep the cluster's API server reachable from ArgoCD pods and avoid clashes between multiple Kind clusters.

Create and verify:
```bash
kind create cluster --name argocd-cluster --config kind-config.yaml
kubectl cluster-info
kubectl get nodes
```
You should see 3 nodes (1 control-plane, 2 workers) in `Ready` state.

---

## Step 2: Install ArgoCD

Pick **one** method. Both install into a dedicated `argocd` namespace (never `default`).

### Method 1: Helm (recommended for customization / production)

```bash
# 1. Add the Argo Helm repo
helm repo add argo https://argoproj.github.io/argo-helm
helm repo update

# 2. Create the namespace
kubectl create namespace argocd

# 3. Install ArgoCD
helm install argocd argo/argo-cd -n argocd

# 4. Verify
kubectl get pods -n argocd
kubectl get svc -n argocd
```

Access the UI (port-forward):
```bash
kubectl port-forward svc/argocd-server -n argocd 8080:443 --address=0.0.0.0 &
```
Open **https://\<instance_public_ip\>:8080** (accept the self-signed certificate warning).

Get the initial admin password:
```bash
kubectl get secret argocd-initial-admin-secret -n argocd \
  -o jsonpath="{.data.password}" | base64 -d && echo
```
Login with username `admin` and the password printed above.

### Method 2: Official manifests (fastest, for demos and learning)

```bash
# 1. Create the namespace
kubectl create namespace argocd

# 2. Apply the official install manifest
kubectl apply -n argocd \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# 3. Verify
kubectl get pods -n argocd
kubectl get svc -n argocd

# 4. Expose the ArgoCD server
kubectl port-forward svc/argocd-server -n argocd 8080:443 --address=0.0.0.0 &

# 5. Get the initial admin password
kubectl get secret argocd-initial-admin-secret -n argocd \
  -o jsonpath="{.data.password}" | base64 -d && echo
```
Open **https://\<instance_public_ip\>:8080** and log in as `admin`.

### Helm vs Manifest

| | Helm (Method 1) | Manifest (Method 2) |
|---|---|---|
| **Flexibility** | High (override `values.yaml`) | Low (default config only) |
| **Needs** | Helm | Only kubectl |
| **Best for** | Production, customization | Quick demo / lab |

> **Gotcha for later chapters:** Monitoring (08) and HA (09) need the **manifest** install, because the metrics services and HA manifests come from the official manifests.

---

## Step 3: Install the ArgoCD CLI (Ubuntu/Linux)

The server runs inside Kubernetes. The CLI is a **separate client** that talks to the server's API (like `kubectl` talks to the Kubernetes API). It does nothing if the server isn't running.

```bash
# 1. Download and install
curl -sSL -o argocd-linux-amd64 https://github.com/argoproj/argo-cd/releases/latest/download/argocd-linux-amd64
sudo install -m 555 argocd-linux-amd64 /usr/local/bin/argocd
rm argocd-linux-amd64

# 2. Verify
argocd version --client

# 3. Login
argocd login <instance_public_ip>:8080 --username admin --password <initial_password> --insecure

# 4. Check who you're logged in as
argocd account get-user-info
```

**Why `--insecure`?** A port-forward uses a **self-signed TLS certificate**. In production you configure proper certificates and drop the flag.

---

## Best practices

- Local demo/testing → **kubectl apply**. Production → **Helm**.
- Always use a **separate namespace** for ArgoCD.
- Store **Application definitions in Git** (the GitOps way, see chapter 04).
