# app.py
"""
Streamlit Scientific / Criteria Analysis App
SAFE VERSION — NO MODULE ERRORS
Compatible with share.streamlit.io + GitHub
"""

import streamlit as st
import pandas as pd
import os
import io
import matplotlib.pyplot as plt

st.set_page_config(page_title="Data Analyzer (Safe Version)", layout="wide", page_icon="📊")

# ----------------------- Helper Functions -----------------------

@st.cache_data
def load_csv_from_path(path: str) -> pd.DataFrame:
    return pd.read_csv(path)

@st.cache_data
def infer_datetime_columns(df: pd.DataFrame) -> list:
    dt_cols = []
    for c in df.columns:
        try:
            preview = df[c].dropna().astype(str).head(20)
            parsed = pd.to_datetime(preview, errors="coerce")
            if parsed.notna().sum() >= len(preview) * 0.6:
                dt_cols.append(c)
        except:
            pass
    return dt_cols

def get_numeric_and_categorical(df: pd.DataFrame):
    numeric = df.select_dtypes(include=['number']).columns.tolist()
    categorical = df.select_dtypes(exclude=['number']).columns.tolist()
    return numeric, categorical

def summary_table(df: pd.DataFrame) -> pd.DataFrame:
    summary = df.describe(include='all').T
    summary["missing"] = df.isna().sum()
    return summary

def apply_criteria(df: pd.DataFrame, criteria):
    df = df.copy()

    total_weight = sum((c.get("weight", 1) for c in criteria.values())) or 1

    pass_flags = []
    scores = []

    for _, row in df.iterrows():
        score = 0.0
        passes = []

        for col, rule in criteria.items():
            op = rule["op"]
            val = rule["value"]
            weight = float(rule["weight"])

            cell = row[col]
            ok = False

            if pd.isna(cell):
                ok = False
            else:
                try:
                    if op == ">":
                        ok = cell > val
                    elif op == "<":
                        ok = cell < val
                    elif op == ">=":
                        ok = cell >= val
                    elif op == "<=":
                        ok = cell <= val
                    elif op == "==":
                        ok = cell == val
                    elif op == "!=":
                        ok = cell != val
                    elif op == "in":
                        ok = str(val) in str(cell)
                except:
                    ok = False

            passes.append(ok)
            if ok:
                score += weight

        pass_flags.append(all(passes))
        scores.append(score / total_weight)

    df["criteria_pass"] = pass_flags
    df["criteria_score"] = scores
    return df

def download_df(df, filename="file.csv"):
    buffer = io.BytesIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return buffer

# ----------------------- UI Layout -----------------------

st.title("📊 Data Analyzer — Safe Version (No Module Errors)")
st.write("Fully compatible with share.streamlit.io — NO plotly, NO numpy.")

with st.sidebar:
    st.header("1) Load Data")
    upload = st.file_uploader("Upload CSV", type=["csv"])

    SERVER_FILE = "a66b132d-99f8-4c30-bd08-e2832d500be5.csv"

    use_server_file = False
    if os.path.exists(SERVER_FILE):
        use_server_file = st.checkbox("Use included CSV", value=True)

    if use_server_file and not upload:
        df = load_csv_from_path(SERVER_FILE)
        st.success("Loaded included CSV")
    elif upload:
        df = pd.read_csv(upload)
        st.success("CSV Uploaded")
    else:
        st.warning("Please upload a CSV or enable included file")
        df = pd.DataFrame()

    st.header("Quick Settings")
    max_rows = st.number_input("Preview rows", 5, 200, 20)
    auto_dt = st.checkbox("Auto-detect Date Columns", True)

if df.empty:
    st.stop()

# Datetime detection
if auto_dt:
    dt_columns = infer_datetime_columns(df)
    for c in dt_columns:
        df[c] = pd.to_datetime(df[c], errors="ignore")

numeric_cols, categorical_cols = get_numeric_and_categorical(df)

# ----------------------- Overview -----------------------

st.subheader("📌 Dataset Overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Rows", df.shape[0])
c2.metric("Columns", df.shape[1])
c3.metric("Numeric Columns", len(numeric_cols))
c4.metric("Categorical", len(categorical_cols))

with st.expander("🔍 Data Preview", True):
    st.dataframe(df.head(max_rows))

with st.expander("📈 Summary Statistics"):
    st.dataframe(summary_table(df))

with st.expander("⚠ Missing Values"):
    st.dataframe(df.isna().sum())

# ----------------------- Criteria Builder -----------------------

st.sidebar.header("2) Criteria Builder")
criteria = {}

rule_count = st.sidebar.number_input("Rules count", 1, 10, 3)

for i in range(rule_count):
    col = st.sidebar.selectbox(f"Rule column {i+1}", ["(none)"] + df.columns.tolist(), key=f"col{i}")

    if col == "(none)":
        continue

    if col in numeric_cols:
        op = st.sidebar.selectbox("Operator", [">", "<", ">=", "<=", "==", "!="], key=f"op{i}")
        val = st.sidebar.number_input("Value", key=f"val{i}")
    else:
        op = st.sidebar.selectbox("Operator", ["==", "!=", "in"], key=f"op{i}")
        val = st.sidebar.text_input("Value", key=f"text{i}")

    weight = st.sidebar.number_input("Weight", 0.0, 10.0, 1.0, key=f"w{i}")

    criteria[col] = {"op": op, "value": val, "weight": weight}

apply_btn = st.sidebar.button("Apply Criteria")

if apply_btn:
    df_scored = apply_criteria(df, criteria)
    st.subheader("✔ Criteria Applied")
    st.dataframe(df_scored.head(max_rows))

    download_file = download_df(df_scored)
    st.download_button("📥 Download Results", download_file, "scored_results.csv")
else:
    df_scored = df

# ----------------------- Visualization (SAFE Matplotlib) -----------------------

st.subheader("📊 Visualizations")

col_choice = st.selectbox("Column to visualize", df.columns)

plot_type = st.radio("Plot Type", ["Histogram", "Boxplot"])

fig, ax = plt.subplots(figsize=(8, 4))

if plot_type == "Histogram":
    try:
        df[col_choice].dropna().hist(ax=ax, bins=40)
        ax.set_title(f"Histogram — {col_choice}")
        st.pyplot(fig)
    except:
        st.warning("Cannot plot histogram")

elif plot_type == "Boxplot":
    try:
        df[col_choice].dropna().plot(kind="box", ax=ax)
        ax.set_title(f"Boxplot — {col_choice}")
        st.pyplot(fig)
    except:
        st.warning("Cannot plot boxplot")

# Footer
st.markdown("---")
st.caption("Safe Version ✔  No Plotly ✔ No Numpy ✔ Ready for deployment 🚀")
