import dash
from dash import html, dcc

app = dash.Dash(__name__, use_pages=True, external_stylesheets=[
    "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap"
])

app.layout = html.Div(style={'display': 'flex', 'fontFamily': '"Inter", sans-serif', 'minHeight': '100vh', 'backgroundColor': '#f1f5f9'}, children=[
    html.Div([
        html.H2("RUSTEAZE", style={'color': '#0ea5e9', 'fontWeight': '800', 'padding': '20px', 'letterSpacing': '2px', 'margin': '0'}),
        html.Div([
            dcc.Link(f"{page['name']}", href=page["relative_path"], style={
                'display': 'block', 'padding': '12px 20px', 'color': '#0f172a', 'textDecoration': 'none', 'fontWeight': '600'
            }) for page in dash.page_registry.values()
        ], style={'marginTop': '20px'})
    ], style={'width': '250px', 'backgroundColor': '#ffffff', 'borderRight': '1px solid #e2e8f0'}),
    
    html.Div([
        dash.page_container
    ], style={'flex': '1', 'overflowY': 'auto'})
])

if __name__ == '__main__':
    app.run(debug=True, port=8050)