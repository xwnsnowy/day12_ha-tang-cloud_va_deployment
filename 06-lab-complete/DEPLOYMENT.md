# Deployment Information

## Public URL

- Railway: https://day12-agent-deployment-production-9f8d.up.railway.app
- Render: Not deployed

## Platform

Railway

## Environment Variables Set

- `PORT`
- `ENVIRONMENT=production`
- `AGENT_API_KEY`
- `JWT_SECRET`
- `RATE_LIMIT_PER_MINUTE`
- `DAILY_BUDGET_USD`
- `REDIS_URL` (if redis service attached)
- `OPENAI_API_KEY` (optional; blank when using mock)

## Test Commands

### 1) Health check

```bash
curl https://day12-agent-deployment-production-9f8d.up.railway.app/health
```

Expected: JSON with `status: ok`
Verified: `200`

### 2) Readiness check

```bash
curl https://day12-agent-deployment-production-9f8d.up.railway.app/ready
```

Expected: `{"ready": true}`

### 3) Auth required

```bash
curl -X POST https://day12-agent-deployment-production-9f8d.up.railway.app/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Hello"}'
```

Expected: `401`
Verified: `401`

### 4) Valid API key

```bash
curl -X POST https://day12-agent-deployment-production-9f8d.up.railway.app/ask \
  -H "X-API-Key: YOUR_AGENT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"question":"What is deployment?"}'
```

Expected: `200`
Verified: `200`

### 5) Rate limiting

```bash
for i in {1..15}; do
  curl -s -o /dev/null -w "%{http_code}\n" \
    -X POST https://day12-agent-deployment-production-9f8d.up.railway.app/ask \
    -H "X-API-Key: YOUR_AGENT_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{"question":"test"}';
done
```

Expected: first requests `200`, then `429`

## Screenshots

Place images in `screenshots/` folder and reference below:

- `screenshots/deploy-dashboard.png`
- `screenshots/service-running.png`
- `screenshots/api-tests.png`
