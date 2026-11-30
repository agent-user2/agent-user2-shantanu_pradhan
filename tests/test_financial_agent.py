from src.financial_agent import FinancialAnalysisAgent


def test_financial_ratios_and_disposable_income():
    customer = {
        "customer_id": "T1", "monthly_income": 5000, "monthly_expenses": 2500,
        "existing_credit_limit": 10000, "outstanding_balance": 4000,
        "credit_score": 760, "missed_payments": 0,
    }
    result = FinancialAnalysisAgent(use_llm=False).analyze(customer)
    assert result["financial_ratios"]["dti_ratio"] == 0.5
    assert result["financial_ratios"]["credit_utilization_ratio"] == 0.4
    assert result["financial_ratios"]["monthly_disposable_income"] == 2500
    assert result["financial_ratios"]["outstanding_balance_ratio"] == 0.8


def test_missing_invalid_fields_are_reported_without_crashing():
    result = FinancialAnalysisAgent(use_llm=False).analyze({"customer_id": "T2", "monthly_income": "bad"})
    assert result["risk_level"] == "HIGH"
    assert result["financial_ratios"]["dti_ratio"] is None
    assert any("missing or invalid" in item for item in result["risk_factors"])


def test_impossible_numeric_values_are_treated_as_invalid():
    customer = {
        "customer_id": "T9", "monthly_income": -5000, "monthly_expenses": 2000,
        "existing_credit_limit": 5000, "outstanding_balance": 1000,
        "credit_score": 900, "missed_payments": 0,
    }
    result = FinancialAnalysisAgent(use_llm=False).analyze(customer)
    assert result["financial_ratios"]["dti_ratio"] is None
    assert result["risk_level"] == "HIGH"
    assert any("monthly_income" in item and "credit_score" in item for item in result["risk_factors"])


def test_high_risk_classification_for_severe_profile():
    customer = {
        "monthly_income": 3000, "monthly_expenses": 3200, "existing_credit_limit": 3000,
        "outstanding_balance": 2900, "credit_score": 520, "missed_payments": 4,
    }
    assert FinancialAnalysisAgent(use_llm=False).analyze(customer)["risk_level"] == "HIGH"