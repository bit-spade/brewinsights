import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, State, no_update

from data_loader import df, srm_to_hex
from charts import create_scatter, create_style_radar, create_world_map, create_heatmap


def register_callbacks(app):
    """Attach all callbacks to the given Dash app instance."""

    # ---- Tab switching ----
    @app.callback(
        [Output('explorer-workspace', 'style'),
         Output('info-workspace', 'style')],
        Input('tabs', 'value')
    )
    def toggle_tab_views(active_tab):
        """Show / hide the Explorer and Info views when the user clicks the tabs."""
        if active_tab == 'explorer_tab':
            return (
                {'display': 'flex', 'flexDirection': 'row', 'gap': '15px', 'padding': '15px'},
                {'display': 'none'}
            )
        return (
            {'display': 'none'},
            {'display': 'block', 'padding': '30px', 'color': '#fff'}
        )

    # ---- Search bar filters the table ----
    @app.callback(
        [Output('beer-table', 'data', allow_duplicate=True),
         Output('beer-table', 'page_current', allow_duplicate=True)],
        Input('search-input', 'value'),
        prevent_initial_call=True
    )
    def filter_table_data(search_value):
        """Filter the table to rows where name or style contains the search text."""
        if not search_value:
            return df.to_dict('records'), 0
        mask = (df['Name'].str.contains(search_value, case=False, na=False) |
                df['Style'].str.contains(search_value, case=False, na=False))
        return df[mask].to_dict('records'), 0

    # ---- Style dropdown picks the first beer of that style ----
    @app.callback(
        [Output('search-input', 'value', allow_duplicate=True),
         Output('beer-table', 'selected_rows', allow_duplicate=True),
         Output('beer-table', 'page_current', allow_duplicate=True)],
        Input('style-dropdown', 'value'),
        State('beer-table', 'data'),
        prevent_initial_call=True
    )
    def select_style(style_name, current_table_data):
        """When a style is chosen, find the first matching row and select it."""
        if not style_name or not current_table_data:
            return no_update, no_update, no_update
        for idx, row in enumerate(current_table_data):
            if row['Style'] == style_name:
                page = idx // 6
                within = idx % 6
                return style_name, [within], page
        return style_name, no_update, no_update

    # ---- Scatter-plot dot click selects the right table row ----
    @app.callback(
        [Output('beer-table', 'selected_rows', allow_duplicate=True),
         Output('beer-table', 'page_current', allow_duplicate=True)],
        Input('main-plot', 'clickData'),
        State('beer-table', 'derived_virtual_data'),
        prevent_initial_call=True
    )
    def handle_plot_click(clickData, virtual_data):
        """When the user clicks a scatter dot, highlight the matching table row."""
        if not clickData or not virtual_data:
            return no_update, no_update
        point = clickData['points'][0]
        if 'customdata' not in point:
            return no_update, no_update
        target_id = point['customdata']
        if isinstance(target_id, list):
            target_id = target_id[0]
        for idx, row in enumerate(virtual_data):
            if str(row['BeerID']) == str(target_id):
                return [idx], idx // 6
        return no_update, no_update

    # ---- Main dashboard update (glass, gauges, chart, recipe card) ----
    @app.callback(
        [Output('beer-liquid', 'style'), Output('abv-gauge', 'figure'),
         Output('ibu-gauge', 'figure'), Output('color-gauge', 'figure'),
         Output('fg-gauge', 'figure'), Output('main-plot', 'figure'),
         Output('beer-details', 'children')],
        [Input('beer-table', 'derived_virtual_selected_rows'),
         Input('beer-table', 'derived_viewport_data'),
         Input('viz-tabs', 'value')],
        State('beer-table', 'derived_virtual_data')
    )
    def update_dashboard(virtual_selected_rows, viewport_data, viz_tab, virtual_data):
        """
        Central callback: updates the beer glass colour, gauges,
        main chart, and recipe details card.
        """
        if not viewport_data or not virtual_data:
            return (no_update,) * 7

        # Pick the active row
        if virtual_selected_rows and len(virtual_selected_rows) > 0:
            global_idx = virtual_selected_rows[0]
            active = virtual_data[global_idx] if global_idx < len(virtual_data) else viewport_data[0]
        else:
            active = viewport_data[0]

        liquid_color = srm_to_hex(active['Color'])

        # Build gauge figures
        def gauge(label, val, maxv, color):
            fig = go.Figure(go.Indicator(
                mode="gauge+number", value=val,
                title=dict(text=label, font=dict(color='#fff', size=14)),
                gauge=dict(axis=dict(range=[0, maxv], tickcolor='#fff'),
                           bar=dict(color=color), bgcolor='#333')
            ))
            fig.update_layout(margin=dict(t=30, b=10, l=20, r=20),
                              paper_bgcolor='rgba(0,0,0,0)',
                              font=dict(color='#fff'))
            return fig

        abv_fig   = gauge("ABV %", active['ABV'], 15, '#ffb300')
        ibu_fig   = gauge("IBU",   active['IBU'], 120, '#d32f2f')
        color_fig = gauge("SRM",   active['Color'], 40, liquid_color)
        fg_fig    = gauge("FG",    active['FG'], 1.1, '#388e3c')

        # Choose chart
        plot_df = pd.DataFrame(virtual_data)
        chart_map = {
            'scatter': lambda: create_scatter(active, plot_df),
            'radar':   lambda: create_style_radar(active, plot_df),
            'map':     lambda: create_world_map(),
            'heatmap': lambda: create_heatmap(active, plot_df),
        }
        main_fig = chart_map.get(viz_tab, chart_map['scatter'])()

        # Recipe details in European units
        mash_l_kg       = active.get('MashThickness', 0) * 2.086
        primary_temp_c  = (active.get('PrimaryTemp', 0) - 32) * 5 / 9
        priming_g_l     = active.get('PrimingAmount', 0) * 7.489

        from dash import html
        details_children = [
            html.H4("Recipe Details",
                    style={'color': '#ffb300', 'marginTop': 0, 'fontSize': '2em', 'marginBottom': '8px'}),
            html.Div([html.Span("Brew Method: ", style={'fontWeight': 'bold'}),
                      html.Span(f"{active.get('BrewMethod', 'Unknown')}")], style={'marginBottom': '6px'}),
            html.Div([html.Span("Boil Time: ", style={'fontWeight': 'bold'}),
                      html.Span(f"{active.get('BoilTime', 0)} min")], style={'marginBottom': '6px'}),
            html.Div([html.Span("Mash Thickness: ", style={'fontWeight': 'bold'}),
                      html.Span(f"{mash_l_kg:.2f} L/kg")], style={'marginBottom': '6px'}),
            html.Div([html.Span("Pitch Rate: ", style={'fontWeight': 'bold'}),
                      html.Span(f"{active.get('PitchRate', 0):.2f} M cells/mL/°P")], style={'marginBottom': '6px'}),
            html.Div([html.Span("Primary Temp: ", style={'fontWeight': 'bold'}),
                      html.Span(f"{primary_temp_c:.1f} °C")], style={'marginBottom': '6px'}),
            html.Div([html.Span("Priming: ", style={'fontWeight': 'bold'}),
                      html.Span(f"{active.get('PrimingMethod', 'None')} ({priming_g_l:.2f} g/L)")]),
        ]

        liquid_style = {
            'background': f"linear-gradient(to right, rgba(0,0,0,0.3) 0%, {liquid_color} 25%, "
                          f"{liquid_color} 75%, rgba(0,0,0,0.4) 100%)",
            'height': '265px',
            'boxShadow': 'inset 0 -20px 30px rgba(0,0,0,0.2)'
        }

        return liquid_style, abv_fig, ibu_fig, color_fig, fg_fig, main_fig, details_children