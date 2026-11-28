import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Retail BI Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Egypt Retail BI Dashboard")
st.write("Interactive Business Intelligence Dashboard")


# Load cleaned data
@st.cache_data
def load_data():
    return pd.read_csv(
        "data/retail_data_cleaned.csv",
        parse_dates=["Date"]
    )


df = load_data()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

branches = st.sidebar.multiselect(
    "Select Branch",
    df["Branch"].unique(),
    default=list(df["Branch"].unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    df["Category"].unique(),
    default=list(df["Category"].unique())
)

channels = st.sidebar.multiselect(
    "Select Channel",
    df["Channel"].unique(),
    default=list(df["Channel"].unique())
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Apply filters
filtered = df[
    (df["Branch"].isin(branches)) &
    (df["Category"].isin(categories)) &
    (df["Channel"].isin(channels))
].copy()

if len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[
        (filtered["Date"].dt.date >= start_date) &
        (filtered["Date"].dt.date <= end_date)
    ]

if filtered.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# Monthly data (used for the KPI delta and the trend chart)
filtered["Month"] = filtered["Date"].dt.to_period("M").astype(str)
monthly_data = (
    filtered.groupby("Month", as_index=False)["Revenue_EGP"].sum()
)

# KPIs
total_revenue = filtered["Revenue_EGP"].sum()
total_units = filtered["Units_Sold"].sum()
average_rating = filtered["Customer_Rating"].mean()
total_marketing = filtered["Marketing_Spend_EGP"].sum()

# KPI delta: last month vs previous month
revenue_delta = None
if len(monthly_data) >= 2:
    last_m = monthly_data["Revenue_EGP"].iloc[-1]
    prev_m = monthly_data["Revenue_EGP"].iloc[-2]
    if prev_m != 0:
        revenue_delta = f"{(last_m - prev_m) / prev_m * 100:+.1f}% vs prev month"

st.subheader("Business Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Revenue", f"{total_revenue:,.0f} EGP", revenue_delta)
c2.metric("Units Sold", f"{total_units:,}")
c3.metric(
    "Average Rating",
    f"{average_rating:.2f} / 5",
    f"{average_rating - 4.0:+.2f} vs target 4.0"
)
c4.metric("Marketing Spend", f"{total_marketing:,.0f} EGP")

# Automated insight
top_branch = (
    filtered.groupby("Branch")["Revenue_EGP"].sum()
    .sort_values(ascending=False)
)
st.info(
    f"🏆 **{top_branch.index[0]}** leads with "
    f"{top_branch.iloc[0] / total_revenue:.0%} of revenue "
    f"in the selected period."
)

# Download filtered data
st.download_button(
    "⬇️ Download filtered data (CSV)",
    filtered.to_csv(index=False).encode("utf-8"),
    "filtered_retail_data.csv",
    "text/csv"
)

st.divider()

# Charts
st.subheader("Revenue Analysis")

col1, col2 = st.columns(2)

with col1:
    branch_data = (
        filtered.groupby("Branch", as_index=False)["Revenue_EGP"].sum()
    )
    fig1 = px.bar(
        branch_data,
        x="Branch",
        y="Revenue_EGP",
        title="Revenue by Branch",
        color="Branch"
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    category_data = (
        filtered.groupby("Category", as_index=False)["Revenue_EGP"].sum()
    )
    fig2 = px.pie(
        category_data,
        names="Category",
        values="Revenue_EGP",
        title="Revenue by Category"
    )
    st.plotly_chart(fig2, use_container_width=True)

fig3 = px.line(
    monthly_data,
    x="Month",
    y="Revenue_EGP",
    title="Monthly Revenue Trend",
    markers=True
)
st.plotly_chart(fig3, use_container_width=True)

# Relationship chart
fig4 = px.scatter(
    filtered,
    x="Marketing_Spend_EGP",
    y="Revenue_EGP",
    color="Category",
    title="Marketing Spend vs Revenue"
)
st.plotly_chart(fig4, use_container_width=True)

st.divider()

# OLAP Operations
st.header("OLAP Operations")
st.caption("These operations run on the full dataset (not affected by the sidebar filters).")

operation = st.selectbox(
    "Choose OLAP Operation",
    ["Slice", "Dice", "Roll-Up", "Drill-Down", "Pivot"]
)

if operation == "Slice":
    selected_branch = st.selectbox("Choose Branch", df["Branch"].unique())
    result = df[df["Branch"] == selected_branch]
    st.write("Slice: Data for one selected branch")

elif operation == "Dice":
    selected_branches = st.multiselect(
        "Choose Branches",
        df["Branch"].unique(),
        default=list(df["Branch"].unique())[:2]
    )
    selected_categories = st.multiselect(
        "Choose Categories",
        df["Category"].unique(),
        default=list(df["Category"].unique())[:2]
    )
    result = df[
        df["Branch"].isin(selected_branches) &
        df["Category"].isin(selected_categories)
    ]
    st.write("Dice: Data filtered by multiple dimensions")

elif operation == "Roll-Up":
    result = df.groupby("Branch", as_index=False)["Revenue_EGP"].sum()
    st.write("Roll-Up: Total revenue summarized by branch")

elif operation == "Drill-Down":
    drill_data = df.copy()
    drill_data["Year"] = drill_data["Date"].dt.year
    drill_data["Month"] = drill_data["Date"].dt.month

    level = st.selectbox("Choose Detail Level", ["Year", "Month"])

    if level == "Year":
        result = drill_data.groupby("Year", as_index=False)["Revenue_EGP"].sum()
    else:
        result = drill_data.groupby(
            ["Year", "Month"], as_index=False
        )["Revenue_EGP"].sum()

    st.write("Drill-Down: View revenue at a more detailed time level")

else:
    result = pd.pivot_table(
        df,
        values="Revenue_EGP",
        index="Branch",
        columns="Category",
        aggfunc="sum",
        fill_value=0
    )
    st.write("Pivot: Compare branches and categories in a cross-tab")

st.dataframe(result, use_container_width=True)

st.divider()

# Raw data
with st.expander("View Filtered Dataset"):
    st.dataframe(filtered, use_container_width=True)
