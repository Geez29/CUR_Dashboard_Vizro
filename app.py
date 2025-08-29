import streamlit as st
import pandas as pd

# ----------------------------
# Load data
# ----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("monthly_agg.csv")
    df["date"] = pd.to_datetime(df["date"])

    # Example account mapping (replace with real names)
    account_map = {
        "861739000000": "Finance",
        "957375000000": "Engineering",
        "850015000000": "R&D",
        "984159000000": "Corporate"
    }

    df["account_name"] = df["account_id"].astype(str).map(account_map).fillna(df["account_id"])
    return df

df = load_data()

# ----------------------------
# Sidebar filters
# ----------------------------
st.sidebar.header("Filters")

date_range = st.sidebar.date_input(
    "Select Date Range",
    [df["date"].min().date(), df["date"].max().date()]
)

account_filter = st.sidebar.multiselect("Account", df["account_name"].unique())
service_filter = st.sidebar.multiselect("Service", df["service"].unique())
region_filter = st.sidebar.multiselect("Region", df["region"].unique())

# ----------------------------
# Apply filters safely
# ----------------------------
start_date = pd.to_datetime(date_range[0])
end_date = pd.to_datetime(date_range[1])

filtered_df = df[
    (df["date"].between(start_date, end_date))
    & (df["account_name"].isin(account_filter) if account_filter else True)
    & (df["service"].isin(service_filter) if service_filter else True)
    & (df["region"].isin(region_filter) if region_filter else True)
]

# ----------------------------
# Dashboard Views
# ----------------------------
st.title("💰 Cloud FinOps Dashboard")

tab1, tab2, tab3 = st.tabs(["📊 Executive View", "📑 Finance View", "⚙️ Engineering View"])

# ----------------------------
# Executive View
# ----------------------------
with tab1:
    st.header("Executive Summary")
    total_ondemand = filtered_df["ondemand_equiv_cost"].sum()
    total_effective = filtered_df["effective_cost_pre_credits"].sum()

    col1, col2 = st.columns(2)
    col1.metric("Total OnDemand Equivalent Cost", f"${total_ondemand:,.2f}")
    col2.metric("Total Effective Cost (Pre-Credits)", f"${total_effective:,.2f}")

    st.subheader("Cost Trend Over Time")
    trend = filtered_df.groupby("date")[["ondemand_equiv_cost","effective_cost_pre_credits"]].sum()
    trend = trend.rename(columns={
        "ondemand_equiv_cost": "OnDemand ($)",
        "effective_cost_pre_credits": "Effective ($)"
    })
    st.line_chart(trend)

# ----------------------------
# Finance View
# ----------------------------
with tab2:
    st.header("Finance Insights")

    st.subheader("Cost by Account")
    account_summary = filtered_df.groupby("account_name")[["ondemand_equiv_cost","effective_cost_pre_credits"]].sum()
    account_summary = account_summary.rename(columns={
        "ondemand_equiv_cost": "OnDemand ($)",
        "effective_cost_pre_credits": "Effective ($)"
    })
    st.bar_chart(account_summary)

    st.subheader("Cost by Service")
    service_summary = filtered_df.groupby("service")[["ondemand_equiv_cost","effective_cost_pre_credits"]].sum()
    service_summary = service_summary.rename(columns={
        "ondemand_equiv_cost": "OnDemand ($)",
        "effective_cost_pre_credits": "Effective ($)"
    })
    st.bar_chart(service_summary)

# ----------------------------
# Engineering View
# ----------------------------
with tab3:
    st.header("Engineering Insights")

    st.subheader("Cost by Region")
    region_summary = filtered_df.groupby("region")[["ondemand_equiv_cost","effective_cost_pre_credits"]].sum()
    region_summary = region_summary.rename(columns={
        "ondemand_equiv_cost": "OnDemand ($)",
        "effective_cost_pre_credits": "Effective ($)"
    })
    st.bar_chart(region_summary)

    st.subheader("Detailed Data")
    styled = filtered_df[["date","account_name","service","region","ondemand_equiv_cost","effective_cost_pre_credits"]].copy()
    st.dataframe(
        styled.style.format({
            "ondemand_equiv_cost": "${:,.2f}",
            "effective_cost_pre_credits": "${:,.2f}"
        })
    )
