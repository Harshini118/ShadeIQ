"""Consistent Plotly styling; all swatch marker colors come from source hex."""

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from src.config import BINS

PALETTE = ["#49312B", "#795146", "#A67860", "#C6A28A", "#E4CAB2"]


def styled(fig, title=None, height=360):
    fig.update_layout(
        title=title,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial", size=14, color="#39312C"),
        margin=dict(l=15, r=15, t=50, b=25),
        colorway=PALETTE,
        legend_title_text="",
        hoverlabel=dict(bgcolor="#FAF7F2", font_size=14),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#E4DDD4", zeroline=False)
    return fig


def swatch_grid(frame, limit=240):
    shades = (
        frame[frame.hex.notna()].sort_values(["hsl_lightness", "observation_id"]).copy()
    )
    if len(shades) > limit:
        shades = shades.iloc[np.linspace(0, len(shades) - 1, limit, dtype=int)]
    shades["column"] = [i % 24 for i in range(len(shades))]
    shades["row"] = [-(i // 24) for i in range(len(shades))]
    fig = go.Figure(
        go.Scatter(
            x=shades.column,
            y=shades.row,
            mode="markers",
            marker=dict(
                symbol="square",
                size=22,
                color=shades.hex,
                line=dict(color="#FAF7F2", width=1),
            ),
            customdata=shades[
                [
                    "brand",
                    "product",
                    "shade_label",
                    "hex",
                    "hsl_lightness",
                    "market",
                    "source_id",
                ]
            ]
            .fillna("Unknown")
            .values,
            hovertemplate="%{customdata[0]} · %{customdata[1]}<br>%{customdata[2]}<br>%{customdata[3]} · HSL L %{customdata[4]:.1f}<br>%{customdata[5]} · %{customdata[6]}<extra></extra>",
        )
    )
    fig = styled(fig, height=max(240, 80 + len(shades) // 24 * 30))
    fig.update_xaxes(visible=False, range=[-1, 24])
    fig.update_yaxes(visible=False)
    return fig


def naming_matrix(naming):
    """Zero means no category members; NaN means no annotated denominator."""
    matrix = naming.pivot(
        index="category", columns="lightness_bin", values="percent_within_bin"
    ).reindex(columns=BINS)
    for column in naming.lightness_bin.unique():
        matrix[column] = matrix[column].fillna(0)
    return matrix
