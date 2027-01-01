# Agentic AI · Epidemic Prediction Research

A Python research codebase for experimenting with agent-based epidemic monitoring, data processing and dashboard workflows. The current repository is organized around a FastAPI service and an epidemiology-oriented agent system; it is **not** a generic production-ready autonomous agent framework.

`Python` · `FastAPI` · `Streamlit` · `scikit-learn` · `Transformers` · `Ollama` · `Docker`

## Architecture

| Layer | Implementation |
| --- | --- |
| Service entry point | [`run_api.py`](run_api.py), [`src/api/`](src/api) |
| Agents and integrations | [`src/agents/`](src/agents), [`src/integrations/`](src/integrations) |
| Data and models | [`src/data/`](src/data), [`src/models/`](src/models) |
| Dashboard | [`src/dashboard/`](src/dashboard) |
| Verification | [`src/tests/`](src/tests) |
| Dependencies and deployment | [`requirements.txt`](requirements.txt), [`docker-compose.yml`](docker-compose.yml), [`docs/`](docs) |

## Development

```bash
python -m venv .venv
# Activate the virtual environment for your shell.
python -m pip install -r requirements-research.txt
# Generate and set EPISPY_RESEARCH_KEY outside source control (minimum 32 chars).
python run_api.py
```

The launcher points Uvicorn at `src.api.main:app` on loopback port 8000. Only a synthetic aggregate research preview is served. Use private reviewer Bearer access configured outside source control; no patient data, actual predictions, live feeds or operational controls. See [research boundary](docs/RESEARCH_BOUNDARY.md).

## Scope and limitations

The code is an experimental health-data and ML workflow. No independent clinical validation, deployment certification or real patient-data access is established here. Use only synthetic or appropriately authorized test data, and do not rely on the outputs for medical or operational decisions.

See the [original project guide](docs/README.md) for its historical design and the [EpiSpy demo repository](https://github.com/JSR2406/EPISPY-DEMO-) for the related implementation.

## Contributing

Review the implementation before proposing changes. Keep changes scoped to agents, service contracts, or data/model experiments, include a reproducible example or validation step, and submit a pull request against the default branch. Never commit credentials or real user data.
