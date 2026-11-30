"""Coordinate financial and policy agents and enforce deterministic safeguards."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.credit_policy_agent import CreditPolicyAgent
from src.financial_agent import FinancialAnalysisAgent

ROOT = Path(__file__).resolve().parents[1]


class CreditReviewOrchestrator:
    """Run the multi-agent credit review and return an auditable report."""

    def __init__(self, policy_path: str | Path | None = None, use_llm: bool = True) -> None:
        self.financial_agent = FinancialAnalysisAgent(use_llm=use_llm)
        self.policy_agent = CreditPolicyAgent(
            policy_path or ROOT / "data" / "credit_policies.txt"
        )

    def review(self, customer: dict[str, Any]) -> dict[str, Any]:
        """Analyze one customer and apply policy-prioritized action rules."""
        financial = self.financial_agent.analyze(customer)
        policy = self.policy_agent.evaluate(customer, financial)
        action = policy["recommended_action"]
        risk = financial["risk_level"]
        score = self._number(customer.get("credit_score"))
        missed = self._number(customer.get("missed_payments"))
        current_limit = self._number(customer.get("existing_credit_limit")) or 0.0
        income = self._number(customer.get("monthly_income")) or 0.0
        dti = financial["financial_ratios"].get("dti_ratio")
        utilization = financial["financial_ratios"].get("credit_utilization_ratio")

        # Severe repayment signals take precedence over a positive model narrative.
        if missed is not None and missed >= 4:
            action = "SUSPEND"
        elif (score is not None and score < 550) or (missed is not None and missed >= 3):
            action = "REDUCE"
        elif action == "INCREASE" and risk == "LOW" and score is not None and score > 750:
            action = "INCREASE"
        elif action == "INCREASE":
            action = "MAINTAIN"
        elif action not in {"REDUCE", "SUSPEND"} and risk == "HIGH":
            action = "REDUCE"

        if action == "INCREASE":
            proposed_limit = min(current_limit * 1.15, max(current_limit, income * 2))
            proposed_limit = round(proposed_limit / 100) * 100
        elif action == "REDUCE":
            proposed_limit = max(500.0, round((current_limit * 0.8) / 100) * 100)
            proposed_limit = min(proposed_limit, current_limit) if current_limit else 0.0
        elif action == "SUSPEND":
            proposed_limit = 0.0
        else:
            proposed_limit = current_limit

        findings = list(financial["positive_factors"][:2]) + list(financial["risk_factors"][:3])
        if dti is not None:
            findings.append(f"DTI proxy: {dti:.0%}.")
        if utilization is not None:
            findings.append(f"Credit utilization: {utilization:.0%}.")
        evidence = [
            f"{item['policy_id']}: {item['evidence']}"
            for item in policy["applicable_policies"]
            if any(v["policy_id"] == item["policy_id"] for v in policy["policy_violations"])
        ]
        if not evidence and policy["applicable_policies"]:
            evidence = [f"{item['policy_id']}: {item['evidence']}" for item in policy["applicable_policies"][:2]]
        reason = (
            f"{action.title()} is recommended. {financial['financial_summary']} "
            f"Policy assessment: {policy['policy_explanation']}"
        )
        return {
            "customer_id": str(customer.get("customer_id", "")),
            "customer_name": str(customer.get("customer_name", "Unknown customer")),
            "current_credit_limit": round(current_limit, 2),
            "recommended_credit_limit": round(proposed_limit, 2),
            "recommendation": action,
            "risk_level": risk,
            "financial_assessment": financial,
            "policy_assessment": policy,
            "key_findings": findings,
            "supporting_evidence": evidence,
            "recommendation_reason": reason.strip(),
        }

    @staticmethod
    def _number(value: Any) -> float | None:
        try:
            number = float(value)
            return number if number == number and abs(number) != float("inf") else None
        except (TypeError, ValueError):
            return None