# RecallOPS AI

Incident-response and predictive-failure intelligence backend with Flask APIs,
scikit-learn models, local telemetry storage, and optional Groq/Hindsight
integrations.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m backend.app
```

Telemetry is opt-in. Run its independent one-minute worker with:

```powershell
$env:TELEMETRY_COLLECTION_ENABLED="True"
python -m backend.telemetry.worker
```

The worker is separate from Flask, handles SIGINT/SIGTERM, stores observations
in SQLite, suppresses duplicate timestamps, and prunes according to
`TELEMETRY_RETENTION_RECORDS`. Unavailable application metrics remain `null`;
active HTTP requests are not database connections.

## API surface

- `GET /api/health`
- `POST /api/telemetry/collect`
- `GET /api/telemetry/latest`
- `GET /api/telemetry/history?limit=60`
- `GET /api/telemetry/summary`
- `POST /api/telemetry/predict`
- `GET /api/telemetry/alerts?limit=100`
- `POST /api/telemetry/alerts/<alert_id>/acknowledge`
- `GET /api/memory/search?q=...`
- Existing incident, prediction, resolution, and ML analytics routes remain
  registered by `backend.app`.

If `TELEMETRY_AUTH_TOKEN` is configured, send it as the
`X-Telemetry-Token` header to all telemetry and alert endpoints. Leave it
empty only for local-only development.

CORS is disabled by default. Set `CORS_ORIGINS` to a comma-separated allowlist
of trusted frontend origins when browser access is required.

## Tests and limitations

```powershell
python -m pytest -q --basetemp .pytest-tmp
python -m pytest --cov=backend --cov-report=term-missing --basetemp .pytest-tmp
```

Synthetic model metrics are not production validation. Groq/Hindsight tests
must be opt-in and credentialed through environment variables. AI output and
retrieved memories are untrusted; recommendations require human review and
are never executed automatically.

To fingerprint the current model artifacts without retraining:

```powershell
python -m backend.ml.model_manifest
```

This writes `reports/model_manifest.json`, including SHA-256 fingerprints and
the installed scikit-learn version.

The controlled Hindsight comparison helper is available through
`experiments.compare_memory.evaluate_scenarios`. It reports memory presence,
severity, and root-cause observations for predefined scenarios, but does not
claim accuracy improvement without ground-truth labels.
