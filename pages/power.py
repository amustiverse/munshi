import dash
from dash import dcc, html
import plotly.express as px
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv
from ai_ui import get_ai_insight_card

load_dotenv()
dash.register_page(__name__, path='/power', name='Power & Energy', tier='Advanced')

# 1. Fetch Real Database Data
def fetch_power_data():
    connection_string = os.getenv("DATABASE_URL")
    engine = create_engine(connection_string)
    query = "SELECT * FROM power_consumption ORDER BY timestamp ASC"
    df = pd.read_sql(query, engine)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

# 2. UI Styles & Helpers
def create_trend_kpi_card(title, value, change_pct, color):
    # Green is good if power drops, Red if it rises
    trend_color = "#10b981" if change_pct <= 0 else "#ef4444"
    trend_arrow = "▼" if change_pct <= 0 else "▲"
    trend_text = f"{trend_arrow} {abs(change_pct):.1f}% vs previous 30 days"
    
    return html.Div([
        html.P(title, style={'margin': '0 0 10px 0', 'fontSize': '12px', 'color': '#64748b', 'textTransform': 'uppercase', 'letterSpacing': '1.5px', 'fontWeight': '600'}),
        html.H3(value, style={'margin': '0 0 8px 0', 'fontSize': '34px', 'color': '#0f172a', 'fontWeight': '800'}),
        html.Div(trend_text, style={'fontSize': '13px', 'color': trend_color, 'fontWeight': '600'}),
        html.Div(style={'marginTop': '16px', 'height': '3px', 'width': '40px', 'backgroundColor': color, 'borderRadius': '2px'}) 
    ], style={
        'backgroundColor': 'rgba(255, 255, 255, 0.8)', 'backdropFilter': 'blur(12px)',             
        'borderRadius': '16px', 'padding': '24px', 'flex': '1', 'border': '1px solid #e2e8f0',
        'borderTop': '4px solid #10b981', 
        'boxShadow': '0 10px 30px -10px rgba(15, 23, 42, 0.08)'
    })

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
    df = fetch_power_data()

    if not df.empty:
        # Assuming 24-hour operation: Daily kWh = Avg kW * 24 hours
        df['energy_kwh'] = df['active_power_kw'] * 24
        
        latest_date = df['timestamp'].max()
        cutoff_30_days = latest_date - pd.Timedelta(days=30)
        cutoff_60_days = latest_date - pd.Timedelta(days=60)
        
        current_month_df = df[df['timestamp'] > cutoff_30_days]
        prev_month_df = df[(df['timestamp'] <= cutoff_30_days) & (df['timestamp'] > cutoff_60_days)]
        
        current_month_units = current_month_df['energy_kwh'].sum()
        prev_month_units = prev_month_df['energy_kwh'].sum()
        
        if prev_month_units > 0:
            mom_change = ((current_month_units - prev_month_units) / prev_month_units) * 100
        else:
            mom_change = 0
            
        latest_pf = df[df['timestamp'] == latest_date]['power_factor'].mean()
        df_machine_monthly = current_month_df.groupby('machine_id')['energy_kwh'].sum().reset_index()
    else:
        current_month_units = 0
        prev_month_units = 0
        mom_change = 0
        latest_pf = 0
        df_machine_monthly = pd.DataFrame(columns=['machine_id', 'energy_kwh'])

    # Chart A: Daily Energy Trend (60 days)
    fig_trend = px.area(
        df, x="timestamp", y="energy_kwh", color="machine_id",
        color_discrete_sequence=["#3b82f6", "#8b5cf6", "#f59e0b"]
    )
    fig_trend.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#64748b",
        xaxis=dict(showgrid=False, zeroline=False, title="", showline=False), 
        yaxis=dict(showgrid=True, gridcolor="#e2e8f0", zeroline=False, title="Daily Units (kWh)", showline=False),
        margin=dict(l=0, r=0, t=20, b=0), hoverlabel=dict(bgcolor="#ffffff", font_color="#0f172a"),
        legend_title_text="", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    # Chart B: Current Month Consumption by Machine
    fig_bar = px.bar(
        df_machine_monthly, x="machine_id", y="energy_kwh", color="machine_id",
        color_discrete_sequence=["#3b82f6", "#8b5cf6", "#f59e0b"]
    )
    fig_bar.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#64748b",
        xaxis=dict(showgrid=False, zeroline=False, title="", showline=False), 
        yaxis=dict(showgrid=True, gridcolor="#e2e8f0", zeroline=False, title="Units (kWh)", showline=False),
        margin=dict(l=0, r=0, t=20, b=0), showlegend=False
    )

    return html.Div(style={'padding': '50px 20px', 'color': '#0f172a'}, children=[
        html.Div([
            html.Span("ADVANCED TIER", style={'backgroundColor': '#10b981', 'color': 'white', 'padding': '4px 12px', 'borderRadius': '12px', 'fontSize': '12px', 'fontWeight': 'bold', 'marginBottom': '10px', 'display': 'inline-block'}),
            html.H1("Energy Consumption Analytics", style={'margin': '0', 'fontSize': '36px', 'fontWeight': '300', 'letterSpacing': '-0.5px'}),
        ], style={'marginBottom': '40px', 'textAlign': 'center'}),
        
        html.Div([
            create_basic_kpi_card("Previous 30 Days (kWh)", f"{prev_month_units:,.0f}", "#64748b"),
            create_trend_kpi_card("Last 30 Days (kWh)", f"{current_month_units:,.0f}", mom_change, "#0ea5e9"),
            create_basic_kpi_card("Avg Power Factor", f"{latest_pf:.3f}", "#10b981" if latest_pf >= 0.95 else "#f59e0b")
        ], style={'display': 'flex', 'gap': '24px', 'maxWidth': '1100px', 'margin': '0 auto 24px auto'}),
        
        html.Div([
            # Chart A: Current month units consumed by machine
            html.Div([
                html.H3("Last 30 Days by Machine", style={'margin': '0 0 10px 0', 'fontSize': '16px', 'fontWeight': '600'}),
                dcc.Graph(figure=fig_bar, config={'displayModeBar': False}) 
            ], style={**card_style, 'flex': '1'}),
            
            # Chart B: 60-Day daily power trend
            html.Div([
                html.H3("60-Day Energy Trend (kWh)", style={'margin': '0 0 10px 0', 'fontSize': '16px', 'fontWeight': '600'}),
                dcc.Graph(figure=fig_trend, config={'displayModeBar': False}) 
            ], style={**card_style, 'flex': '2'})
        ], style={'display': 'flex', 'gap': '24px', 'maxWidth': '1100px', 'margin': '0 auto'}),

        # AI Operations Analyst Card (read from Aiven MySQL)
        get_ai_insight_card("power", card_style)
    ])