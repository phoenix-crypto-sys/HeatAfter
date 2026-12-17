# Data Sources

This document tracks all datasets, spatial boundaries, and metadata schemas used in **HeatAfter**.

## Directory Conventions

| Directory | Purpose | Tracked in Git |
| :--- | :--- | :--- |
| `data/raw/` | Unmodified source files downloaded from providers | No (`.gitkeep` only) |
| `data/processed/` | Cleaned, joined, and analysis-ready tables | No (`.gitkeep` only) |
| `data/sample/` | Lightweight fixtures for development and demos | Yes |
| `data/metadata/` | Data dictionaries, schemas, and source manifests | Yes |

## Source Catalog

Add an entry below whenever a new dataset is introduced:

| Dataset | Provider | Spatial / Temporal Granularity | License | Target Tier |
| :--- | :--- | :--- | :--- | :--- |
| *TBD* | *TBD* | *TBD* | *TBD* | `data/raw/` |

## Safeguards

- Never commit raw satellite rasters, large CSVs, or sensitive personal health/demographic records.
- Document required environment variables or public API endpoints without storing secrets in the repository.
