from pathlib import Path

import pandas as pd

from src.orchestrator import CreditReviewOrchestrator

ROOT = Path(__file__).resolve().parents[1]


def test_increase_requires_strong_finances_and_policy_eligibility():
    customer = {
        "customer_id": "T5", "customer_name": "Demo", "annual_income": 108000,
        "monthly_income": 9000, "monthly_expenses": 4000, "existing_credit_limit": 8000,
        "outstanding_balance": 1000, "credit_score": 810,
        "payment_history": "100% on-time in past 12 months", "missed_payments": 0,
        "account_age_months": 36,
    }
    report = CreditReviewOrchestrator(use_llm=False).review(customer)
    assert report["recommendation"] == "INCREASE"
    assert report["recommended_credit_limit"] > report["current_credit_limit"]
    assert report["policy_assessment"]["eligibility_status"] == "ELIGIBLE_FOR_INCREASE"
    policy_ids = {item["policy_id"] for item in report["policy_assessment"]["applicable_policies"]}
    assert {"CP001", "CP006"}.issubset(policy_ids)
    assert "CP007" not in policy_ids


def test_safety_check_suspends_severe_repayment_case():
    customer = {
        "customer_id": "T6", "customer_name": "Demo", "monthly_income": 4000,
        "monthly_expenses": 3000, "existing_credit_limit": 4000, "outstanding_balance": 3900,
        "credit_score": 680, "missed_payments": 4, "account_age_months": 24,
    }
    report = CreditReviewOrchestrator(use_llm=False).review(customer)
    assert report["recommendation"] == "SUSPEND"
    assert report["recommended_credit_limit"] == 0


def test_sample_dataset_has_at_least_twenty_fictional_customers():
    customers = pd.read_csv(ROOT / "data" / "customer_data.csv")
    assert len(customers) >= 20
    assert customers["customer_id"].is_unique