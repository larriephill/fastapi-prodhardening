# Kubernetes Production Readiness Hardening for FastAPI

## Overview
This project demonstrates how to harden a Kubernetes workload to behave like a production-ready service rather than a simple demo deployment.

The goal was to implement reliability safeguards, safe deployment practices, autoscaling, and CI guardrails around a containerized FastAPI application.

The service runs inside a local Kubernetes cluster (kind) and integrates with an observability stack using Prometheus, Grafana, Loki, and Alertmanager.

---

## Architecture Overview

FastAPI Application  
→ Containerized with Docker  
→ Deployed to Kubernetes (kind)  
→ Monitored with Prometheus & Grafana  
→ Logs collected via Loki  
→ Alerts managed through Alertmanager  

The project focuses on operational safety and production readiness rather than just application deployment.

---

## Technologies Used

- FastAPI
- Docker
- Kubernetes (kind)
- Prometheus
- Grafana
- Loki
- Alertmanager
- GitHub Actions
- Python

---

## Application Endpoints

| Endpoint | Purpose |
|--------|--------|
| /healthz | Liveness probe |
| /readyz | Readiness probe |
| /metrics | Prometheus metrics |

---

## Kubernetes Namespace

```
fastapi-prod
```

---

## Production Hardening Implemented

### Readiness Probe

```
/readyz
```

Ensures Kubernetes only sends traffic to pods that are ready.

Purpose:

- Prevent traffic during startup
- Prevent traffic during shutdown
- Avoid routing traffic to unhealthy pods

---

### Liveness Probe

```
/healthz
```

Detects application crashes or hung processes.

Purpose:

- Automatically restart unhealthy containers
- Improve reliability

---

### Graceful Shutdown

The FastAPI service handles SIGTERM signals allowing clean shutdown during deployments.

Kubernetes configuration:

```
terminationGracePeriodSeconds: 30
```

Purpose:

- Prevent dropped requests during rolling updates
- Allow safe container termination

---

### Resource Requests and Limits
<img width="1120" height="147" alt="image" src="https://github.com/user-attachments/assets/ca8ae02a-3944-43a1-9c34-bb6a3ac98fa0" />

```
requests:
  cpu: 100m
  memory: 128Mi

limits:
  cpu: 300m
  memory: 256Mi
```

Purpose:

- Improve scheduling decisions
- Prevent noisy neighbor resource contention
- Enable autoscaling

---

### Horizontal Pod Autoscaler
<img width="848" height="91" alt="image" src="https://github.com/user-attachments/assets/78d23960-cf19-4f26-ba75-e8cfff0f9975" />


Configuration:

```
targetCPUUtilization: 70%
minReplicas: 2
maxReplicas: 5
```

Purpose:

- Automatically scale the service under load
- Maintain availability

---

### PodDisruptionBudget
<img width="939" height="124" alt="image" src="https://github.com/user-attachments/assets/e634ab5f-c11d-4174-b857-bffd2f14e792" />


```
minAvailable: 1
```

Purpose:

- Ensure at least one pod remains available
- Protect service availability during maintenance

---

## Reliability Alerting

Prometheus alert rule:
<img width="1915" height="914" alt="image" src="https://github.com/user-attachments/assets/382caf1d-2527-4c41-9379-a1d4c6fbb2f1" />


```
increase(kube_pod_container_status_restarts_total{container="fastapi",namespace="fastapi-prod"}[10m]) >= 2
```

Meaning:

Trigger an alert if the container restarts two times within 10 minutes.

This alert was validated by intentionally triggering a CrashLoopBackOff scenario.

## Failure Simulation Test

To validate the reliability monitoring and alerting system, a failure scenario was intentionally introduced.

The FastAPI container was configured with an invalid command to trigger a CrashLoopBackOff.


## Failure Simulation and Alert Validation

A failure scenario was intentionally introduced to verify that the monitoring and reliability safeguards work correctly.

### Failure Simulation

The FastAPI deployment was patched to run a command that intentionally crashes the container.
<img width="1113" height="523" alt="image" src="https://github.com/user-attachments/assets/5a596e84-9022-4854-b446-2a4d77af713b" />

```bash
kubectl patch deployment fastapi -n fastapi-prod --type='json' \
-p='[
{"op":"add","path":"/spec/template/spec/containers/0/command","value":["/bin/sh","-c","echo failing; sleep 5; exit 1"]}
]'

### Observed Behavior

Kubernetes restarted the container multiple times.

kubectl get pods -n fastapi-prod

STATUS: CrashLoopBackOff

### Alert Trigger

Prometheus detected repeated container restarts and triggered the alert:

increase(kube_pod_container_status_restarts_total{container="fastapi",namespace="fastapi-prod"}[10m]) >= 2

### Result


The monitoring system successfully detected the instability and raised an alert, demonstrating that the system can detect unhealthy deployments automatically.

---

## CI Guardrail (GitHub Actions)
<img width="1914" height="691" alt="image" src="https://github.com/user-attachments/assets/28128c51-36e4-464a-bb2b-b2e32486c6f1" />


A GitHub Actions pipeline validates Kubernetes manifests before merge.

The Python script checks for:

- readiness probe
- liveness probe
- CPU requests
- memory requests
- CPU limits
- memory limits

If any requirement is missing, the pipeline fails.

This prevents unsafe configuration changes.

---

## Project Structure

```
fastapi-prod-hardening
│
├── app
│   ├── main.py
│   └── requirements.txt
│
├── k8s/base
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── hpa.yaml
│   └── pdb.yaml
│
├── scripts
│   └── check_k8s_hardening.py
│
├── .github/workflows
│   └── k8s-hardening-check.yml
│
└── Dockerfile
```

---

## DevOps Concepts Demonstrated

- Kubernetes health probes
- Graceful shutdown handling
- Resource management
- Horizontal Pod Autoscaling
- Pod disruption protection
- Observability alerting
- CI/CD deployment guardrails

---

## Key Takeaway

Deploying an application to Kubernetes is easy.

Running a reliable production workload requires:

- health checks
- autoscaling
- disruption protection
- monitoring
- alerting
- CI guardrails

This project demonstrates how to move from "it runs" to "it runs reliably in production."
