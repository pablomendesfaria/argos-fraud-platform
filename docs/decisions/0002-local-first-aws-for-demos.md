# 0002. Local-first development, AWS only for demos

- **Status:** Accepted
- **Date:** 2026-12-02

## Context

- Total cloud budget is about R$ 200.
- Target job postings ask for AWS (S3, Glue, Redshift).
- Development machine: 16 GB RAM, Windows 11 with Docker Desktop (WSL2).

## Options considered

1. **Everything on AWS** (S3, Glue jobs, Redshift, MWAA): closest to production; cost far above budget (MWAA and Redshift alone exceed it in days).
2. **Everything local**: free; no cloud evidence for the AWS requirement.
3. **Local-first, AWS for demos**: develop on Docker Compose with S3-compatible storage (MinIO); provision a minimal AWS environment with Terraform only to demo, then destroy it.

## Decision

Option 3. Storage endpoint and catalog are configuration. The same jobs run against MinIO + Nessie locally and S3 + Glue Data Catalog on AWS. Gold is queried with Athena on AWS instead of Redshift.

## Consequences

- Near-zero cloud cost; an AWS Budgets alarm at US$ 15 guards it.
- Code must not depend on MinIO- or Nessie-specific behaviour.
- Redshift is not used. The README explains why Athena over Iceberg fits this workload and budget.
- Docker Compose profiles are required to fit 16 GB of RAM.
