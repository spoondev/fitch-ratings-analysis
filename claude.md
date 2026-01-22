# Fitch Ratings Data Analysis Project

## Purpose
Analyze Fitch ratings action data for Fortune 100 and corporate issuers. This project processes NRSRO (Nationally Recognized Statistical Rating Organization) filings to enable credit analysis and research.

## Data Sources

### Primary Data File
- **File**: `fitch_ratings_consolidated.parquet`
- **Rows**: 2,369,144
- **Columns**: 14

### Column Definitions
| Column | Description |
|--------|-------------|
| `file_name` | Source NRSRO XML file name |
| `filing_date` | Date of NRSRO filing |
| `period_start` | Start of rating period |
| `period_end` | End of rating period |
| `sector` | Sector classification (Corporate, US Public, Financial, etc.) |
| `issuer_name` | Name of the rated entity |
| `issuer_lei` | Legal Entity Identifier |
| `instrument_name` | Name of the rated instrument |
| `cusip` | CUSIP identifier |
| `rating` | Credit rating (AAA, AA, A, BBB, BB, B, CCC, etc.) |
| `rating_date` | Date of rating action |
| `rating_action` | Type of rating action |
| `rating_type` | Classification of rating |
| `is_current` | Whether rating is current |

### Rating Action Codes
| Code | Meaning |
|------|---------|
| `UP` | Upgrade |
| `DG` | Downgrade |
| `NW` | New Rating |
| `WE` | Withdrawn - Entity Related |
| `WO` | Withdrawn - Other |
| `WD` | Withdrawn |
| `HS` | Historical |

### Rating Types
- Long Term Rating
- Short Term Rating
- Long Term Issuer Default Rating
- Short Term Issuer Default Rating
- Unenhanced Long Term Rating
- Enhanced Long Term Rating
- Local Currency Long Term/Short Term Issuer Default Rating
- Rating variants with `(xgs)` suffix

### Sector Values
- Corporate (~116K records)
- US Public
- Financial
- Insurance
- Sovereign
- INT Public
- CDO, CLO, CMBS, RMBS, Other ABS, ABCP

## Scripts

### `match_cusips.py`
Matches Fortune 100 companies to Fitch ratings data via CUSIP lookup.

### `create_baskets.py`
Creates three analytical data baskets:

1. **Capital Structure Basket** (`capital_structure.csv`)
   - Top 100 corporate issuers with multiple debt types
   - Enables multi-facility rating analysis
   - Criteria: >= 2 distinct rating types, ranked by instrument count

2. **Credit Cycle Basket** (`credit_cycle.csv`)
   - Issuers with both upgrades (UP) and downgrades (DG) in 2015-2024
   - Enables fallen angel / rising star analysis
   - Useful for identifying high action velocity issuers

3. **Sector Basket** (`sector_basket.csv`)
   - All Corporate sector records
   - Base dataset for industry-level filtering

## Output Files
- `fortune100_ratings_action.csv` - Fortune 100 company ratings
- `capital_structure.csv` - Multi-facility issuers basket
- `credit_cycle.csv` - Credit cycle analysis basket
- `sector_basket.csv` - Full Corporate sector data

## Environment
- Python virtual environment: `.venv`
- Dependencies: `pandas`, `pyarrow`

## Usage
```bash
# Activate virtual environment
source .venv/bin/activate

# Create all baskets
python create_baskets.py
```
