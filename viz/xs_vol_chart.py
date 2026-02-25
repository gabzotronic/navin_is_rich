import pandas as pd
import plotly.graph_objects as go


def xs_vol_chart(xs_vol: pd.Series, percentile: float) -> go.Figure:
    """
    Line chart of XS vol series with percentile bands and current value annotation.
    """
    current_val = xs_vol.iloc[-1]
    p25 = xs_vol.quantile(0.25)
    p75 = xs_vol.quantile(0.75)

    fig = go.Figure()

    # 25th-75th percentile shaded band
    fig.add_trace(go.Scatter(
        x=xs_vol.index,
        y=[p75] * len(xs_vol),
        mode="lines",
        line=dict(width=0),
        showlegend=False,
        hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=xs_vol.index,
        y=[p25] * len(xs_vol),
        mode="lines",
        line=dict(width=0),
        fill="tonexty",
        fillcolor="rgba(70, 130, 180, 0.15)",
        name="25th–75th Percentile",
        hoverinfo="skip",
    ))

    # Main XS vol line
    fig.add_trace(go.Scatter(
        x=xs_vol.index,
        y=xs_vol.values,
        mode="lines",
        name="XS Vol",
        line=dict(color="#1f3a5f", width=2),
    ))

    # Horizontal dashed line at current value
    fig.add_hline(
        y=current_val,
        line_dash="dash",
        line_color="#e74c3c",
        annotation_text=f"Current: {current_val:.4f} ({percentile:.0f}th %ile)",
        annotation_position="top left",
        annotation_font_color="#e74c3c",
    )

    fig.update_layout(
        title="Cross-Sectional Volatility Over Time",
        xaxis_title="Date",
        yaxis_title="XS Vol (Std Dev of Returns)",
        template="plotly_dark",
        height=400,
        margin=dict(l=60, r=30, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )

    return fig
