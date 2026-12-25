from fastapi.testclient import TestClient

from api import app

client = TestClient(app)
BASE = dict(tenure=2, MonthlyCharges=90, Contract="Month-to-month", InternetService="Fiber optic",
            PaymentMethod="Electronic check", OnlineSecurity="No", TechSupport="No",
            PaperlessBilling="Yes", SeniorCitizen=0, Partner="No", Dependents="No")


def test_summary_matches_sql():
    s = client.get("/api/summary").json()
    assert s["customers"] == 7043 and s["churn_pct"] == 26.5


def test_risky_profile_scores_higher():
    high = client.post("/api/predict", json=BASE).json()["risk"]
    low = client.post("/api/predict", json={**BASE, "tenure": 60, "Contract": "Two year"}).json()["risk"]
    assert high > low


def test_invalid_category_rejected():
    assert client.post("/api/predict", json={**BASE, "Contract": "Weekly"}).status_code == 422


def test_at_risk_sorted_by_expected_loss():
    rows = client.get("/api/at-risk").json()
    values = [r["risk"] * r["monthly"] for r in rows]
    assert len(rows) == 15 and values == sorted(values, reverse=True)
