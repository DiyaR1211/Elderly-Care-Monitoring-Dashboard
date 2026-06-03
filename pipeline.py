

import sqlite3
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, 'data', 'elderly_care.db')


def get_connection():
    """Return a SQLite connection to the elderly care database."""
    return sqlite3.connect(DB_PATH)


# ── KPI FUNCTIONS ─────────────────────────────────────────
# Each function returns one number or dataframe the dashboard needs.
# Filters (condition, age_range, living_condition) are passed in
# so the dashboard sidebar can filter everything dynamically.

def get_all_patients(filters=None):
    """
    Return full patient table, optionally filtered.
    filters = dict with keys: condition, age_min, age_max, living
    """
    conn = get_connection()
    query = "SELECT * FROM patients WHERE 1=1"
    params = []

    if filters:
        if filters.get('condition') and filters['condition'] != 'All':
            query += " AND primary_condition = ?"
            params.append(filters['condition'])
        if filters.get('living') and filters['living'] != 'All':
            query += " AND living_condition = ?"
            params.append(filters['living'])
        if filters.get('age_min'):
            query += " AND age >= ?"
            params.append(filters['age_min'])
        if filters.get('age_max'):
            query += " AND age <= ?"
            params.append(filters['age_max'])

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def get_kpi_summary(df):
    """
    Compute the 4 headline KPI cards for the dashboard.
    Returns a dict of values.
    All KPIs are grounded in Project 1 findings.
    """
    return {
        # KPI 1: total patients being monitored
        'total_patients': len(df),

        # KPI 2: mean risk score — baseline from Project 1 (45.3)
        'mean_risk_score': round(df['risk_score'].mean(), 1),

        # KPI 3: patients needing immediate or high priority action
        'action_needed': len(df[df['alert_level'].isin(['Immediate','High Priority'])]),

        # KPI 4: mean medication adherence — baseline from Project 1 (0.69)
        'mean_adherence': round(df['medication_adherence'].mean(), 2),

        # KPI 5: patients in danger zone (2+ flags) — from H5
        'danger_zone_count': len(df[df['risk_flag_count'] >= 2]),

        # KPI 6: immediate alerts specifically
        'immediate_alerts': len(df[df['alert_level'] == 'Immediate']),
    }


def get_alerts_table(df):
    """
    Return patients needing action, sorted by priority.
    This is the actionable alerts table in the dashboard.
    """
    alerts = df[df['alert_level'].isin(['Immediate','High Priority','Monitor'])].copy()
    alerts = alerts.sort_values(['priority_score','risk_score'], ascending=[False, False])

    return alerts[[
        'patient_id','age','living_condition','primary_condition',
        'risk_score','medication_adherence','risk_flag_count',
        'alert_level','systolic_bp','falls_last_month'
    ]].reset_index(drop=True)


def get_condition_summary(df):
    """Risk and adherence by condition — from H4."""
    return df.groupby('primary_condition').agg(
        mean_risk        = ('risk_score',           'mean'),
        mean_adherence   = ('medication_adherence',  'mean'),
        patient_count    = ('patient_id',            'count'),
        immediate_alerts = ('alert_level', lambda x: (x == 'Immediate').sum())
    ).round(2).reset_index().sort_values('mean_risk', ascending=False)


def get_age_living_summary(df):
    """Risk by age group × living condition — from H2 and H3."""
    return df.groupby(['age_group','living_condition']).agg(
        mean_risk     = ('risk_score',   'mean'),
        patient_count = ('patient_id',   'count')
    ).round(2).reset_index()


def get_flag_distribution(df):
    """Risk flag count distribution — from H5."""
    return df.groupby('risk_flag_count').agg(
        patient_count = ('patient_id', 'count'),
        mean_risk     = ('risk_score', 'mean')
    ).round(2).reset_index()


def get_compound_risk_summary(df):
    """Activity + sleep compound group summary — from H1."""
    return df.groupby('compound_risk_group').agg(
        mean_risk     = ('risk_score', 'mean'),
        patient_count = ('patient_id', 'count')
    ).round(2).reset_index().sort_values('mean_risk', ascending=False)


# ── PIPELINE TEST ─────────────────────────────────────────
if __name__ == "__main__":
    print("Testing pipeline functions...\n")

    df = get_all_patients()
    print(f"Total patients loaded: {len(df)}")

    kpis = get_kpi_summary(df)
    print("\n--- KPI SUMMARY ---")
    for k, v in kpis.items():
        print(f"  {k:<25} {v}")

    print("\n--- ALERTS TABLE (top 10) ---")
    alerts = get_alerts_table(df)
    print(alerts.head(10).to_string(index=False))

    print("\n--- CONDITION SUMMARY (H4) ---")
    print(get_condition_summary(df).to_string(index=False))

    print("\n--- AGE × LIVING CONDITION (H2, H3) ---")
    print(get_age_living_summary(df).to_string(index=False))

    print("\n--- RISK FLAG DISTRIBUTION (H5) ---")
    print(get_flag_distribution(df).to_string(index=False))

    print("\n--- COMPOUND RISK GROUPS (H1) ---")
    print(get_compound_risk_summary(df).to_string(index=False))

    # Test filters (sidebar simulation)
    print("\n--- FILTER TEST: cognitive patients only ---")
    df_filtered = get_all_patients(filters={'condition': 'cognitive'})
    kpis_filtered = get_kpi_summary(df_filtered)
    print(f"  Patients: {kpis_filtered['total_patients']}")
    print(f"  Mean risk: {kpis_filtered['mean_risk_score']}")
    print(f"  Mean adherence: {kpis_filtered['mean_adherence']}")

    print("\n--- PIPELINE TEST COMPLETE ---")
    print("All KPI functions working. Ready for Day 2: Dashboard UI")