# 📈 UK Stock Market Performance Analysis & Dashboard

A full end-to-end data analysis project exploring FTSE 100 stock performance from 2020 to 2024, including SQL analysis, data visualisations, and an interactive Plotly Dash dashboard.

---

## 📌 Project Overview

This project simulates a real-world financial analyst workflow — from data generation through SQL querying to interactive visual storytelling — using a realistic FTSE 100 dataset modelled on real market patterns.

**Core business questions answered:**
- Which stocks and sectors performed best over 2020–2024?
- How did COVID-19 impact different sectors in 2020?
- Which stocks carry the most risk vs reward?
- What do moving averages tell us about trading signals?
- Which months historically perform best and worst?

---

## 🗂️ Project Structure

```
uk-stock-analysis/
│
├── data/
│   └── stock_data.csv               ← synthetic FTSE 100 dataset (27,000+ records)
│
├── sql/
│   └── queries.sql                  ← 12 business SQL queries
│
├── notebooks/
│   ├── 01_eda.ipynb                 ← exploratory data analysis
│   └── 02_dashboard.ipynb          ← charts & insights walkthrough
│
├── src/
│   ├── data_generator.py            ← generates the dataset
│   ├── analysis.py                  ← produces 8 static charts
│   └── run_queries.py               ← runs all SQL queries via SQLite
│
├── dashboard/
│   └── app.py                       ← interactive Plotly Dash dashboard
│
├── outputs/                         ← all charts and query CSVs
├── requirements.txt
└── README.md
```

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python (pandas, numpy) | Data generation, cleaning, analysis |
| SQLite + SQL | 12 business analytical queries |
| Matplotlib + Seaborn | Static data visualisations |
| Plotly + Dash | Interactive web dashboard |
| Jupyter Notebooks | Interactive analysis & storytelling |
| Git + GitHub | Version control |

---

## 📊 Key Findings

### Stock Performance (2020–2024)
- **BP** was the best performing stock with a total return of **+235%**
- **Glencore** and **Smith+Nephew** also delivered strong returns of **+154%** and **+151%**
- **Aveva** and **Anglo American** were the worst performers at **-54%** and **-43%**

### Sector Analysis
- **Energy** and **Finance** sectors led overall with **+237%** total return each
- **Technology** was the weakest sector at **+82%** total return

### COVID-19 Impact (2020)
- **Finance** was hit hardest in Q1 2020 with **-175%** total return
- **Healthcare** was the only sector to gain during the COVID crash (**+13%** in Q1)
- All sectors recovered strongly by Q4 2020

### Risk & Volatility
- **Glencore** and **Centrica** were the most volatile stocks
- **Unilever** and **GSK** were the most stable (lowest volatility)
- Higher volatility did NOT always mean higher returns

### Seasonality
- **November** is historically the best month (avg return **+0.23%/day**)
- **March** is historically the worst month (avg return **-0.13%/day**)

---

## 🌐 Interactive Dashboard

Run the Plotly Dash dashboard for full interactivity:

```bash
python3 dashboard/app.py
```

Then open your browser and go to:
```
http://127.0.0.1:8050
```

**Dashboard features:**
- 📊 Live KPI cards (avg return, volatility, best performer)
- 📈 Normalised price trend chart with multi-stock comparison
- 🏢 Sector returns bar chart
- 🌡️ Annual sector returns heatmap
- 🎯 Risk vs return scatter plot
- 🕯️ Candlestick chart with MA50 and MA200
- 🎛️ Filters by sector, stock, and year range

---

## 🚀 How to Run

```bash
# 1. Clone the repo
git clone https://github.com/hamza8158/uk-stock-analysis.git
cd uk-stock-analysis

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate the dataset
python3 src/data_generator.py

# 4. Run SQL queries
python3 src/run_queries.py

# 5. Generate static charts
python3 src/analysis.py

# 6. Launch interactive dashboard
python3 dashboard/app.py
# Then open http://127.0.0.1:8050
```

---

## 📋 SQL Queries Included

1. Overview headline metrics
2. Best performing stocks (total return)
3. Sector performance comparison
4. Annual performance by sector
5. COVID impact Q1–Q4 2020
6. Most volatile stocks
7. Monthly seasonality
8. Top 10 best single days
9. Top 10 worst single days
10. Bullish trading signals 2024
11. Volume analysis
12. Year on year comparison

---

## 📁 Data Note

The dataset is synthetically generated to mirror realistic FTSE 100 market patterns including COVID-19 crash (March 2020), energy crisis (2022), and interest rate hike effects (2022–2023). It is not real market data and should not be used for investment decisions.

---

## 👤 Author

**Hamza Khan** — MSc Data Science, Nottingham Trent University
📧 hamzuuk8158@gmail.com | 📍 Nottingham, UK
🔗 [LinkedIn](https://www.linkedin.com/in/hamza-khan-47799a404/) | [GitHub](https://github.com/hamza8158)
