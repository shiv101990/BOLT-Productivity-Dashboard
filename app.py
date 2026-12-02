
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from datetime import date

st.set_page_config(page_title="BOLT | Productivity Dashboard", page_icon="📊", layout="wide")

st.title("📊 BOLT Productivity Analytics & WFM Dashboard")
st.caption("Upload your productivity report to explore every available sheet, column and record.")

with st.sidebar:
    st.header("Data source")
    uploaded = st.file_uploader("Upload report (.xlsb, .xlsx, .xls, .csv)", type=["xlsb","xlsx","xls","csv"])
    st.divider()
    st.subheader("Project context")
    st.write("Focus: WFM productivity, agent/team performance, target achievement and operational reporting.")
    st.caption("Source file expected: Productivity Report 30th Nov'26.xlsb")

@st.cache_data(show_spinner=False)
def load_workbook(file_bytes, filename):
    ext = Path(filename).suffix.lower()
    if ext == ".csv":
        return {"Data": pd.read_csv(pd.io.common.BytesIO(file_bytes))}
    engine = "pyxlsb" if ext == ".xlsb" else None
    book = pd.ExcelFile(pd.io.common.BytesIO(file_bytes), engine=engine)
    return {sheet: pd.read_excel(book, sheet_name=sheet) for sheet in book.sheet_names}

if uploaded is None:
    st.info("Upload the source productivity report to populate the dashboard. The project is configured to read all workbook sheets automatically.")
    st.subheader("Dashboard modules")
    cols = st.columns(4)
    modules = [
        ("Executive overview","Record counts, KPIs and data coverage"),
        ("Agent & team analysis","Performance rankings and comparisons"),
        ("Target vs actual","Achievement and productivity gaps"),
        ("Data quality","Missing values, duplicates and full raw data"),
    ]
    for c, (head, desc) in zip(cols, modules):
        with c:
            st.markdown(f"**{head}**")
            st.write(desc)
    st.subheader("WFM project profile")
    st.write({
        "Project": "BOLT Productivity Dashboard",
        "Primary use": "Productivity analytics and WFM reporting",
        "Source": "Productivity Report 30th Nov'26.xlsb",
        "Technology": "Python, Streamlit, Pandas, NumPy, Plotly",
        "Capabilities": "Multi-sheet ingestion, dynamic filters, KPI exploration, export"
    })
    st.stop()

try:
    sheets = load_workbook(uploaded.getvalue(), uploaded.name)
except Exception as e:
    st.error(f"Could not read this file: {e}")
    st.warning("For .xlsb files, install pyxlsb. See requirements.txt.")
    st.stop()

sheet_name = st.sidebar.selectbox("Workbook sheet", list(sheets.keys()))
df0 = sheets[sheet_name].copy()
df = df0.copy()
df.columns = [str(c).strip() for c in df.columns]

# Normalize common blank markers without changing original source
df = df.replace(r"^\s*$", np.nan, regex=True)
all_columns = list(df.columns)

def find_col(words):
    for c in all_columns:
        cl = c.lower().replace("_", " ").replace("-", " ")
        if any(w in cl for w in words):
            return c
    return None

date_col = find_col(["date", "day"])
agent_col = find_col(["agent", "employee", "associate", "login id", "user id", "name"])
team_col = find_col(["team", "process", "campaign", "queue", "supervisor"])
target_col = find_col(["target"])
actual_col = find_col(["actual", "achieved", "productivity", "output", "handled"])
numeric_cols = list(df.select_dtypes(include="number").columns)

st.sidebar.divider()
st.sidebar.subheader("Filters")
filtered = df.copy()
if date_col:
    parsed = pd.to_datetime(filtered[date_col], errors="coerce")
    valid = parsed.dropna()
    if not valid.empty:
        lo, hi = valid.min().date(), valid.max().date()
        chosen = st.sidebar.date_input("Date range", value=(lo, hi), min_value=lo, max_value=hi)
        if isinstance(chosen, tuple) and len(chosen) == 2:
            filtered = filtered[(parsed.dt.date >= chosen[0]) & (parsed.dt.date <= chosen[1])]
if team_col:
    vals = sorted(filtered[team_col].dropna().astype(str).unique().tolist())
    selected = st.sidebar.multiselect("Team / process", vals, default=vals)
    if selected:
        filtered = filtered[filtered[team_col].astype(str).isin(selected)]
if agent_col:
    vals = sorted(filtered[agent_col].dropna().astype(str).unique().tolist())
    selected = st.sidebar.multiselect("Agent", vals, default=vals)
    if selected:
        filtered = filtered[filtered[agent_col].astype(str).isin(selected)]

st.caption(f"Workbook: **{uploaded.name}**  |  Sheet: **{sheet_name}**  |  Columns: **{len(all_columns)}**")
a,b,c,d = st.columns(4)
a.metric("Records", f"{len(filtered):,}")
b.metric("Agents", f"{filtered[agent_col].nunique():,}" if agent_col else "Not detected")
c.metric("Teams", f"{filtered[team_col].nunique():,}" if team_col else "Not detected")
d.metric("Numeric fields", f"{len(numeric_cols):,}")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview","Agent & Team","Target vs Actual","Data Quality","All Data"])

