# AI-Powered Credit Limit Review System

A compact capstone demonstrating a two-agent credit-review workflow over entirely fictional customer records. Python calculates all financial metrics and deterministic rules control recommendations; Azure GPT-4.1-mini is used only for optional explanations. This is an educational demo, not a lending tool, regulatory interpretation, or financial advice.

## Business Problem

Manual credit-limit reviews can be slow and inconsistent. This prototype combines a transparent financial assessment with retrieved policy evidence so a reviewer can inspect the factors behind an `INCREASE`, `MAINTAIN`, `REDUCE`, or `SUSPEND` recommendation.

## Architecture

```mermaid
flowchart LR
    CSV["Fictional customer CSV"] --> UI["Streamlit dashboard"]
    UI --> ORCH["CreditReviewOrchestrator"]
    ORCH --> FIN["FinancialAnalysisAgent"]
    FIN -->|"Ratios + assessment"| ORCH
    ORCH --> POL["CreditPolicyAgent"]
    POL --> RAG["TF-IDF embeddings + FAISS"]
    DOC["Fictional policy documents"] --> RAG
    RAG -->|"Retrieved evidence"| POL
    POL -->|"Policy result"| ORCH
    ORCH --> SAFE["Deterministic safety checks"]
    SAFE --> UI
    FIN -. "Optional explanation" .-> AZ["Azure OpenAI GPT-4.1-mini"]
```

## Technology

Python 3.11+, Streamlit, Pandas, scikit-learn TF-IDF vectorization, FAISS CPU, Azure OpenAI, python-dotenv, and pytest. The local vectorizer means no Azure embedding deployment is required.

## Project Structure

```text
src/                 Agents, RAG, orchestration, and UI
data/                22 synthetic customers and fictional policies
tests/               Offline unit and integration tests
screenshots/         Application and project overview screenshots
presentation/        10-slide deck and presentation builder
.env.example         Azure configuration template
```

The requested `XX` assignment number was not provided, so this project uses the existing workspace root rather than inventing a numbered parent folder.

## Agents and RAG

`FinancialAnalysisAgent` computes DTI proxy, credit utilization, disposable income, and balance-to-monthly-income ratio with Python. It identifies positive and risk factors, handles incomplete data, and optionally asks Azure for a short explanation. For this dataset, DTI is defined as monthly expenses divided by monthly income because debt-service payments are not separately supplied; it should not be read as a verified regulatory DTI.

`RAGEngine` splits the policy text at policy IDs, creates normalized TF-IDF vectors locally, and indexes them with FAISS inner-product similarity. The credit policy agent retrieves relevant chunks and evaluates explicit thresholds in code. Policy IDs and their source text are returned with the assessment. If there is no retrievable evidence, it reports insufficient evidence rather than inventing policy. Policy explanations and actions are deterministic; GPT output is never used to create or alter policy conclusions.

The `CreditReviewOrchestrator` passes one agent's structured output to the next. Severe missed-payment and low-score rules override optimistic summaries. Proposed limit changes use fixed, explainable rules: increase by 15% subject to a two-month-income cap, reduce by 20% with a $500 floor, maintain the current limit, or set a suspended facility to $0.

## Installation

From the project root:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run the app:

```powershell
streamlit run src/app.py
```

Run tests without Azure credentials or API usage:

```powershell
python -m pytest -q
```

## Presentation and Screenshots

The 10-slide presentation is saved at `presentation/AI_Credit_Limit_Review_Capstone.pptx`. It covers the problem and solution, architecture, agents, workflow, technology stack, RAG and safeguards, application demonstration, testing, GitHub Copilot usage, and limitations. Screenshots are saved as `screenshots/application-output.png` and `screenshots/vscode-project-overview.png`.

To regenerate the deck, install its isolated dependency and run the builder:

```powershell
python -m pip install -r presentation/requirements.txt
python presentation/build_presentation.py
```

## Azure Configuration

Copy `.env.example` to `.env` or edit the ignored local `.env` file. Set `AZURE_AI_ENDPOINT`, `AZURE_AI_KEY`, `AZURE_AI_REGION`, and `AZURE_OPENAI_DEPLOYMENT` to the values for your existing resource and deployment. The app uses `AZURE_OPENAI_API_VERSION` if set, otherwise `2024-12-01-preview`. Azure is optional: without credentials the deterministic demo remains fully usable. If an Azure request fails, the system logs the failure and keeps its deterministic explanation and recommendation.

**Credential hygiene:** a key pasted into a chat should be treated as exposed. Revoke/rotate it in Azure before use, then place the replacement only in your local ignored `.env`; do not commit it.

## Demo Workflow

1. Select one of the fictional customers.
2. Inspect the financial profile and click **Analyze Customer**.
3. Review the ratios, risk level, applicable policy excerpts, violations, and proposed limit.
4. Download the final report as JSON.

Example scenarios include strong profiles (C001, C002, C021), irregular income and elevated utilization (C011, C013), and multiple missed payments (C015-C017). With the current deterministic rules, C001 is eligible for an increase; a profile with four missed payments is escalated to suspension.

Example report shape:

```json
{
  "customer_id": "C001",
  "recommendation": "INCREASE",
  "risk_level": "LOW",
  "current_credit_limit": 12000,
  "recommended_credit_limit": 13800
}
```

Exact report text and applicable policy retrieval scores are generated at runtime. Policies are fictional and rules are deliberately simplified.

## Limitations and Future Enhancements

- The dataset uses a single missed-payment count without separate six- and twelve-month windows; zero misses is a conservative proxy for the increase rule, and production use would require dated repayment events.
- Expenses are used as a DTI proxy; actual debt obligations are not in the sample schema.
- TF-IDF is a lightweight lexical embedding method, not a semantic embedding model. FAISS is used for nearest-neighbor search; a managed vector store or validated embedding model may be preferable at scale.
- Limit changes and thresholds are illustrative, not calibrated or approved for real credit decisions.
- Future work could add human approval, explainability audits, data lineage, time-windowed payment history, accessibility checks, model monitoring, and institution-approved policy governance.