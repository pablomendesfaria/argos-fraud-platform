# Roadmap

Time budget: ~12–18 h/week. Estimates assume that pace.
Every phase ends in a **demoable state**: it runs with one command and has an updated README.

> **Job-search checkpoint:** after Phase 2, the project is strong enough to put on the CV and portfolio. Start applying then. Keep building in parallel.

Legend: `[ ]` todo · `[x]` done · **Learn** = concepts to study before or during the phase.

---

## Phase 0 — Foundations (~1 week)

Goal: a clean, professional repository with CI before any feature exists.

**Learn:** uv workflows, ruff, mypy, pytest refresh, GitHub Actions basics, Conventional Commits, ADRs.

- [x] `uv init` as a package (`src/argos`), Python 3.12 pinned in `.python-version`
- [ ] Dev dependencies: ruff, mypy, pytest, pytest-cov, pre-commit
- [x] Configure ruff + mypy (strict on `src/`) in `pyproject.toml`
- [ ] `pre-commit` hooks: ruff, ruff-format, end-of-file, trailing whitespace
- [x] A first trivial function + test, to prove the toolchain works
- [ ] GitHub Actions CI: lint + type check + tests on every push and PR
- [ ] Branch protection on `main` (PR required, CI must pass)
- [ ] `README.md` skeleton: one-paragraph pitch, architecture placeholder, "How to run", status badge
- [ ] `.env.example`
- [ ] Docker Desktop: cap WSL2 memory at 12 GB (`%UserProfile%\.wslconfig`)
- [ ] AWS account: root MFA, an IAM user/role for Terraform, **AWS Budgets alarm at US$ 15**

**Done when:** a PR with the toolchain is merged on `main`, CI is green, the README badge shows it.

---

## Phase 1 — Simulator + Bronze (~2–3 weeks)

Goal: Banco Ipê generates realistic events, and they land as Iceberg bronze tables, orchestrated by Airflow.

**Learn:** Pix and card payment flows, fraud typologies, Faker `pt_BR`, valid CPF generation, object storage (S3 API), Iceberg basics (snapshots, partitioning, schema evolution), Nessie, Spark sessions with Iceberg, Airflow 3 (DAGs, logical date, retries, backfill).

### 1a. Simulator
- [ ] Domain model (pydantic) for all entities in `CONTEXT.md` §3
- [ ] Population generator: customers, accounts, devices, Pix keys, cards, merchants
- [ ] Normal behaviour: seasonality, payday spikes, log-normal amounts by income band
- [ ] Fraud scenarios: ATO, mule accounts, card testing, APP scam
- [ ] Separate `fraud_label` stream
- [ ] Deterministic by `--seed`; CLI: `argos-sim --start ... --end ... --seed ...`
- [ ] Writes JSONL (or Parquet) to `landing/<event_type>/dt=YYYY-MM-DD/hour=HH/`
- [ ] Unit tests on invariants (fraud rate within range, no tx before account opening, valid CPFs, same seed = same output)

### 1b. Platform + Bronze
- [ ] Docker Compose: MinIO, Nessie, Postgres (Airflow metadata), Airflow 3, Spark job image; profiles (`core`, `orchestration`, `observability`)
- [ ] `argos.common`: settings, structured logging, Spark session factory with Iceberg + Nessie
- [ ] Bronze job: landing → Iceberg bronze, append-only with `_ingested_at`, `_source_file`; idempotent per hour
- [ ] Airflow DAG: hourly, simulate → ingest bronze; backfill for a past week works
- [ ] Query bronze from DuckDB in a notebook or script
- [ ] Integration test: run bronze job on a small fixture against MinIO + Nessie

**Done when:** `docker compose --profile core --profile orchestration up` + one DAG trigger produces bronze Iceberg tables you can query. README has an architecture diagram.

---

## Phase 2 — Silver + Gold dimensional (~2–3 weeks)

Goal: clean, trustworthy, LGPD-compliant data and an analytical model.

**Learn:** dedup strategies, `MERGE INTO`, partition overwrite, late data, SCD Type 2, Kimball star schema, HMAC tokenization, data quality dimensions (completeness, uniqueness, validity, freshness).

- [ ] Silver jobs: explicit schemas, typing, dedup by `event_id`, validation → quarantine tables
- [ ] PII tokenization (HMAC-SHA256) in silver; raw PII only in restricted bronze namespace
- [ ] Late-arriving data: reprocess a sliding window of hours
- [ ] Gold dimensions: `dim_customer` (SCD2), `dim_account`, `dim_merchant`, `dim_device`, `dim_date`
- [ ] Gold facts: `fct_pix_transaction`, `fct_card_transaction`, `fct_login`
- [ ] Data quality checks after each layer; results stored in a table; DAG fails on critical checks
- [ ] Idempotency tests (run twice → same row counts and checksums)
- [ ] README: data model diagram + data dictionary (`docs/data-dictionary.md`)

