# Argos — Project Context

> Argos Panoptes, the hundred-eyed giant of Greek myth, never slept and never stopped watching.
> Argos watches every Pix and card transaction of a simulated Brazilian digital bank.

## 1. What this is

**Argos** is an end-to-end **fraud detection data platform** for **Banco Ipê**, a fictional Brazilian digital bank.

It simulates the bank's activity (customers, accounts, devices, logins, Pix transfers, card purchases) with realistic fraud patterns injected. It then runs that data through a production-style data platform:

```
Simulator ──► Landing (object storage) ──► Bronze ──► Silver ──► Gold ──► Serving
 (Banco Ipê)       raw JSONL/Parquet        Iceberg    Iceberg    Iceberg    Postgres + FastAPI
                                                │          │          │
                                     Airflow orchestration, data quality checks,
                                     LGPD tokenization, observability, catalog
```

The output is a set of **fraud prevention data products**:

- **Fraud features** per account and per customer (transaction velocity, new devices, new Pix recipients, mule-account signals).
- **A rules engine + risk score**, evaluated against the simulator's ground-truth labels (precision, recall, false-positive rate).
- **A scoring API** (`POST /score`, `GET /accounts/{id}/risk`) that a payment authorizer could call.
- **Dimensional marts** for risk and fraud analysts.
- **(Phase 5) An analyst assistant**: an LLM agent that answers questions such as "why was account X flagged?" by calling safe, read-only tools over the gold layer.

## 2. Why it exists (the business problem)

Brazilian digital banks process millions of Pix and card transactions per day. Fraud is fast. A Pix transfer settles in seconds and is hard to reverse. Fraud teams need:

1. **Reliable, timely data**: late or wrong data means fraud gets through or good customers get blocked.
2. **Features that capture behaviour**, not single transactions: "10th Pix to a new recipient in 15 minutes from a device first seen today".
3. **Measurable rules and models**: every rule has a cost (false positives = blocked customers, support calls) and a benefit (fraud caught).
4. **Compliance**: LGPD requires minimizing and protecting personal data (CPF, name, phone, Pix keys).

Argos addresses each of these with real engineering, not mock-ups.

## 3. Domain: Banco Ipê

### Entities

| Entity | Key fields | Notes |
|---|---|---|
| `customer` | customer_id, name, cpf, birth_date, state, income_band, created_at | PII: name, cpf, birth_date |
| `account` | account_id, customer_id, branch, number, type, opened_at, status | |
| `device` | device_id, customer_id, os, first_seen_at | |
| `pix_key` | key_id, account_id, key_type (cpf/email/phone/random), key_value | PII: key_value |
| `card` | card_id, account_id, last4, status | Never store a full PAN |
| `merchant` | merchant_id, name, mcc, city, state | |
| `login_event` | event_id, customer_id, device_id, ip_state, occurred_at, success | |
| `pix_transaction` | tx_id, payer_account_id, payee_account_id or external key, amount_cents, occurred_at, device_id, channel | |
| `card_transaction` | tx_id, card_id, merchant_id, amount_cents, occurred_at, entry_mode, status | |

Every event carries `event_id` (UUID), `occurred_at` (UTC), and `schema_version`.
The simulator also writes a **separate label stream** (`fraud_label`: tx_id, is_fraud, scenario). Labels are never mixed into transaction events, because in real life labels arrive late, via chargebacks and customer complaints.

### Fraud scenarios injected by the simulator

| Scenario | Pattern | Expected signals |
|---|---|---|
| **Account takeover (ATO)** | Login from a new device and another state, then several high-value Pix to new recipients, often at night | new device, geo change, recipient novelty, velocity |
| **Mule accounts (contas laranja)** | Recently opened accounts receive money from many unrelated payers, then cash out within minutes | fan-in, fan-out, account age, pass-through ratio |
| **Card testing** | Burst of tiny card purchases at many merchants, then a large purchase | micro-amount velocity, merchant diversity |
| **Social engineering / APP scam** | The real customer, on their usual device, sends an unusually large Pix to a new recipient | amount z-score vs. history, recipient novelty |

