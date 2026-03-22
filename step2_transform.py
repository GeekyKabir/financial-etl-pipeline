# ============================================================
# ETL PROJECT - STEP 2: TRANSFORM
# Author: Mohammad Kabir Sheikh
# Description: Reads the raw JSON saved in Step 1,
#              cleans it, fixes data types, enriches it,
#              and saves a clean CSV ready for loading.
# ============================================================

import json        # To read the raw JSON file we saved in Step 1
import pandas as pd  # For all data transformation work
import os


# ------------------------------------------------------------
# CONFIGURATION
# Make sure SYMBOL matches what you used in Step 1
# ------------------------------------------------------------

SYMBOL     = "TSLA"
INPUT_FILE = f"raw_data/{SYMBOL}_raw.json"
OUTPUT_DIR = "clean_data"


# ------------------------------------------------------------
# STEP 2A: LOAD THE RAW JSON FILE
# We saved this file in Step 1 — now we read it back.
# This is why we always save raw data first.
# ------------------------------------------------------------

def load_raw_data(filepath):
    print(f"Loading raw data from: {filepath}")

    if not os.path.exists(filepath):
        print(f"ERROR: File not found - {filepath}")
        print("Make sure you ran Step 1 first.")
        return None

    with open(filepath, "r") as f:
        data = json.load(f)

    print("Raw data loaded successfully.")
    return data


# ------------------------------------------------------------
# STEP 2B: PARSE JSON INTO A PANDAS DATAFRAME
# The API returns data as nested dictionaries.
# We need to "flatten" it into rows and columns — a DataFrame.
# ------------------------------------------------------------

def parse_to_dataframe(data):
    print("\nParsing JSON into DataFrame...")

    # The actual price data lives under this key
    time_series = data.get("Time Series (Daily)", {})

    if not time_series:
        print("ERROR: No time series data found in JSON.")
        return None

    # pd.DataFrame.from_dict() converts a dictionary into a table
    # orient="index" means each dictionary key (the date) becomes a row
    df = pd.DataFrame.from_dict(time_series, orient="index")

    print(f"Parsed {len(df)} rows of trading data.")
    print(f"\nRaw column names from API: {list(df.columns)}")

    return df


# ------------------------------------------------------------
# STEP 2C: CLEAN COLUMN NAMES
# The API gives ugly column names like "1. open", "2. high"
# We rename them to clean, professional names.
# This is exactly the kind of standardization you did at S&P Global.
# ------------------------------------------------------------

def clean_column_names(df):
    print("\nCleaning column names...")

    rename_map = {
        "1. open":    "open",
        "2. high":    "high",
        "3. low":     "low",
        "4. close":   "close",
        "5. volume":  "volume"
    }

    df = df.rename(columns=rename_map)
    print(f"Clean column names: {list(df.columns)}")

    return df


# ------------------------------------------------------------
# STEP 2D: FIX DATA TYPES
# Everything comes out of JSON as a string ("214.50", "54000000")
# We need numbers to do any math or analysis.
# ------------------------------------------------------------

def fix_data_types(df):
    print("\nFixing data types...")

    # Convert price columns from string to float (decimal numbers)
    price_columns = ["open", "high", "low", "close"]
    for col in price_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        # errors="coerce" means: if conversion fails, put NaN instead of crashing

    # Convert volume from string to integer (whole numbers)
    df["volume"] = pd.to_numeric(df["volume"], errors="coerce").astype("Int64")

    print("Data types after fixing:")
    print(df.dtypes)

    return df


# ------------------------------------------------------------
# STEP 2E: HANDLE THE DATE INDEX
# Right now the date is the "index" (row label), not a column.
# We move it into its own column so it's easier to work with.
# ------------------------------------------------------------

