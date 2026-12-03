import plotly.express as px


def airline_delays(df):
    airline_delay = (df.groupby("airline")[["dep_delay_capped", "arr_delay_capped"]].mean().round(2)
                     .rename(columns={"dep_delay_capped": "Departure delay", "arr_delay_capped": "Arrival delay"})
                     .sort_values("Departure delay").reset_index())
    return airline_delay


def chart5(airline_delay):
    airline_long = airline_delay.melt(id_vars="airline", var_name="type", value_name="avg_delay")

    fig = px.bar(airline_long, x="avg_delay", y="airline", color="type", orientation="h", barmode="group",
                 labels={"avg_delay": "Average delay (min)", "airline": "", "type": ""},
                 title="Average departure and arrival delay by airline")
    fig.update_layout(height=700, yaxis=dict(categoryorder="array", categoryarray=airline_delay["airline"][::-1]))
    return fig
