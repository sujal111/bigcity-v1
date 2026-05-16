from app.models.schemas import OrderBrief


def validate_program(ob: OrderBrief, program: dict, structured: dict) -> dict:
    issues: list[str] = []
    warnings: list[str] = []
    score = 100

    validation = structured.get("validation", {})
    if not validation.get("is_complete"):
        issues.append("Order Brief incomplete – cannot proceed to launch")
        score -= 40

    for flag in validation.get("red_flags", []):
        if "Missing mandatory" in flag:
            continue
        warnings.append(flag)
        score -= 5

    method = program.get("validation_method")
    guardrails = (ob.campaign_rules_guardrails or "").lower()
    if method == "unique_code" and "12" not in guardrails and "alphanumeric" not in guardrails:
        warnings.append("Code format guardrail not explicit in OB")
        score -= 10

    if not (ob.cap_limits or "").strip():
        warnings.append("Cap limits not specified – finance approval required")
        score -= 15

    if not (ob.go_live_date or "").strip():
        issues.append("Go-live date missing")
        score -= 20

    budget_ok = bool(ob.cap_limits or ob.campaign_rules_guardrails)
    fraud_risk = "medium" if method == "bill_upload" else "low"
    if method == "bill_upload":
        fraud_risk = "medium-high"

    passed = len(issues) == 0 and score >= 60

    return {
        "passed": passed,
        "health_score": max(0, min(100, score)),
        "issues": issues,
        "warnings": warnings,
        "finance": {
            "budget_defined": budget_ok,
            "recommendation": "Lock budget and per-user cap before go-live approval",
        },
        "fraud": {
            "risk_level": fraud_risk,
            "controls": program.get("validation_rules", []),
        },
        "requires_human_approval": True,
        "approval_types": ["program_design", "budget", "go_live"],
    }
