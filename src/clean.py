import pandas as pd
import os

def clean_data(df):
    if df.empty:
        print("DataFrame is empty. Skipping cleaning.")
        return df

    # Normalize column names
    df.columns = df.columns.str.strip().str.lower()
    print("Normalized columns:", list(df.columns))

    # Check required columns
    required_cols = ['city', 'parameter', 'value', 'date_utc']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise KeyError(f"Missing required columns: {missing_cols}")

    # Convert date_utc to datetime
    df['date_utc'] = pd.to_datetime(df['date_utc'], errors='coerce')

    # Drop rows with missing values
    df = df.dropna(subset=required_cols)

    # Convert 'value' to numeric safely
    df['value'] = pd.to_numeric(df['value'], errors='coerce')
    df = df.dropna(subset=['value'])

    # Sort by city and date
    df = df.sort_values(by=['city', 'date_utc']).reset_index(drop=True)

    # Ensure directory exists
    os.makedirs("data/processed", exist_ok=True)

    # Save cleaned CSV
    df.to_csv("data/processed/clean_air_quality.csv", index=False)
    print("✅ Cleaned data saved to data/processed/clean_air_quality.csv")

    return df
