# Customer Churn Prediction and Retention System

**Live demo:** https://customer-churn-retention-91h1.onrender.com

Finds which telecom customers are likely to leave, why, and whom to contact first.
SQL analysis, a scikit-learn model, a FastAPI backend and a web dashboard.

![Dashboard](dashboard.png)

## Problem
A company cannot call every customer. This project ranks current customers by
**revenue at risk = churn probability x monthly charge**.

## Features
- KPIs and churn by contract, internet service and payment method, with filters
- Ranked list of customers to contact first
- Churn prediction for a single customer, with the top factors raising the risk
- Model comparison with cross-validation, and API tests

## Data
[IBM sample Telco churn dataset](https://github.com/IBM/telco-customer-churn-on-icp4d):
7,043 customers of a fictional company.

## Key findings
| Finding | Value |
|---|---|
| Overall churn | 26.5% |
| Month-to-month vs two-year contract | 42.7% vs 2.8% |
| First 12 months vs 49+ months | 47.4% vs 9.5% |
| Fiber optic vs DSL | 41.9% vs 19.0% |
| Month-to-month and first year: share of all churn | 54.8% |

## Model
| Model | 5-fold CV ROC AUC |
|---|---|
| Gradient Boosting | 0.848 |
| **Logistic Regression (used)** | 0.843 |
| Random Forest | 0.841 |

Logistic Regression is used because it is close to the best and easy to explain.

Held-out test set (20%): ROC AUC **0.836**, recall 0.75 and precision 0.51 at a 0.3 threshold.
The riskiest 20% of customers contain 50% of churners.

## How it works
    CSV data -> SQL analysis / model training -> FastAPI -> web dashboard

## Project structure
| Path | Purpose |
|---|---|
| `queries.sql`, `analysis.py` | SQL analysis |
| `data.py` | data loading and feature list |
| `train.py` | compare, test and save the model |
| `api.py` | backend API |
| `static/index.html` | dashboard |
| `tests/` | API tests |

## Run locally
Python 3.12 recommended.

    pip install -r requirements.txt
    python train.py
    python -m uvicorn api:app

Open http://127.0.0.1:8000. Run tests with `python -m pytest`.

## API
| Method | Endpoint | Returns |
|---|---|---|
| GET | `/api/summary` | KPIs and segment churn |
| GET | `/api/at-risk` | customers ranked by revenue at risk |
| GET | `/api/options` | allowed input values |
| POST | `/api/predict` | churn risk and main factors |

## Limitations
- Findings are correlations, not proven causes.
- The 0.3 threshold is not tuned to real campaign costs.
- The dashboard also scores customers used in training.
- No login or database.
