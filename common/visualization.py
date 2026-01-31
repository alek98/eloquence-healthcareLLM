
import pandas as pd
import plotly.graph_objects as go
import seaborn as sns

def plot_radar_chart(
        df: pd.DataFrame, 
        metrics: list[str], 
        title: str = "LLM Experiment Metrics",
        palette='husl'
    ):
    """Plots a radar chart from a DataFrame containing experiment results."""
    palette = sns.color_palette(palette, len(df)).as_hex()
    fig = go.Figure()

    # Loop over each row and add a trace for each experiment
    for idx, row in df.iterrows():
        fig.add_trace(go.Scatterpolar(
            r=[row[m] for m in metrics],
            theta=metrics,
            fill='toself',
            name=row['experiment_name'],
            marker=dict(color=palette[idx])
        ))

    # Update layout for better visualization
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True)),
        showlegend=True,
        title=title
    )

    return fig


def plot_vertical_bar_chart(
        df: pd.DataFrame, 
        metrics: list[str], 
        title: str = "LLM Experiment Metrics",
        palette='husl'
    ):
    """Plots a vertical bar chart with Seaborn color palette."""
    palette = sns.color_palette(palette, len(df)).as_hex()
    fig = go.Figure()

    # Loop over each row and create bars for each experiment
    for idx, row in df.iterrows():
        fig.add_trace(go.Bar(
            y=metrics,
            x=[row[m] for m in metrics],
            name=row['experiment_name'],
            orientation='h',
            marker=dict(color=palette[idx])
        ))

    # Update layout for clarity
    fig.update_layout(
        barmode='group',
        showlegend=True,
        legend={'traceorder': 'reversed'}, # for horizontal plot
        title=title,
        yaxis_title="Metrics",
        xaxis_title="Scores",
    )

    return fig

import plotly.graph_objects as go
import plotly.io as pio
import io
from PIL import Image
from IPython.display import display

def plotly_fig_to_image(fig: go.Figure, show: bool = False, width: int = 1000, height: int = 400) -> Image.Image:
    """
    Converts a Plotly figure to a static PIL Image in memory.
    
    Args:
        fig (go.Figure): The Plotly figure to convert.
        show (bool): Whether to display the image using PIL.
        width (int): Width of the output image in pixels.
        height (int): Height of the output image in pixels.
    
    Returns:
        PIL.Image.Image: The resulting image.
    """
    img_bytes = pio.to_image(fig, format='png', width=width, height=height, scale=2)
    img = Image.open(io.BytesIO(img_bytes))
    
    if show:
        display(img)
    
    return img
