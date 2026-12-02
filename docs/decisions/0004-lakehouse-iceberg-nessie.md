# 0004. Medallion lakehouse on Apache Iceberg with Nessie as local catalog

- **Status:** Proposed
- **Date:** 2026-12-02

## Context

Fraud data needs reliable updates (dedup, late data, corrections), schema evolution, time travel for audits and reproducible model evaluation. Target postings mention Lakehouse / Medallion, Delta or Iceberg, Nessie and AWS Glue.

## Options considered

1. **Plain Parquet on object storage**: simple; no ACID, no `MERGE`, painful updates.
2. **Delta Lake**: mature with Spark; strongest outside Databricks only with open-source Delta; weaker AWS Glue/Athena integration than Iceberg.
3. **Apache Iceberg**: open table format, native in AWS Glue Catalog and Athena, works with Spark, DuckDB and Trino; catalog choice is pluggable.

Local catalog options for Iceberg: Nessie (git-like branches over data, Iceberg REST API), a JDBC catalog on Postgres, or a generic Iceberg REST catalog.

## Decision (proposed)

Iceberg tables in bronze, silver and gold. Nessie as the local catalog, AWS Glue Data Catalog on AWS.

## Consequences

- `MERGE INTO`, partition overwrite, snapshots and time travel are available.
- Nessie branches allow testing a pipeline change on an isolated branch of the data.
- Two catalogs (Nessie locally, Glue on AWS) must stay behind one configuration interface.
- To confirm in Phase 1: versions of Spark, Iceberg runtime and Nessie that work together.
