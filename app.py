
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Retail BI Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- CUSTOM THEME ----------------

st.markdown("""
<style>
.stApp {
    background-color: #F5F7FB;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E5E7EB;
}
h1, h2, h3 {
    color: #243B53;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "retail_data_cleaned.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH, parse_dates=["Date"])
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("Dataset not found. Check data/retail_data_cleaned.csv")
    st.stop()

# ---------------- TITLE ----------------

st.title("📊 Retail Business Intelligence Dashboard")
st.markdown("### Executive Overview")
st.caption("Interactive retail performance analysis")

# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.title("Dashboard Filters")

branches = st.sidebar.multiselect(
    "Select Branch",
    options=sorted(df["Branch"].dropna().unique()),
    default=sorted(df["Branch"].dropna().unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    options=sorted(df["Category"].dropna().unique()),
    default=sorted(df["Category"].dropna().unique())
)

channels = st.sidebar.multiselect(
    "Select Channel",
    options=sorted(df["Channel"].dropna().unique()),
    default=sorted(df["Channel"].dropna().unique())
)

# ---------------- FILTER DATA ----------------

filtered_df = df[
    df["Branch"].isin(branches)
    & df["Category"].isin(categories)
    & df["Channel"].isin(channels)
].copy()

if filtered_df.empty:
    st.warning("No data available for the selected filters. Please change your selection.")
    st.stop()

# ---------------- KPI CALCULATIONS ----------------

total_revenue = filtered_df["Revenue_EGP"].sum()
total_units = filtered_df["Units_Sold"].sum()
average_rating = filtered_df["Customer_Rating"].mean()
total_marketing = filtered_df["Marketing_Spend_EGP"].sum()

previous_revenue = df["Revenue_EGP"].sum()

revenue_delta = (
    (total_revenue - previous_revenue) / previous_revenue * 100
    if previous_revenue != 0 else 0
)

# ---------------- KPI CARDS ----------------

st.subheader("Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"{total_revenue:,.0f} EGP",
    f"{revenue_delta:.1f}% vs all data"
)

col2.metric(
    "Units Sold",
    f"{total_units:,.0f}"
)

col3.metric(
    "Average Rating",
    f"{average_rating:.2f} / 5"
)

col4.metric(
    "Marketing Spend",
    f"{total_marketing:,.0f} EGP"
)

st.divider()

# ---------------- AUTOMATED INSIGHTS ----------------

st.subheader("💡 Automated Business Insights")

top_branch = (
    filtered_df.groupby("Branch")["Revenue_EGP"]
    .sum()
    .idxmax()
)

top_category = (
    filtered_df.groupby("Category")["Revenue_EGP"]
    .sum()
    .idxmax()
)

best_channel = (
    filtered_df.groupby("Channel")["Revenue_EGP"]
    .sum()
    .idxmax()
)

st.info(
    f"Your best-performing branch is {top_branch}. "
    f"The highest-revenue category is {top_category}, "
    f"and the strongest sales channel is {best_channel}."
)

st.markdown("**Business Recommendations:**")
st.write(f"1. Analyze the successful strategies used by the {top_branch} branch.")
st.write(f"2. Consider increasing promotion for the {top_category} category.")
st.write(f"3. Study the performance of the {best_channel} channel before allocating marketing budget.")

# ---------------- VISUAL 1: TREND ----------------

st.subheader("1. Revenue Trend Over Time")

monthly_revenue = (
    filtered_df.set_index("Date")
    .resample("ME")["Revenue_EGP"]
    .sum()
    .reset_index()
)

fig1 = px.line(
    monthly_revenue,
    x="Date",
    y="Revenue_EGP",
    markers=True,
    title="Monthly Revenue Trend"
)

st.plotly_chart(fig1, use_container_width=True)

# ---------------- VISUAL 2: COMPARISON ----------------

st.subheader("2. Revenue by Branch")

branch_revenue = (
    filtered_df.groupby("Branch", as_index=False)["Revenue_EGP"]
    .sum()
)

fig2 = px.bar(
    branch_revenue,
    x="Branch",
    y="Revenue_EGP",
    color="Branch",
    title="Branch Performance Comparison"
)

st.plotly_chart(fig2, use_container_width=True)

# ---------------- VISUAL 3: RELATIONSHIP ----------------

st.subheader("3. Marketing Spend vs Revenue")

fig3 = px.scatter(
    filtered_df,
    x="Marketing_Spend_EGP",
    y="Revenue_EGP",
    color="Branch",
    size="Units_Sold",
    hover_data=["Category", "Channel"],
    title="Marketing Spend and Revenue Relationship"
)

st.plotly_chart(fig3, use_container_width=True)

# ---------------- VISUAL 4: CATEGORY ----------------

st.subheader("4. Revenue Distribution by Category")

category_revenue = (
    filtered_df.groupby("Category", as_index=False)["Revenue_EGP"]
    .sum()
)

fig4 = px.pie(
    category_revenue,
    names="Category",
    values="Revenue_EGP",
    title="Revenue Share by Category"
)

st.plotly_chart(fig4, use_container_width=True)

# ---------------- FILTERED DATA ----------------

st.subheader("Filtered Dataset")

st.dataframe(filtered_df, use_container_width=True)

# ---------------- CSV DOWNLOAD ----------------

csv_data = filtered_df.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    label="📥 Download Filtered Data as CSV",
    data=csv_data,
    file_name="filtered_retail_data.csv",
    mime="text/csv"
)

# ---------------- FOOTER ----------------

st.divider()
st.caption("Retail BI Dashboard | Business Intelligence Assignment 3")
