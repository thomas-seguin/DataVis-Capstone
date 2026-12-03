"""NYC Flights 2013 dashboard.

Run with:  streamlit run app.py

The chart functions in capstone/ are written by the notebook's %%writefile cells.
Run the notebook once first: it saves the cleaned data and the model results to data/.
"""
import joblib
import pandas as pd
import streamlit as st

from capstone.config import DATA_DIR
from capstone.chart1 import airline_share, chart1
from capstone.chart2 import chart2
from capstone.chart3 import destination_counts, chart3
from capstone.chart4 import monthly_delays, chart4
from capstone.chart5 import airline_delays, chart5
from capstone.chart6 import chart6
from capstone.chart7 import delay_heatmap, chart7
from capstone.chart8 import busiest_route, chart8

st.set_page_config(page_title="NYC Flights 2013", layout="wide")


@st.cache_data
def load_data():
    return pd.read_parquet(f"{DATA_DIR}/flights_clean.parquet")


@st.cache_resource
def load_results(name):
    return joblib.load(f"{DATA_DIR}/{name}_results.joblib")


try:
    df = load_data()
except FileNotFoundError:
    st.error("No cleaned data found. Run 6151_Data_Visualization_Capstone.ipynb once to create data/.")
    st.stop()

st.title("NYC Flights 2013")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Flights (not cancelled)", f"{len(df):,}")
c2.metric("Airlines", df["airline"].nunique())
c3.metric("Destinations", df["dest"].nunique())
c4.metric("Avg departure delay", f"{df['dep_delay_capped'].mean():.1f} min")

PAGES = {
    "1. Flights by airline": lambda: chart1(airline_share(df)),
    "2. Departure vs arrival delay": lambda: chart2(**load_results("chart2")),
    "3. Destinations": lambda: chart3(destination_counts(df)),
    "4. Monthly delay by origin": lambda: chart4(monthly_delays(df)),
    "5. Average delay by airline": lambda: chart5(airline_delays(df)),
    "6. Predicting delayed flights": lambda: chart6(**load_results("chart6")),
    "7. When are delays worst?": lambda: chart7(delay_heatmap(df)),
    "8. Busiest route": lambda: chart8(*busiest_route(df)),
}

page = st.sidebar.radio("Chart", list(PAGES))
st.plotly_chart(PAGES[page](), width="stretch")
