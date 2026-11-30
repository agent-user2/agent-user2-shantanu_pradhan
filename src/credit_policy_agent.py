"""Policy-grounded eligibility assessment over retrieved fictional policies."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.rag_engine import RAGEngine


class CreditPolicyAgent:
    """Retrieve policy evidence and apply transparent, deterministic policy checks."""

    def __init__(self, policy_path: str | Path) -> None:
        self.rag = RAGEngine(policy_path)

    def evaluate(
        self, customer: dict[str, Any], financial_assessment: dict[str, Any]
    ) -> dict[str, Any]:
        """Evaluate eligibility using only policies retrieved for this customer."""
        ratios = financial_assessment.get("financial_ratios", {})
        score = self._float(customer.get("credit_score"))
        missed = self._float(customer.get("missed_payments"))
        age = self._float(customer.get("account_age_months"))
        dti = ratios.get("dti_ratio")
        utilization = ratios.get("credit_utilization_ratio")
        disposable = ratios.get("monthly_disposable_income")
        query = (
            f"credit score {score} utilization {utilization} DTI debt to income {dti} "
            f"missed payments {missed} repayment history credit limit increase reduction suspension "
            f"account age {age} monthly disposable income"
        )
        retrieved = self.rag.retrieve(query, top_k=len(self.rag.chunks))
        by_id = {item["policy_id"]: item for item in retrieved}
        violations: list[dict[str, str]] = []
        notes: list[str] = []
        if not retrieved:
            return {
                "customer_id": str(customer.get("customer_id", "")),
                "applicable_policies": [],
                "eligibility_status": "INSUFFICIENT_EVIDENCE",
                "policy_violations": [],
                "policy_explanation": "No relevant policy evidence could be retrieved; no policy-based decision is supported.",
                "recommended_action": "MAINTAIN",
            }

        def violation(policy_id: str, explanation: str) -> None:
            if policy_id in by_id:
                violations.append({"policy_id": policy_id, "explanation": explanation})

        if score is not None and score < 550:
            violation("CP005", f"Credit score {score:.0f} is below 550; policy allows a reduction or suspension review.")
        if missed is not None and missed >= 3:
            violation("CP004", f"{missed:.0f} missed payments meet the policy's high-risk threshold of three.")
        if missed is not None and missed >= 4:
            violation("CP009", f"{missed:.0f} missed payments meet the policy's critical repayment threshold.")
        if dti is not None and dti > 0.5:
            violation("CP003", f"DTI proxy {dti:.0%} exceeds the 50% limit for a credit limit increase.")
        if utilization is not None and utilization > 0.8:
            notes.append(f"CP002: utilization is {utilization:.0%}; additional assessment is required.")
        if age is not None and age < 12:
            violation("CP006", f"Account age of {age:.0f} months is below the 12-month increase requirement.")
        if utilization is not None and utilization > 0.9 and disposable is not None and disposable < 0:
            violation("CP007", "Utilization is above 90% and monthly disposable income is negative; review for a limit reduction.")
        if any("missing or invalid" in item for item in financial_assessment.get("risk_factors", [])):
            violation("CP008", "Required financial information is missing or invalid; a limit increase is blocked until it is complete.")

        increase_qualified = (
            score is not None and score > 750
            and missed == 0
            and (dti is None or dti <= 0.5)
            and (utilization is None or utilization <= 0.8)
            and (age is None or age >= 12)
            and financial_assessment.get("risk_level") == "LOW"
            and "CP001" in by_id and "CP006" in by_id
        )
        missing_information = any(
            "missing or invalid" in item
            for item in financial_assessment.get("risk_factors", [])
        )
        relevant_ids: set[str] = set()
        increase_candidate = score is not None and score > 750 and missed == 0
        if increase_candidate:
            relevant_ids.update({"CP001", "CP006"})
        if utilization is not None and utilization > 0.8:
            relevant_ids.add("CP002")
        if dti is not None and dti > 0.5:
            relevant_ids.add("CP003")
        if missed is not None and missed >= 3:
            relevant_ids.add("CP004")
        if score is not None and score < 550:
            relevant_ids.add("CP005")
        if age is not None and age < 12:
            relevant_ids.add("CP006")
        if utilization is not None and utilization > 0.9 and disposable is not None and disposable < 0:
            relevant_ids.add("CP007")
        if missing_information:
            relevant_ids.add("CP008")
        if missed is not None and missed >= 4:
            relevant_ids.add("CP009")
        applicable = [
            {"policy_id": item["policy_id"], "evidence": item["text"], "relevance": item["score"]}
            for item in retrieved if item["policy_id"] in relevant_ids
        ]
        if increase_qualified:
            notes.append("CP001: the supplied score and repayment record meet the increase criteria.")

        if missed is not None and missed >= 4:
            action = "SUSPEND"
        elif score is not None and score < 550 or (missed is not None and missed >= 3):
            action = "REDUCE"
        elif increase_qualified:
            action = "INCREASE"
        elif violations or notes:
            action = "MAINTAIN" if not any(
                item["policy_id"] in {"CP004", "CP005", "CP007", "CP009"}
                for item in violations
            ) else "REDUCE"
        else:
            action = "MAINTAIN"

        status = "ELIGIBLE_FOR_INCREASE" if increase_qualified else "NOT_ELIGIBLE_FOR_INCREASE"
        explanation = " ".join(notes + [item["explanation"] for item in violations])
        if not explanation:
            explanation = "Retrieved policy evidence does not establish a violation or qualify the customer for an increase."
        result: dict[str, Any] = {
            "customer_id": str(customer.get("customer_id", "")),
            "applicable_policies": applicable,
            "eligibility_status": status,
            "policy_violations": violations,
            "policy_explanation": explanation,
            "recommended_action": action,
        }
        return result

    @staticmethod
    def _float(value: Any) -> float | None:
        try:
            number = float(value)
            return number if number == number and abs(number) != float("inf") else None
        except (TypeError, ValueError):
            return None