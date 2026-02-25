import numpy as np
import pandas as pd
import plotly.graph_objects as go


def heatmap(corr_matrix: pd.DataFrame, window_label: str) -> go.Figure:
    """
    Correlation heatmap with annotated values.
    """
    labels = corr_matrix.columns.tolist()
    z = corr_matrix.values

    # Build text annotations rounded to 2dp
    text = np.round(z, 2).astype(str)

    # Build custom hover text
    hover = []
    for i, row_label in enumerate(labels):
        row_hover = []
        for j, col_label in enumerate(labels):
            row_hover.append(
                f"{row_label} vs {col_label}<br>"
                f"Correlation: {z[i][j]:.2f}<br>"
                f"Window: {window_label}"
            )
        hover.append(row_hover)

    fig = go.Figure(data=go.Heatmap(
        z=z,
        x=labels,
        y=labels,
        colorscale="RdBu_r",
        zmin=-1,
        zmax=1,
        text=text,
        texttemplate="%{text}",
        textfont=dict(size=9),
        hovertext=hover,
        hoverinfo="text",
        colorbar=dict(title="Corr"),
    ))

    fig.update_layout(
        title=f"Pairwise Correlation Matrix ({window_label} Rolling Window)",
        template="plotly_dark",
        height=600,
        margin=dict(l=100, r=30, t=50, b=100),
        xaxis=dict(tickangle=-45),
    )

    return fig
