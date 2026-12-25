"""Compare models with cross-validation, test the best once, save it: python train.py"""
import json

import joblib
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from data import HERE, NUMERIC, FEATURES, load


def build(model):
    categorical = [c for c in FEATURES if c not in NUMERIC]
    prep = ColumnTransformer([("num", StandardScaler(), NUMERIC),
                              ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical)])
    return Pipeline([("prep", prep), ("model", model)])


def main():
    df = load()
    X, y = df[FEATURES], df["Churn"] == "Yes"
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    models = {
        "logistic_regression": LogisticRegression(max_iter=2000),
        "random_forest": RandomForestClassifier(300, min_samples_leaf=5, random_state=42),
        "gradient_boosting": HistGradientBoostingClassifier(learning_rate=0.05, max_depth=3, random_state=42),
    }
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    scores = {n: cross_val_score(build(m), X_train, y_train, cv=cv, scoring="roc_auc").mean()
              for n, m in models.items()}
    for name, s in scores.items():
        print(f"{name:20s} CV ROC AUC {s:.3f}")
    # Logistic regression is served because each prediction can be explained.
    model = build(models["logistic_regression"]).fit(X_train, y_train)
    p = model.predict_proba(X_test)[:, 1]
    top = p.argsort()[::-1][: len(p) // 5]
    metrics = {
        "test_roc_auc": round(float(roc_auc_score(y_test, p)), 3),
        "precision_at_0.3": round(float(precision_score(y_test, p >= 0.3)), 3),
        "recall_at_0.3": round(float(recall_score(y_test, p >= 0.3)), 3),
        "churners_in_top_20pct": round(float(y_test.iloc[top].sum() / y_test.sum()), 3),
        "cv_roc_auc": {n: round(float(s), 3) for n, s in scores.items()},
    }
    print(json.dumps(metrics, indent=2))
    joblib.dump(model, HERE / "model.joblib")
    (HERE / "metrics.json").write_text(json.dumps(metrics))


if __name__ == "__main__":
    main()
