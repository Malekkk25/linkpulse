# LinkPulse — URL Risk Analysis API

LinkPulse is a lightweight **FastAPI** service that analyses URL strings for common phishing indicators and assigns a risk score from 0 to 100. It demonstrates an end-to-end DevOps workflow, from source control to automated delivery, security scanning, observability and Kubernetes.

**Author:** Malek Ayed | ENICarthage | DevOps Project

> LinkPulse uses seven transparent, rule-based indicators. It does not visit the submitted URL, check website availability, or certify that a link is safe.

## Quick access

| Resource | Link |
| --- | --- |
| Interactive API (Swagger) | [Open the live API](https://linkpulse-ngo2.onrender.com/docs) |
| Health | [GET /health](https://linkpulse-ngo2.onrender.com/health) |
| Application statistics | [GET /stats](https://linkpulse-ngo2.onrender.com/stats) |
| Raw Prometheus metrics | [GET /metrics](https://linkpulse-ngo2.onrender.com/metrics) |
| GitHub CI/CD | [Workflow runs](https://github.com/Malekkk25/linkpulse/actions) |
| SAST and DAST results | [Security scan artifacts](https://github.com/Malekkk25/linkpulse/actions/runs/52820969227) |
| Published image | [Docker Hub tags](https://hub.docker.com/r/malekk25/linkpulse/tags) |
| GitLab bonus | [Repository](https://gitlab.com/Malekkk25/linkpulse) · [Passed pipeline](https://gitlab.com/Malekkk25/linkpulse/-/pipelines/3265937391) |
| Project tracking | [Issues](https://github.com/Malekkk25/linkpulse/issues) · [Pull requests](https://github.com/Malekkk25/linkpulse/pulls) |
| Final report and evidence | [Complete report with Grafana, Prometheus and Jaeger evidence](docs/LinkPulse-DevOps-Report-With-Evidence.pdf) |

The Render service may need a moment to wake up. The four public API endpoints above were verified on 30 December 2026. Render hosts the API; the monitoring stack runs locally with Docker Compose.

## 1. How it works

LinkPulse evaluates seven indicators: missing HTTPS, IP-address hosts, the `@` symbol, excessive subdomains, Punycode, common phishing words and unusually long URLs.

| Score | Verdict |
| --- | --- |
| 0–29 | LOW RISK |
| 30–59 | SUSPICIOUS |
| 60–100 | DANGEROUS |

The API returns the URL, verdict, score, warning reasons and advice. Statistics are held in memory and reset when the application restarts.

## 2. Test the API (no installation)

Open [Swagger UI](https://linkpulse-ngo2.onrender.com/docs), expand an endpoint, select **Try it out**, then **Execute**.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Health status and uptime |
| POST | `/check` | Analyse a URL and return a score and verdict |
| GET | `/stats` | Totals by verdict and five most recent analyses |
| GET | `/metrics` | Request count, latency and analysis counters |

### Example request

`POST /check`

```json
{
  "url": "https://example.com"
}
```

Expected response:

```json
{
  "url": "https://example.com",
  "verdict": "LOW RISK",
  "score": "0/100",
  "summary": "0 warning(s) out of 7 checks",
  "reasons": [],
  "advice": "No major warning, but stay careful."
}
```

Other examples (synthetic URLs; the API does not fetch them):

| JSON url value | Expected verdict | Expected score |
| --- | --- | --- |
| `https://example.com` | LOW RISK | 0/100 |
| `http://example.com/free-gift` | SUSPICIOUS | 40/100 |
| `http://192.0.2.1/login-verify` | DANGEROUS | 70/100 |

### PowerShell

```powershell
$base = "https://linkpulse-ngo2.onrender.com"
Invoke-RestMethod "$base/health"
Invoke-RestMethod -Uri "$base/check" -Method Post -ContentType "application/json" -Body '{"url":"https://example.com"}'
Invoke-RestMethod "$base/stats"
(Invoke-WebRequest -UseBasicParsing "$base/metrics").Content
```

## 3. Run locally

Prerequisites: Git, Python 3.13, Docker with Docker Compose, and (for Section 6) Kind and kubectl.

```powershell
git clone https://github.com/Malekkk25/linkpulse.git
cd linkpulse
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

On Linux/macOS, use `.venv/bin/python` instead of `.\.venv\Scripts\python.exe`.

Open [local Swagger](http://localhost:8000/docs). Stop the Python server before running another service on port 8000.

### Run the published image

```powershell
docker pull malekk25/linkpulse:latest
docker run --rm -p 8000:8000 malekk25/linkpulse:latest
```

The image is tagged with both `latest` and the Git commit SHA. The SHA tag makes the validated source revision identifiable; `latest` is updated by successful main-branch runs.

## 4. Architecture and CI/CD

```mermaid
flowchart LR
    Git[GitHub issues and PRs] --> Tests[Pytest]
    Tests --> Security[Bandit SAST and ZAP DAST]
    Security --> Build[Docker build]
    Build --> Kind[Kind deployment and API validation]
    Kind --> Registry[Docker Hub on main]
    Registry --> Render[Render API]
    Registry --> Local[Local Kubernetes]
```

| Stage | Implementation |
| --- | --- |
| Version control | Feature branches, Conventional Commits, pull requests and issue tracking |
| CI | Pytest with Python 3.13 |
| Security | Bandit static analysis and OWASP ZAP dynamic API testing |
| Build | Docker image tagged with the commit SHA |
| CD validation | Load the built image into a temporary Kind cluster; validate rollout, health, OpenAPI and metrics |
| Publication | Push validated SHA and latest tags to Docker Hub on main |
| Cloud bonus | Render public service configured from the Docker Hub image |
| GitLab bonus | Test, SAST and container validation (including ZAP); registry publication is configured for the default branch |

Workflow files: [CI/CD](.github/workflows/ci.yml), [Security](.github/workflows/security.yml), [GitLab CI](.gitlab-ci.yml).

Render deployment is separate from the temporary CI Kind cluster; automatic Render redeployment is not configured in these workflows.

## 5. Observability: reproduce the demonstration

Start the complete stack from the repository root.

```powershell
docker compose up -d --build
docker compose ps -a
```

| Component | Image / source | Address |
| --- | --- | --- |
| FastAPI | Local Dockerfile | [Swagger](http://localhost:8000/docs) |
| Prometheus | `prom/prometheus` | [Query UI](http://localhost:9090) · [Targets](http://localhost:9090/targets) |
| Grafana | `grafana/grafana` | [Dashboard](http://localhost:3000) |
| Jaeger | `jaegertracing/jaeger:latest` | [Traces](http://localhost:16686) |
| Traffic generator | `python:3.13-slim` | Terminal logs |

Grafana is provisioned from `grafana/` and supports anonymous viewer access in the local Compose setup.

### Generate traffic

The `traffic` service runs `traffic.py` automatically when the stack starts. It waits for the API to be healthy and executes five 30-second phases: calm, rush hour, synthetic phishing-like URLs, intentional errors, and calm again. The intended rates are 1, 8, 5, 3 and 1 requests per second, respectively.

```powershell
docker compose logs -f traffic
```

To repeat the workload after completion:

```powershell
docker compose restart traffic
docker compose logs -f traffic
```

The intentionally invalid requests produce HTTP 404 and 422 responses, which are useful for observing error traffic.

### Prometheus queries

Confirm the API target is UP:

```promql
up{job="linkpulse"}
```

Total request rate (requests per second; rolling two-minute interval):

```promql
sum(rate(linkpulse_requests_total[2m]))
```

Request rate by endpoint and status:

```promql
sum by (path, status) (rate(linkpulse_requests_total[2m]))
```

Average response time in milliseconds (when traffic exists):

```promql
1000 * sum(rate(linkpulse_request_seconds_sum[2m])) / sum(rate(linkpulse_request_seconds_count[2m]))
```

Select **Graph** and a recent time range. Generate traffic before evaluating rate and latency.

### Grafana, logs and Jaeger

1. Open Grafana and select the provisioned LinkPulse dashboard. Set the time range to the last 15–30 minutes.
2. Inspect verdict totals, links per second and requests per second by route/status.
3. Run `docker compose logs --tail=30 api` to inspect structured JSON logs for request and analysis events.
4. Open Jaeger, choose service `linkpulse`, select operation `POST /check`, and open a recent trace to examine its spans and duration.

### Recorded demonstration (30 December 2026)

| Evidence | Observed result |
| --- | --- |
| Grafana | 450 links analysed: 191 low risk, 109 suspicious, 150 dangerous |
| Prometheus | Peak approximately 4.4 requests/second on the captured two-minute rate graph |
| Jaeger | 20 traces returned; displayed POST /check traces contained five spans |

These are observed results from the local demonstration, not performance guarantees.

Cleanup: `docker compose down`.

## 6. Kubernetes deployment with Kind

Stop any server using the desired host port if needed. Create a new cluster only if it does not already exist.

```powershell
kind get clusters
kind create cluster --name linkpulse-cluster
kubectl config use-context kind-linkpulse-cluster
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl rollout status deployment/linkpulse -n linkpulse --timeout=120s
kubectl get all -n linkpulse
kubectl port-forward svc/linkpulse 8080:8000 -n linkpulse
```

Keep port-forward running and open [Kubernetes Swagger](http://localhost:8080/docs).

### Self-healing test

Run in a second PowerShell terminal:

```powershell
Invoke-RestMethod http://localhost:8080/health
kubectl get pods -n linkpulse
kubectl delete pod -l app=linkpulse -n linkpulse
kubectl get pods -n linkpulse -w
```

Kubernetes automatically creates a replacement pod. In the recorded demonstration, the new pod was Ready at an age of 8 seconds. With one replica, there may be a brief interruption; restart port-forwarding if needed.

The manifests define the namespace, Deployment, Service, health probes and resource requests/limits. Cleanup your demo cluster with `kind delete cluster --name linkpulse-cluster`.

## 7. Security reports

- **SAST — Bandit:** analyses Python source files (`main.py`, `observability.py`).
- **DAST — OWASP ZAP:** starts the API, waits for health, and scans its OpenAPI specification at runtime.
- The workflow retains the text Bandit report and the HTML ZAP report as downloadable artifacts, even when a scan step fails.

Open the [security workflow run](https://github.com/Malekkk25/linkpulse/actions/runs/52820969227), scroll to **Artifacts**, and download the reports. A passing workflow is not proof of zero vulnerabilities: review the findings and warnings. The ZAP `-I` option allows warnings without failing the job.

## 8. Main challenge and resolution

During security integration, earlier CI/CD jobs remained at **Waiting for a runner** for over 30 minutes. Incorrect YAML step indentation was also identified. The exact cause of the runner delay was not confirmed.

The workflow structure was corrected and the pipeline rerun. [PR #17](https://github.com/Malekkk25/linkpulse/pull/17) passed its five checks. [PR #19](https://github.com/Malekkk25/linkpulse/pull/19) integrated the reusable security workflow into the delivery pipeline.

**Lesson learned:** validate workflow syntax, distinguish queued jobs from failing steps, check runner availability and review scan artifacts before concluding that a deployment is successful.

## 9. Project structure

```text
linkpulse/
├── .github/workflows/    # GitHub CI/CD and security workflows
├── grafana/              # Provisioned dashboards and datasource
├── k8s/                  # Namespace, Deployment and Service
├── docs/                 # Final report and evidence
├── .gitlab-ci.yml        # GitLab bonus pipeline
├── Dockerfile
├── compose.yaml
├── main.py               # API and URL risk rules
├── observability.py      # Metrics and structured logging
├── prometheus.yml
├── requirements.txt
├── test_main.py
├── traffic.py            # Controlled traffic simulation
└── README.md
```

## 10. Limitations

LinkPulse is an educational heuristic classifier, not a production threat intelligence service. Its verdicts do not prove a link is malicious or safe. Statistics reset with process restarts. The local Compose monitoring lab is separate from Render, and the temporary Kind environment validates delivery rather than providing a production Kubernetes service.
