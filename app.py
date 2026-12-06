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

# Columns that uniquely identify a flight in both the raw and the cleaned data
FLIGHT_KEY = ["year", "month", "day", "carrier", "flight", "origin", "sched_dep_time"]


@st.cache_resource
def load_data():
    return pd.read_parquet(f"{DATA_DIR}/flights_clean.parquet")


@st.cache_resource
def load_raw_tables():
    from nycflights13 import flights, weather, planes, airports, airlines
    return {"Flights": flights.copy(), "Weather": weather.copy(), "Planes": planes.copy(),
            "Airports": airports.copy(), "Airlines": airlines.copy()}


@st.cache_resource
def load_results(name):
    return joblib.load(f"{DATA_DIR}/{name}_results.joblib")


# How each raw table appears in the cleaned data, one row per weather hour / plane / destination
WEATHER_COLS = ["temp", "dewp", "humid", "wind_dir", "wind_speed", "precip", "pressure", "visib", "has_gust"]
PLANE_COLS = ["plane_year", "plane_type", "manufacturer", "plane_model", "engines", "seats", "plane_speed", "engine_type"]
AIRPORT_COLS = ["dest_name", "dest_lat", "dest_lon"]


@st.cache_resource
def cleaned_weather():
    weather = load_data()[["origin", "time_hour"] + WEATHER_COLS].dropna(subset=["has_gust"])
    return weather.drop_duplicates(["origin", "time_hour"])


@st.cache_resource
def cleaned_planes():
    return load_data()[["tailnum"] + PLANE_COLS].dropna(subset=["tailnum"]).drop_duplicates("tailnum")


@st.cache_resource
def cleaned_airports():
    return load_data()[["dest"] + AIRPORT_COLS].drop_duplicates("dest")


def with_status(before_keys, cleaned, on, found, missing):
    """Look up rows of a raw table in the cleaned data and label whether each was found."""
    after = before_keys.merge(cleaned, on=on, how="left", indicator=True)
    after.insert(0, "status", after.pop("_merge").map({"both": found, "left_only": missing}).astype(str))
    return after


def show_before_after(before, after, before_label, after_label):
    st.markdown(f"**Before preprocessing** ({before_label})")
    st.dataframe(before, hide_index=True)
    st.markdown(f"**After preprocessing** ({after_label})")
    st.dataframe(after, hide_index=True)


def preview_flights(raw, n_rows, seed):
    n_cancelled = int(raw["dep_time"].isna().sum())
    m1, m2, m3 = st.columns(3)
    m1.metric("Rows", f"{len(raw):,} → {len(df):,}")
    m2.metric("Columns", f"{raw.shape[1]} → {df.shape[1]}")
    m3.metric("Cancelled flights removed", f"{n_cancelled:,}")
    added = [c for c in df.columns if c not in raw.columns]
    st.caption("Columns added by preprocessing: " + ", ".join(added))

    include_cancelled = st.checkbox("Include cancelled flights", value=True)
    pool = raw if include_cancelled else raw[raw["dep_time"].notna()]
    before = pool.sample(n_rows, random_state=seed)
    after = with_status(before[FLIGHT_KEY], df, FLIGHT_KEY, "kept", "removed (cancelled)")
    show_before_after(before, after, "raw `flights` table",
                      "the same flights in `data/flights_clean.parquet`")


def preview_weather(raw, n_rows, seed):
    cleaned = cleaned_weather()
    m1, m2, m3 = st.columns(3)
    m1.metric("Weather readings", f"{len(raw):,}")
    m2.metric("Matched to flights", f"{len(cleaned):,}")
    m3.metric("Impossible wind speeds removed", f"{int((raw['wind_speed'] > 100).sum())}")
    st.caption("Joined to flights on origin airport and hour. wind_gust is replaced by a has_gust flag "
               "(1 = a gust was recorded), wind speeds over 100 mph are set to missing, and "
               "year/month/day/hour are dropped because the flights table already has them.")

    before = raw.sample(n_rows, random_state=seed)
    keys = before[["origin"]].assign(time_hour=pd.to_datetime(before["time_hour"], utc=True))
    after = with_status(keys, cleaned, ["origin", "time_hour"], "joined to flights", "no flights that hour")
    show_before_after(before, after, "raw `weather` table", "weather columns on the flights from that airport and hour")


