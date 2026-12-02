# 0003. Python 3.12 with uv, ruff, mypy and pytest

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

The project needs one reproducible toolchain for the simulator, Spark jobs, API and tests, set up quickly and run identically in CI.

## Options considered

1. **Poetry**: mature, already known; slower resolution and installs.
2. **uv**: very fast, manages Python versions, lockfile, dependency groups and tools in one binary; now a common standard for new projects.
3. **pip + venv + requirements.txt**: minimal; no lockfile semantics.

## Decision

Python 3.12 managed by **uv**, with **ruff** (lint + format), **mypy** (strict on `src/`) and **pytest**. Code, comments, commits and docs are in English.

## Consequences

- `uv sync` reproduces the environment locally and in CI.
- Python 3.12 is chosen for broad compatibility with PySpark and Airflow; revisit when both support newer versions.
- Airflow runs in its own container image, not in the project's virtual environment, to avoid dependency conflicts.
