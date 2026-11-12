import dash
from dash import html, dcc

# Initialize the Dash app with multi-page support
app = dash.Dash(__name__, use_pages=True, suppress_callback_exceptions=True)
server = app.server  

# 1. Layout Styles
SIDEBAR_STYLE = {
    "position": "fixed",
    "top": 0,
    "left": 0,
    "bottom": 0,
    "width": "260px",
    "padding": "40px 20px",
    "backgroundColor": "#0f172a", # Dark slate sidebar
    "color": "#f8fafc",
    "overflowY": "auto",
    "boxShadow": "4px 0 15px rgba(0,0,0,0.1)",
    "zIndex": "100"
}

CONTENT_STYLE = {
    "marginLeft": "300px",
    "padding": "0px",
    "backgroundColor": "#f1f5f9", # Light gray background for contrast
    "minHeight": "100vh"
}

def create_nav_link(page):
    return dcc.Link(
        page['name'], 
        href=page['relative_path'], 
        style={
            'display': 'block', 'padding': '12px 16px', 'marginBottom': '8px',
            'color': '#cbd5e1', 'textDecoration': 'none', 'borderRadius': '8px',
            'backgroundColor': 'rgba(255, 255, 255, 0.05)',
            'fontSize': '14px', 'fontWeight': '500'
        }
    )

# 2. Main App Layout
def serve_layout():
    # Dynamically group pages based on the 'tier' property
    # If a page doesn't have a tier defined (like your older pages), it defaults to 'Basic'
    basic_pages = [page for page in dash.page_registry.values() if page.get('tier', 'Basic') == 'Basic']
    advanced_pages = [page for page in dash.page_registry.values() if page.get('tier') == 'Advanced']

    return html.Div([
        # SIDEBAR
        html.Div(style=SIDEBAR_STYLE, children=[
            html.Div([
                html.H2("Rusteaze OS", style={'margin': '0', 'fontSize': '24px', 'fontWeight': '800', 'color': '#ffffff', 'letterSpacing': '0.5px'}),
                html.P("FACTORY COMMAND", style={'margin': '5px 0 40px 0', 'fontSize': '10px', 'color': '#64748b', 'letterSpacing': '2px'})
            ]),
            
            # BASIC TIER SECTION
            html.Div([
                html.P("BASIC TIER", style={'fontSize': '11px', 'color': '#64748b', 'textTransform': 'uppercase', 'letterSpacing': '1.5px', 'fontWeight': '700', 'marginBottom': '16px'}),
                html.Div([create_nav_link(page) for page in basic_pages])
            ], style={'marginBottom': '40px'}),
            
            # ADVANCED TIER SECTION
            html.Div([
                html.P("ADVANCED TIER", style={'fontSize': '11px', 'color': '#10b981', 'textTransform': 'uppercase', 'letterSpacing': '1.5px', 'fontWeight': '700', 'marginBottom': '16px'}),
                html.Div([create_nav_link(page) for page in advanced_pages])
            ])
        ]),

        # MAIN CONTENT CONTAINER
        html.Div(style=CONTENT_STYLE, children=[
            dash.page_container
        ])
    ])

# Assign the layout function
app.layout = serve_layout

if __name__ == '__main__':
    # Running on port 8050
    app.run(debug=True, port=8050)