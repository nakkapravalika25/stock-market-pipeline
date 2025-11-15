# 📊 Stock Market Data Pipeline (Pandas + Parquet + Streamlit)

This project processes a messy real-world stock market dataset and produces a fully cleaned dataset, analytical aggregations, and an interactive Streamlit dashboard for visualization.

The pipeline is fully built using **Python + Pandas**, with optional **PyArrow** for Parquet outputs.

---

## 📁 Project Structure

stock-market-pipeline/
│
├── stock_market.csv # Raw dataset (input)
│
├── prepare_stock_data.py # Pandas-only data cleaning + 3 aggregations
├── app.py # Streamlit dashboard
├── requirements.txt # Dependencies
│
├── outputs/ # Generated outputs
│ ├── cleaned.csv
│ ├── cleaned.parquet
│ ├── agg_daily_avg_close_by_ticker.csv / .parquet
│ ├── agg_avg_volume_by_sector.csv / .parquet
│ ├── agg_daily_return_by_ticker.csv / .parquet
│ └── screenshots/ # 3–5 dashboard screenshots
│
└── README.md


---

## 🧹 Data Cleaning Steps (in `prepare_stock_data.py`)

The cleaning pipeline performs the following:

### **1️⃣ Load raw CSV**
- Reads all columns as *strings* to avoid type issues  
- Inspects shape, head, and column summary  

### **2️⃣ Normalize schema**
- Converts headers → `snake_case`
- Strips all whitespace
- Standardizes case (`USD`, `NASDAQ`, etc.)

### **3️⃣ Normalize missing values**
The following values are converted to `NaN`:

"", "NA", "N/A", "na", "null", "-", "None", "nan"

markdown
Copy code

### **4️⃣ Convert types**
- `trade_date` → datetime (`YYYY-MM-DD`)
- `open_price`, `close_price` → float  
- `volume` → integer (`Int64`)
- `ticker`, `sector`, `exchange`, `currency` → string  
- `validated` → boolean / `NA`

### **5️⃣ Deduplicate rows**
Based on:
(trade_date, ticker, close_price, volume)

yaml
Copy code
Or full row if those fields missing.

### **6️⃣ Save cleaned outputs**
- `outputs/cleaned.csv`
- `outputs/cleaned.parquet` (if pyarrow installed)

---

## 📈 Analytical Aggregations (3 outputs)

Three small analytics datasets are generated:

### **1️⃣ Daily Average Close by Ticker**
File: `agg_daily_avg_close_by_ticker.parquet`  
- Groups by: `trade_date`, `ticker`
- Metrics: average close, data points count

### **2️⃣ Average Volume by Sector**
File: `agg_avg_volume_by_sector.parquet`  
- Groups by `sector`
- Metrics: mean volume, median volume, row count

### **3️⃣ Daily Return by Ticker**
File: `agg_daily_return_by_ticker.parquet`  
- Computes `% return = (close - prev_close) / prev_close`
- Produces time series per ticker

---

## 🖥️ Streamlit Dashboard (`app.py`)

The Streamlit app allows you to:

### ✔ Filter  
- Date range  
- Ticker(s)  
- Sector(s)  

### ✔ Visualize  
- Line chart: daily average close  
- Bar chart: average volume by sector  
- Line chart: daily returns (volatility)  

### ✔ Inspect data  
- Filtered sample table  
- Raw cleaned dataset preview  

### ✔ Screenshot-ready  
Used to generate 3–5 screenshots for assignment.

Run with:
streamlit run app.py


---

## ▶️ How to Run the Project

### **1️⃣ Create Virtual Environment**
python -m venv .venv

scss
Copy code
Activate (Windows):
..venv\Scripts\activate

### **2️⃣ Install Dependencies**
pip install -r requirements.txt

markdown
Copy code

### **3️⃣ Run Cleaning + Aggregations**
python prepare_stock_data.py

markdown
Copy code
Creates:
- cleaned.csv  
- cleaned.parquet  
- three aggregate parquet/csv outputs  

### **4️⃣ Launch Streamlit Dashboard**
streamlit run app.py



---

## 📸 Screenshots


outputs/screenshots/
├── chart1.png
├── chart2.png
├── chart3.png


Expected screenshots:
- Daily average close chart  
- Average sector volume bar chart  
- Daily returns line chart  
- Filter UI section (optional)

---

## ✔ Summary

This project demonstrates a full **ETL + analytics + visualization pipeline**:

- Robust cleaning using **pandas only**
- Schema normalization & type enforcement
- Parquet creation for efficient storage
- Multiple analytics datasets
- Interactive dashboard with Streamlit
- Clear folder structure that fits academic and professional submission requirements

