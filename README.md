# 🏥 Elderly Care Monitoring & Decision Support System

> A real-time caregiver dashboard that transforms elderly health data into actionable alerts — every design decision backed by statistically tested findings from Project 1 EDA.

---

## 📌 Project Overview

Most elderly care systems monitor patients in isolation — a single metric, a single alert. This system takes a different approach: it tracks **compound risk**, where combinations of behavioral and clinical factors predict deterioration far better than any individual signal.

Every alert rule, KPI threshold, and chart in this dashboard was derived directly from **5 tested hypotheses** in the Elderly Health Risk EDA (Project 1). This is not an arbitrary dashboard — it is a **data-driven decision support tool**.

---

## 🎯 Problem It Solves

Caregivers managing multiple elderly patients lack a single view of:
- Who needs attention **right now**
- Which patients are silently accumulating risk
- What specific action to take for each patient

This system answers all three.

---

## 🔬 How Project 1 EDA Powers This Dashboard

| EDA Finding | Dashboard Implementation |
|---|---|
| **H1** — Low activity + poor sleep compound risk (+18.5pts) | Compound risk group tracked in Segment Analysis |
| **H2** — Living alone adds +8.3pts risk across ALL metrics | Living condition filter + weighted in alert rules |
| **H3** — 85+ living alone = highest risk cohort (mean 52.4) | Direct Immediate alert: age ≥ 85 AND living alone |
| **H4** — Cognitive patients: adherence 0.53 vs 0.74 avg, r = −0.48 | Direct Immediate alert: cognitive + adherence < 0.60 |
| **H5** — 63.4% of 85+ carry 2+ simultaneous risk flags | Risk flag counter per patient, Danger Zone KPI card |

---

## 🖥️ Dashboard Features

### 📊 Risk Overview
- 6 color-coded KPI cards (total patients, mean risk, immediate alerts, action needed, adherence, danger zone)
- Risk score distribution histogram with mean line
- Alert level breakdown donut chart
- Mean risk by condition (H4)
- Risk by age × living condition grouped bars (H2, H3)
- Risk distribution boxplot by condition
- Dual-axis adherence vs risk chart
- Risk heatmap — age group × condition matrix

### 🔴 Alerts & Actions
- Color-coded patient alert table sorted by priority
- Live search by patient ID or condition
- Toggle to show/hide stable patients
- Alert rule justifications linked to EDA findings

### 🔍 Patient Drill-Down
- Filter by alert level + condition to find specific patients
- 7 metric pills per patient (risk score, activity, sleep, adherence, BP, flags, falls)
- Radar chart — patient vs condition cohort average
- Risk flag status bar chart (which of 5 flags are active)
- Population comparison histograms (where does this patient sit vs everyone)
- Dynamic caregiver action recommendation based on patient's actual data

### 📈 Segment Analysis
- Interactive adherence vs risk scatter with trend line + correlation coefficient
- Risk flag distribution with mean risk annotations
- Activity + sleep compound risk groups (H1)
- Social interaction vs risk scatter
- Activity vs sleep colored by risk level

### 🔬 EDA Connection
- Full explanation of how each H1–H5 finding translates into a dashboard feature
- Designed for interview walkthroughs

---

## 🚨 Alert System Logic

```
🔴 Immediate     → cognitive + adherence < 0.60  (H4)
                 → age 85+ AND living alone       (H3)
🟡 High Priority → 3+ simultaneous risk flags     (H5)
                 → risk score > 60
🔵 Monitor       → 2 simultaneous risk flags      (H5)
🟢 Stable        → no active flags
```

**Risk flags tracked per patient:**
- Low activity (bottom 33rd percentile)
- Poor sleep (bottom 33rd percentile)
- Low medication adherence (bottom 33rd percentile)
- High blood pressure (top 67th percentile)
- Recent fall (last month)

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Data Processing | pandas, NumPy |
| Database | SQLite (via sqlite3) |
| Dashboard | Streamlit |
| Charts | Plotly Express + Graph Objects |
| Dataset | Synthetic — 300 patients, 14 features |

---

## 🗂️ Project Structure

```
elderly-care-monitor/
├── data/
│   └── elderly_health_data.csv   # 300-patient synthetic dataset
├── db_setup.py                   # Loads CSV → SQLite, computes derived columns
├── pipeline.py                   # All KPI query functions
├── app.py                        # Streamlit dashboard (5 pages)
├── requirements.txt              # Dependencies
└── README.md
```

---

## ⚡ Run Locally

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/elderly-care-monitor.git
cd elderly-care-monitor

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up the database (run once)
python db_setup.py

# 4. Launch the dashboard
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## 📊 Dataset

300 synthetic elderly patients with 14 features:

| Feature | Description |
|---|---|
| age, age_group | Patient age (65–90) and group |
| living_condition | Alone or Assisted |
| primary_condition | mobility, cardiac, cognitive, diabetes |
| activity_score | Daily physical activity (0–100) |
| sleep_hours | Average nightly sleep |
| medication_adherence | Rate of medication compliance (0–1) |
| systolic_bp | Blood pressure reading |
| heart_rate | Resting heart rate |
| falls_last_month | Binary fall indicator |
| social_interaction_score | Social engagement score (1–10) |
| risk_score | Composite health risk score (0–100) |

Dataset is synthetically generated to reflect realistic clinical patterns while avoiding any privacy concerns. Designed to prototype analytical workflows for real-world elderly care systems.

---

## 📄 License

MIT License — free to use and modify.

---

*Part of an elderly care analytics portfolio demonstrating end-to-end data science: analysis → monitoring → prediction.*
