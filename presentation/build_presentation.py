"""Build the capstone presentation from project facts and captured screenshots."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path(__file__).resolve().parent / "AI_Credit_Limit_Review_Capstone.pptx"
APP_SCREENSHOT = ROOT / "screenshots" / "application-output.png"

INK = "173B3D"
TEAL = "087E78"
MINT = "D8ECE7"
CORAL = "E57B5A"
GOLD = "E6B85C"
PAPER = "F4F5F1"
WHITE = "FFFFFF"
MUTED = "597174"
PALE = "E8EFEB"


def color(value: str) -> RGBColor:
    return RGBColor.from_string(value)


def background(slide, value: str) -> None:
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color(value)


def rect(slide, x, y, w, h, fill: str, rounded: bool = False, line: str | None = None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    shape.line.color.rgb = color(line or fill)
    if rounded:
        shape.adjustments[0] = 0.08
    return shape


def add_text(slide, x, y, w, h, value: str, size=18, fill=INK, bold=False,
             font="Aptos", align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.02)
    frame.margin_right = Inches(0.02)
    frame.margin_top = Inches(0.02)
    frame.margin_bottom = Inches(0.02)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = value
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color(fill)
    return shape


def footer(slide, number: int) -> None:
    add_text(slide, 0.58, 7.13, 5.2, 0.18, "CAPSTONE PROJECT  /  FICTIONAL DATA", 9, MUTED, True)
    add_text(slide, 12.35, 7.10, 0.4, 0.22, f"{number:02d}", 10, TEAL, True, align=PP_ALIGN.RIGHT)


def content_slide(prs, number: int, section: str, title: str, subtitle: str = ""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background(slide, PAPER)
    rect(slide, 0, 0, 0.14, 7.5, TEAL)
    add_text(slide, 0.62, 0.38, 6, 0.24, section.upper(), 10, TEAL, True)
    add_text(slide, 0.62, 0.78, 12, 0.58, title, 30, INK, True, "Aptos Display")
    if subtitle:
        add_text(slide, 0.65, 1.42, 11.9, 0.42, subtitle, 14, MUTED)
    footer(slide, number)
    return slide


def card(slide, x, y, w, h, title, body, accent=TEAL, body_size=15):
    rect(slide, x, y, w, h, WHITE, True, PALE)
    rect(slide, x, y, 0.07, h, accent)
    add_text(slide, x + 0.23, y + 0.18, w - 0.42, 0.32, title, 17, INK, True)
    add_text(slide, x + 0.23, y + 0.62, w - 0.42, h - 0.78, body, body_size, MUTED)


def bullets(slide, x, y, w, items, size=16, gap=0.58):
    for index, item in enumerate(items):
        top = y + index * gap
        rect(slide, x, top + 0.1, 0.09, 0.09, TEAL, True)
        add_text(slide, x + 0.2, top, w - 0.2, gap, item, size, INK)


def cover(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background(slide, INK)
    rect(slide, 8.55, 0, 4.78, 7.5, TEAL)
    rect(slide, 9.15, 1.08, 3.55, 2.0, MINT, True)
    add_text(slide, 9.45, 1.42, 2.95, 0.38, "REVIEW STATUS", 11, TEAL, True)
    add_text(slide, 9.45, 1.92, 2.95, 0.6, "INCREASE", 27, INK, True, "Aptos Display")
    add_text(slide, 9.45, 2.62, 2.95, 0.28, "LOW FINANCIAL RISK", 11, MUTED, True)
    rect(slide, 9.15, 3.42, 1.65, 1.16, WHITE, True)
    rect(slide, 11.05, 3.42, 1.65, 1.16, WHITE, True)
    add_text(slide, 9.35, 3.62, 1.3, 0.22, "CURRENT LIMIT", 9, MUTED, True)
    add_text(slide, 9.35, 3.98, 1.3, 0.4, "$12,000", 19, INK, True)
    add_text(slide, 11.25, 3.62, 1.3, 0.22, "PROPOSED", 9, MUTED, True)
    add_text(slide, 11.25, 3.98, 1.3, 0.4, "$13,800", 19, INK, True)
    add_text(slide, 0.8, 0.82, 6.8, 0.3, "AI + POLICY EVIDENCE", 12, GOLD, True)
    add_text(slide, 0.8, 1.55, 7.1, 1.65, "AI-Powered\nCredit Limit Review", 37, WHITE, True, "Aptos Display")
    add_text(slide, 0.84, 3.48, 6.6, 0.78, "A transparent multi-agent capstone for reviewing\nfictional customer credit profiles.", 20, "D8E6E2")
    rect(slide, 0.84, 5.35, 5.55, 0.03, GOLD)
    add_text(slide, 0.84, 5.62, 6.4, 0.42, "FINANCIAL ANALYSIS  /  POLICY RAG  /  SAFETY RULES", 11, "BBD0CC", True)
    add_text(slide, 0.84, 6.75, 4, 0.25, "CAPSTONE PRESENTATION", 10, "BBD0CC", True)


def problem(prs):
    slide = content_slide(prs, 2, "01  /  Context", "Why review credit limits?", "A reviewer needs a decision that is consistent, explainable, and tied to evidence.")
    card(slide, 0.75, 2.12, 5.55, 3.75, "The problem", "Manual reviews require analysts to combine income, spending, balances, repayment behavior, and policy text.\n\nThat makes a fast, consistent explanation difficult, especially when risk signals conflict.", CORAL, 17)
    card(slide, 6.72, 2.12, 5.75, 3.75, "The proposed solution", "A two-agent workflow computes financial indicators, retrieves relevant fictional policy clauses, and applies explicit safety rules.\n\nThe result is a structured recommendation with supporting evidence for human review.", TEAL, 17)
    add_text(slide, 0.88, 6.22, 11.6, 0.4, "INCREASE    MAINTAIN    REDUCE    SUSPEND", 18, TEAL, True, align=PP_ALIGN.CENTER)


def architecture(prs):
    slide = content_slide(prs, 3, "02  /  Architecture", "A small, auditable pipeline", "Azure writes an optional financial explanation; deterministic code controls policy outcomes.")
    nodes = [
        (0.72, 2.5, 2.05, 1.02, "Customer CSV", "Pandas", MINT),
        (3.15, 2.5, 2.05, 1.02, "Streamlit UI", "Selection + report", WHITE),
        (5.58, 2.5, 2.2, 1.02, "Orchestrator", "Route agent outputs", MINT),
        (8.18, 1.92, 2.1, 1.02, "Financial agent", "Ratios + summary", WHITE),
        (8.18, 3.2, 2.1, 1.02, "Policy agent", "RAG + rules", WHITE),
        (10.68, 2.5, 1.95, 1.02, "Safety checks", "Final action", "FCE5D8"),
    ]
    for x, y, w, h, heading, detail, fill in nodes:
        rect(slide, x, y, w, h, fill, True, PALE)
        add_text(slide, x + 0.12, y + 0.19, w - 0.24, 0.27, heading, 15, INK, True, align=PP_ALIGN.CENTER)
        add_text(slide, x + 0.12, y + 0.56, w - 0.24, 0.25, detail, 10, MUTED, align=PP_ALIGN.CENTER)
    for x1, y1, x2, y2 in [(2.77, 3.01, 3.15, 3.01), (5.2, 3.01, 5.58, 3.01), (7.78, 2.85, 8.18, 2.43), (7.78, 3.12, 8.18, 3.7), (10.28, 2.43, 10.68, 2.87), (10.28, 3.7, 10.68, 3.16)]:
        slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)).line.color.rgb = color(TEAL)
    rect(slide, 1.7, 4.85, 4.4, 0.88, WHITE, True, PALE)
    add_text(slide, 1.92, 5.08, 4, 0.4, "Credit policies  →  TF-IDF  →  FAISS retrieval", 15, INK, True, align=PP_ALIGN.CENTER)
    slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(9.2), Inches(4.22), Inches(5.85), Inches(4.85)).line.color.rgb = color(TEAL)
    rect(slide, 7.02, 5.02, 4.8, 0.62, INK, True)
    add_text(slide, 7.22, 5.19, 4.4, 0.28, "Azure OpenAI GPT-4.1-mini · optional narration", 13, WHITE, True, align=PP_ALIGN.CENTER)
    add_text(slide, 0.85, 6.18, 11.7, 0.35, "Output: a structured credit review with recommendation, limit, risk, policy IDs, and explanation.", 15, MUTED, align=PP_ALIGN.CENTER)


def stack(prs):
    slide = content_slide(prs, 4, "03  /  Technology", "Practical tools, minimal machinery", "The retrieval index is local; no separate embedding service is needed.")
    items = [
        (0.75, 2.16, "Python 3.11+", "Agent logic, validation, and orchestration.", TEAL),
        (3.9, 2.16, "Pandas", "Loads the fictional customer dataset.", CORAL),
        (7.05, 2.16, "Streamlit", "Dashboard, metrics, and JSON download.", GOLD),
        (10.2, 2.16, "Azure OpenAI", "GPT-4.1-mini for optional narrative.", TEAL),
        (2.28, 4.15, "scikit-learn TF-IDF", "Local text vectors for policy chunks.", GOLD),
        (5.43, 4.15, "FAISS CPU", "Nearest-neighbor search over policy vectors.", TEAL),
        (8.58, 4.15, "pytest + dotenv", "Offline tests and local configuration.", CORAL),
    ]
    for x, y, heading, detail, accent in items:
        card(slide, x, y, 2.65, 1.48, heading, detail, accent, 12)


def agents(prs):
    slide = content_slide(prs, 5, "04  /  Specialized agents", "Two agents, separate responsibilities", "The model explains a computed assessment; it does not calculate ratios or invent policy.")
    card(slide, 0.8, 2.06, 5.7, 3.95, "01  Financial Analysis Agent", "INPUT\nCustomer income, expenses, limit, balance, score, and repayment fields.\n\nCOMPUTES IN PYTHON\nDTI proxy, utilization, disposable income, and balance-to-income ratio.\n\nRETURNS\nHealth level, positive factors, risks, and a concise explanation.", TEAL, 15)
    card(slide, 6.82, 2.06, 5.7, 3.95, "02  Credit Policy Agent", "INPUT\nStructured financial assessment and customer details.\n\nRETRIEVES + EVALUATES\nRelevant policy chunks, explicit thresholds, and policy violations.\n\nRETURNS\nEligibility, policy IDs, supporting text, and a rule-based action.", CORAL, 15)
    add_text(slide, 1.02, 6.35, 11.2, 0.34, "Policy actions are deterministic. Retrieved source text is returned for auditability.", 15, TEAL, True, align=PP_ALIGN.CENTER)


def workflow(prs):
    slide = content_slide(prs, 6, "05  /  Multi-agent workflow", "From customer record to review report", "Each stage hands a typed, inspectable result to the next.")
    steps = [(0.8, "01", "Select", "Load customer record"), (2.82, "02", "Analyze", "Calculate ratios + risk"), (4.84, "03", "Retrieve", "Search fictional policies"), (6.86, "04", "Evaluate", "Apply policy thresholds"), (8.88, "05", "Safeguard", "Override severe violations"), (10.9, "06", "Report", "Show evidence + limit")]
    for x, number, title, detail in steps:
        rect(slide, x, 2.73, 1.62, 2.15, WHITE, True, PALE)
        add_text(slide, x + 0.15, 2.97, 1.3, 0.35, number, 20, CORAL if number in {"05", "06"} else TEAL, True, align=PP_ALIGN.CENTER)
        add_text(slide, x + 0.12, 3.48, 1.38, 0.3, title, 16, INK, True, align=PP_ALIGN.CENTER)
        add_text(slide, x + 0.13, 3.93, 1.36, 0.66, detail, 11, MUTED, align=PP_ALIGN.CENTER)
    for x in [2.48, 4.5, 6.52, 8.54, 10.56]:
        slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(3.82), Inches(x + 0.27), Inches(3.82)).line.color.rgb = color(TEAL)
    rect(slide, 1.45, 5.55, 10.45, 0.64, MINT, True)
    add_text(slide, 1.7, 5.74, 9.95, 0.25, "Final action: INCREASE  /  MAINTAIN  /  REDUCE  /  SUSPEND", 15, INK, True, align=PP_ALIGN.CENTER)


def rag(prs):
    slide = content_slide(prs, 7, "06  /  Retrieval + safeguards", "Ground policy conclusions in retrieved text", "This prototype uses fictional rules only; policy evidence is not generated by the language model.")
    card(slide, 0.8, 2.02, 3.75, 3.62, "Retrieve", "Split policy documents by CP-ID.\n\nCreate local TF-IDF vectors.\n\nRank chunks with FAISS inner-product search.", TEAL, 15)
    card(slide, 4.8, 2.02, 3.75, 3.62, "Evaluate", "Check explicit score, utilization, DTI-proxy, account-age, and missed-payment thresholds.\n\nReturn applicable CP-IDs and exact supporting clauses.", GOLD, 15)
    card(slide, 8.8, 2.02, 3.75, 3.62, "Protect", "Severe missed-payment signals trigger reduction or suspension.\n\nMissing evidence blocks increases.\n\nLLM narration cannot override rules.", CORAL, 15)
    add_text(slide, 0.98, 6.03, 11.3, 0.5, "Monthly expenses ÷ monthly income is a demo DTI proxy, not verified debt-service DTI.", 14, MUTED, True, align=PP_ALIGN.CENTER)


def demo(prs):
    slide = content_slide(prs, 8, "07  /  Application demonstration", "A review that can be inspected", "C001 is a fictional example selected to demonstrate a policy-supported increase.")
    if APP_SCREENSHOT.exists():
        slide.shapes.add_picture(str(APP_SCREENSHOT), Inches(0.65), Inches(2.55), width=Inches(8.35))
    else:
        rect(slide, 0.65, 1.95, 8.35, 4.7, WHITE, True, PALE)
        add_text(slide, 1.0, 3.2, 7.65, 1.0, "Application screenshot is generated at\nscreenshots/application-output.png", 20, MUTED, align=PP_ALIGN.CENTER)
    rect(slide, 9.35, 2.06, 3.28, 1.1, MINT, True)
    add_text(slide, 9.6, 2.28, 2.8, 0.26, "RECOMMENDATION", 10, TEAL, True)
    add_text(slide, 9.6, 2.65, 2.8, 0.35, "INCREASE", 21, INK, True)
    card(slide, 9.35, 3.42, 3.28, 1.18, "Limit", "$12,000 → $13,800", CORAL, 15)
    card(slide, 9.35, 4.77, 3.28, 1.18, "Evidence", "LOW risk · 46.7% DTI proxy\n15% utilization · CP001 + CP006", TEAL, 12)


def testing(prs):
    slide = content_slide(prs, 9, "08  /  Testing", "Validated without Azure credits", "All tests use deterministic mode; numerical values are calculated in Python.")
    rect(slide, 0.85, 2.12, 3.1, 2.25, INK, True)
    add_text(slide, 1.15, 2.5, 2.5, 0.85, "12", 48, WHITE, True, "Aptos Display", PP_ALIGN.CENTER)
    add_text(slide, 1.1, 3.52, 2.6, 0.35, "TESTS PASSING", 12, "D8E6E2", True, align=PP_ALIGN.CENTER)
    bullets(slide, 4.55, 2.2, 7.5, [
        "Ratio calculations, invalid and missing inputs, and risk classification",
        "RAG retrieval and policy eligibility / violation behavior",
        "Increase and suspension decisions with deterministic safety checks",
        "22-row sample dataset and end-to-end orchestrator report",
    ], size=16, gap=0.72)
    rect(slide, 4.58, 5.62, 7.6, 0.63, MINT, True)
    add_text(slide, 4.8, 5.81, 7.16, 0.24, "Run:  .venv\\Scripts\\python.exe -m pytest -q", 13, INK, True)


def copilot(prs):
    slide = content_slide(prs, 10, "09  /  Development notes", "GitHub Copilot in the build", "Copilot accelerated implementation; human review kept the decision path explainable.")
    card(slide, 0.82, 2.0, 5.7, 2.25, "Used for", "Project scaffolding, agent and UI implementation, test authoring, debugging, and documentation.", TEAL, 16)
    card(slide, 6.82, 2.0, 5.7, 2.25, "Human-checked", "Financial formulas, policy thresholds, credential handling, test results, and browser behavior.", CORAL, 16)
    rect(slide, 0.82, 4.67, 11.7, 1.25, INK, True)
    add_text(slide, 1.12, 4.91, 11.1, 0.32, "LIMITATIONS", 11, GOLD, True)
    add_text(slide, 1.12, 5.3, 11, 0.44, "Fictional policy only · DTI is a proxy · payment periods are not time-windowed · recommendations require human review.", 14, WHITE)
    add_text(slide, 0.96, 6.35, 11.3, 0.28, "Never commit .env. Rotate any key shared in chat before Azure use.", 13, TEAL, True, align=PP_ALIGN.CENTER)


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "AI-Powered Credit Limit Review System"
    prs.core_properties.subject = "Capstone project presentation"
    prs.core_properties.author = "Credit Review Capstone Team"
    cover(prs)
    problem(prs)
    architecture(prs)
    stack(prs)
    agents(prs)
    workflow(prs)
    rag(prs)
    demo(prs)
    testing(prs)
    copilot(prs)
    prs.save(OUTPUT)
    print(f"Created {OUTPUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()