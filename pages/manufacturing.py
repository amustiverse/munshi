import dash
from dash import dcc, html, Input, Output, callback
import plotly.express as px
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()
dash.register_page(__name__, path='/', name='Manufacturing')

def fetch_manufacturing_data():
    connection_string = os.getenv("DATABASE_URL")
    engine = create_engine(connection_string)
    query = "SELECT date, batch_id, raw_materials_input_l, bulk_liquid_output_l, qc_status FROM manufacturing"
    df = pd.read_sql(query, engine)
    df['yield_loss_l'] = df['raw_materials_input_l'] - df['bulk_liquid_output_l']
    return df

df = fetch_manufacturing_data()

total_input = df['raw_materials_input_l'].sum()
total_output = df['bulk_liquid_output_l'].sum()
total_loss = df['yield_loss_l'].sum()
loss_rate = (total_loss / total_input) * 100 if total_input > 0 else 0

fig_donut = px.pie(df, names="qc_status", hole=0.75, color="qc_status", 
                   color_discrete_map={"Pass": "#10b981", "Rework": "#f59e0b", "Drain": "#ef4444"})
fig_donut.update_traces(hovertemplate="<b>%{label}</b>: %{value} Batches<extra></extra>", textinfo='none') 
fig_donut.update_layout(
    title="QC Breakdown", title_font=dict(size=16, color="#0f172a", family="Inter"),
    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#64748b",
    margin=dict(l=0, r=0, t=50, b=0), showlegend=True, 
    legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
)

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

layout = html.Div(style={'padding': '50px 20px', 'color': '#0f172a'}, children=[
    html.Div([
        html.H1("Manufacturing Hub", style={'margin': '0', 'fontSize': '36px', 'fontWeight': '300', 'letterSpacing': '-0.5px'}),
    ], style={'marginBottom': '50px', 'textAlign': 'center'}),
    
    html.Div([
        create_kpi_card("Total Output", f"{total_output:,.0f} L", "#10b981"),
        create_kpi_card("Yield Loss", f"{total_loss:,.0f} L", "#ef4444"),
        create_kpi_card("Scrap Rate", f"{loss_rate:.2f}%", "#f59e0b")
    ], style={'display': 'flex', 'gap': '24px', 'maxWidth': '1100px', 'margin': '0 auto 24px auto'}),
    
    html.Div([
        html.Div([
            html.Div([
                html.H3("Daily Yield Loss Trend", style={'margin': '0 0 10px 0', 'fontSize': '16px', 'fontWeight': '600', 'color': '#0f172a'}),
                html.P("Filter by selecting a QC status on the right.", id='chart-subtitle', style={'margin': '0', 'fontSize': '12px', 'color': '#64748b'})
            ], style={'marginBottom': '10px'}),
            dcc.Graph(id='area-chart', config={'displayModeBar': False}) 
        ], style={**card_style, 'flex': '2'}),
        
        html.Div([
            dcc.Graph(id='donut-chart', figure=fig_donut, config={'displayModeBar': False}) 
        ], style={**card_style, 'flex': '1', 'display': 'flex', 'flexDirection': 'column', 'justifyContent': 'center'})
    ], style={'display': 'flex', 'gap': '24px', 'maxWidth': '1100px', 'margin': '0 auto'}),
    
    html.Div([
        html.Button('Reset Filters', id='reset-button', n_clicks=0, style={
            'backgroundColor': 'transparent', 'color': '#64748b', 'border': '1px solid #cbd5e1', 
            'padding': '8px 24px', 'borderRadius': '20px', 'cursor': 'pointer', 
            'fontWeight': '600', 'fontSize': '12px', 'marginTop': '24px', 'transition': '0.3s'
        })
    ], style={'maxWidth': '1100px', 'margin': '0 auto', 'textAlign': 'right'})
])

@callback(
    [Output('area-chart', 'figure'), Output('chart-subtitle', 'children')],
    [Input('donut-chart', 'clickData'), Input('reset-button', 'n_clicks')]
)
def update_area_chart(clickData, reset_clicks):
    ctx = dash.callback_context
    filtered_df = df.copy()
    subtitle_text = "Filter by selecting a QC status on the right."

    if ctx.triggered and 'reset-button' not in ctx.triggered[0]['prop_id'] and clickData:
        status_clicked = clickData['points'][0]['label']
        filtered_df = filtered_df[filtered_df['qc_status'] == status_clicked]
        subtitle_text = f"Currently showing only batches marked as: {status_clicked}"

    fig = px.area(filtered_df, x="date", y="yield_loss_l", text="batch_id", markers=True)
    fig.update_traces(
        line_color="#0ea5e9", line_width=3, fillcolor="rgba(14, 165, 233, 0.1)",
        marker=dict(size=6, color="#ffffff", line=dict(width=2, color="#0ea5e9")), 
        textposition="top center", hovertemplate="<b>%{text}</b><br>%{x}<br>%{y} L<extra></extra>"
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#64748b",
        xaxis=dict(showgrid=False, zeroline=False, title="", showline=False), 
        yaxis=dict(showgrid=True, gridcolor="#e2e8f0", zeroline=False, title="", showline=False),
        margin=dict(l=0, r=0, t=20, b=0), hoverlabel=dict(bgcolor="#ffffff", font_color="#0f172a", bordercolor="#e2e8f0", font_size=13, font_family="Inter")
    )
    return fig, subtitle_text