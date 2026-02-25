import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def regime_overlay(xs_vol: pd.Series, avg_corr: pd.Series) -> go.Figure:
    """
    Dual y-axis chart: XS Vol (left, blue) and Avg Pairwise Correlation (right, red dashed).
    """
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Scatter(
            x=xs_vol.index,
            y=xs_vol.values,
            mode="lines",
            name="XS Vol",
            line=dict(color="#1f77b4", width=2),
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=avg_corr.index,
            y=avg_corr.values,
            mode="lines",
            name="Avg Pairwise Correlation",
            line=dict(color="#e74c3c", width=2, dash="dash"),
        ),
        secondary_y=True,
    )

    fig.update_layout(
        title="Regime Overlay: XS Vol vs Average Pairwise Correlation",
        template="plotly_dark",
        height=400,
        margin=dict(l=60, r=60, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )

    fig.update_yaxes(title_text="XS Vol", secondary_y=False)
    fig.update_yaxes(title_text="Avg Pairwise Correlation", secondary_y=True)
    fig.update_xaxes(title_text="Date")

    return fig
