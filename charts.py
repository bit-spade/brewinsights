import numpy as np
import plotly.graph_objects as go

from data_loader import (
    COUNTRY_DF,
    norm_abv, norm_ibu, norm_color, norm_og, norm_fg
)


def create_scatter(active, full_df):
    """
    Build a scatter plot of ABV vs IBU for all beers of the same style,
    with the currently selected beer highlighted in gold.
    """
    peers = full_df[full_df['Style'] == active['Style']]
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=peers['ABV'], y=peers['IBU'], mode='markers',
        marker=dict(color='#555', opacity=0.6, size=8),
        name='Style peers',
        customdata=peers['BeerID'].tolist(),
        hovertemplate="<b>%{text}</b><br>ABV: %{x}%<br>IBU: %{y}<extra></extra>",
        text=peers['Name']
    ))

    fig.add_trace(go.Scatter(
        x=[active['ABV']], y=[active['IBU']], mode='markers',
        marker=dict(color='#ffb300', size=16, line=dict(color='#d32f2f', width=3)),
        name='Selected',
        customdata=[active['BeerID']],
        hovertemplate="<b>%{text}</b><br>ABV: %{x}%<br>IBU: %{y}<extra></extra>",
        text=[active['Name']]
    ))

    fig.update_layout(
        title=dict(text=f"{active['Style']} Style Spread", font=dict(color='#ffb300', size=20)),
        xaxis_title="ABV (%)", yaxis_title="IBU",
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='#111',
        font=dict(color='#aaa'), clickmode='event+select',
        margin=dict(t=50, b=40, l=40, r=20)
    )
    fig.update_xaxes(showgrid=True, gridcolor='#222')
    fig.update_yaxes(showgrid=True, gridcolor='#222')
    return fig


def create_style_radar(active, full_df):
    """
    Radar chart comparing the selected beer (gold) with the average
    of its style (red) across five normalized metrics.
    """
    peers = full_df[full_df['Style'] == active['Style']]
    metrics = ['ABV', 'IBU', 'Color', 'OG', 'FG']

    def norm_row(row):
        return [
            np.clip(norm_abv(row['ABV']), 0, 100),
            np.clip(norm_ibu(row['IBU']), 0, 100),
            np.clip(norm_color(row['Color']), 0, 100),
            np.clip(norm_og(row['OG']), 0, 100),
            np.clip(norm_fg(row['FG']), 0, 100)
        ]

    selected_norm = norm_row(active)
    avg_norm = [
        np.clip(norm_abv(peers['ABV'].mean()), 0, 100),
        np.clip(norm_ibu(peers['IBU'].mean()), 0, 100),
        np.clip(norm_color(peers['Color'].mean()), 0, 100),
        np.clip(norm_og(peers['OG'].mean()), 0, 100),
        np.clip(norm_fg(peers['FG'].mean()), 0, 100)
    ]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=selected_norm, theta=metrics, fill='toself',
        name=active['Name'], line=dict(color='#ffb300', width=2)
    ))
    fig.add_trace(go.Scatterpolar(
        r=avg_norm, theta=metrics, fill='toself',
        name=f"Avg {active['Style']}", line=dict(color='#d32f2f', width=2)
    ))

    fig.update_layout(
        title=dict(
            text=f"<span style='color:#ffb300'>{active['Name']}</span>"
                 f"<span style='color:#666'> vs </span>"
                 f"<span style='color:#d32f2f'>{active['Style']} Average</span>",
            font=dict(size=20)
        ),
        polar=dict(
            radialaxis=dict(range=[0, 100], tickcolor='#aaa', gridcolor='#333', tickfont=dict(color='#aaa')),
            angularaxis=dict(tickfont=dict(color='#aaa'), gridcolor='#333'),
            bgcolor='#111'
        ),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='#111',
        font=dict(color='#fff'), showlegend=True,
        margin=dict(t=50, b=40, l=40, r=40)
    )
    return fig


def create_world_map():
    """
    Choropleth map showing the number of recipes by country.
    Uses pre-aggregated COUNTRY_DF from data_loader.
    """
    if COUNTRY_DF.empty:
        fig = go.Figure()
        fig.add_annotation(text="No country data", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='#111')
        return fig

    fig = go.Figure(data=go.Choropleth(
        locations=COUNTRY_DF['ISO3'],
        z=COUNTRY_DF['Recipe_Count'],
        text=COUNTRY_DF['Country'],
        colorscale='Viridis',
        marker_line_color='#444',
        marker_line_width=0.5,
        colorbar_title="Recipes",
        colorbar_tickfont=dict(color='white')
    ))
    fig.update_layout(
        title=dict(text="Global Beer Recipe Distribution", font=dict(color='#ffb300', size=20)),
        geo=dict(
            showframe=False, showcoastlines=True, coastlinecolor='#555',
            showland=True, landcolor='#1a1a1a',
            showocean=True, oceancolor='#0a0a0a',
            showcountries=True, countrycolor='#666',
            projection_type='natural earth', bgcolor='black'
        ),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='#111',
        font=dict(color='#fff'), margin=dict(t=50, b=40, l=40, r=20)
    )
    return fig


def create_heatmap(active, full_df):
    """
    Correlation heatmap of the numerical beer properties for the active style.
    """
    peers = full_df[full_df['Style'] == active['Style']]
    corr = peers[['ABV', 'IBU', 'Color', 'OG', 'FG']].corr()
    fig = go.Figure(data=go.Heatmap(
        z=corr.values, x=corr.columns, y=corr.columns,
        colorscale='Viridis', zmin=-1, zmax=1,
        text=corr.round(2).values, texttemplate='%{text}', textfont=dict(size=10)
    ))
    fig.update_layout(
        title=dict(text=f"{active['Style']} Correlation Matrix", font=dict(color='#ffb300', size=20)),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='#111',
        font=dict(color='#fff'),
        margin=dict(t=50, b=40, l=40, r=20)
    )
    return fig