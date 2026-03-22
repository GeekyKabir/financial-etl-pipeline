# ============================================================
# ETL PROJECT - STEP 3: LOAD
# Author: Mohammad Kabir Sheikh
# Description: Loads the clean CSV into a SQLite database,
#              then runs SQL queries to generate insights.
# ============================================================

import pandas as pd    # To read the clean CSV
import sqlite3         # Built into Python — no install needed
import os


# ------------------------------------------------------------
# CONFIGURATION
# ------------------------------------------------------------

SYMBOL      = "TSLA"
INPUT_FILE  = f"clean_data/{SYMBOL}_clean.csv"
DB_FILE     = "financial_data.db"   # SQLite database file
TABLE_NAME  = "stock_prices"


# ------------------------------------------------------------
# STEP 3A: LOAD THE CLEAN CSV
# ------------------------------------------------------------

def load_clean_csv(filepath):
    print(f"Loading clean data from: {filepath}")

    if not os.path.exists(filepath):
        print(f"ERROR: File not found - {filepath}")
        print("Make sure you ran Step 2 first.")
        return None

    df = pd.read_csv(filepath, parse_dates=["date"])
    print(f"Loaded {len(df)} rows successfully.")
    return df


# ------------------------------------------------------------
# STEP 3B: LOAD DATAFRAME INTO SQLITE DATABASE
# sqlite3 is a lightweight database that lives in a single file.
# It's perfect for projects and portfolios.
# In production pipelines this would be PostgreSQL or BigQuery —
# but the concept is exactly the same.
# ------------------------------------------------------------

def load_to_sqlite(df, db_file, table_name):
    print(f"\nConnecting to database: {db_file}")

    # connect() creates the .db file if it doesn't exist yet
    conn = sqlite3.connect(db_file)

    print(f"Loading data into table: '{table_name}'...")

    # if_exists="replace" means: drop and recreate table each run
    # This is fine for our project. In production you'd use "append"
    df.to_sql(table_name, conn, if_exists="replace", index=False)

    print(f"Successfully loaded {len(df)} rows into '{table_name}'.")

    conn.close()
    return True


# ------------------------------------------------------------
# STEP 3C: RUN SQL QUERIES FOR INSIGHTS
# This is where the pipeline pays off.
# We query our own database just like a Data Engineer would.
# ------------------------------------------------------------

