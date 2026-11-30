from pathlib import Path

from src.credit_policy_agent import CreditPolicyAgent
from src.financial_agent import FinancialAnalysisAgent
from src.rag_engine import RAGEngine

ROOT = Path(__file__).resolve().parents[1]


def test_rag_retrieves_relevant_policy():
    results = RAGEngine(ROOT / "data" / "credit_policies.txt").retrieve("credit score below 550 reduction suspension", top_k=3)
    assert results
    assert "CP005" in {item["policy_id"] for item in results}


def test_policy_agent_flags_increase_ineligibility():
    customer = {
        "customer_id": "T3", "credit_score": 720, "missed_payments": 0,
        "account_age_months": 24, "monthly_income": 5000, "monthly_expenses": 3000,
        "existing_credit_limit": 5000, "outstanding_balance": 1000,
    }
    financial = FinancialAnalysisAgent(use_llm=False).analyze(customer)
    result = CreditPolicyAgent(ROOT / "data" / "credit_policies.txt").evaluate(customer, financial)
    assert result["eligibility_status"] == "NOT_ELIGIBLE_FOR_INCREASE"
    assert result["recommended_action"] == "MAINTAIN"


def test_critical_missed_payments_trigger_suspension():
    customer = {
        "customer_id": "T4", "credit_score": 510, "missed_payments": 4,
        "account_age_months": 30, "monthly_income": 4000, "monthly_expenses": 2500,
        "existing_credit_limit": 4000, "outstanding_balance": 3500,
    }
    financial = FinancialAnalysisAgent(use_llm=False).analyze(customer)
    result = CreditPolicyAgent(ROOT / "data" / "credit_policies.txt").evaluate(customer, financial)
    assert result["recommended_action"] == "SUSPEND"
    assert {"CP004", "CP005", "CP009"}.issubset({v["policy_id"] for v in result["policy_violations"]})


def test_high_utilization_and_negative_disposable_income_triggers_reduction():
    customer = {
        "customer_id": "T7", "credit_score": 700, "missed_payments": 0,
        "account_age_months": 24, "monthly_income": 3000, "monthly_expenses": 3400,
        "existing_credit_limit": 5000, "outstanding_balance": 4800,
    }
    financial = FinancialAnalysisAgent(use_llm=False).analyze(customer)
    result = CreditPolicyAgent(ROOT / "data" / "credit_policies.txt").evaluate(customer, financial)
    assert result["recommended_action"] == "REDUCE"
    assert "CP007" in {item["policy_id"] for item in result["policy_violations"]}


def test_missing_information_blocks_increase():
    customer = {
        "customer_id": "T8", "credit_score": 810, "missed_payments": 0,
        "account_age_months": 36, "monthly_expenses": 3000,
        "existing_credit_limit": 5000, "outstanding_balance": 500,
    }
    financial = FinancialAnalysisAgent(use_llm=False).analyze(customer)
    result = CreditPolicyAgent(ROOT / "data" / "credit_policies.txt").evaluate(customer, financial)
    assert result["eligibility_status"] == "NOT_ELIGIBLE_FOR_INCREASE"
    assert "CP008" in {item["policy_id"] for item in result["policy_violations"]}