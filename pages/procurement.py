import dash
from dash import dcc, html
import plotly.express as px
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()
dash.register_page(__name__, path='/procurement', name='Procurement')

# 1. Fetch Data
def fetch_procurement_data():
    connection_string = os.getenv("DATABASE_URL")
    engine = create_engine(connection_string)
    query = "SELECT order_id, vendor_name, expected_delivery_date, actual_delivery_date, qa_status FROM procurement"
    df = pd.read_sql(query, engine)
    
    # Ensure dates are proper datetime objects
    df['expected_delivery_date'] = pd.to_datetime(df['expected_delivery_date'])
    df['actual_delivery_date'] = pd.to_datetime(df['actual_delivery_date'])
    
    # Determine delivery status
    def check_status(row):
        if pd.isna(row['actual_delivery_date']):
            return 'Pending'
        elif row['actual_delivery_date'] <= row['expected_delivery_date']:
            return 'On Time'
        else:
            return 'Late'
            
    df['delivery_status'] = df.apply(check_status, axis=1)
    return df

df = fetch_procurement_data()

# 2. Calculate KPI Metrics
total_orders = len(df)

# Calculate On-Time Rate (excluding pending orders)
completed_orders = df[df['delivery_status'] != 'Pending']
if len(completed_orders) > 0:
    on_time_rate = (len(completed_orders[completed_orders['delivery_status'] == 'On Time']) / len(completed_orders)) * 100
else:
    on_time_rate = 0

# Calculate QA Pass Rate (Assuming your column uses 'Pass' or similar. Adjust if it uses 'Approved', etc.)
qa_passed = len(df[df['qa_status'].astype(str).str.contains('Pass|Approved', case=False, na=False)])
qa_rate = (qa_passed / total_orders) * 100 if total_orders > 0 else 0

# 3. Create Horizontal Bar Chart (Vendor Performance)
vendor_df = df.groupby(['vendor_name', 'delivery_status']).size().reset_index(name='order_count')

fig_bar = px.bar(
    vendor_df, y="vendor_name", x="order_count", color="delivery_status", orientation='h',
    color_discrete_map={"On Time": "#10b981", "Late": "#ef4444", "Pending": "#cbd5e1"}
)
fig_bar.update_layout(
    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#64748b",
    xaxis=dict(showgrid=True, gridcolor="#e2e8f0", zeroline=False, title="Number of Orders", showline=False), 
    yaxis=dict(showgrid=False, zeroline=False, title="", showline=False),
    margin=dict(l=0, r=0, t=20, b=0), hoverlabel=dict(bgcolor="#ffffff", font_color="#0f172a", bordercolor="#e2e8f0", font_size=13, font_family="Inter"),
    legend_title_text="", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)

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
        html.H1("Procurement & Vendors", style={'margin': '0', 'fontSize': '36px', 'fontWeight': '300', 'letterSpacing': '-0.5px'}),
    ], style={'marginBottom': '50px', 'textAlign': 'center'}),
    
    html.Div([
        create_kpi_card("Total Orders", f"{total_orders:,}", "#0ea5e9"),
        create_kpi_card("On-Time Rate", f"{on_time_rate:.1f}%", "#10b981" if on_time_rate >= 90 else "#f59e0b"),
        create_kpi_card("QA Pass Rate", f"{qa_rate:.1f}%", "#8b5cf6")
    ], style={'display': 'flex', 'gap': '24px', 'maxWidth': '1100px', 'margin': '0 auto 24px auto'}),
    
    html.Div([
        html.Div([
            html.H3("Vendor Delivery Performance", style={'margin': '0 0 10px 0', 'fontSize': '16px', 'fontWeight': '600', 'color': '#0f172a'}),
            html.P("Track which vendors are delivering on time versus causing delays.", style={'margin': '0 0 20px 0', 'fontSize': '12px', 'color': '#64748b'}),
            dcc.Graph(figure=fig_bar, config={'displayModeBar': False}) 
        ], style=card_style)
    ], style={'maxWidth': '1100px', 'margin': '0 auto'})
])