def fix_date_column(df):
    print("\nFixing date column...")

    # Move index into a proper column
    df = df.reset_index()
    df = df.rename(columns={"index": "date"})

    # Convert date from string to actual datetime type
    df["date"] = pd.to_datetime(df["date"])

    # Sort by date oldest to newest (API returns newest first)
    df = df.sort_values("date").reset_index(drop=True)

    print(f"Date range: {df['date'].min().date()} to {df['date'].max().date()}")

    return df


# ------------------------------------------------------------
# STEP 2F: ENRICH THE DATA
# Add new columns that make the data more useful.
# This is called "feature engineering" in data engineering.
# ------------------------------------------------------------

def enrich_data(df, symbol):
    print("\nEnriching data with new columns...")

    # Add the stock symbol so we know which company this is
    df["symbol"] = symbol

    # Extract year, month, day into separate columns — useful for filtering
    df["year"]  = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"]   = df["date"].dt.day

    # Daily price change = close price minus open price
    # Positive = stock went up that day, Negative = stock went down
    df["daily_change"] = (df["close"] - df["open"]).round(2)

    # Daily change as a percentage
    df["daily_change_pct"] = ((df["daily_change"] / df["open"]) * 100).round(2)

    # Price range of the day = difference between highest and lowest price
    df["daily_range"] = (df["high"] - df["low"]).round(2)

    print("New columns added: symbol, year, month, day, daily_change, daily_change_pct, daily_range")

    return df


# ------------------------------------------------------------
# STEP 2G: VALIDATE DATA QUALITY
# Always check for problems before saving.
# This mirrors the data quality checks you did at S&P Global.
# ------------------------------------------------------------

def validate_data(df):
    print("\n--- DATA QUALITY REPORT ---")

    total_rows = len(df)
    print(f"Total rows     : {total_rows}")

    # Check for missing values in each column
    missing = df.isnull().sum()
    if missing.sum() == 0:
        print("Missing values : None found. Data is clean.")
    else:
        print("Missing values found:")
        print(missing[missing > 0])

    # Check for any negative prices (should never happen)
    negative_prices = (df[["open", "high", "low", "close"]] < 0).sum().sum()
    if negative_prices == 0:
        print("Negative prices: None found. Prices look valid.")
    else:
        print(f"WARNING: {negative_prices} negative price values found!")

    # Summary statistics — good sanity check
    print("\nPrice summary:")
    print(df[["open", "high", "low", "close"]].describe().round(2))

    print("---------------------------\n")


# ------------------------------------------------------------
# STEP 2H: SAVE CLEAN DATA TO CSV
# Clean, structured CSV — ready for Step 3 (Load into SQLite)
# ------------------------------------------------------------

def save_clean_data(df, symbol, output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created folder: {output_dir}/")

    filename = f"{output_dir}/{symbol}_clean.csv"
    df.to_csv(filename, index=False)

    print(f"Clean data saved to: {filename}")
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")

    return filename


# ------------------------------------------------------------
# STEP 2I: PREVIEW THE FINAL CLEAN DATA
# ------------------------------------------------------------

def preview_clean_data(df):
    print("\n--- FINAL DATA PREVIEW (last 5 rows) ---")
    print(df.tail(5).to_string(index=False))
    print("----------------------------------------\n")


# ------------------------------------------------------------
# MAIN: Run all transform steps in order
# ------------------------------------------------------------

if __name__ == "__main__":

    # Load
    raw_data = load_raw_data(INPUT_FILE)
    if raw_data is None:
        exit()

    # Transform pipeline (each step feeds into the next)
    df = parse_to_dataframe(raw_data)
    if df is None:
        exit()

    df = clean_column_names(df)
    df = fix_data_types(df)
    df = fix_date_column(df)
    df = enrich_data(df, SYMBOL)

    # Validate before saving
    validate_data(df)

    # Save
    saved_file = save_clean_data(df, SYMBOL, OUTPUT_DIR)
    preview_clean_data(df)

    print("STEP 2 COMPLETE. Clean CSV saved. Ready for Step 3 (Load).")