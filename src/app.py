"""Streamlit dashboard for the AI-powered credit limit review system."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.financial_agent import FinancialAnalysisAgent
from src.llm import azure_configured
from src.orchestrator import CreditReviewOrchestrator

DATA_PATH = ROOT / "data" / "customer_data.csv"


@st.cache_data
def load_customers() -> pd.DataFrame:
    """Load the fictional customer dataset."""
    return pd.read_csv(DATA_PATH)


def _money(value: Any) -> str:
    try:
        return f"${float(value):,.0f}"
    except (TypeError, ValueError):
        return "Unavailable"


def _dashboard_stats(customers: pd.DataFrame) -> tuple[dict[str, int], dict[str, int]]:
    analyzer = FinancialAnalysisAgent(use_llm=False)
    risk_counts = {level: 0 for level in ("LOW", "MEDIUM", "HIGH")}
    action_counts = {action: 0 for action in ("INCREASE", "MAINTAIN", "REDUCE", "SUSPEND")}
    orchestrator = CreditReviewOrchestrator(use_llm=False)
    for customer in customers.to_dict(orient="records"):
        risk_counts[analyzer.analyze(customer)["risk_level"]] += 1
        action_counts[orchestrator.review(customer)["recommendation"]] += 1
    return risk_counts, action_counts


def main() -> None:
    load_dotenv(ROOT / ".env")
    st.set_page_config(page_title="Credit Limit Review", page_icon="📊", layout="wide")
    st.title("AI-Powered Credit Limit Review System")
    st.caption("A fictional-data capstone demonstrating financial analysis, policy retrieval, and auditable credit recommendations.")
    customers = load_customers()
    risk_counts, action_counts = _dashboard_stats(customers)

    top = st.columns(4)
    top[0].metric("Total customers", len(customers))
    top[1].metric("Low risk", risk_counts["LOW"])
    top[2].metric("Medium risk", risk_counts["MEDIUM"])
    top[3].metric("High risk", risk_counts["HIGH"])
    st.subheader("Recommendation distribution")
    dist = pd.DataFrame({"Recommendation": list(action_counts), "Customers": list(action_counts.values())})
    st.bar_chart(dist.set_index("Recommendation"))

    st.subheader("Customer review")
    labels = {
        str(row.customer_id): f"{row.customer_id} · {row.customer_name}"
        for row in customers.itertuples(index=False)
    }
    selected_id = st.selectbox("Select a customer", list(labels), format_func=labels.get)
    customer = customers.loc[customers["customer_id"] == selected_id].iloc[0].to_dict()
    details = st.columns(4)
    details[0].metric("Annual income", _money(customer["annual_income"]))
    details[1].metric("Monthly expenses", _money(customer["monthly_expenses"]))
    details[2].metric("Credit score", int(customer["credit_score"]))
    details[3].metric("Current limit", _money(customer["existing_credit_limit"]))
    with st.expander("Customer financial information"):
        st.dataframe(pd.DataFrame([customer]), hide_index=True, width="stretch")

    if not azure_configured():
        st.info("Demo mode is active. Add a rotated Azure key to your local .env to enable GPT-4.1-mini explanations.")
    if st.button("Analyze Customer", type="primary"):
        with st.spinner("Running financial analysis, policy retrieval, and safety checks..."):
            try:
                report = CreditReviewOrchestrator().review(customer)
            except Exception as exc:
                st.error(f"The review could not be completed: {exc}")
                return
        st.session_state["last_report"] = report

    report = st.session_state.get("last_report")
    if report and report["customer_id"] == selected_id:
        st.subheader("Credit review result")
        metrics = st.columns(4)
        metrics[0].metric("Current limit", _money(report["current_credit_limit"]))
        metrics[1].metric("Recommended limit", _money(report["recommended_credit_limit"]))
        metrics[2].metric("Recommendation", report["recommendation"])
        metrics[3].metric("Financial risk", report["risk_level"])
        assessment = report["financial_assessment"]
        ratios = assessment["financial_ratios"]
        ratio_cols = st.columns(3)
        ratio_cols[0].metric("DTI proxy", f"{ratios['dti_ratio']:.1%}" if ratios["dti_ratio"] is not None else "Unavailable")
        ratio_cols[1].metric("Credit utilization", f"{ratios['credit_utilization_ratio']:.1%}" if ratios["credit_utilization_ratio"] is not None else "Unavailable")
        ratio_cols[2].metric("Monthly disposable income", _money(ratios["monthly_disposable_income"]))
        st.write(assessment["financial_summary"])
        st.markdown(f"**Policy status:** {report['policy_assessment']['eligibility_status']}")
        if report["policy_assessment"]["policy_violations"]:
            st.markdown("**Policy violations / review triggers**")
            st.dataframe(pd.DataFrame(report["policy_assessment"]["policy_violations"]), hide_index=True, width="stretch")
        st.markdown("**Applicable policies**")
        for policy in report["policy_assessment"]["applicable_policies"]:
            with st.expander(f"{policy['policy_id']} · relevance {policy['relevance']:.2f}"):
                st.write(policy["evidence"])
        st.markdown("**Key findings**")
        for finding in report["key_findings"]:
            st.write(f"- {finding}")
        st.markdown("**Recommendation explanation**")
        st.write(report["recommendation_reason"])
        st.download_button(
            "Download review as JSON",
            data=json.dumps(report, indent=2, ensure_ascii=True),
            file_name=f"credit-review-{report['customer_id']}.json",
            mime="application/json",
        )


if __name__ == "__main__":
    main()