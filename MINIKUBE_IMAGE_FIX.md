# Minikube Docker Image Loading Fix

## Problem
After rebuilding Docker images with code fixes (specifically UUID validation in routes-app), Kubernetes pods continued using old image versions. The symptomatic behavior was:
- Fresh Docker images contained correct UUID validation code
- K8s pods were running old code without UUID validation
- `docker run routes-app:latest` confirmed new image had correct code
- `kubectl exec` in running pod showed old code

**Root Cause**: Minikube has its own isolated Docker daemon. When building Docker images on the host machine, they exist in host Docker but NOT in minikube's Docker. When K8s pods are created with `imagePullPolicy: Never`, they look for images in minikube's local Docker registry and find old cached images instead of the fresh ones.

## Solution
Use `minikube image load` command to synchronize Docker images from host into minikube's Docker daemon.

### Commands Applied

1. **Build fresh Docker images** (host Docker):
```bash
docker build -t routes-app:latest routes_app/
docker build -t offers-app:latest offers_app/
```

2. **Load images into minikube**:
```bash
minikube image load routes-app:latest
minikube image load offers-app:latest
```

3. **Verify images loaded**:
```bash
minikube ssh "docker images" | grep routes-app
# Result: routes-app  latest  06ec4f9ecc67  4 minutes ago  235MB
```

4. **Redeploy K8s with fresh image**:
```bash
kubectl delete deployment routes-app
kubectl apply -f k8s/routes_app.yaml
```

## Verification
After loading fresh images into minikube and redeploying:

```bash
# Verify UUID validation code is in pod
kubectl exec routes-app-69fbd947f-462cf -- grep -n "Validate UUID format" /app/src/views/route.py
# Result: 62:        # Validate UUID format

# Test UUID validation via API
curl http://localhost:3003/routes/invalid-id
# Result: HTTP 400 BadRequest ✓
```

## Key Learnings

### Minikube Architecture
- Minikube runs its own Kubernetes cluster with an isolated Docker daemon
- Host Docker and minikube Docker are separate registries
- `imagePullPolicy: Never` means K8s will ONLY use images from minikube's Docker

### Image Management
- `docker build` creates images in host Docker only
- `minikube image load <image-name>` copies image from host Docker into minikube Docker
- Without this step, K8s cannot access freshly built images

### Best Practices for Minikube Development
1. Build Docker image
2. **Always use `minikube image load`** to sync to minikube
3. Redeploy K8s manifests to trigger pod recreation
4. Verify with `kubectl exec` that new code is running

## Test Results After Fix
- ✅ Routes app: UUID validation working (returns 400 for non-UUID)
- ✅ Routes app: Error responses in correct format
- ✅ Offers app: Now running with fresh code
- ✅ All services accessible and responsive

## Files Modified
- None (this was a runtime/deployment issue, not a code issue)

## Related Issues Resolved
- Routes app returning 404 instead of 400 for invalid UUID endpoints
- Offers app timeouts due to running old code
- K8s pods using stale image cached from previous deployments
