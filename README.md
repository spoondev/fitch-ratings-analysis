# Fitch Ratings Data Analysis

Python scripts for analyzing Fitch credit ratings data from NRSRO filings. Creates analytical data baskets for corporate credit research.

## Overview

This project processes Fitch ratings data (~2.4M records) to create focused analytical datasets for:
- Multi-facility capital structure analysis
- Credit cycle analysis (fallen angels & rising stars)
- Sector-level corporate credit research

## Scripts

### `create_baskets.py`
Creates three analytical CSV files from the source parquet data:

1. **Capital Structure Basket** (`capital_structure.csv`)
   - Top 100 corporate issuers with multiple debt types
   - Enables comparison of Long Term vs Unenhanced ratings across instruments

2. **Credit Cycle Basket** (`credit_cycle.csv`)
   - Issuers with both upgrades and downgrades (2015-2024)
   - Identifies fallen angels and rising stars

3. **Sector Basket** (`sector_basket.csv`)
   - All Corporate sector records for industry-level analysis

### `match_cusips.py`
Matches Fortune 100 companies to Fitch ratings data via CUSIP lookup.

## Setup

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install pandas pyarrow
```

## Usage

```bash
# Generate all three baskets
python create_baskets.py
```

## Data Requirements

Place the source data file in the project root:
- `fitch_ratings_consolidated.parquet` - Consolidated Fitch NRSRO filings

## Documentation

See `claude.md` for detailed column definitions, rating action codes, and data schema.
