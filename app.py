import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ===============================
# PAGE CONFIG
# ===============================
st.set_page_config(
    page_title="Global Prison Analytics",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===============================
# CUSTOM CSS (MODERN UI)
# ===============================
st.markdown("""
<style>
body {
    background-color: #0e1117;
}
.kpi-card {
    background: linear-gradient(135deg, #6a11cb, #2575fc);
    border-radius: 18px;
    padding: 22px;
    color: white;
    box-shadow: 0px 8px 24px rgba(0,0,0,0.4);
    text-align: center;
}
.kpi-title {
    font-size: 14px;
    opacity: 0.85;
}
.kpi-value {
    font-size: 32px;
    font-weight: 700;
}
.section-title {
    font-size: 26px;
    font-weight: 700;
    margin-top: 30px;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# ===============================
# LOAD DATA
# ===============================
@st.cache_data
def load_data():
    return pd.read_csv("data_cts_prisons_and_prisoners.csv")

df = load_data()

# ===============================
# DATA CLEANING
# ===============================
df = df.dropna(subset=["VALUE"])
df["VALUE"] = pd.to_numeric(df["VALUE"], errors="coerce")
df = df[df["VALUE"] >= 0]
df["Year"] = pd.to_numeric(df["Year"], errors="coerce").astype("Int64")
df = df.drop_duplicates()

for col in ["Country", "Region", "Category", "Sex", "Age"]:
    df[col] = df[col].astype(str).str.title()

# ===============================
# SIDEBAR FILTERS
# ===============================
st.sidebar.markdown("## 🎛️ Dashboard Filters")

def multi_filter(label, column):
    return st.sidebar.multiselect(
        label,
        options=sorted(df[column].dropna().unique())
    )

country = multi_filter("🌍 Country", "Country")
region = multi_filter("🗺️ Region", "Region")
year = multi_filter("📅 Year", "Year")
sex = multi_filter("👥 Sex", "Sex")
crime = multi_filter("⚖️ Crime Category", "Category")

filtered_df = df.copy()
for col, val in {
    "Country": country,
    "Region": region,
    "Year": year,
    "Sex": sex,
    "Category": crime
}.items():
    if val:
        filtered_df = filtered_df[filtered_df[col].isin(val)]

# ===============================
# KPI CALCULATIONS
# ===============================
total_prisoners = int(filtered_df["VALUE"].sum())
total_countries = filtered_df["Country"].nunique()
peak_year = filtered_df.groupby("Year")["VALUE"].sum().idxmax()
top_region = filtered_df.groupby("Region")["VALUE"].sum().idxmax()

st.markdown("## 🏛️ Global Prison Analytics Dashboard")
st.caption("✨ Clean Data • Smart Insights • Modern Visuals")

k1, k2, k3, k4 = st.columns(4)

def kpi(col, title, value):
    col.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

kpi(k1, "👥 Total Prisoners", f"{total_prisoners:,}")
kpi(k2, "🌍 Countries", total_countries)
kpi(k3, "📅 Peak Year", peak_year)
kpi(k4, "📌 Top Region", top_region)

# ===============================
# VISUALIZATIONS
# ===============================
st.markdown("<div class='section-title'>🌍 Global Overview</div>", unsafe_allow_html=True)

map_df = filtered_df.groupby(["Iso3_code", "Country"], as_index=False)["VALUE"].sum()
fig_map = px.choropleth(
    map_df,
    locations="Iso3_code",
    color="VALUE",
    hover_name="Country",
    color_continuous_scale="Turbo",
    template="plotly_dark"
)
st.plotly_chart(fig_map, use_container_width=True)

st.markdown("<div class='section-title'>📊 Country & Time Analysis</div>", unsafe_allow_html=True)

c1, c2 = st.columns(2)

top_countries = (
    filtered_df.groupby("Country", as_index=False)["VALUE"].sum()
    .sort_values("VALUE", ascending=False)
    .head(10)
)
fig_bar = px.bar(
    top_countries,
    x="Country",
    y="VALUE",
    color="VALUE",
    color_continuous_scale="Viridis",
    template="plotly_dark"
)

trend = filtered_df.groupby("Year", as_index=False)["VALUE"].sum()
fig_line = px.line(
    trend,
    x="Year",
    y="VALUE",
    markers=True,
    template="plotly_dark"
)

c1.plotly_chart(fig_bar, use_container_width=True)
c2.plotly_chart(fig_line, use_container_width=True)

st.markdown("<div class='section-title'>🧩 Demographics & Crime</div>", unsafe_allow_html=True)

c3, c4 = st.columns(2)

crime_region = filtered_df.groupby(["Region", "Category"], as_index=False)["VALUE"].sum()
fig_crime = px.bar(
    crime_region,
    x="Region",
    y="VALUE",
    color="Category",
    template="plotly_dark"
)

gender = filtered_df.groupby("Sex", as_index=False)["VALUE"].sum()
fig_gender = px.pie(
    gender,
    names="Sex",
    values="VALUE",
    hole=0.5,
    color_discrete_sequence=px.colors.sequential.Plasma,
    template="plotly_dark"
)

c3.plotly_chart(fig_crime, use_container_width=True)
c4.plotly_chart(fig_gender, use_container_width=True)

age = filtered_df.groupby("Age", as_index=False)["VALUE"].sum()
fig_age = px.bar(
    age,
    x="Age",
    y="VALUE",
    color="VALUE",
    color_continuous_scale="Magma",
    template="plotly_dark"
)

st.plotly_chart(fig_age, use_container_width=True)

# ===============================
# FOOTER
# ===============================
st.markdown("---")
st.markdown("💎 **Modern Analytics Dashboard | Portfolio-Ready Project**")
