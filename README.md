# E-Commerce Sales Dashboard

Interactive KPI dashboard (revenue, churn, basket size) over 500k rows of e-commerce data. Built with Python, Power BI, and PostgreSQL. Includes automated weekly refresh and anomaly alerts.

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Database | PostgreSQL |
| Data Processing | Python, Pandas, SQLAlchemy |
| Visualisation | Power BI (primary), Matplotlib/Seaborn (EDA) |
| Alerting | Python scheduler (APScheduler) + email/Slack |
| Automation | GitHub Actions (weekly refresh) |

---

## Project Structure

```
ecommerce-sales-dashboard/
├── data/
│   ├── schema.sql              # PostgreSQL schema
│   ├── sample_data.csv         # Sample 1k rows for testing
│   └── generate_sample.py      # Generate synthetic data
├── etl/
│   ├── extract.py              # Pull from source systems / CSV
│   ├── transform.py            # Clean, aggregate, compute KPIs
│   └── load.py                 # Load into PostgreSQL
├── kpis/
│   ├── revenue.py              # Revenue metrics
│   ├── churn.py                # Churn rate calculation
│   ├── basket.py               # Average basket size
│   └── anomaly_detector.py     # Z-score anomaly detection
├── alerts/
│   ├── scheduler.py            # APScheduler weekly job
│   └── notifier.py             # Email / Slack alert sender
├── powerbi/
│   └── dashboard.pbix          # Power BI dashboard file
├── notebooks/
│   └── eda.ipynb               # Exploratory analysis
├── .github/
│   └── workflows/
│       └── weekly_refresh.yml  # GitHub Actions cron
├── config.py
├── requirements.txt
└── README.md
```

---

## KPI Definitions

### Revenue
- **Daily Revenue**: Sum of `order_total` per day
- **MoM Growth**: (Current month revenue / Previous month) - 1
- **Rolling 7-day**: 7-day rolling average to smooth noise

### Churn Rate
```
Churn Rate = Customers lost in period / Customers at start of period
```
A customer is "lost" if they haven't ordered in 90 days (configurable).

### Average Basket Size
```
Basket Size = Total Revenue / Number of Orders
```

---

## Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up PostgreSQL

```bash
psql -U postgres -f data/schema.sql
```

### 3. Configure environment

```bash
cp .env.example .env
# Set DB_URL, SLACK_WEBHOOK_URL, EMAIL_* vars
```

### 4. Generate sample data (for testing)

```bash
python data/generate_sample.py --rows 500000 --output data/ecommerce.csv
```

### 5. Run ETL pipeline

```bash
python etl/extract.py && python etl/transform.py && python etl/load.py
```

### 6. Start anomaly alert scheduler

```bash
python alerts/scheduler.py
```

### 7. Open Power BI dashboard

Open `powerbi/dashboard.pbix` in Power BI Desktop and update the PostgreSQL connection string.

---

## Anomaly Detection

Uses a rolling Z-score approach:
```python
# Flag a data point as anomalous if |z-score| > threshold
z_score = (value - rolling_mean) / rolling_std
is_anomaly = abs(z_score) > 2.5
```

Anomalies trigger alerts via Slack webhook and/or email.

---

## Automated Weekly Refresh

GitHub Actions cron job (`.github/workflows/weekly_refresh.yml`) runs every Monday at 06:00 UTC:
1. Pulls latest orders from PostgreSQL
2. Recomputes all KPIs
3. Runs anomaly detection
4. Sends weekly summary to Slack

---

## Environment Variables

```env
DB_URL=postgresql://user:password@localhost:5432/ecommerce
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
EMAIL_FROM=alerts@yourdomain.com
EMAIL_TO=team@yourdomain.com
ANOMALY_Z_THRESHOLD=2.5
CHURN_WINDOW_DAYS=90
```

---

## License

MIT
