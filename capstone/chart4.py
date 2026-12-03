import plotly.express as px


def monthly_delays(df):
    monthly = (df.groupby(["origin", "month"])["dep_delay_capped"].mean().reset_index(name="avg_dep_delay"))
    return monthly


def chart4(monthly):
    fig = px.line(monthly, x="month", y="avg_dep_delay", color="origin", markers=True,
                  labels={"month": "Month", "avg_dep_delay": "Average departure delay (min)", "origin": "Origin"},
                  title="Average monthly departure delay by origin airport")
    fig.update_xaxes(tickmode="array", tickvals=list(range(1, 13)),
                     ticktext=["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    fig.update_layout(height=500)
    return fig