def preview_planes(raw, n_rows, seed):
    cleaned = cleaned_planes()
    m1, m2, m3 = st.columns(3)
    m1.metric("Planes", f"{len(raw):,}")
    m2.metric("Planes on kept flights", f"{len(cleaned[cleaned['manufacturer'].notna()]):,}")
    m3.metric("Flights with no plane info", f"{int(df['manufacturer'].isna().sum()):,}")
    st.caption("Joined to flights on tailnum. Columns are renamed so they don't clash with flight columns: "
               "year → plane_year, type → plane_type, model → plane_model, speed → plane_speed, engine → engine_type.")

    before = raw.sample(n_rows, random_state=seed)
    after = with_status(before[["tailnum"]], cleaned, "tailnum", "joined to flights", "not on any kept flight")
    show_before_after(before, after, "raw `planes` table", "plane columns on the flights with that tailnum")


def preview_airports(raw, n_rows, seed):
    cleaned = cleaned_airports()
    in_table = cleaned["dest"].isin(raw["faa"])
    m1, m2, m3 = st.columns(3)
    m1.metric("Airports in table", f"{len(raw):,}")
    m2.metric("Destinations served", f"{len(cleaned)}")
    m3.metric("Added manually", f"{int((~in_table).sum())}")
    st.caption("Joined to flights on the destination airport (faa → dest, name → dest_name, lat → dest_lat, "
               "lon → dest_lon). SJU, BQN, STT and PSE are missing from the airports table, so their "
               "details were added by hand.")

    dests = cleaned.sample(min(n_rows, len(cleaned)), random_state=seed)[["dest"]]
    before = dests.merge(raw, left_on="dest", right_on="faa", how="left").drop(columns="dest")
    after = dests.merge(cleaned, on="dest", how="left")
    after.insert(0, "status", after["dest"].isin(raw["faa"]).map(
        {True: "from airports table", False: "added manually"}))
    show_before_after(before, after, "raw `airports` rows for a sample of destinations (empty = not in the table)",
                      "destination columns on the flights")


def preview_airlines(raw, n_rows, seed):
    st.metric("Airlines", f"{len(raw)}")
    st.caption("Joined to flights on carrier, with name renamed to airline so charts can show full airline names. "
               "The table is small enough to show in full.")
    after = df.groupby(["carrier", "airline"]).size().reset_index(name="flights")
    show_before_after(raw, after, "raw `airlines` table", "airline column on the flights, with flight counts")


PREVIEWS = {"Flights": preview_flights, "Weather": preview_weather, "Planes": preview_planes,
            "Airports": preview_airports, "Airlines": preview_airlines}


def data_preview():
    raw_tables = load_raw_tables()
    st.subheader("Input data before and after preprocessing")

    if "preview_seed" not in st.session_state:
        st.session_state.preview_seed = 42

    c1, c2, c3 = st.columns([2, 2, 1])
    table = c1.radio("Table", list(PREVIEWS), horizontal=True)
    n_rows = c2.slider("Number of rows", 5, 50, 10)
    if c3.button("New random sample"):
        st.session_state.preview_seed += 1

    PREVIEWS[table](raw_tables[table], n_rows, st.session_state.preview_seed)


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
    "Data preview": data_preview,
    "1. Flights by airline": lambda: chart1(airline_share(df)),
    "2. Departure vs arrival delay": lambda: chart2(**load_results("chart2")),
    "3. Destinations": lambda: chart3(destination_counts(df)),
    "4. Monthly delay by origin": lambda: chart4(monthly_delays(df)),
    "5. Average delay by airline": lambda: chart5(airline_delays(df)),
    "6. Predicting delayed flights": lambda: chart6(**load_results("chart6")),
    "7. When are delays worst?": lambda: chart7(delay_heatmap(df)),
    "8. Busiest route": lambda: chart8(*busiest_route(df)),
}

page = st.sidebar.radio("Page", list(PAGES))
if page == "Data preview":
    data_preview()
else:
    st.plotly_chart(PAGES[page](), width="stretch")