**Done when:** full DAG bronze → silver → gold runs for a week of data, quality checks pass, and analytical questions ("fraud rate by state and channel") are answerable with SQL.

> **Checkpoint:** update CV and portfolio site. Start applying.

---

## Phase 3 — Fraud features, rules and scoring API (~2–3 weeks)

Goal: the actual fraud prevention data product.

**Learn:** window functions over event time, feature engineering for fraud, precision/recall/F1 under class imbalance, cost of false positives, offline vs. online feature stores, FastAPI + pydantic v2, OAuth 2.0 client credentials and JWT.

- [ ] Feature tables in gold: velocity (1 h / 24 h / 7 d), recipient novelty, device novelty, geo change, amount z-score, account age, fan-in/fan-out, pass-through ratio
- [ ] Rules engine: rules as data (YAML) with severity; produces `risk_score` and `reasons`
- [ ] Evaluation job: precision, recall, false-positive rate per rule and per scenario, using `fraud_label`; report written to gold + markdown
- [ ] Publish latest features + scores to Postgres (online serving table)
- [ ] FastAPI: `POST /score` (decision: approve / review / block + reasons), `GET /accounts/{id}/risk`, `/health`, OpenAPI docs
- [ ] JWT auth (client credentials)
- [ ] API tests (pytest + httpx), p95 latency measured
- [ ] README: "Results" section with the evaluation numbers and honest limitations

**Done when:** a script replays a day of transactions through `POST /score` and prints fraud caught vs. false positives.

---

## Phase 4 — Production readiness + AWS demo (~2–3 weeks)

Goal: show the operational side: observability, governance, cloud.

**Learn:** Prometheus metrics types, Grafana dashboards, Airflow StatsD metrics, OpenMetadata, Terraform basics, S3 + Glue Catalog + Athena with Iceberg, IAM least privilege, GitHub Actions for images.

- [ ] Prometheus + Grafana: pipeline durations, row counts, quality check results, data freshness, API latency/error rate
- [ ] Alerting rule examples (freshness SLA broken, fraud rate anomaly)
- [ ] OpenMetadata (separate profile): catalog + lineage of the Iceberg tables
- [ ] Terraform: S3 buckets, Glue database, Athena workgroup, IAM role, budget
- [ ] Run the pipeline against S3 + Glue; query gold in Athena; record a demo (GIF/video) and destroy
- [ ] CI: build and push Docker images on tag; `terraform fmt` + `validate` in CI
- [ ] `docs/architecture.md` complete; ADRs up to date

**Done when:** the README shows a Grafana screenshot, an Athena query on AWS and a lineage graph, and the AWS bill is under budget.

---

## Phase 5 — Analyst assistant + ML (~2–3 weeks, optional but high value)

Goal: match the "IA generativa / agentes" requirement and go beyond rules.

**Learn:** tool-calling LLM agents, LangGraph, prompt engineering, guardrails, agent evaluation; gradient boosting (LightGBM), handling class imbalance, model vs. rules comparison.

- [ ] Agent tools (read-only): `get_account_risk`, `get_recent_transactions`, `explain_score`, `run_safe_query` (allowlisted gold tables, row limit, no PII)
- [ ] LangGraph agent; LLM via API or local model on the RTX 3060 (Ollama)
- [ ] Evaluation set: 20–30 analyst questions with expected answers; score the agent
- [ ] `POST /assistant/ask` endpoint
- [ ] LightGBM model on gold features; compare with rules on the same evaluation; document the result

**Done when:** an analyst can ask "Por que a conta X foi marcada como suspeita?" and get a correct, PII-free answer grounded in real data.

---

## Decisions to make (when the phase starts)

| Phase | Decision | Options to compare |
|---|---|---|
| 1 | Landing file format | JSONL vs. Parquet |
| 1 | How Airflow runs Spark jobs | DockerOperator vs. SparkSubmitOperator + Spark standalone vs. BashOperator in a shared image |
| 1 | Spark + Iceberg versions | Check the Iceberg/Spark compatibility matrix at that time |
| 2 | Data quality tool | Custom PySpark checks vs. Soda Core vs. Great Expectations |
| 2 | Transform style | PySpark DataFrame API vs. Spark SQL files vs. dbt-spark |
| 3 | Rules representation | YAML rules vs. Python classes |
| 5 | LLM provider | Hosted API vs. local model (Ollama) |

## Stretch goals (only after Phase 4)

- Streaming ingestion with Redpanda/Kafka + Spark Structured Streaming
- Graph features for mule rings (connected components)
- Data contracts between simulator and bronze
