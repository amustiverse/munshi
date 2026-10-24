import dash
from dash import dcc, html
import plotly.express as px
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()
dash.register_page(__name__, path='/labor', name='Labor')

# 1. Fetch Data
def fetch_labor_data():
    connection_string = os.getenv("DATABASE_URL")
    engine = create_engine(connection_string)
    query = "SELECT date, target_headcount, actual_headcount FROM labor"
    df = pd.read_sql(query, engine)
    df['headcount_variance'] = df['target_headcount'] - df['actual_headcount']
    return df

df = fetch_labor_data()

# 2. Calculate KPI Metrics
avg_target = df['target_headcount'].mean()
avg_actual = df['actual_headcount'].mean()
attendance_rate = (df['actual_headcount'].sum() / df['target_headcount'].sum()) * 100 if df['target_headcount'].sum() > 0 else 0

# 3. Create Line Chart
fig_line = px.line(
    df, x="date", y=["target_headcount", "actual_headcount"], markers=True,
    color_discrete_sequence=["#94a3b8", "#0ea5e9"] # Muted slate for target, vibrant blue for actual
)
fig_line.update_traces(line_width=3, marker=dict(size=6, line=dict(width=2, color="#ffffff")))
fig_line.update_layout(
    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#64748b",
    xaxis=dict(showgrid=False, zeroline=False, title="Date", showline=False), 
    yaxis=dict(showgrid=True, gridcolor="#e2e8f0", zeroline=False, title="Headcount", showline=False),
    margin=dict(l=0, r=0, t=20, b=0), hoverlabel=dict(bgcolor="#ffffff", font_color="#0f172a", bordercolor="#e2e8f0", font_size=13, font_family="Inter"),
    legend_title_text="", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)
# Clean up legend labels
newnames = {'target_headcount': 'Target', 'actual_headcount': 'Actual'}
fig_line.for_each_trace(lambda t: t.update(name=newnames[t.name], legendgroup=newnames[t.name], hovertemplate=t.hovertemplate.replace(t.name, newnames[t.name])))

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
        html.H1("Labor & Attendance", style={'margin': '0', 'fontSize': '36px', 'fontWeight': '300', 'letterSpacing': '-0.5px'}),
    ], style={'marginBottom': '50px', 'textAlign': 'center'}),
    
    html.Div([
        create_kpi_card("Avg Target", f"{avg_target:.0f}", "#94a3b8"),
        create_kpi_card("Avg Actual", f"{avg_actual:.0f}", "#0ea5e9"),
        create_kpi_card("Attendance Rate", f"{attendance_rate:.1f}%", "#f59e0b" if attendance_rate < 95 else "#10b981")
    ], style={'display': 'flex', 'gap': '24px', 'maxWidth': '1100px', 'margin': '0 auto 24px auto'}),
    
    html.Div([
        html.Div([
            html.H3("Headcount Tracking Over Time", style={'margin': '0 0 10px 0', 'fontSize': '16px', 'fontWeight': '600', 'color': '#0f172a'}),
            html.P("Compare daily target staffing against actual employee attendance.", style={'margin': '0 0 20px 0', 'fontSize': '12px', 'color': '#64748b'}),
            dcc.Graph(figure=fig_line, config={'displayModeBar': False}) 
        ], style=card_style)
    ], style={'maxWidth': '1100px', 'margin': '0 auto'})
])