def run_queries(db_file, table_name):
    print("\n" + "=" * 55)
    print("  RUNNING SQL QUERIES ON THE DATABASE")
    print("=" * 55)

    conn = sqlite3.connect(db_file)

    # ----------------------------------------------------------
    # QUERY 1: Overview — latest 5 trading days
    # ----------------------------------------------------------
    print("\nQUERY 1: Last 5 trading days")
    print("-" * 55)

    q1 = f"""
        SELECT
            date,
            open,
            close,
            daily_change,
            daily_change_pct,
            volume
        FROM {table_name}
        ORDER BY date DESC
        LIMIT 5
    """
    df1 = pd.read_sql_query(q1, conn)
    print(df1.to_string(index=False))

    # ----------------------------------------------------------
    # QUERY 2: Best performing days (biggest % gain)
    # ----------------------------------------------------------
    print("\nQUERY 2: Top 5 best performing days (biggest % gain)")
    print("-" * 55)

    q2 = f"""
        SELECT
            date,
            open,
            close,
            daily_change_pct
        FROM {table_name}
        WHERE daily_change_pct > 0
        ORDER BY daily_change_pct DESC
        LIMIT 5
    """
    df2 = pd.read_sql_query(q2, conn)
    print(df2.to_string(index=False))

    # ----------------------------------------------------------
    # QUERY 3: Worst performing days (biggest % loss)
    # ----------------------------------------------------------
    print("\nQUERY 3: Top 5 worst performing days (biggest % drop)")
    print("-" * 55)

    q3 = f"""
        SELECT
            date,
            open,
            close,
            daily_change_pct
        FROM {table_name}
        WHERE daily_change_pct < 0
        ORDER BY daily_change_pct ASC
        LIMIT 5
    """
    df3 = pd.read_sql_query(q3, conn)
    print(df3.to_string(index=False))

    # ----------------------------------------------------------
    # QUERY 4: Monthly average closing price
    # ----------------------------------------------------------
    print("\nQUERY 4: Monthly average closing price")
    print("-" * 55)

    q4 = f"""
        SELECT
            year,
            month,
            ROUND(AVG(close), 2)  AS avg_close,
            ROUND(MIN(close), 2)  AS min_close,
            ROUND(MAX(close), 2)  AS max_close,
            ROUND(AVG(volume), 0) AS avg_volume
        FROM {table_name}
        GROUP BY year, month
        ORDER BY year, month
    """
    df4 = pd.read_sql_query(q4, conn)
    print(df4.to_string(index=False))

    # ----------------------------------------------------------
    # QUERY 5: Volatility — days with biggest price swings
    # ----------------------------------------------------------
    print("\nQUERY 5: Top 5 most volatile days (largest daily range)")
    print("-" * 55)

    q5 = f"""
        SELECT
            date,
            high,
            low,
            daily_range,
            ROUND((daily_range / open) * 100, 2) AS range_pct
        FROM {table_name}
        ORDER BY daily_range DESC
        LIMIT 5
    """
    df5 = pd.read_sql_query(q5, conn)
    print(df5.to_string(index=False))

    # ----------------------------------------------------------
    # QUERY 6: Summary statistics — single row overview
    # ----------------------------------------------------------
    print("\nQUERY 6: Overall summary statistics")
    print("-" * 55)

    q6 = f"""
        SELECT
            COUNT(*)                        AS total_trading_days,
            ROUND(MIN(close), 2)            AS lowest_close,
            ROUND(MAX(close), 2)            AS highest_close,
            ROUND(AVG(close), 2)            AS avg_close,
            ROUND(AVG(volume) / 1000000, 2) AS avg_volume_millions,
            SUM(CASE WHEN daily_change > 0 THEN 1 ELSE 0 END) AS up_days,
            SUM(CASE WHEN daily_change < 0 THEN 1 ELSE 0 END) AS down_days
        FROM {table_name}
    """
    df6 = pd.read_sql_query(q6, conn)
    print(df6.to_string(index=False))

    conn.close()
    print("\n" + "=" * 55)


# ------------------------------------------------------------
# STEP 3D: CONFIRM WHAT GOT SAVED
# ------------------------------------------------------------

def confirm_database(db_file, table_name):
    print(f"\nDatabase file created : {db_file}")
    print(f"File size             : {round(os.path.getsize(db_file) / 1024, 1)} KB")

    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # List all tables in the database
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"Tables in database    : {[t[0] for t in tables]}")

    # Count rows
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    row_count = cursor.fetchone()[0]
    print(f"Rows in '{table_name}' : {row_count}")

    conn.close()


# ------------------------------------------------------------
# MAIN: Run all load steps in order
# ------------------------------------------------------------

if __name__ == "__main__":

    # Load CSV
    df = load_clean_csv(INPUT_FILE)
    if df is None:
        exit()

    # Load into SQLite
    success = load_to_sqlite(df, DB_FILE, TABLE_NAME)
    if not success:
        exit()

    # Run SQL queries
    run_queries(DB_FILE, TABLE_NAME)

    # Confirm database
    confirm_database(DB_FILE, TABLE_NAME)

    print("\nSTEP 3 COMPLETE.")
    print("\nYour ETL pipeline is fully built:")
    print("  step1_extract.py   -> raw_data/TSLA_raw.json")
    print("  step2_transform.py -> clean_data/TSLA_clean.csv")
    print("  step3_load.py      -> financial_data.db")
    print("\nNext: Upload everything to GitHub. You have a real portfolio project.")