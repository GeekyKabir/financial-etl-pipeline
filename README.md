# Financial Data ETL Pipeline
**Author: Mohammad Kabir Sheikh**

An end-to-end ETL (Extract, Transform, Load) pipeline that pulls live stock market
data from the Alpha Vantage API, cleans and transforms it using Python and Pandas,
and loads structured output into SQLite for SQL-based analysis.

---

## Pipeline Architecture

```
Alpha Vantage API
      |
      | (JSON via HTTP)
      v
step1_extract.py      --> raw_data/TSLA_raw.json
      |
      | (parse + clean + enrich)
      v
step2_transform.py    --> clean_data/TSLA_clean.csv
      |
      | (load + query)
      v
step3_load.py         --> financial_data.db
```

---

## What Each Step Does

### Step 1 — Extract
- Calls the Alpha Vantage REST API using Python `requests`
- Fetches 100 days of daily OHLCV data (Open, High, Low, Close, Volume)
- Saves raw JSON response to disk before any transformation
- Includes error handling for API failures and rate limits

### Step 2 — Transform
- Parses nested JSON into a structured Pandas DataFrame
- Renames messy API column names to clean, readable labels
- Converts all price columns from strings to float (numeric)
- Adds enriched columns: `daily_change`, `daily_change_pct`, `daily_range`
- Extracts `year`, `month`, `day` from date for easier filtering
- Runs a data quality report (missing values, negative price check)

### Step 3 — Load
- Loads clean CSV into a SQLite database using Python `sqlite3`
- Runs 6 analytical SQL queries:
  - Last 5 trading days
  - Top 5 best performing days
  - Top 5 worst performing days
  - Monthly average closing price
  - Most volatile trading days
  - Overall summary statistics

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python 3 | Core pipeline language |
| `requests` | REST API calls |
| `pandas` | Data transformation and cleaning |
| `sqlite3` | Local database (built into Python) |
| Alpha Vantage API | Free financial market data source |

---

## How to Run

### 1. Install dependencies
```bash
pip install requests pandas
```

### 2. Get a free API key
Sign up at https://www.alphavantage.co/support/#api-key (free, instant)

### 3. Configure the symbol
Open `step1_extract.py` and set:
```python
API_KEY = "your_api_key_here"
SYMBOL  = "TSLA"   # Change to any stock: AAPL, MSFT, GOOGL, AMZN
```

### 4. Run the full pipeline
```bash
python step1_extract.py
python step2_transform.py
python step3_load.py
```

---

## Sample Output (Query 4 — Monthly Average Close)

```
year  month  avg_close  min_close  max_close  avg_volume
2024     12     352.41     316.79     479.86   99154320
2025      1     391.28     355.52     429.97   89472100
2025      2     344.17     282.93     396.78   78234560
2025      3     271.65     218.89     301.44   91823400
```

---

## Project Structure

```
etl-pipeline/
├── step1_extract.py       # Extract: API call + raw JSON save
├── step2_transform.py     # Transform: clean, fix types, enrich
├── step3_load.py          # Load: SQLite + SQL analysis queries
├── README.md
└── .gitignore
```

---

## Key Concepts Demonstrated

- REST API integration and JSON parsing
- ETL pipeline design and separation of concerns
- Data cleaning and type correction with Pandas
- Data enrichment (feature engineering)
- Data quality validation
- SQL aggregation queries on a structured database
- Raw data preservation best practices

---

## Author

**Mohammad Kabir Sheikh**
Data Engineering | Python | SQL | Pandas | Cloud
[LinkedIn](https://www.linkedin.com/in/mohammad-kabir-sheikh/)
