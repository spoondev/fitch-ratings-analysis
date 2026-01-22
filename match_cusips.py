#!/usr/bin/env python3
"""
Match Fitch ratings action history with Fortune 100 companies by CUSIP.
"""

import pandas as pd


def normalize_cusip(cusip):
    """Normalize CUSIP to 9 characters with leading zeros if needed."""
    if pd.isna(cusip):
        return None
    cusip_str = str(cusip).strip()
    # Remove any decimal points (in case of numeric formatting issues)
    if '.' in cusip_str:
        cusip_str = cusip_str.split('.')[0]
    # Pad with leading zeros to 9 characters
    return cusip_str.zfill(9)


def get_issuer_id(cusip):
    """Extract 6-character issuer identifier from CUSIP."""
    if pd.isna(cusip) or cusip is None:
        return None
    cusip_str = str(cusip)
    if len(cusip_str) < 6:
        return None
    return cusip_str[:6]


def main():
    print("Loading Fortune 100 companies CSV...")
    fortune100_df = pd.read_csv(
        "Fortune 100 Companies_ CUSIPs & Sectors - Fortune 100 Companies_ CUSIPs & Sectors.csv"
    )
    print(f"Fortune 100 companies loaded: {len(fortune100_df)} rows")
    print(f"Columns: {fortune100_df.columns.tolist()}")

    # Normalize Fortune 100 CUSIPs
    fortune100_df['cusip_normalized'] = fortune100_df['CUSIP'].apply(normalize_cusip)
    fortune100_cusips = set(fortune100_df['cusip_normalized'].dropna())

    # Also create a set of 6-character issuer identifiers for broader matching
    fortune100_issuer_ids = set(
        get_issuer_id(c) for c in fortune100_cusips if c is not None
    )

    print(f"\nFortune 100 CUSIPs (normalized): {len(fortune100_cusips)}")
    print("Sample CUSIPs:", list(fortune100_cusips)[:5])
    print(f"Fortune 100 issuer IDs (6-char): {len(fortune100_issuer_ids)}")
    print("Sample issuer IDs:", list(fortune100_issuer_ids)[:5])

    print("\nLoading Fitch ratings parquet file...")
    fitch_df = pd.read_parquet("fitch_ratings_consolidated.parquet")
    print(f"Fitch ratings loaded: {len(fitch_df)} rows")

    # Normalize Fitch CUSIPs
    print("\nNormalizing Fitch CUSIPs...")
    fitch_df['cusip_normalized'] = fitch_df['cusip'].apply(normalize_cusip)
    fitch_df['issuer_id'] = fitch_df['cusip_normalized'].apply(get_issuer_id)

    # Match on full CUSIP (9 characters)
    print("\nMatching on full 9-character CUSIP...")
    full_matches = fitch_df[fitch_df['cusip_normalized'].isin(fortune100_cusips)]
    print(f"Full CUSIP matches: {len(full_matches)} rows")

    # Match on 6-character issuer ID (broader match)
    print("\nMatching on 6-character issuer ID...")
    issuer_matches = fitch_df[fitch_df['issuer_id'].isin(fortune100_issuer_ids)]
    print(f"Issuer ID matches: {len(issuer_matches)} rows")

    if len(issuer_matches) > 0:
        # Show unique issuers matched
        matched_issuers = issuer_matches['issuer_name'].unique()
        print(f"\nUnique issuers matched: {len(matched_issuers)}")
        print("Sample matched issuers:")
        for issuer in matched_issuers[:15]:
            print(f"  - {issuer}")

    # Use issuer ID matches (broader) as our result
    result_df = issuer_matches.copy()

    # Drop the helper columns before saving
    result_df = result_df.drop(columns=['cusip_normalized', 'issuer_id'])

    # Save to CSV
    output_file = "fortune100_ratings_action.csv"
    print(f"\nSaving {len(result_df)} matched rows to {output_file}...")
    result_df.to_csv(output_file, index=False)
    print("Done!")

    # Summary statistics
    print("\n=== Summary ===")
    print(f"Total Fitch ratings records: {len(fitch_df):,}")
    print(f"Matched records (by issuer ID): {len(result_df):,}")
    print(f"Unique matched issuers: {result_df['issuer_name'].nunique()}")

    if len(result_df) > 0:
        print("\nRating actions breakdown:")
        print(result_df['rating_action'].value_counts().head(10))


if __name__ == "__main__":
    main()
