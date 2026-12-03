import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.metrics import confusion_matrix


def chart6(y_test6, y_hat, importance, auc, prec, rec, f1):
    cm = confusion_matrix(y_test6, y_hat, normalize="true")
    labels = ["On time", "Delayed"]

    fig = make_subplots(rows=1, cols=2, subplot_titles=("Confusion matrix (row-normalised)", "Feature importance (permutation, drop in AUC)"))

    fig.add_trace(go.Heatmap(z=cm, x=labels, y=labels, text=np.round(cm, 2), texttemplate="%{text}",
                             colorscale="Blues", showscale=False), row=1, col=1)

    fig.add_trace(go.Bar(x=importance["importance"], y=importance["feature"], orientation="h", name="Importance"), row=1, col=2)

    fig.add_annotation(text=f"AUC = {auc:.3f} | Precision = {prec:.2f} | Recall = {rec:.2f} | F1 = {f1:.2f}",
                       xref="x domain", yref="paper", x=0.5, y=-0.3, showarrow=False, align="center")

    fig.update_xaxes(title_text="Predicted", row=1, col=1)
    fig.update_yaxes(title_text="Actual", autorange="reversed", row=1, col=1)
    fig.update_xaxes(title_text="Drop in AUC", row=1, col=2)
    fig.update_layout(title="Chart 6: Predicting flights delayed by more than 15 minutes (Random Forest)",
                      height=550, showlegend=False, margin=dict(b=120))
    return fig
