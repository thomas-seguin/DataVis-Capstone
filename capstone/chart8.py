import plotly.graph_objects as go
from plotly.subplots import make_subplots


def busiest_route(df):
    route_counts = df.groupby(["origin", "dest"]).size().reset_index(name="flights").sort_values("flights", ascending=False)
    top = route_counts.iloc[0]
    route_name = f"{top['origin']} → {top['dest']}"

    route_df = df[(df["origin"] == top["origin"]) & (df["dest"] == top["dest"])].dropna(subset=["arr_delay"])
    route_df = route_df.assign(on_time=route_df["arr_delay"] <= 15)

    ontime = (route_df.groupby("airline").agg(flights=("on_time", "size"), on_time_rate=("on_time", "mean")).reset_index()
              .sort_values("on_time_rate", ascending=False))
    ontime["on_time_rate"] = (ontime["on_time_rate"] * 100).round(1)

    best = ontime.iloc[0]
    return top, route_name, ontime, best


def chart8(top, route_name, ontime, best):
    colours = ["gold" if a == best["airline"] else "lightsteelblue" for a in ontime["airline"]]

    fig = make_subplots(rows=2, cols=2, row_heights=[0.35, 0.65],
                        specs=[[{"type": "indicator"}, {"type": "indicator"}], [{"type": "xy", "colspan": 2}, None]])

    fig.add_trace(go.Indicator(mode="number", value=top["flights"],
                               title={"text": f"Busiest route<br><b>{route_name}</b> (flights)"},
                               number={"valueformat": ","}), row=1, col=1)
    fig.add_trace(go.Indicator(mode="number", value=best["on_time_rate"],
                               title={"text": f"Best on-time rate<br><b>{best['airline']}</b>"},
                               number={"suffix": "%"}), row=1, col=2)

    fig.add_trace(go.Bar(x=ontime["on_time_rate"], y=ontime["airline"], orientation="h", marker_color=colours,
                         text=ontime["on_time_rate"].astype(str) + "%", textposition="outside", showlegend=False), row=2, col=1)

    fig.update_xaxes(title_text="On-time arrival rate (%)", range=[0, 100], row=2, col=1)
    fig.update_yaxes(autorange="reversed", row=2, col=1)
    fig.update_layout(title=f"Busiest route and its most punctual airline", height=600)
    return fig
