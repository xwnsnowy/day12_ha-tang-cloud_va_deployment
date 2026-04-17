# Day 12 Lab - Mission Answers

Student: 2A202600487_NguyenTienThanh

Date: 2026-04-17

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found

1. API key hardcoded directly in source code.
2. Database credential hardcoded directly in source code.
3. Logging secrets to stdout.
4. No `/health` endpoint for liveness checks.
5. Fixed `localhost` host binding, not suitable for containers.
6. Fixed `port=8000`, does not read cloud-injected `PORT`.
7. Debug reload mode enabled in runtime path.
8. No graceful shutdown handling for SIGTERM.

### Exercise 1.3: Comparison table

| Feature      | Develop                | Production                              | Why Important?                               |
| ------------ | ---------------------- | --------------------------------------- | -------------------------------------------- |
| Config       | Hardcoded values       | Environment variables via config module | Secure and portable across environments      |
| Health check | Missing                | `/health` endpoint exists               | Platform can auto-restart unhealthy instance |
| Logging      | `print()`              | Structured JSON logging                 | Better observability and parsing             |
| Shutdown     | Abrupt stop            | Graceful handling in lifespan/signal    | Avoid dropping in-flight requests            |
| Host/Port    | `localhost:8000` fixed | `0.0.0.0` + env `PORT`                  | Required for container/cloud networking      |

## Part 2: Docker

### Exercise 2.1: Dockerfile questions

1. Base image: `python:3.11` (develop) and `python:3.11-slim` (production).
2. Working directory: `/app` (runtime) and `/build` in builder stage.
3. Copy `requirements.txt` first to maximize Docker layer caching for dependencies.
4. `CMD` is default command and can be overridden; `ENTRYPOINT` is fixed executable semantics.

### Exercise 2.3: Image size comparison

- Develop image: ~800+ MB (single-stage, full image)
- Production image: ~160-300 MB (multi-stage, slim runtime)
- Reduction: major reduction due to removing build-time dependencies

### Exercise 2.4: Docker Compose architecture

- `agent` service: FastAPI application
- `redis` service: shared state / cache backend
- Service communication: internal compose network, `redis` reachable by hostname `redis`

## Part 3: Cloud Deployment

### Exercise 3.1: Railway deployment

- Platform: Railway
- URL: https://day12-agent-deployment-production-9f8d.up.railway.app
- Env vars configured: `AGENT_API_KEY`, `JWT_SECRET`, `ENVIRONMENT`, `PORT`, `RATE_LIMIT_PER_MINUTE`, `DAILY_BUDGET_USD`
- Screenshot: [Deployment dashboard](screenshots/deploy-dashboard.png)

### Exercise 3.2: render.yaml vs railway.toml

- `railway.toml`: concise deployment instructions and runtime command.
- `render.yaml`: more declarative IaC style, includes service and env definitions in YAML.

## Part 4: API Security

### Exercise 4.1-4.3: Test results summary

- Missing API key returns `401 Unauthorized`.
- Valid API key returns `200 OK` with answer payload.
- Rate limiter returns `429 Too Many Requests` after threshold.

### Exercise 4.4: Cost guard implementation

Approach implemented:

1. Estimate token usage from input/output lengths.
2. Track daily accumulated cost in application state.
3. Reject requests with `503` when budget threshold exceeded.
4. Reset accumulated counters by date boundary.

## Part 5: Scaling & Reliability

### Exercise 5.1-5.5: Implementation notes

1. Added `/health` endpoint for liveness.
2. Added `/ready` endpoint for readiness and startup state.
3. Added SIGTERM handler and app lifespan hooks for graceful shutdown.
4. Stateless-compatible architecture via Redis URL configuration (shared backing store).
5. Added Docker Compose service orchestration and health checks.

## Self-check summary

- Security: implemented API key auth + rate limit + budget guard
- Reliability: health/readiness + graceful shutdown present
- Deployment readiness: Dockerfile, compose, env template, platform configs present
- Deployment and evidence: completed with public URL and screenshots attached
