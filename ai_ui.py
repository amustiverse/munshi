import os
import json
from dash import html
from sqlalchemy import create_engine, text

def get_ai_insight_card(page_name: str, card_style: dict = None) -> html.Div:
    """
    Queries the latest AI summary and recommendations from Aiven MySQL
    and returns a structured Dash card component.
    """
    base_style = card_style or {
        'backgroundColor': '#ffffff',
        'borderRadius': '12px',
        'padding': '24px',
        'boxShadow': '0 1px 3px rgba(0,0,0,0.1)'
    }

    engine = create_engine(os.getenv("DATABASE_URL"))
    query = text("""
        SELECT summary, recommendations, model_used, created_at
        FROM ai_insights
        WHERE page_name = :page_name
        ORDER BY created_at DESC
        LIMIT 1
    """)

    with engine.connect() as conn:
        row = conn.execute(query, {"page_name": page_name}).fetchone()

    if not row:
        return html.Div([
            html.H3("AI Operations Analyst", style={'margin': '0 0 8px 0', 'fontSize': '18px'}),
            html.P(
                "No AI insights found yet. Run generate_ai_insights.py locally to populate this section.",
                style={'color': '#64748b', 'fontSize': '14px', 'margin': '0'}
            )
        ], style={**base_style, 'maxWidth': '1100px', 'margin': '24px auto 0 auto', 'borderTop': '4px solid #8b5cf6'})

    summary, raw_recs, model_used, created_at = row

    # MySQL JSON columns may return as a string or pre-parsed list depending on the driver
    recommendations = json.loads(raw_recs) if isinstance(raw_recs, str) else raw_recs
    timestamp_str = created_at.strftime('%Y-%m-%d %H:%M UTC')

    return html.Div([
        # Header Row
        html.Div([
            html.H3(
                "AI Operations Analyst",
                style={'margin': '0', 'fontSize': '18px', 'fontWeight': '700', 'color': '#0f172a'}
            ),
            html.Span(
                f"Updated: {timestamp_str}",
                style={
                    'fontSize': '12px', 'color': '#64748b', 'backgroundColor': '#f1f5f9',
                    'padding': '4px 10px', 'borderRadius': '999px', 'fontWeight': '500'
                }
            )
        ], style={'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center', 'marginBottom': '16px'}),

        # Executive Summary
        html.Div([
            html.H4("Executive Summary", style={'margin': '0 0 6px 0', 'fontSize': '14px', 'color': '#475569', 'textTransform': 'uppercase', 'letterSpacing': '0.05em'}),
            html.P(summary, style={'margin': '0', 'fontSize': '15px', 'lineHeight': '1.6', 'color': '#1e293b'})
        ], style={'marginBottom': '20px'}),

        # Actionable Recommendations
        html.Div([
            html.H4("Actionable Recommendations", style={'margin': '0 0 10px 0', 'fontSize': '14px', 'color': '#475569', 'textTransform': 'uppercase', 'letterSpacing': '0.05em'}),
            html.Ul([
                html.Li(
                    rec,
                    style={'marginBottom': '8px', 'fontSize': '14px', 'lineHeight': '1.5', 'color': '#334155'}
                ) for rec in recommendations
            ], style={'margin': '0', 'paddingLeft': '20px'})
        ])
    ], style={**base_style, 'maxWidth': '1100px', 'margin': '24px auto 0 auto', 'borderTop': '4px solid #8b5cf6'})