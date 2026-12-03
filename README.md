# NYC Flights 2013 – Data Visualization Capstone

Analysis and interactive dashboard of all 336,776 flights that departed New York City
(JFK, LGA, EWR) in 2013, using the [nycflights13](https://pypi.org/project/nycflights13/) dataset.

## Project layout

```
6151_Data_Visualization_Capstone.ipynb   main notebook: preprocessing, models and charts
capstone/                                files written by the notebook's %%writefile cells
  config.py      local paths (data/ and models/)
  chart1.py ... chart8.py   one module per chart, each with a function that returns a Plotly figure
app.py           Streamlit dashboard (imports capstone/)
requirements.txt
```

`data/` and `models/` are created when the notebook runs and aren't tracked by git.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`setuptools<81` is pinned because the nycflights13 package still uses `pkg_resources`, which newer setuptools removed.

## Running

1. Run the notebook top to bottom. It writes the `capstone/` files and saves the cleaned data
   (`data/flights_clean.parquet`), the trained models (`models/`) and the chart 2 / chart 6 results (`data/`).
2. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

Set `RETRAIN = True` in the notebook to retrain and overwrite the saved models.

## Editing the code

The files in `capstone/` are generated from the notebook. To change a chart, edit its
`%%writefile` cell in the notebook and **re-run that cell**, then commit both the notebook and the updated file.

## Charts

1. Share of flights by airline (pie)
2. Departure vs arrival delay with a linear regression model
3. Destinations map (bubble size = number of flights)
4. Monthly departure delay by origin airport
5. Average departure and arrival delay by airline
6. Predicting flights delayed more than 15 minutes (random forest)
7. Heatmap of delay by scheduled hour and month
8. Busiest route and its most punctual airline
