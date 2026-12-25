from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
NUMERIC = ["tenure", "MonthlyCharges"]
FEATURES = NUMERIC + ["Contract", "InternetService", "PaymentMethod", "OnlineSecurity",
                      "TechSupport", "PaperlessBilling", "SeniorCitizen", "Partner", "Dependents"]


def load():
    return pd.read_csv(HERE / "telco_churn.csv")
