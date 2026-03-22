# ============================================================
# ETL PROJECT - STEP 1: EXTRACT
# Author: Mohammad Kabir Sheikh
# Description: Pulls stock data from Alpha Vantage API
#              and saves the raw JSON response to a file.
# ============================================================

import requests   # For making API calls (like browsing the web in code)
import json       # For reading/writing JSON data
import os         # For file/folder operations


# ------------------------------------------------------------
# CONFIGURATION
# Replace YOUR_API_KEY_HERE after signing up at:
# https://www.alphavantage.co/support/#api-key  (free, instant)
# ------------------------------------------------------------

API_KEY    = "1VAODAOFACIR2ODO"
SYMBOL     = "TSLA"              # Try: MSFT, GOOGL, TSLA, AMZN
OUTPUT_DIR = "raw_data"          # Folder where raw JSON will be saved


# ------------------------------------------------------------
# STEP 1A: BUILD THE API URL
# We are calling the "TIME_SERIES_DAILY" endpoint.
# It gives us daily open/high/low/close/volume for a stock.
# ------------------------------------------------------------

def build_url(symbol, api_key):
    base_url = "https://www.alphavantage.co/query"
    params = {
        "function":   "TIME_SERIES_DAILY",
        "symbol":     symbol,
        "outputsize": "compact",   # "compact" = last 100 days (enough for us)
        "apikey":     api_key
    }
    return base_url, params


# ------------------------------------------------------------
# STEP 1B: CALL THE API AND GET DATA
# requests.get() sends a GET request — like typing a URL in Chrome.
# response.json() converts the reply from text into a Python dict.
# ------------------------------------------------------------

def fetch_data(symbol, api_key):
    print(f"Fetching data for: {symbol} ...")

    url, params = build_url(symbol, api_key)

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()  # Raises an error if request failed (e.g. 404)
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Could not connect to API. Details: {e}")
        return None

    data = response.json()

    # Alpha Vantage returns an error message inside the JSON
    # if something is wrong (wrong API key, wrong symbol, etc.)
    if "Error Message" in data:
        print(f"ERROR from API: {data['Error Message']}")
        return None

    if "Note" in data:
        print("WARNING: API rate limit reached. Wait 1 minute and try again.")
        print(f"Message: {data['Note']}")
        return None

    print(f"Success! Received data for {symbol}.")
    return data


# ------------------------------------------------------------
# STEP 1C: SAVE RAW DATA TO A JSON FILE
# Always save raw data BEFORE transforming it.
# This way if anything breaks later, you don't need to re-fetch.
# This is a real-world best practice used in production pipelines.
# ------------------------------------------------------------

def save_raw_data(data, symbol, output_dir):
    # Create folder if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created folder: {output_dir}/")

    filename = f"{output_dir}/{symbol}_raw.json"

    with open(filename, "w") as f:
        json.dump(data, f, indent=4)  # indent=4 makes the JSON human-readable

    print(f"Raw data saved to: {filename}")
    return filename


# ------------------------------------------------------------
# STEP 1D: QUICK PREVIEW - see what the data looks like
# ------------------------------------------------------------

def preview_data(data):
    print("\n--- DATA PREVIEW ---")

    # The API returns metadata and the actual time series
    if "Meta Data" in data:
        meta = data["Meta Data"]
        print(f"Symbol        : {meta.get('2. Symbol', 'N/A')}")
        print(f"Last Refreshed: {meta.get('3. Last Refreshed', 'N/A')}")
        print(f"Time Zone     : {meta.get('5. Time Zone', 'N/A')}")

    if "Time Series (Daily)" in data:
        time_series = data["Time Series (Daily)"]
        dates = list(time_series.keys())

        print(f"\nTotal trading days available: {len(dates)}")
        print(f"\nMost recent day: {dates[0]}")

        # Show one record as example
        latest = time_series[dates[0]]
        print(f"  Open  : ${latest['1. open']}")
        print(f"  High  : ${latest['2. high']}")
        print(f"  Low   : ${latest['3. low']}")
        print(f"  Close : ${latest['4. close']}")
        print(f"  Volume: {latest['5. volume']}")

    print("--------------------\n")


# ------------------------------------------------------------
# MAIN: Run everything
# ------------------------------------------------------------

if __name__ == "__main__":

    # Check if API key was filled in
    if API_KEY == "YOUR_API_KEY_HERE":
        print("=" * 50)
        print("SETUP NEEDED:")
        print("1. Go to https://www.alphavantage.co/support/#api-key")
        print("2. Enter your email — you get a free key instantly")
        print("3. Replace YOUR_API_KEY_HERE at the top of this file")
        print("=" * 50)
    else:
        # Run the extract pipeline
        raw_data = fetch_data(SYMBOL, API_KEY)

        if raw_data:
            saved_file = save_raw_data(raw_data, SYMBOL, OUTPUT_DIR)
            preview_data(raw_data)
            print("STEP 1 COMPLETE. Ready for Step 2 (Transform).")
        else:
            print("Step 1 failed. Check the error above and try again.")