"""Start: uvicorn api:app   (run train.py first)"""
import joblib
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from data import HERE, FEATURES, load

app = FastAPI(title="Churn Retention")
model = joblib.load(HERE / "model.joblib")
df = load()


class Customer(BaseModel):
    tenure: int = Field(ge=0, le=100)
    MonthlyCharges: float = Field(gt=0, le=500)
    Contract: str
    InternetService: str
    PaymentMethod: str
    OnlineSecurity: str
    TechSupport: str
    PaperlessBilling: str
    SeniorCitizen: int = Field(ge=0, le=1)
    Partner: str
    Dependents: str


def filtered(contract: str = "", internet: str = ""):
    out = df
    if contract:
        out = out[out.Contract == contract]
    if internet:
        out = out[out.InternetService == internet]
    return out


@app.get("/")
def home():
    return FileResponse(HERE / "static" / "index.html")


@app.get("/api/options")
def options():
    return {c: sorted(df[c].unique().tolist()) for c in FEATURES if c not in ("tenure", "MonthlyCharges")}


@app.get("/api/summary")
def summary(contract: str = "", internet: str = ""):
    d = filtered(contract, internet)
    if d.empty:
        return {"customers": 0, "churn_pct": 0, "revenue_lost": 0, "segments": {}}
    lost = d.Churn == "Yes"

    def by(col):
        g = d.assign(lost=lost, money=d.MonthlyCharges.where(lost, 0)).groupby(col)
        return [{"name": str(k), "churn_pct": round(100 * v.lost.mean(), 1), "revenue_lost": round(float(v.money.sum()))}
                for k, v in g]

    return {"customers": len(d), "churn_pct": round(100 * float(lost.mean()), 1),
            "revenue_lost": round(float(d[lost].MonthlyCharges.sum())),
            "segments": {c: by(c) for c in ("Contract", "InternetService", "PaymentMethod")}}


@app.get("/api/at-risk")
def at_risk(contract: str = "", internet: str = "", limit: int = 15):
    """Current customers ranked by expected monthly revenue at risk."""
    d = filtered(contract, internet)
    d = d[d.Churn == "No"]
    if d.empty:
        return []
    p = model.predict_proba(d[FEATURES])[:, 1]
    d = d.assign(risk=p, value=p * d.MonthlyCharges).nlargest(min(max(limit, 1), 100), "value")
    return [{"id": r.customerID, "risk": round(float(r.risk), 3), "monthly": float(r.MonthlyCharges),
             "contract": r.Contract, "tenure": int(r.tenure)} for r in d.itertuples()]


@app.post("/api/predict")
def predict(c: Customer):
    import pandas as pd
    allowed = options()
    values = c.model_dump()
    bad = [k for k, v in allowed.items() if values[k] not in v]
    if bad:
        raise HTTPException(422, f"Invalid value for: {', '.join(bad)}")
    row = pd.DataFrame([values])[FEATURES]
    prep, clf = model.named_steps["prep"], model.named_steps["model"]
    # contribution of each feature to the log-odds, relative to the average customer
    diff = (prep.transform(row) - prep.transform(df[FEATURES]).mean(axis=0))[0] * clf.coef_[0]
    totals = {}
    for name, value in zip(prep.get_feature_names_out(), diff):
        col = name.split("__")[1]
        col = next(f for f in FEATURES if col == f or col.startswith(f + "_"))
        totals[col] = totals.get(col, 0) + float(value)
    reasons = [f"{k} = {values[k]}" for k, v in sorted(totals.items(), key=lambda kv: -kv[1]) if v > 0][:3]
    return {"risk": round(float(model.predict_proba(row)[0, 1]), 3), "reasons": reasons}
