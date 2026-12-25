# Customer Churn Prediction and Retention System

SQL analysis, a churn model, a FastAPI backend and a web dashboard that ranks which
customers to contact first. Data: IBM sample Telco churn (7,043 customers, fictional company),
https://github.com/IBM/telco-customer-churn-on-icp4d

## Run
    pip install -r requirements.txt
    python train.py
    uvicorn api:app            # open http://127.0.0.1:8000
    python -m pytest

## Results
| Model | 5-fold CV ROC AUC |
|---|---|
| Logistic Regression (served) | 0.843 |
| Random Forest | 0.841 |
| Gradient Boosting | 0.848 |

Served model on a 20% held-out test set: ROC AUC 0.836. At threshold 0.3: recall 0.75,
precision 0.51. The riskiest 20% of customers contain 50% of churners.
Logistic Regression is used because its predictions can be explained and it is close to the best.

## Limitations
Correlations, not causes. The threshold is not tuned to real campaign costs.
The dashboard also scores customers that were used in training.
