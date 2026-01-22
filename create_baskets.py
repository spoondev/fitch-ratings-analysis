#!/usr/bin/env python3
"""
Fitch Ratings Data Segmentation

Creates three analytical baskets from the Fitch ratings consolidated parquet file:
1. Capital Structure Basket - Top issuers with multiple debt types
2. Credit Cycle Basket - Issuers with both upgrades and downgrades (2015-2024)
3. Sector Basket - All Corporate sector data
"""

import pandas as pd
from pathlib import Path


def load_corporate_data(parquet_path: str) -> pd.DataFrame:
    """Load parquet file and filter to Corporate sector."""
    df = pd.read_parquet(parquet_path)
    corporate_df = df[df['sector'] == 'Corporate'].copy()
    return corporate_df


def create_capital_structure_basket(corporate_df: pd.DataFrame, output_path: str, top_n: int = 100) -> pd.DataFrame:
    """
    Basket 1: Capital Structure Basket

    Identifies top US corporate issuers that maintain multiple types of debt
    for multi-facility rating analysis.

    Criteria:
    - Issuers with >= 2 distinct rating_type values
    - Ranked by count of distinct instruments (instrument_name or cusip)
    - Top N issuers selected
    """
    # Count distinct rating types per issuer
    rating_type_counts = corporate_df.groupby('issuer_name')['rating_type'].nunique().reset_index()
    rating_type_counts.columns = ['issuer_name', 'distinct_rating_types']

    # Filter to issuers with multiple rating types
    multi_type_issuers = rating_type_counts[rating_type_counts['distinct_rating_types'] >= 2]['issuer_name'].tolist()

    # For these issuers, count distinct instruments
    multi_type_df = corporate_df[corporate_df['issuer_name'].isin(multi_type_issuers)]

    # Count distinct instruments per issuer (using both instrument_name and cusip)
    instrument_counts = multi_type_df.groupby('issuer_name').agg({
        'instrument_name': 'nunique',
        'cusip': 'nunique'
    }).reset_index()
    instrument_counts.columns = ['issuer_name', 'distinct_instruments', 'distinct_cusips']
    instrument_counts['max_instruments'] = instrument_counts[['distinct_instruments', 'distinct_cusips']].max(axis=1)

    # Rank by instrument count and select top N
    top_issuers = instrument_counts.nlargest(top_n, 'max_instruments')['issuer_name'].tolist()

    # Extract all records for these top issuers
    result_df = corporate_df[corporate_df['issuer_name'].isin(top_issuers)].copy()

    # Save to CSV
    result_df.to_csv(output_path, index=False)

    # Print summary statistics
    print("\n" + "=" * 60)
    print("CAPITAL STRUCTURE BASKET")
    print("=" * 60)
    print(f"Total records: {len(result_df):,}")
    print(f"Unique issuers: {result_df['issuer_name'].nunique()}")
    print(f"Unique instruments: {result_df['instrument_name'].nunique()}")
    print(f"Unique CUSIPs: {result_df['cusip'].nunique()}")
    print(f"Rating types: {result_df['rating_type'].unique().tolist()}")
    print(f"Date range: {result_df['rating_date'].min()} to {result_df['rating_date'].max()}")
    print(f"Output saved to: {output_path}")

    return result_df


