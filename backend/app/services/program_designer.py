from app.db.memory import db
from app.models.schemas import OrderBrief


def design_program(ob: OrderBrief, structured: dict) -> dict:
    sector = ob.industry_sector or "FMCG"
    campaign = (ob.campaign_type or "").lower()
    pop = (ob.sub_type_pop or "").lower()
    tech = (ob.tech_type or "Microsite").strip()
    reward = (ob.reward_type or "Cashback").strip()

    validation_method = "bill_upload"
    if "code" in pop or "unique" in pop:
        validation_method = "unique_code"
    elif "bill" in pop:
        validation_method = "bill_upload"

    kb = db.search_knowledge("assured cashback", sector=sector, limit=6)
    tasks = _playbook_tasks(validation_method, tech)

    return {
        "program_type": "Assured Cashback" if "cashback" in campaign or "assured" in campaign else ob.campaign_type,
        "medium": tech,
        "validation_method": validation_method,
        "reward_logic": {
            "type": reward,
            "assured": True,
            "caps": ob.cap_limits or "Per user: 1 payout; campaign budget per OB/estimate",
        },
        "user_journey": [
            "Entry via QR / URL / SMS / WhatsApp",
            "Mobile + OTP",
            f"POP: {validation_method}",
            "Backend validation",
            "Assured reward trigger",
            "Confirmation message",
        ],
        "validation_rules": _validation_rules(validation_method),
        "finance_checks": [
            "Budget cap locked pre-launch",
            "No duplicate payout (code/bill/user)",
            "OTP + valid POP before payout",
            "Daily reconciliation",
        ],
        "legal": {
            "tnc_source": "T&C dossier – Assured Cashback",
            "customize": ["dates", "mechanics", "caps"],
            "approval": "Delivery Team if deviation",
        },
        "workflow_tasks": tasks,
        "kb_citations": [{"id": k["id"], "title": k["title"]} for k in kb],
    }


def _validation_rules(method: str) -> list[str]:
    if method == "unique_code":
        return [
            "Code ≥12 alphanumeric, exists in master DB, single-use",
            "Reject special characters unless approved",
            "Flag same code across IPs/regions",
        ]
    return [
        "Bill JPG/PNG/PDF, readable, full frame",
        "OCR: date, brand, retailer; within campaign period",
        "Duplicate check: hash, bill number, store combo",
        "Low confidence → manual review",
    ]


def _playbook_tasks(pop_method: str, tech: str) -> list[dict]:
    base = [
        {"phase": 1, "task": "Sales → CS handover validation", "owner": "CS"},
        {"phase": 1, "task": "Campaign initiation call", "owner": "CS"},
        {"phase": 2, "task": "Code generation request" if pop_method == "unique_code" else "Bill validation rules config", "owner": "Operations"},
        {"phase": 2, "task": "QR generation + URL test", "owner": "Tech"},
        {"phase": 2, "task": f"{tech} setup (flow, caps, T&C)", "owner": "Tech"},
        {"phase": 2, "task": "Reward procurement / funding", "owner": "Finance"},
        {"phase": 3, "task": "Internal testing (full journey)", "owner": "CS"},
        {"phase": 3, "task": "Client testing + go-live deck", "owner": "CS"},
        {"phase": 4, "task": "Go-live mail + MIS setup", "owner": "CS"},
    ]
    return base
