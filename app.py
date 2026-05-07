
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Interactive Voter Dashboard", layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv("voters_data.csv")

df = load_data()

st.title("Interactive Voter Dashboard")
st.markdown("### Voter Demographics and Turnout Analysis Across 5 Constituencies")

st.sidebar.header("Dashboard Filters")

selected_constituencies = st.sidebar.multiselect(
    "Select Constituencies",
    options=df["Constituency"].unique(),
    default=df["Constituency"].unique()
)

search = st.sidebar.text_input("Search Constituency")

category = st.sidebar.radio(
    "Select Voter Category",
    ["All", "Male", "Female", "Youth", "PWD"]
)

turnout_filter = st.sidebar.slider(
    "Minimum Turnout Percentage",
    0, 100, 50
)

filtered_df = df[
    (df["Constituency"].isin(selected_constituencies)) &
    (df["Turnout_Percentage"] >= turnout_filter)
]

filtered_df = filtered_df[
    filtered_df["Constituency"].str.contains(search, case=False)
]

if category == "Male":
    selected_total = filtered_df["Male_Voters"].sum()
elif category == "Female":
    selected_total = filtered_df["Female_Voters"].sum()
elif category == "Youth":
    selected_total = filtered_df["Youth_Voters"].sum()
elif category == "PWD":
    selected_total = filtered_df["PWD_Voters"].sum()
else:
    selected_total = filtered_df["Registered_Voters"].sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Selected Voters", f"{selected_total:,}")
col2.metric("Average Turnout", f"{filtered_df['Turnout_Percentage'].mean():.1f}%")
col3.metric("Polling Stations", f"{filtered_df['Polling_Stations'].sum():,}")
col4.metric("Constituencies", filtered_df["Constituency"].nunique())

st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "Overview",
    "Demographics",
    "Turnout Analysis",
    "Dataset"
])

with tab1:
    fig1 = px.bar(
        filtered_df,
        x="Constituency",
        y="Registered_Voters",
        color="Constituency",
        title="Registered Voters by Constituency",
        text_auto=True
    )
    st.plotly_chart(fig1, use_container_width=True)

with tab2:
    demographic_df = pd.DataFrame({
        "Category": ["Male", "Female", "Youth", "PWD"],
        "Count": [
            filtered_df["Male_Voters"].sum(),
            filtered_df["Female_Voters"].sum(),
            filtered_df["Youth_Voters"].sum(),
            filtered_df["PWD_Voters"].sum()
        ]
    })

    fig2 = px.pie(
        demographic_df,
        names="Category",
        values="Count",
        title="Voter Demographics"
    )
    st.plotly_chart(fig2, use_container_width=True)

with tab3:
    fig3 = px.scatter(
        filtered_df,
        x="Polling_Stations",
        y="Turnout_Percentage",
        size="Registered_Voters",
        color="Constituency",
        title="Turnout vs Polling Stations"
    )
    st.plotly_chart(fig3, use_container_width=True)

with tab4:
    st.dataframe(filtered_df, use_container_width=True)

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Filtered Data",
        csv,
        "filtered_voters_data.csv",
        "text/csv"
    )
