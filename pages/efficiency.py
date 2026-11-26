import dash
from dash import dcc, html
import plotly.express as px
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv
from ai_ui import get_ai_insight_card

load_dotenv()
dash.register_page(__name__, path='/efficiency', name='Machine Efficiency', tier='Advanced')

# 1. Fetch Real Database Data
def fetch_efficiency_data():
    connection_string = os.getenv("DATABASE_URL")
    engine = create_engine(connection_string)
    query = "SELECT * FROM machine_efficiency ORDER BY timestamp ASC"
    df = pd.read_sql(query, engine)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # If oee_score was omitted in the daily bulk upload, derive it dynamically
    if 'oee_score' not in df.columns or df['oee_score'].isna().all():
        def derive_oee(row):
            if row['status'] == 'Fault': return 35.0  # Massive hit to Availability
            if row['status'] == 'Idle': return 75.0   # Hit to Performance
            # Running smoothly: base it on vibration health
            return min(99.9, 100 - (row['vibration_mm_s'] * 1.5))
        df['oee_score'] = df.apply(derive_oee, axis=1)
        
    return df

# 2. UI Styles & Helpers
def create_basic_kpi_card(title, value, color):
    return html.Div([
        html.P(title, style={'margin': '0 0 10px 0', 'fontSize': '12px', 'color': '#64748b', 'textTransform': 'uppercase', 'letterSpacing': '1.5px', 'fontWeight': '600'}),
        html.H3(value, style={'margin': '0', 'fontSize': '34px', 'color': '#0f172a', 'fontWeight': '800'}),
        html.Div(style={'marginTop': '37px', 'height': '3px', 'width': '40px', 'backgroundColor': color, 'borderRadius': '2px'}) 
    ], style={
        'backgroundColor': 'rgba(255, 255, 255, 0.8)', 'backdropFilter': 'blur(12px)',             
        'borderRadius': '16px', 'padding': '24px', 'flex': '1', 'border': '1px solid #e2e8f0',
        'borderTop': '4px solid #10b981', 
        'boxShadow': '0 10px 30px -10px rgba(15, 23, 42, 0.08)'
    })

card_style = {
    'backgroundColor': 'rgba(255, 255, 255, 0.8)', 'backdropFilter': 'blur(12px)',
    'borderRadius': '16px', 'padding': '24px', 'border': '1px solid #e2e8f0',
    'boxShadow': '0 10px 30px -10px rgba(15, 23, 42, 0.08)'
}

# 3. Dynamic Layout (queries fresh data & latest AI insights on every page load)
def layout():
    df = fetch_efficiency_data()

    # Calculate 30-Day KPIs
    if not df.empty:
        latest_date = df['timestamp'].max()
        last_30_df = df[df['timestamp'] > (latest_date - pd.Timedelta(days=30))]
        
        avg_oee_30d = last_30_df['oee_score'].mean()
        faults_df = last_30_df[last_30_df['fault_code'] != 'NONE']
        total_faults_30d = len(faults_df)
        avg_temp_30d = last_30_df['motor_temp_c'].mean()
    else:
        faults_df = pd.DataFrame()
        avg_oee_30d = 0
        total_faults_30d = 0
        avg_temp_30d = 0

    # Chart A: 60-Day OEE Trend
    fig_oee = px.line(
        df, x="timestamp", y="oee_score", color="machine_id", markers=True,
        color_discrete_sequence=["#3b82f6", "#8b5cf6", "#f59e0b"]
    )
    fig_oee.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#64748b",
        xaxis=dict(showgrid=False, zeroline=False, title="", showline=False), 
        yaxis=dict(showgrid=True, gridcolor="#e2e8f0", zeroline=False, title="OEE Score (%)", showline=False, range=[0, 105]),
        margin=dict(l=0, r=0, t=20, b=0), hoverlabel=dict(bgcolor="#ffffff", font_color="#0f172a"),
        legend_title_text="", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    # Chart B: Fault Code Breakdown (Last 30 Days)
    if not faults_df.empty:
        fault_counts = faults_df['fault_code'].value_counts().reset_index()
        fault_counts.columns = ['fault_code', 'count']
        fig_faults = px.bar(
            fault_counts, x="fault_code", y="count", color="fault_code",
            color_discrete_sequence=["#ef4444", "#f43f5e", "#f97316"]
        )
    else:
        fig_faults = px.bar(title="No Faults Recorded")

    fig_faults.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#64748b",
        xaxis=dict(showgrid=False, zeroline=False, title="", showline=False), 
        yaxis=dict(showgrid=True, gridcolor="#e2e8f0", zeroline=False, title="Occurrences", showline=False),
        margin=dict(l=0, r=0, t=20, b=0), showlegend=False
    )

    return html.Div(style={'padding': '50px 20px', 'color': '#0f172a'}, children=[
        html.Div([
            html.Span("ADVANCED TIER", style={'backgroundColor': '#10b981', 'color': 'white', 'padding': '4px 12px', 'borderRadius': '12px', 'fontSize': '12px', 'fontWeight': 'bold', 'marginBottom': '10px', 'display': 'inline-block'}),
            html.H1("Machine Health & OEE", style={'margin': '0', 'fontSize': '36px', 'fontWeight': '300', 'letterSpacing': '-0.5px'}),
        ], style={'marginBottom': '40px', 'textAlign': 'center'}),
        
        html.Div([
            create_basic_kpi_card("30-Day Avg OEE", f"{avg_oee_30d:.1f}%", "#10b981" if avg_oee_30d >= 85 else "#f59e0b"),
            create_basic_kpi_card("30-Day Fault Events", f"{total_faults_30d}", "#ef4444" if total_faults_30d > 5 else "#64748b"),
            create_basic_kpi_card("Avg Motor Temp", f"{avg_temp_30d:.1f} °C", "#0ea5e9")
        ], style={'display': 'flex', 'gap': '24px', 'maxWidth': '1100px', 'margin': '0 auto 24px auto'}),
        
        html.Div([
            # Chart A: Faults Bar Chart
            html.Div([
                html.H3("Fault Codes (Last 30 Days)", style={'margin': '0 0 10px 0', 'fontSize': '16px', 'fontWeight': '600'}),
                dcc.Graph(figure=fig_faults, config={'displayModeBar': False}) 
            ], style={**card_style, 'flex': '1'}),
            
            # Chart B: OEE Trend Line Chart
            html.Div([
                html.H3("60-Day OEE Trend (%)", style={'margin': '0 0 10px 0', 'fontSize': '16px', 'fontWeight': '600'}),
                dcc.Graph(figure=fig_oee, config={'displayModeBar': False}) 
            ], style={**card_style, 'flex': '2'})
        ], style={'display': 'flex', 'gap': '24px', 'maxWidth': '1100px', 'margin': '0 auto'}),

        # AI Operations Analyst Card (read from Aiven MySQL)
        get_ai_insight_card("efficiency", card_style)
    ])