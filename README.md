# accuknox-wisecow

Wisecow app containerized with Docker, deployed on Kubernetes with TLS via nginx-ingress and cert-manager, and built/deployed with GitHub Actions.

## Docker

```bash
docker build -t wisecow .
docker run -p 4499:4499 wisecow
```

## Kubernetes

```bash
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
kubectl port-forward svc/wisecow 4499:80
```

For TLS, install ingress-nginx and cert-manager, replace `you@example.com` in `k8s/cluster-issuer.yaml` and `wisecow.example.com` in `k8s/ingress-tls.yaml`, then run:

```bash
kubectl apply -f k8s/cluster-issuer.yaml
kubectl apply -f k8s/ingress-tls.yaml
```

Make sure the GHCR package is public (or add an `imagePullSecret` to the deployment).

## CI/CD

Pushing to `main` builds and pushes `ghcr.io/<owner>/wisecow:latest` and `:<sha>`.
Add a base64-encoded kubeconfig as the `KUBE_CONFIG` repository secret to enable the auto-deploy job.

## Problem Statement 2

- `scripts/system_health_monitor.py` - checks CPU, memory, disk, and running process count on Linux and logs alerts above thresholds (default 80% / 300 processes).
- `scripts/app_health_checker.py` - checks HTTP status codes and prints `UP` or `DOWN`.

## What I learned / issues I faced

- On `debian:bookworm-slim`, `cowsay` and `fortune` sit in `/usr/games`, and I had to install `fortunes-min` along with `fortune-mod` and `netcat-openbsd` or the cow stayed empty.
- Wisecow runs on port `4499`, so I made sure the Dockerfile, Service `targetPort`, and Kubernetes probes all used the same port.
- I had to make sure the GHCR package is public so Kubernetes can pull the image without needing extra pull secrets.
- I kept `wisecow.example.com` and `you@example.com` as placeholder values for TLS because Let's Encrypt needs a real domain pointed to the cluster.