The APP scam is deliberately hard: rules will miss part of it. Documenting that limitation honestly is part of the project.

### Realism targets

- Daily and weekly seasonality (peaks at lunch and evening; payday spikes on the 5th business day).
- Log-normal amounts per customer income band.
- Fraud rate around 0.1–0.5% of transactions (heavily imbalanced, as in reality).
- Deterministic output for a given `--seed`, so tests and bug reports are reproducible.

## 4. Target architecture (summary)

Full decisions live in `docs/decisions/`. Current direction:

| Layer | Local (dev) | AWS (demo) |
|---|---|---|
| Object storage | MinIO | S3 |
| Table format | Apache Iceberg | Apache Iceberg |
| Catalog | Nessie | AWS Glue Data Catalog |
| Processing | PySpark (local mode in a container) | PySpark (same image) |
| Ad-hoc query | DuckDB | Athena |
| Orchestration | Airflow 3 (Docker Compose) | Same, local, pointing at AWS |
| Serving | Postgres + FastAPI | Same |
| Observability | Prometheus + Grafana | Same |
| Catalog / lineage (phase 4) | OpenMetadata | — |
| IaC | — | Terraform |
| CI | GitHub Actions | GitHub Actions |

Storage and catalog are **configuration**, not code: the same jobs run against MinIO+Nessie or S3+Glue.

## 5. Constraints

| Constraint | Value | Consequence |
|---|---|---|
| Machine | Ryzen 5 4500, 16 GB RAM, RTX 3060 12 GB, Windows 11 + Docker Desktop (WSL2) | Compose **profiles** so only the needed services run. WSL2 capped at ~12 GB. Heavy services (OpenMetadata) never run with the full stack. |
| Cloud budget | Max ~R$ 200 total; AWS Budgets alarm at US$ 15 | Develop 100% locally. AWS only for demos: `terraform apply`, demo, `terraform destroy`. No Redshift, no EMR, no NAT Gateway. |
| Time | ~12–18 h/week, in short sessions (mornings, late nights, Tuesday afternoons) | Tasks sized to fit 1.5–3 h. Every phase ends in a demoable state. |
| Language | Code, commits, docs: English. Mentoring conversation: Portuguese (PT-BR). | |

## 6. Repository layout (target)

```
argos-fraud-platform/
├── src/argos/
│   ├── common/        # config, logging, Spark session, storage/catalog helpers
│   ├── simulator/     # Banco Ipê event generator
│   ├── pipelines/     # bronze/, silver/, gold/ PySpark jobs
│   ├── quality/       # data quality checks
│   ├── fraud/         # features, rules, evaluation
│   ├── api/           # FastAPI scoring service
│   └── agent/         # (phase 5) analyst assistant
├── dags/              # Airflow DAGs (thin: they only call jobs)
├── infra/
│   ├── docker/        # Dockerfiles
│   └── terraform/     # AWS demo environment
├── tests/
│   ├── unit/
│   └── integration/
├── docs/
│   ├── decisions/     # ADRs
│   └── architecture.md
├── docker-compose.yml
├── pyproject.toml     # uv
├── ROADMAP.md
├── CONTEXT.md         # this file
└── AGENTS.md          # rules for AI assistants and contributors
```

## 7. Current status

> Update this section at the end of every work session.

- **Phase:** 0 — Foundations
- **Last done:** repository created; CONTEXT, AGENTS, ROADMAP and first ADRs written. Linear project set up with Phase 0 and Phase 1 issues (ARG-1 to ARG-28).
- **In progress:** ARG-1 — Python toolchain (uv, ruff, mypy, pytest).
- **Next:** remaining Phase 0 issues (ARG-2 to ARG-7).
- **Open questions:** see `ROADMAP.md` → "Decisions to make".
