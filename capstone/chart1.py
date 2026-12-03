import plotly.express as px


def airline_share(df):
    share = df["airline"].value_counts().rename_axis("airline").reset_index(name="flights")
    return share


def chart1(share):
    fig = px.pie(share, names="airline", values="flights", title="Share of NYC departures by airline, 2013")
    fig.update_traces(textposition='inside', textinfo='percent+label', sort=False)
    return fig
