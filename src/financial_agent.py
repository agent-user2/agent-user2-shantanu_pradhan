"""Financial calculations and grounded customer risk summaries."""

from __future__ import annotations

import json
import logging
from typing import Any

from src.llm import azure_configured, generate_completion

logger = logging.getLogger(__name__)


def _number(customer: dict[str, Any], key: str) -> float | None:
    """Read a finite numeric value, treating blank, missing, and invalid as unknown."""
    try:
        value = customer.get(key)
        if value is None or value == "":
            return None
        number = float(value)
        return number if number == number and abs(number) != float("inf") else None
    except (TypeError, ValueError):
        return None


class FinancialAnalysisAgent:
    """Compute financial ratios in Python and optionally narrate them with Azure."""

    def __init__(self, use_llm: bool = True) -> None:
        self.use_llm = use_llm

    def analyze(self, customer: dict[str, Any]) -> dict[str, Any]:
        """Return a structured financial assessment for one customer."""
        values = {
            name: _number(customer, name)
            for name in (
                "monthly_income", "monthly_expenses", "existing_credit_limit",
                "outstanding_balance", "credit_score", "missed_payments",
            )
        }
        invalid_fields = []
        for name, value in values.items():
            invalid = value is not None and value < 0
            invalid = invalid or (name == "monthly_income" and value == 0)
            invalid = invalid or (name == "credit_score" and value is not None and value > 850)
            invalid = invalid or (name == "missed_payments" and value is not None and not value.is_integer())
            if invalid:
                invalid_fields.append(name)
                values[name] = None

        income = values["monthly_income"]
        expenses = values["monthly_expenses"]
        limit = values["existing_credit_limit"]
        balance = values["outstanding_balance"]
        score = values["credit_score"]
        missed = values["missed_payments"]
        missing_fields = [name for name, value in values.items() if value is None]

        disposable = income - expenses if income is not None and expenses is not None else None
        dti = expenses / income if income and income > 0 and expenses is not None else None
        utilization = balance / limit if limit and limit > 0 and balance is not None else None
        balance_to_income = balance / income if income and income > 0 and balance is not None else None

        positive: list[str] = []
        risks: list[str] = []
        if disposable is not None:
            (positive if disposable > 0 else risks).append(
                f"Monthly disposable income is ${disposable:,.0f}." if disposable > 0
                else "Monthly expenses meet or exceed monthly income."
            )
        if score is not None:
            if score >= 700:
                positive.append(f"Credit score is {score:.0f}.")
            elif score < 550:
                risks.append(f"Credit score is low at {score:.0f}.")
        if utilization is not None:
            if utilization <= 0.3:
                positive.append(f"Credit utilization is low at {utilization:.0%}.")
            elif utilization > 0.8:
                risks.append(f"Credit utilization is elevated at {utilization:.0%}.")
        if missed is not None:
            if missed == 0:
                positive.append("No missed payments are recorded in the supplied period.")
            elif missed >= 2:
                risks.append(f"{missed:.0f} missed payments are recorded in the supplied period.")
            else:
                risks.append("A missed payment is recorded in the supplied period.")
        if dti is not None and dti > 0.5:
            risks.append(f"Monthly expenses are high relative to income (DTI proxy {dti:.0%}).")
        if missing_fields:
            risks.append("Some financial fields are missing or invalid: " + ", ".join(missing_fields) + ".")

        critical = (
            (score is not None and score < 550)
            or (missed is not None and missed >= 3)
            or (utilization is not None and utilization > 0.95)
            or (dti is not None and dti > 0.65)
            or (disposable is not None and disposable < 0)
        )
        elevated = (
            bool(missing_fields)
            or (score is not None and score < 650)
            or (missed is not None and missed > 0)
            or (utilization is not None and utilization > 0.8)
            or (dti is not None and dti > 0.5)
        )
        risk_level = "HIGH" if critical else "MEDIUM" if elevated else "LOW"
        if invalid_fields:
            risk_level = "HIGH"
        if missing_fields and not any(value is not None for value in (income, score, balance)):
            risk_level = "HIGH"

        ratios = {
            "dti_ratio": round(dti, 4) if dti is not None else None,
            "credit_utilization_ratio": round(utilization, 4) if utilization is not None else None,
            "monthly_disposable_income": round(disposable, 2) if disposable is not None else None,
            "outstanding_balance_ratio": round(balance_to_income, 4) if balance_to_income is not None else None,
        }
        health = {"LOW": "Healthy", "MEDIUM": "Needs attention", "HIGH": "Financially strained"}[risk_level]
        summary = self._fallback_summary(health, ratios, positive, risks)

        assessment: dict[str, Any] = {
            "customer_id": str(customer.get("customer_id", "")),
            "financial_health": health,
            "financial_ratios": ratios,
            "positive_factors": positive,
            "risk_factors": risks,
            "financial_summary": summary,
            "risk_level": risk_level,
        }
        if self.use_llm and azure_configured():
            try:
                assessment["financial_summary"] = generate_completion(
                    "Explain the supplied financial assessment clearly and briefly. Do not recalculate values, infer missing facts, or make a credit decision.",
                    json.dumps(assessment, ensure_ascii=True),
                )
            except Exception:
                logger.exception("Azure financial explanation failed; using deterministic summary")
        return assessment

    @staticmethod
    def _fallback_summary(
        health: str, ratios: dict[str, Any], positives: list[str], risks: list[str]
    ) -> str:
        dti = ratios["dti_ratio"]
        utilization = ratios["credit_utilization_ratio"]
        parts = [f"Financial profile: {health.lower()}."]
        if dti is not None:
            parts.append(f"DTI proxy is {dti:.0%}.")
        if utilization is not None:
            parts.append(f"Credit utilization is {utilization:.0%}.")
        if positives:
            parts.append(positives[0])
        if risks:
            parts.append(risks[0])
        return " ".join(parts)