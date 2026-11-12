import dash
from dash import dcc, html
import plotly.express as px
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()
dash.register_page(__name__, path='/packaging', name='Packaging')

# 1. Fetch Data
def fetch_packaging_data():
    connection_string = os.getenv("DATABASE_URL")
    engine = create_engine(connection_string)
    # Using your exact database columns
    query = "SELECT date, good_cans_produced, scrapped_cans FROM packaging"
    df = pd.read_sql(query, engine)
    df['total_units'] = df['good_cans_produced'] + df['scrapped_cans']
    return df

df = fetch_packaging_data()

# 2. Calculate KPI Metrics
total_good = df['good_cans_produced'].sum()
total_scrapped = df['scrapped_cans'].sum()
total_packaged = total_good + total_scrapped
defect_rate = (total_scrapped / total_packaged) * 100 if total_packaged > 0 else 0

# 3. Create Stacked Bar Chart
fig_bar = px.bar(
    df, x="date", y=["good_cans_produced", "scrapped_cans"], 
    color_discrete_sequence=["#10b981", "#ef4444"] # Emerald for good, Red for defects
)
fig_bar.update_layout(
    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#64748b",
    xaxis=dict(showgrid=False, zeroline=False, title="Date", showline=False), 
    yaxis=dict(showgrid=True, gridcolor="#e2e8f0", zeroline=False, title="Cans Produced", showline=False),
    margin=dict(l=0, r=0, t=20, b=0), hoverlabel=dict(bgcolor="#ffffff", font_color="#0f172a", bordercolor="#e2e8f0", font_size=13, font_family="Inter"),
    legend_title_text="", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    barmode="stack"
)
# Clean up legend labels
newnames = {'good_cans_produced': 'Good Cans', 'scrapped_cans': 'Scrapped Cans'}
fig_bar.for_each_trace(lambda t: t.update(name=newnames[t.name], legendgroup=newnames[t.name], hovertemplate=t.hovertemplate.replace(t.name, newnames[t.name])))

# 4. Light Mode UI Styles
def create_kpi_card(title, value, color):
    return html.Div([
        html.P(title, style={'margin': '0 0 10px 0', 'fontSize': '12px', 'color': '#64748b', 'textTransform': 'uppercase', 'letterSpacing': '1.5px', 'fontWeight': '600'}),
        html.H3(value, style={'margin': '0', 'fontSize': '34px', 'color': '#0f172a', 'fontWeight': '800'}),
        html.Div(style={'marginTop': '16px', 'height': '3px', 'width': '40px', 'backgroundColor': color, 'borderRadius': '2px', 'boxShadow': f'0 2px 6px {color}80'}) 
    ], style={
        'backgroundColor': 'rgba(255, 255, 255, 0.8)', 'backdropFilter': 'blur(12px)',             
        'borderRadius': '16px', 'padding': '24px', 'flex': '1', 'border': '1px solid #e2e8f0', 
        'boxShadow': '0 10px 30px -10px rgba(15, 23, 42, 0.08)'
    })

card_style = {
    'backgroundColor': 'rgba(255, 255, 255, 0.8)', 'backdropFilter': 'blur(12px)',
    'borderRadius': '16px', 'padding': '24px', 'border': '1px solid #e2e8f0',
    'boxShadow': '0 10px 30px -10px rgba(15, 23, 42, 0.08)'
}

# 5. Define Layout
layout = html.Div(style={'padding': '50px 20px', 'color': '#0f172a'}, children=[
    html.Div([
        html.H1("Packaging Lines", style={'margin': '0', 'fontSize': '36px', 'fontWeight': '300', 'letterSpacing': '-0.5px'}),
    ], style={'marginBottom': '50px', 'textAlign': 'center'}),
    
    html.Div([
        create_kpi_card("Total Packaged", f"{total_packaged:,.0f}", "#0ea5e9"),
        create_kpi_card("Scrapped Cans", f"{total_scrapped:,.0f}", "#ef4444"),
        create_kpi_card("Defect Rate", f"{defect_rate:.2f}%", "#10b981" if defect_rate < 2 else "#f59e0b")
    ], style={'display': 'flex', 'gap': '24px', 'maxWidth': '1100px', 'margin': '0 auto 24px auto'}),
    
    html.Div([
        html.Div([
            html.H3("Daily Packaging Output vs Defects", style={'margin': '0 0 10px 0', 'fontSize': '16px', 'fontWeight': '600', 'color': '#0f172a'}),
            html.P("Monitor daily throughput and packaging quality issues.", style={'margin': '0 0 20px 0', 'fontSize': '12px', 'color': '#64748b'}),
            dcc.Graph(figure=fig_bar, config={'displayModeBar': False}) 
        ], style=card_style)
    ], style={'maxWidth': '1100px', 'margin': '0 auto'})
])