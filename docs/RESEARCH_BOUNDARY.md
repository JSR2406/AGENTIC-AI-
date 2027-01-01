# Synthetic research preview (not a clinical or operational system)

## Source findings
Previous API returned fixed outbreak probabilities, peak dates, confidence, active case counts, trend and alert levels when models were missing; monitoring and alert routes claimed jobs started without actual work. App state annotations/fields were inconsistent, health probes invoked inference and startup logs included configuration URLs. Authentication and rate middleware were placeholders.

## Supported contract
Private reviewer-only API: set EPISPY_RESEARCH_KEY to a randomly generated key of at least 32 characters outside source control and use Bearer authentication via trusted local client or private TLS reverse proxy. Missing key fails closed. This is one reviewer boundary, not patient/user ownership. No browser secret and no private records stored or retrieved. Public GET /api/v1/ reports process alive only. Detailed health reports no model or live feed run.

POST /api/v1/prediction/analyze accepts only caller-declared synthetic daily aggregate counts:
```json
{"source":"synthetic_fixture","start_date":"2025-01-01","end_date":"2025-01-02","observations":[{"day":"2025-01-01","count":3},{"day":"2025-01-02","count":0}]}
```
These are invented fixture counts, not patients. Patient records, coordinates, identifiers, free text, live feeds and extra fields are rejected; a source declaration alone does not prove anonymization, so never submit actual or sensitive records. Dates and counts are bounded, duplicates and out-of-window rows rejected. Complete synthetic observation windows get a descriptive total only. Empty/incomplete windows return insufficient_data and null total (missing is not zero). No epidemiology/diagnostic inference, forecast, score, confidence, peak date, alert or response recommendation is produced. Legacy patient-shaped request is intentionally not supported; dashboard migration is required before use. Patient/live ingestion, operational risk-assessment/continuous-monitoring and alert generation remain disabled. No storage, model calls, externally transmitted data or made-up job successes.

## Security and deployment
Per-process 30-request/minute authorized-research limit; body cap 64 KiB including unknown/chunked length, five-second read deadline, compressed bodies denied; generic validation errors without echoing input; no debug traces, no store response, no startup credentials/config URL logging. No host metrics exposed. API image uses minimal existing dependency ranges, nonroot user, no data directories or model dependencies; loopback launcher disables access logging. No actual Docker build or network runtime was performed.
Root legacy epidemic agent entrypoint returns disabled status instead of reading files or sending fabricated predictions to a model. Other historical ML/data/dashboard modules remain unverified and must not be treated as a live health system. Before any real use: independent clinical validation, privacy and data governance, accountable owner identity, reviewed de-identification and secure storage, distributed quotas/ingress and observability, deployment tests and appropriate regulatory review. This change is not healthcare guidance.

## Verification
`python -m pytest src/tests/test_api.py -q`: seven synthetic tests passed (authorization, complete/empty/missing/zero distinctions, adverse payloads, no operational success, rate/byte/timeout limits). No patient data, provider, model, feed, deployment, or external service calls. Existing historical test files and full dashboard not verified.
