---
name: verify-public-dataset
description: "Validate any downloaded public CSV or JSON dataset for schema, freshness, completeness, and duplicate keys before using it in analysis or dashboards."
---

# Verify Public Dataset Before Use

Use this skill whenever pulling public datasets (government stats, benchmarks, registries, open indices) into a report, tracker, or routine.

## 1. Run the Deterministic Gate First
Run `scripts/verify_public_dataset.py <file>` with:
- `--required-fields col1,col2,...` for every field your downstream report depends on
- `--min-rows N` to catch empty or truncated downloads
- `--date-field <col> --max-age-days <D>` to catch stale sources before citing them as current
- `--unique-field <col>` when records should not repeat

## 2. Failure Rules
- Exit code `0` (`PASS`): safe to summarize or feed into a dashboard, citing the `latest_date` from the receipt.
- Exit code `1` (`FAIL`): do not guess or fill missing values; report the exact schema, freshness, or duplicate issue and either fetch a newer source or flag the data as stale.