with tab1:
    st.subheader("Executive overview")
    if numeric_cols:
        kpi = st.selectbox("Numeric KPI to summarize", numeric_cols)
        x1,x2,x3 = st.columns(3)
        x1.metric(f"Average {kpi}", f"{filtered[kpi].mean():,.2f}" if filtered[kpi].notna().any() else "N/A")
        x2.metric(f"Total {kpi}", f"{filtered[kpi].sum():,.2f}" if filtered[kpi].notna().any() else "N/A")
        x3.metric(f"Median {kpi}", f"{filtered[kpi].median():,.2f}" if filtered[kpi].notna().any() else "N/A")
        if date_col:
            trend = filtered.copy()
            trend["_date"] = pd.to_datetime(trend[date_col], errors="coerce")
            trend = trend.dropna(subset=["_date"])
            if not trend.empty:
                agg = trend.groupby(trend["_date"].dt.date)[kpi].mean().reset_index(name="Average")
                agg.columns = ["Date","Average"]
                st.plotly_chart(px.line(agg, x="Date", y="Average", markers=True, title=f"Daily average {kpi}"), use_container_width=True)
        st.plotly_chart(px.histogram(filtered, x=kpi, title=f"Distribution of {kpi}"), use_container_width=True)
    else:
        st.warning("No numeric columns detected in this sheet.")
    st.subheader("Available fields")
    st.write(", ".join(all_columns))

with tab2:
    st.subheader("Agent and team performance")
    if agent_col and numeric_cols:
        metric = st.selectbox("Performance measure", numeric_cols, key="agent_metric")
        group_cols = [agent_col] + ([team_col] if team_col and team_col != agent_col else [])
        ranking = filtered.groupby(group_cols, dropna=False)[metric].agg(["mean","sum","count"]).reset_index()
        ranking = ranking.sort_values("mean", ascending=False)
        st.dataframe(ranking, use_container_width=True, hide_index=True)
        st.plotly_chart(px.bar(ranking.head(20), x=agent_col, y="mean", color=team_col if team_col else None,
                               title=f"Top 20 by average {metric}"), use_container_width=True)
        st.markdown("**Bottom performers**")
        st.dataframe(ranking.tail(20).sort_values("mean"), use_container_width=True, hide_index=True)
    else:
        st.info("Agent/name and numeric measure columns were not both detected. Use All Data to inspect available fields.")

with tab3:
    st.subheader("Target vs actual")
    if target_col and actual_col:
        tmp = filtered.copy()
        tmp[target_col] = pd.to_numeric(tmp[target_col], errors="coerce")
        tmp[actual_col] = pd.to_numeric(tmp[actual_col], errors="coerce")
        tmp["Achievement %"] = np.where(tmp[target_col] != 0, tmp[actual_col] / tmp[target_col] * 100, np.nan)
        x1,x2,x3 = st.columns(3)
        x1.metric("Total target", f"{tmp[target_col].sum():,.2f}")
        x2.metric("Total actual", f"{tmp[actual_col].sum():,.2f}")
        x3.metric("Overall achievement", f"{tmp[actual_col].sum()/tmp[target_col].sum()*100:,.1f}%" if tmp[target_col].sum() else "N/A")
        st.dataframe(tmp[[c for c in [agent_col,team_col,target_col,actual_col,"Achievement %"] if c]].sort_values("Achievement %", ascending=True), use_container_width=True)
        st.plotly_chart(px.histogram(tmp, x="Achievement %", title="Achievement distribution"), use_container_width=True)
    else:
        st.info(f"Automatic target/actual detection did not find both fields. Detected target: {target_col or 'None'}; actual: {actual_col or 'None'}. Choose the correct columns in the source workbook or rename them to include Target and Actual.")

with tab4:
    st.subheader("Data quality")
    quality = pd.DataFrame({
        "Column": all_columns,
        "Data type": [str(df[c].dtype) for c in all_columns],
        "Missing": [int(df[c].isna().sum()) for c in all_columns],
        "Missing %": [round(df[c].isna().mean()*100,2) for c in all_columns],
        "Unique values": [int(df[c].nunique(dropna=True)) for c in all_columns],
    })
    st.dataframe(quality, use_container_width=True, hide_index=True)
    st.metric("Duplicate rows", f"{int(df.duplicated().sum()):,}")
    st.metric("Missing cells", f"{int(df.isna().sum().sum()):,}")

with tab5:
    st.subheader("Complete filtered data")
    st.write(f"Showing {len(filtered):,} of {len(df):,} records.")
    st.dataframe(filtered, use_container_width=True, height=520)
    st.download_button("Download filtered data as CSV", filtered.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{Path(uploaded.name).stem}_{sheet_name}_filtered.csv", mime="text/csv")

st.divider()
st.subheader("Workbook inventory")
inventory = pd.DataFrame([{"Sheet": n, "Rows": len(x), "Columns": len(x.columns)} for n,x in sheets.items()])
st.dataframe(inventory, use_container_width=True, hide_index=True)
all_rows = []
for n, x in sheets.items():
    t = x.copy()
    t.insert(0, "_source_sheet", n)
    all_rows.append(t)
if all_rows:
    combined = pd.concat(all_rows, ignore_index=True, sort=False)
    st.download_button("Download all sheets combined as CSV", combined.to_csv(index=False).encode("utf-8-sig"),
                       file_name="BOLT_all_sheets_combined.csv", mime="text/csv")
