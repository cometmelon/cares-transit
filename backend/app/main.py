"""
CARES-Transit Backend - Main FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


app = FastAPI(
    title="CARES-Transit API",
    description="Context-Aware RFID-Enabled Smart Transit Assistance Framework",
    version="1.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Mock data store
mock_users = {
    "user_042": {"user_id": "user_042", "name": "John Smith", "mu_hr": 72.0, "mu_spo2": 98.0, "trips": 156},
    "user_015": {"user_id": "user_015", "name": "Maria Garcia", "mu_hr": 68.0, "mu_spo2": 97.0, "trips": 284},
    "user_028": {"user_id": "user_028", "name": "David Chen", "mu_hr": 75.0, "mu_spo2": 98.0, "trips": 92},
    "user_033": {"user_id": "user_033", "name": "Sarah Johnson", "mu_hr": 70.0, "mu_spo2": 99.0, "trips": 203},
}

mock_alerts = [
    {"id": 1, "type": "warning", "title": "Wrong Bus Alert", "message": "User U-042 approached wrong bus", "time": "2 min ago", "user": "user_042"},
    {"id": 2, "type": "success", "title": "Successful Boarding", "message": "User U-015 boarded Route 42", "time": "5 min ago", "user": "user_015"},
    {"id": 3, "type": "error", "title": "Health Alert", "message": "User U-028 SpO2 at 92%", "time": "8 min ago", "user": "user_028"},
    {"id": 4, "type": "info", "title": "Stop Approaching", "message": "User U-033 destination in 2 stops", "time": "12 min ago", "user": "user_033"},
]

mock_sessions = [
    {"id": "user_042", "route": "42A", "status": "On Bus", "hr": 76, "spo2": 97, "stop": "Central Station"},
    {"id": "user_015", "route": "15B", "status": "Boarding", "hr": 82, "spo2": 98, "stop": "Market Square"},
    {"id": "user_028", "route": "7C", "status": "Approaching", "hr": 95, "spo2": 94, "stop": "University (3 stops)"},
    {"id": "user_033", "route": "23A", "status": "On Bus", "hr": 71, "spo2": 99, "stop": "City Park"},
]


@app.get("/")
async def root():
    return {"message": "CARES-Transit API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# Users API
@app.get("/api/users")
async def list_users():
    return list(mock_users.values())


@app.get("/api/users/{user_id}")
async def get_user(user_id: str):
    return mock_users.get(user_id, {"error": "User not found"})


@app.get("/api/users/{user_id}/personalization")
async def get_personalization(user_id: str):
    user = mock_users.get(user_id)
    if user:
        return {"mu_route": 0.0, "mu_gait": 0.0, "mu_hr": user["mu_hr"], "mu_spo2": user["mu_spo2"]}
    return {"error": "User not found"}


# Dashboard API
@app.get("/api/dashboard/stats")
async def get_stats():
    return {
        "active_users": 142,
        "buses_tracked": 48,
        "health_normal_pct": 98.2,
        "alerts_today": 23,
        "critical_alerts": 7,
        "warnings": 16
    }


@app.get("/api/dashboard/sessions")
async def get_sessions():
    return mock_sessions


@app.get("/api/alerts")
async def get_alerts():
    return mock_alerts


# Inference API
@app.post("/api/inference/predict")
async def predict(data: dict = None):
    return {
        "boarding": {"prediction": 0, "label": "correct_bus", "confidence": 0.92},
        "stop": {"prediction": 1, "label": "approaching", "confidence": 0.85},
        "health": {"prediction": 0, "label": "normal", "confidence": 0.95},
        "alerts": []
    }


# Health API
@app.post("/api/health/risk")
async def calculate_risk(data: dict = None):
    user_id = data.get("user_id", "user_042") if data else "user_042"
    hr = data.get("heart_rate", 75) if data else 75
    spo2 = data.get("spo2", 98) if data else 98
    
    user = mock_users.get(user_id, mock_users["user_042"])
    baseline_hr = user["mu_hr"]
    baseline_spo2 = user["mu_spo2"]
    
    delta_hr = abs(hr - baseline_hr) / baseline_hr
    delta_spo2 = abs(spo2 - baseline_spo2) / baseline_spo2
    risk_score = 0.6 * delta_hr + 0.4 * delta_spo2
    
    severity = "low"
    if risk_score >= 0.7:
        severity = "critical"
    elif risk_score >= 0.5:
        severity = "high"
    elif risk_score >= 0.3:
        severity = "medium"
    
    return {
        "risk_score": round(risk_score, 4),
        "delta_hr": round(delta_hr, 4),
        "delta_spo2": round(delta_spo2, 4),
        "severity": severity,
        "is_emergency": risk_score >= 0.9 or hr < 50 or hr > 150 or spo2 < 90
    }


@app.get("/api/analytics/performance")
async def get_performance():
    return {
        "comparison": [
            {"metric": "Wrong-Bus Rate", "ours": 2.1, "baseline": 15.8},
            {"metric": "Missed-Stop Rate", "ours": 2.5, "baseline": 12.3},
            {"metric": "Health Sensitivity", "ours": 97.2, "baseline": 75.1}
        ],
        "boarding_results": [
            {"name": "Correct", "value": 142, "color": "#10b981"},
            {"name": "Corrected", "value": 8, "color": "#f59e0b"},
            {"name": "Wrong", "value": 2, "color": "#f43f5e"}
        ],
        "weekly": [
            {"day": "Mon", "trips": 245, "alerts": 12},
            {"day": "Tue", "trips": 312, "alerts": 8},
            {"day": "Wed", "trips": 287, "alerts": 15},
            {"day": "Thu", "trips": 356, "alerts": 6},
            {"day": "Fri", "trips": 402, "alerts": 9},
            {"day": "Sat", "trips": 189, "alerts": 4},
            {"day": "Sun", "trips": 156, "alerts": 3}
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