def create_credit_cycle_basket(corporate_df: pd.DataFrame, output_path: str) -> pd.DataFrame:
    """
    Basket 2: Credit Cycle Basket (Fallen Angels & Rising Stars)

    Identifies issuers that experienced both credit deterioration and recovery
    within a 10-year span (2015-2024).

    Criteria:
    - rating_date between 2015-01-01 and 2024-12-31
    - Issuers with at least one UP (upgrade) AND at least one DG (downgrade)
    """
    # Parse rating_date to datetime
    corporate_df = corporate_df.copy()
    corporate_df['rating_date_dt'] = pd.to_datetime(corporate_df['rating_date'], errors='coerce')

    # Filter to date range
    start_date = pd.Timestamp('2015-01-01')
    end_date = pd.Timestamp('2024-12-31')
    date_filtered_df = corporate_df[
        (corporate_df['rating_date_dt'] >= start_date) &
        (corporate_df['rating_date_dt'] <= end_date)
    ].copy()

    # Find issuers with both UP and DG actions
    upgrades = date_filtered_df[date_filtered_df['rating_action'] == 'UP']['issuer_name'].unique()
    downgrades = date_filtered_df[date_filtered_df['rating_action'] == 'DG']['issuer_name'].unique()

    # Issuers with both
    qualifying_issuers = set(upgrades) & set(downgrades)

    # Extract all records for qualifying issuers within the date range
    result_df = date_filtered_df[date_filtered_df['issuer_name'].isin(qualifying_issuers)].copy()

    # Drop the temporary datetime column
    result_df = result_df.drop(columns=['rating_date_dt'])

    # Save to CSV
    result_df.to_csv(output_path, index=False)

    # Print summary statistics
    print("\n" + "=" * 60)
    print("CREDIT CYCLE BASKET (Fallen Angels & Rising Stars)")
    print("=" * 60)
    print(f"Total records: {len(result_df):,}")
    print(f"Unique issuers: {result_df['issuer_name'].nunique()}")
    print(f"Issuers with upgrades: {len(upgrades)}")
    print(f"Issuers with downgrades: {len(downgrades)}")
    print(f"Issuers with both UP and DG: {len(qualifying_issuers)}")
    print(f"Rating actions distribution:")
    print(result_df['rating_action'].value_counts().to_string())
    print(f"Date range: {result_df['rating_date'].min()} to {result_df['rating_date'].max()}")
    print(f"Output saved to: {output_path}")

    return result_df


def create_sector_basket(corporate_df: pd.DataFrame, output_path: str) -> pd.DataFrame:
    """
    Basket 3: Sector Basket (ETF Proxy)

    Extracts all Corporate sector data for future industry-level filtering
    and macro event analysis.

    Criteria:
    - All Corporate sector records (no further filtering)
    """
    result_df = corporate_df.copy()

    # Save to CSV
    result_df.to_csv(output_path, index=False)

    # Print summary statistics
    print("\n" + "=" * 60)
    print("SECTOR BASKET (Corporate)")
    print("=" * 60)
    print(f"Total records: {len(result_df):,}")
    print(f"Unique issuers: {result_df['issuer_name'].nunique()}")
    print(f"Unique instruments: {result_df['instrument_name'].nunique()}")
    print(f"Unique CUSIPs: {result_df['cusip'].nunique()}")
    print(f"Rating actions distribution:")
    print(result_df['rating_action'].value_counts().to_string())
    print(f"Rating types distribution:")
    print(result_df['rating_type'].value_counts().to_string())
    print(f"Date range: {result_df['rating_date'].min()} to {result_df['rating_date'].max()}")
    print(f"Output saved to: {output_path}")

    return result_df


def main():
    """Main function to create all three baskets."""
    # Define paths
    base_dir = Path(__file__).parent
    parquet_path = base_dir / 'fitch_ratings_consolidated.parquet'

    print("Loading Fitch ratings data...")
    corporate_df = load_corporate_data(parquet_path)
    print(f"Loaded {len(corporate_df):,} Corporate sector records")

    # Create Basket 1: Capital Structure
    create_capital_structure_basket(
        corporate_df,
        output_path=base_dir / 'capital_structure.csv',
        top_n=100
    )

    # Create Basket 2: Credit Cycle
    create_credit_cycle_basket(
        corporate_df,
        output_path=base_dir / 'credit_cycle.csv'
    )

    # Create Basket 3: Sector Basket
    create_sector_basket(
        corporate_df,
        output_path=base_dir / 'sector_basket.csv'
    )

    print("\n" + "=" * 60)
    print("ALL BASKETS CREATED SUCCESSFULLY")
    print("=" * 60)


if __name__ == '__main__':
    main()
