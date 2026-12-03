import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def chart2(test, y_test, y_pred, r2, rmse, mae):
    sample = test.sample(5000, random_state=42).index
    pos = test.index.get_indexer(sample)

    fig = make_subplots(rows=1, cols=2, subplot_titles=(
        "Departure delay vs arrival delay",
        "Predicted vs actual arrival delay (linear regression)"))

    fig.add_trace(go.Scattergl(x=test.loc[sample, "dep_delay"], y=test.loc[sample, "arr_delay"],
                               mode="markers", marker=dict(size=4, opacity=0.3), name="Flights"), row=1, col=1)
    x_line = np.linspace(test["dep_delay"].min(), test["dep_delay"].max(), 50)
    y_line = np.polyval(np.polyfit(test["dep_delay"], test["arr_delay"], 1), x_line)
    fig.add_trace(go.Scatter(x=x_line, y=y_line, mode="lines", name="Linear fit",
                             line=dict(color="red")), row=1, col=1)

    fig.add_trace(go.Scattergl(x=y_test.iloc[pos], y=y_pred[pos], mode="markers",
                               marker=dict(size=4, opacity=0.3), name="Predictions"), row=1, col=2)
    lims = [y_test.min(), y_test.max()]
    fig.add_trace(go.Scatter(x=lims, y=lims, mode="lines", name="Perfect prediction",
                             line=dict(color="black", dash="dash")), row=1, col=2)

    fig.add_annotation(text=f"R² = {r2:.3f}<br>RMSE = {rmse:.1f} min<br>MAE = {mae:.1f} min",
                       xref="x2 domain", yref="y2 domain", x=0.02, y=0.98, showarrow=False, align="left",
                       bgcolor="white", bordercolor="grey")
    fig.update_xaxes(title_text="Departure delay (min)", row=1, col=1)
    fig.update_yaxes(title_text="Arrival delay (min)", row=1, col=1)
    fig.update_xaxes(title_text="Actual arrival delay (min)", row=1, col=2)
    fig.update_yaxes(title_text="Predicted arrival delay (min)", row=1, col=2)
    fig.update_layout(title="Chart 2: How departure delay drives arrival delay", height=500)
    return fig
