

import sqlite3
import pandas as pd
import numpy as np
import os

# ── PATHS ─────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'data', 'elderly_health_data.csv')
DB_PATH  = os.path.join(BASE_DIR, 'data', 'elderly_care.db')

def load_and_enrich(csv_path):
    """
    Load raw CSV and compute all derived columns.
    Every derived column here is justified by a Project 1 finding.
    """
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} patients from CSV.")

    # ── DERIVED COLUMNS (all from Project 1 findings) ─────

    # 1. Risk flags — from H5: patients with 2+ flags are danger zone
    df['flag_low_activity']  = (df['activity_score']      < df['activity_score'].quantile(0.33)).astype(int)
    df['flag_poor_sleep']    = (df['sleep_hours']          < df['sleep_hours'].quantile(0.33)).astype(int)
    df['flag_low_adherence'] = (df['medication_adherence'] < df['medication_adherence'].quantile(0.33)).astype(int)
    df['flag_high_bp']       = (df['systolic_bp']          > df['systolic_bp'].quantile(0.67)).astype(int)
    df['flag_fall']          = df['falls_last_month'].astype(int)
    df['risk_flag_count']    = (df[['flag_low_activity','flag_poor_sleep',
                                    'flag_low_adherence','flag_high_bp',
                                    'flag_fall']].sum(axis=1))

    # 2. Alert level — from H1, H2, H4 findings
    #    Rule 1 (H4): cognitive + low adherence → immediate
    #    Rule 2 (H2+H3): alone + age 85+ → high priority
    #    Rule 3 (H5): 3+ simultaneous flags → high priority
    #    Rule 4: risk_score > 60 → monitor
    def assign_alert(row):
        if (row['primary_condition'] == 'cognitive' and
                row['medication_adherence'] < 0.60):
            return 'Immediate'
        if (row['living_condition'] == 'Alone' and
                row['age'] >= 85):
            return 'Immediate'
        if row['risk_flag_count'] >= 3:
            return 'High Priority'
        if row['risk_score'] > 60:
            return 'High Priority'
        if row['risk_flag_count'] == 2:
            return 'Monitor'
        return 'Stable'

    df['alert_level'] = df.apply(assign_alert, axis=1)

    # 3. Compound risk group — from H1
    df['low_activity_flag'] = df['activity_score'] < df['activity_score'].median()
    df['poor_sleep_flag']   = df['sleep_hours']    < df['sleep_hours'].median()
    df['compound_risk_group'] = 'Both Good'
    df.loc[df['low_activity_flag'] & ~df['poor_sleep_flag'], 'compound_risk_group'] = 'Low Activity Only'
    df.loc[~df['low_activity_flag'] & df['poor_sleep_flag'], 'compound_risk_group'] = 'Poor Sleep Only'
    df.loc[df['low_activity_flag'] & df['poor_sleep_flag'],  'compound_risk_group'] = 'Both Poor'

    # 4. Priority score — composite for sorting the alerts table
    #    Higher = needs attention sooner
    alert_order = {'Immediate': 3, 'High Priority': 2, 'Monitor': 1, 'Stable': 0}
    df['priority_score'] = df['alert_level'].map(alert_order)

    # clean up temp columns
    df.drop(columns=['low_activity_flag','poor_sleep_flag'], inplace=True)

    return df


def setup_database():
    """Create SQLite DB and load enriched data into it."""

    # make sure data/ folder exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    # load and enrich
    df = load_and_enrich(CSV_PATH)

    # connect to SQLite (creates file if not exists)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # drop table if re-running
    cursor.execute("DROP TABLE IF EXISTS patients")

    # write dataframe to SQLite
    df.to_sql('patients', conn, if_exists='replace', index=False)
    conn.commit()

    print(f"Database created at: {DB_PATH}")
    print(f"Table 'patients' — {len(df)} rows, {len(df.columns)} columns")

    # ── VERIFY with SQL queries ────────────────────────────
    print("\n--- VERIFICATION QUERIES ---")

    # Q1: total patients
    result = pd.read_sql_query("SELECT COUNT(*) as total FROM patients", conn)
    print(f"Total patients: {result['total'][0]}")

    # Q2: alert level breakdown
    result = pd.read_sql_query("""
        SELECT alert_level, COUNT(*) as count
        FROM patients
        GROUP BY alert_level
        ORDER BY count DESC
    """, conn)
    print("\nAlert level distribution:")
    print(result.to_string(index=False))

    # Q3: mean risk by condition (from H4)
    result = pd.read_sql_query("""
        SELECT primary_condition,
               ROUND(AVG(risk_score), 2)        as mean_risk,
               ROUND(AVG(medication_adherence), 2) as mean_adherence,
               COUNT(*)                           as patients
        FROM patients
        GROUP BY primary_condition
        ORDER BY mean_risk DESC
    """, conn)
    print("\nRisk by condition (H4 verification):")
    print(result.to_string(index=False))

    # Q4: immediate alerts — who are they?
    result = pd.read_sql_query("""
        SELECT patient_id, age, living_condition,
               primary_condition, risk_score,
               medication_adherence, risk_flag_count,
               alert_level
        FROM patients
        WHERE alert_level = 'Immediate'
        ORDER BY risk_score DESC
    """, conn)
    print(f"\nImmediate alert patients ({len(result)} total):")
    print(result.to_string(index=False))

    # Q5: 85+ living alone (H2+H3 highest risk group)
    result = pd.read_sql_query("""
        SELECT COUNT(*) as count,
               ROUND(AVG(risk_score), 2) as mean_risk,
               ROUND(AVG(medication_adherence), 2) as mean_adherence
        FROM patients
        WHERE age >= 85 AND living_condition = 'Alone'
    """, conn)
    print(f"\n85+ living alone cohort (highest risk from Project 1):")
    print(result.to_string(index=False))

    conn.close()
    print("\n--- DB SETUP COMPLETE ---")
    print("Next: run pipeline.py to verify KPI computations")


if __name__ == "__main__":
    setup_database()