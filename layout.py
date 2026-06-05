from dash import html, dcc, dash_table

from data_loader import df, COUNTRY_DF


def create_layout():
    """Return the full Dash component tree for the app."""
    return html.Div(style={
        'fontFamily': 'Segoe UI, sans-serif',
        'backgroundColor': '#1a1a1a',
        'color': '#fff',
        'minHeight': '100vh'
    }, children=[

        # ---------- Custom CSS ----------
        dcc.Markdown("""
        <style>
            .Select-control {
                background-color: #1a1a1a !important;
                border: 1px solid #ffb300 !important;
            }
            .Select-value-label { color: #fff !important; }
            .Select-placeholder { color: #aaa !important; }
            .Select-arrow { border-color: #ffb300 transparent transparent !important; }
            .Select-menu-outer {
                background-color: #1a1a1a !important;
                border: 1px solid #ffb300 !important;
            }
            .Select-option {
                background-color: #1a1a1a !important;
                color: #ccc !important;
            }
            .Select-option.is-focused {
                background-color: #ffb300 !important;
                color: #000 !important;
            }
            .Select-menu-outer::-webkit-scrollbar { width: 8px; }
            .Select-menu-outer::-webkit-scrollbar-track { background: #111; }
            .Select-menu-outer::-webkit-scrollbar-thumb {
                background: #444;
                border-radius: 4px;
            }
        </style>
        """, dangerously_allow_html=True),

        # ---------- HEADER WITH TABS ----------
        html.Div([
            html.Div([
                html.Span("🍺", style={'fontSize': '28px', 'marginRight': '10px'}),
                html.H1("BrewInsights Platform",
                        style={'color': '#fff', 'margin': '0', 'fontSize': '24px', 'display': 'inline-block'})
            ], style={'display': 'flex', 'alignItems': 'center'}),

            html.Div([
                dcc.Tabs(id='tabs', value='explorer_tab', children=[
                    dcc.Tab(label='Explorer View', value='explorer_tab',
                            style={'backgroundColor': '#2a2a2a', 'color': '#aaa', 'padding': '8px 18px',
                                   'borderRadius': '6px 0 0 6px', 'fontSize': '13px', 'border': 'none',
                                   'width': '160px', 'textAlign': 'center'},
                            selected_style={'backgroundColor': '#ffb300', 'color': '#000', 'fontWeight': 'bold',
                                            'padding': '8px 18px', 'borderRadius': '6px 0 0 6px', 'border': 'none',
                                            'width': '160px', 'textAlign': 'center'}),
                    dcc.Tab(label='Info', value='info_tab',
                            style={'backgroundColor': '#2a2a2a', 'color': '#aaa', 'padding': '8px 18px',
                                   'borderRadius': '0 6px 6px 0', 'fontSize': '13px', 'border': 'none',
                                   'width': '100px', 'textAlign': 'center'},
                            selected_style={'backgroundColor': '#ffb300', 'color': '#000', 'fontWeight': 'bold',
                                            'padding': '8px 18px', 'borderRadius': '0 6px 6px 0', 'border': 'none',
                                            'width': '100px', 'textAlign': 'center'})
                ])
            ], style={'marginLeft': 'auto'})
        ], style={'background': '#111', 'padding': '12px 25px', 'display': 'flex',
                  'alignItems': 'center', 'justifyContent': 'space-between',
                  'borderBottom': '3px solid #ffb300'}),

        # ---------- MAIN AREA ----------
        html.Div(id='main-viewport', children=[

            # ---------- EXPLORER WORKSPACE ----------
            html.Div(id='explorer-workspace',
                     style={'display': 'flex', 'flexDirection': 'row', 'gap': '15px', 'padding': '15px'},
                     children=[

                # ------ LEFT SIDE ------
                html.Div(style={'flex': '1', 'display': 'flex', 'flexDirection': 'column'}, children=[

                    # Beer glass
                    html.Div([
                        html.Div(style={'position': 'relative', 'width': '240px', 'margin': '25px auto'}, children=[
                            html.Div(style={'position': 'absolute', 'right': '-35px', 'top': '60px', 'width': '50px',
                                            'height': '150px', 'border': '12px solid #eee', 'borderLeft': 'none',
                                            'borderRadius': '0 50px 50px 0', 'zIndex': '1'}),
                            html.Div(id='beer-glass',
                                     style={'width': '220px', 'height': '340px',
                                            'border': '8px solid rgba(255,255,255,0.8)', 'borderTop': 'none',
                                            'borderRadius': '0 0 40px 40px', 'position': 'relative',
                                            'overflow': 'hidden', 'boxShadow': '0 15px 30px rgba(0,0,0,0.7)',
                                            'backgroundColor': '#222', 'zIndex': '2'},
                                     children=[
                                         html.Div(style={'position': 'absolute', 'bottom': '0', 'left': '0',
                                                          'right': '0', 'height': '25px',
                                                          'background': 'rgba(255,255,255,0.15)', 'zIndex': '5'}),
                                         html.Div(id='beer-foam',
                                                  style={'height': '55px',
                                                         'background': 'linear-gradient(to bottom, #ffffff 0%, #f4f4f4 80%, #e0e0e0 100%)',
                                                         'boxShadow': '0 4px 6px rgba(0,0,0,0.15)',
                                                         'position': 'relative', 'zIndex': '4'}),
                                         html.Div(id='beer-liquid',
                                                  style={'height': '260px', 'transition': 'all 0.6s ease-in-out',
                                                         'position': 'relative', 'zIndex': '3'},
                                                  children=[
                                                      html.Div(style={
                                                          'position': 'absolute', 'top': '0', 'left': '20%',
                                                          'width': '25%', 'height': '100%',
                                                          'background': 'linear-gradient(to right, rgba(255,255,255,0.25) 0%, rgba(255,255,255,0) 100%)',
                                                          'transform': 'skewX(-10deg)', 'pointerEvents': 'none'
                                                      })
                                                  ])
                                     ])
                        ])
                    ], style={'background': '#222', 'padding': '20px', 'borderRadius': '8px',
                              'textAlign': 'center', 'flex': '1', 'display': 'flex',
                              'alignItems': 'center', 'justifyContent': 'center'}),

                    # Recipe detail card
                    html.Div(id='beer-details', style={
                        'background': '#222', 'color': '#fff', 'padding': '15px', 'borderRadius': '8px',
                        'marginTop': '15px', 'fontSize': '14px', 'lineHeight': '1.8'
                    }, children=[
                        html.H4("Recipe Details", style={'color': '#ffb300', 'marginTop': 0}),
                        html.P("Select a beer to see its recipe details."),
                    ]),

                    # Gauges row
                    html.Div([
                        dcc.Graph(id='abv-gauge', style={'width': '25%', 'height': '160px'}),
                        dcc.Graph(id='ibu-gauge', style={'width': '25%', 'height': '160px'}),
                        dcc.Graph(id='color-gauge', style={'width': '25%', 'height': '160px'}),
                        dcc.Graph(id='fg-gauge', style={'width': '25%', 'height': '160px'})
                    ], style={'background': '#222', 'padding': '10px', 'borderRadius': '8px',
                              'marginTop': '15px', 'display': 'flex', 'flexDirection': 'row',
                              'justifyContent': 'space-between'})
                ]),

                # ------ RIGHT SIDE ------
                html.Div(style={'flex': '1', 'display': 'flex', 'flexDirection': 'column'}, children=[

                    # Style selector + search + table
                    html.Div([
                        html.Div([
                            html.Label("Select Beer Style:",
                                       style={'color': '#ffb300', 'marginRight': '10px', 'fontSize': '18px'}),
                            dcc.Dropdown(
                                id='style-dropdown',
                                options=[{'label': s, 'value': s} for s in sorted(df['Style'].unique())],
                                value=df.iloc[0]['Style'],
                                clearable=False,
                                style={'backgroundColor': "#000000", 'color': '#000',
                                       'border': '1px solid #ffb300', 'borderRadius': '4px', 'width': '250px'},
                                optionHeight=35
                            )
                        ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '15px'}),

                        dcc.Input(id='search-input', type='text',
                                  placeholder='Search beer name or style...',
                                  style={'width': '100%', 'padding': '12px 15px', 'marginBottom': '10px',
                                         'borderRadius': '4px', 'border': '1px solid #444',
                                         'backgroundColor': '#333', 'color': '#fff',
                                         'fontSize': '15px', 'height': '48px'}),

                        dash_table.DataTable(
                            id='beer-table',
                            columns=[{'name': c, 'id': c} for c in ['Name', 'Style', 'ABV', 'IBU']],
                            data=df.to_dict('records'),
                            row_selectable='single',
                            selected_rows=[0],
                            page_current=0,
                            page_size=6,
                            style_table={'overflowX': 'auto'},
                            style_header={'backgroundColor': '#111', 'color': '#ffb300', 'fontWeight': 'bold'},
                            style_cell={'backgroundColor': '#222', 'color': '#fff', 'padding': '8px',
                                        'border': '1px solid #333'},
                            style_data_conditional=[{
                                'if': {'state': 'selected'},
                                'backgroundColor': '#ffb300',
                                'color': '#000'
                            }]
                        )
                    ], style={'background': '#222', 'padding': '15px', 'borderRadius': '8px',
                              'marginBottom': '15px'}),

                    # Chart type tabs
                    html.Div([
                        dcc.Tabs(id='viz-tabs', value='scatter', children=[
                            dcc.Tab(label='Style Spread', value='scatter',
                                    style={'backgroundColor': '#2a2a2a', 'color': '#aaa', 'padding': '8px 18px',
                                           'borderRadius': '6px 0 0 6px', 'fontSize': '15px', 'border': 'none'},
                                    selected_style={'backgroundColor': '#ffb300', 'color': '#000', 'fontWeight': 'bold',
                                                    'padding': '8px 18px', 'borderRadius': '6px 0 0 6px',
                                                    'border': 'none'}),
                            dcc.Tab(label='Beer Fingerprint', value='radar',
                                    style={'backgroundColor': '#2a2a2a', 'color': '#aaa', 'padding': '8px 18px',
                                           'fontSize': '15px', 'border': 'none'},
                                    selected_style={'backgroundColor': '#ffb300', 'color': '#000', 'fontWeight': 'bold',
                                                    'padding': '8px 18px', 'border': 'none'}),
                            dcc.Tab(label='Brew Map', value='map',
                                    style={'backgroundColor': '#2a2a2a', 'color': '#aaa', 'padding': '8px 18px',
                                           'fontSize': '15px', 'border': 'none'},
                                    selected_style={'backgroundColor': '#ffb300', 'color': '#000', 'fontWeight': 'bold',
                                                    'padding': '8px 18px', 'border': 'none'}),
                            dcc.Tab(label='Trait Ties', value='heatmap',
                                    style={'backgroundColor': '#2a2a2a', 'color': '#aaa', 'padding': '8px 18px',
                                           'borderRadius': '0 6px 6px 0', 'fontSize': '15px', 'border': 'none'},
                                    selected_style={'backgroundColor': '#ffb300', 'color': '#000', 'fontWeight': 'bold',
                                                    'padding': '8px 18px', 'borderRadius': '0 6px 6px 0',
                                                    'border': 'none'}),
                        ], style={'marginBottom': '10px'})
                    ], style={'padding': '0 10px'}),

                    # Main chart
                    html.Div([
                        dcc.Graph(id='main-plot', style={'height': '380px'})
                    ], style={'background': '#222', 'padding': '10px', 'borderRadius': '8px', 'flex': '1'})
                ])
            ]),

            # ---------- INFO WORKSPACE ----------
            html.Div(id='info-workspace', style={'display': 'none'}, children=[
                html.Div([
                    html.H2("Beer Properties Guide",
                            style={'color': '#ffb300', 'marginBottom': '25px', 'fontSize': '28px'}),

                    # Metric cards
                    html.Div([
                        _metric_card("ABV", "Alcohol By Volume", "0 – 15 %"),
                        _metric_card("IBU", "International Bitterness Units", "0 – 120"),
                        _metric_card("SRM", "Standard Reference Method", "0 – 40"),
                        _metric_card("OG", "Original Gravity", "1.000 – 1.150"),
                        _metric_card("FG", "Final Gravity", "1.000 – 1.100"),
                    ], style={'display': 'flex', 'gap': '10px', 'marginBottom': '30px', 'flexWrap': 'wrap'}),

                    html.Hr(style={'borderColor': '#ffb300', 'margin': '30px 0'}),

                    # How to use
                    html.Div([
                        html.H3("How to Use", style={'color': '#ffb300', 'marginTop': '0'}),
                        html.P("Use the dropdown to filter by style, the search box to find a beer, "
                               "and click any row or scatter dot to see its full recipe details.")
                    ], style={'background': '#2a2a2a', 'padding': '20px', 'borderRadius': '8px',
                              'border': '1px solid #444', 'marginBottom': '20px'}),

                    # Chart explanations
                    html.Div([
                        html.H3("Understanding the Charts",
                                style={'color': '#ffb300', 'marginTop': '0', 'marginBottom': '15px'}),
                        _chart_explanation(
                            "Style Spread",
                            "Each dot is a beer of the selected style. The horizontal axis shows alcohol content (ABV), "
                            "the vertical axis shows bitterness (IBU). The big gold dot is your chosen beer. "
                            "Use this to see where a recipe sits compared to its style peers – "
                            "whether it's stronger, milder, hoppier, or more balanced than the rest."
                        ),
                        _chart_explanation(
                            "Beer Fingerprint",
                            "This chart overlays your beer (gold) on top of the style average (red) across five key "
                            "properties: ABV, IBU, Color, Original Gravity, and Final Gravity. The farther the gold "
                            "shape reaches outward, the more that attribute exceeds the style norm. Perfect for "
                            "spotting unique character at a glance."
                        ),
                        _chart_explanation(
                            "Brew Map",
                            f"The map shows where the beer recipes in our dataset come from, based on their style. "
                            f"Currently {len(COUNTRY_DF)} countries are represented. Darker countries have more recipes. "
                            "Styles without a clear geographic origin are excluded, so this is a rough but lively "
                            "snapshot of brewing traditions around the globe."
                        ),
                        _chart_explanation(
                            "Trait Ties",
                            "This matrix shows how strongly the numerical attributes (ABV, IBU, Color, OG, FG) "
                            "correlate within the chosen style. A value close to 1 means two properties tend to rise "
                            "together (e.g., stronger beers may also be darker); a value near -1 means they move in "
                            "opposite directions. Use it to understand the hidden relationships inside the style."
                        ),
                    ], style={'background': '#2a2a2a', 'padding': '20px', 'borderRadius': '8px',
                              'border': '1px solid #444', 'marginBottom': '20px'}),

                    # Learn more
                    html.Div([
                        html.H3("Learn More", style={'color': '#ffb300', 'marginTop': '0'}),
                        html.P("If you'd like to explore beer styles a little deeper, these resources are a wonderful "
                               "place to start", style={'fontSize': '14px', 'marginBottom': '10px'}),
                        _link_button("How did ancient civilizations brew beer? (YouTube)",
                                     "https://www.youtube.com/watch?v=D98UJl6Ea6o"),
                        _link_button("BJCP 2021 Style Guidelines (PDF)",
                                     "https://www.bjcp.org/download/2021_Guidelines_Beer.pdf"),
                        _link_button("BJCP Official Website", "https://www.bjcp.org"),
                        html.P([
                            "Data sourced from: ",
                            html.A("Beer Recipes Dataset on Kaggle",
                                   href="https://www.kaggle.com/datasets/jtrofe/beer-recipes",
                                   target="_blank", style={'color': '#ffb300'})
                        ], style={'fontSize': '13px', 'color': '#aaa', 'marginTop': '20px'})
                    ], style={'background': '#2a2a2a', 'padding': '20px', 'borderRadius': '8px',
                              'border': '1px solid #444'})

                ], style={'maxWidth': '860px', 'margin': 'auto', 'padding': '40px 30px',
                          'lineHeight': '1.6', 'color': '#fff'})
            ])
        ])
    ])


# ---------- Private helper components ----------

def _metric_card(title, subtitle, range_text):
    return html.Div([
        html.Strong(title, style={'fontSize': '18px'}),
        html.Br(),
        html.Span(subtitle, style={'fontSize': '14px', 'color': '#ccc'}),
        html.Br(),
        html.Span(range_text, style={'fontSize': '15px', 'fontWeight': '500'})
    ], style={'background': '#2a2a2a', 'padding': '16px', 'borderRadius': '8px',
              'textAlign': 'center', 'flex': '1', 'border': '1px solid #ffb300'})


def _chart_explanation(title, description):
    return html.Div([
        html.Strong(title, style={'fontSize': '16px', 'color': '#fff'}),
        html.P(description, style={'margin': '6px 0 0 0', 'fontSize': '14px'})
    ], style={'marginBottom': '18px'})


def _link_button(label, href):
    return html.A(label, href=href, target="_blank",
                  style={'color': '#ffb300', 'textDecoration': 'none', 'fontWeight': 'bold',
                         'fontSize': '16px', 'border': '1px solid #ffb300', 'padding': '8px 16px',
                         'borderRadius': '6px', 'display': 'block', 'marginBottom': '10px'})