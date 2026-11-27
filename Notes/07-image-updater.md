# 07 · ArgoCD Image Updater

## The problem it solves

Normally, when a new container image is pushed, someone has to **edit the manifest** with the new tag, commit and push. Image Updater **does this automatically**: it watches the container registry, spots new tags, and updates your app.

**Full flow:**

```
Push new image tag to registry
        ↓
Image Updater detects it (polls registry)
        ↓
Writes the new tag back  (to Git)
        ↓
ArgoCD sees the Git commit and syncs
        ↓
Cluster runs the new image
```

---

## Key concepts

### 1. Write-back mode (where the update is written)

| Mode | What happens | Verdict |
|---|---|---|
| **git** | Image Updater **commits** the new tag to your Git repo | Best practice. Git stays the source of truth. |
| **argocd** | Directly edits the Application in the cluster | Faster but **imperative**, not recorded in Git |

The demo uses **git write-back** (needs a GitHub token with `repo` permission, stored as a Secret).

### 2. Update strategy (which new tag counts as "newer")

| Strategy | Behavior |
|---|---|
| **semver** | Updates only within semantic-version rules. Safe and controlled. |
| **latest / newest-build** | Takes the most recently built image |
| **digest** | Tracks the SHA digest of a given tag |
| **name / alphabetical** | Picks the alphabetically highest tag |

### Semantic versioning (semver)
Format **MAJOR.MINOR.PATCH**, e.g. `1.4.2`.

| Part | Changes when |
|---|---|
| MAJOR | Breaking changes (1.x → 2.0) |
| MINOR | New features (1.1 → 1.2) |
| PATCH | Bug fixes (1.1.1 → 1.1.2) |

With `semver`, Image Updater won't jump to a breaking major version unless your constraint allows it.

### 3. Image alias
A **symbolic name** for an image, used to attach per-image settings through annotations.

```
argocd-image-updater.argoproj.io/image-list: chai-app=<dockerhub-user>/chai-devops
argocd-image-updater.argoproj.io/chai-app.update-strategy: semver
```
`chai-app` is the alias. It's reused in the other annotations. It lets you set different options per image and is required for Helm charts with custom parameter names.

---

## How you configure it

You **annotate the Application** (the same trick as Notifications). The annotations say which image to track, the strategy, and the write-back method.

---

## Important: it needs Kustomize or Helm

Image Updater **skips plain "Directory" apps** (a folder of raw YAML). Applications must be rendered by **Kustomize or Helm**.

That's why the demo converts the manifest folder into a **Kustomize** directory. Image Updater then updates the `images:` entry in `kustomization.yaml` (or writes a small override file) instead of editing your original `deployment.yml`.

Bonus: this works well with overlays for staging/prod.

---

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| No updates | Alias in `image-list` doesn't match the one used in other annotations |
| Git errors | Token lacks the right repo permission |
| Private registry | Add a registry credentials secret |
| Unexpected versions | Use `semver`, not `latest` |

---

## Summary

- Image Updater = **auto-updates image tags** so you don't edit manifests by hand.
- Prefer **git write-back** (keeps GitOps intact) and **semver** (safe upgrades).
- Use **versioned tags** (`v1.0.1`), not `:latest`.
- Needs a **Kustomize/Helm** based app.
- Never commit real secrets to Git. Use Sealed Secrets or Vault in production.
