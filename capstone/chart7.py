import plotly.express as px


def delay_heatmap(df):
    heat = df.pivot_table(index="hour", columns="month", values="dep_delay_capped", aggfunc="mean").round(1)
    return heat


def chart7(heat):
    fig = px.imshow(heat, x=["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], y=heat.index,
                    color_continuous_scale="YlOrRd", aspect="auto", text_auto=".0f",
                    labels=dict(x="Month", y="Scheduled hour of day", color="Avg delay (min)"),
                    title="Average departure delay by scheduled hour and month, 2013")
    fig.update_yaxes(dtick=1)
    fig.update_layout(height=650)
    return fig
