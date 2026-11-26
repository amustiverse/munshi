import os
import json
import pandas as pd
import ollama
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))
MODEL_NAME = "gemma4:e4b"

class PageInsight(BaseModel):
    summary: str = Field(
        description="2-3 concise sentences summarizing performance and anomalies."
    )
    recommendations: list[str] = Field(
        description="Exactly 3 short, specific, actionable recommendations for the factory manager."
    )

def generate_structured_insight(page_title: str, metrics: dict) -> PageInsight:
    prompt = f"""
    You are an industrial operations analyst for the Rusteaze Factory OS dashboard.
    Analyze these pre-calculated metrics for the '{page_title}' page:
    {json.dumps(metrics, indent=2)}

    Base your summary and 3 recommendations strictly on these numbers. Do not invent data.
    """
    response = ollama.chat(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        format=PageInsight.model_json_schema(),
        options={
            "num_ctx": 4096,
            "temperature": 0
        }
    )
    return PageInsight.model_validate_json(response.message.content)

def save_insight(page_name: str, insight: PageInsight):
    query = text("""
        INSERT INTO ai_insights (page_name, summary, recommendations, model_used)
        VALUES (:page_name, :summary, :recommendations, :model_used);
    """)
    with engine.begin() as conn:
        conn.execute(query, {
            "page_name": page_name,
            "summary": insight.summary,
            "recommendations": json.dumps(insight.recommendations),
            "model_used": MODEL_NAME
        })

# --- 1. Power & Energy Metrics ---
df_power = pd.read_sql("SELECT * FROM power_consumption", engine)
df_power["timestamp"] = pd.to_datetime(df_power["timestamp"])
df_power["energy_kwh"] = df_power["active_power_kw"] * 24

latest_p = df_power["timestamp"].max()
curr_30 = df_power[df_power["timestamp"] > (latest_p - pd.Timedelta(days=30))]
prev_30 = df_power[
    (df_power["timestamp"] <= (latest_p - pd.Timedelta(days=30))) &
    (df_power["timestamp"] > (latest_p - pd.Timedelta(days=60)))
]

curr_kwh = curr_30["energy_kwh"].sum()
prev_kwh = prev_30["energy_kwh"].sum()
mom_pct = ((curr_kwh - prev_kwh) / prev_kwh * 100) if prev_kwh > 0 else 0

power_metrics = {
    "last_30_days_kwh": round(curr_kwh, 1),
    "previous_30_days_kwh": round(prev_kwh, 1),
    "mom_change_pct": round(mom_pct, 2),
    "latest_avg_power_factor": round(
        df_power[df_power["timestamp"] == latest_p]["power_factor"].mean(), 3
    ),
    "30d_kwh_by_machine": curr_30.groupby("machine_id")["energy_kwh"].sum().round(1).to_dict()
}

print("Running gemma4:e4b for Power & Energy...")
power_insight = generate_structured_insight("Power & Energy", power_metrics)
save_insight("power", power_insight)

# --- 2. Machine Efficiency Metrics ---
df_eff = pd.read_sql("SELECT * FROM machine_efficiency", engine)
df_eff["timestamp"] = pd.to_datetime(df_eff["timestamp"])
latest_e = df_eff["timestamp"].max()
eff_30 = df_eff[df_eff["timestamp"] > (latest_e - pd.Timedelta(days=30))]
faults_30 = eff_30[eff_30["fault_code"] != "NONE"]

eff_metrics = {
    "30d_total_faults": int(len(faults_30)),
    "30d_avg_motor_temp_c": round(eff_30["motor_temp_c"].mean(), 1),
    "30d_avg_vibration_mm_s": round(eff_30["vibration_mm_s"].mean(), 2),
    "fault_breakdown": faults_30["fault_code"].value_counts().to_dict()
}

print("Running gemma4:e4b for Machine Efficiency...")
eff_insight = generate_structured_insight("Machine Efficiency & OEE", eff_metrics)
save_insight("efficiency", eff_insight)

print("Done! Structured insights saved to Aiven MySQL.")