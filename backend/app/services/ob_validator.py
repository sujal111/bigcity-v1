from app.db.memory import db
from app.models.schemas import MANDATORY_OB_FIELDS, OrderBrief, OrderBriefValidation


def validate_order_brief(ob: OrderBrief) -> OrderBriefValidation:
    missing: list[str] = []
    red_flags: list[str] = []

    data = ob.model_dump()
    for field in MANDATORY_OB_FIELDS:
        value = (data.get(field) or "").strip()
        if not value:
            missing.append(field)

    campaign_type = (ob.campaign_type or "").lower()
    if "cashback" in campaign_type or "assured" in campaign_type:
        if not (ob.delivery_mechanic or "").strip():
            red_flags.append("delivery_mechanic recommended for Assured Cashback")
        if not (ob.tech_type or "").strip():
            red_flags.append("tech_type recommended (Microsite / WhatsApp)")
        pop = (ob.sub_type_pop or "").lower()
        if pop and "code" in pop:
            if "12" not in (ob.campaign_rules_guardrails or "").lower():
                red_flags.append(
                    "Unique code campaigns require ≥12 alphanumeric rule in guardrails"
                )

    if missing:
        red_flags.insert(0, f"Missing mandatory OB fields: {', '.join(missing)}")

    return OrderBriefValidation(
        is_complete=len(missing) == 0,
        missing_fields=missing,
        red_flags=red_flags,
    )


def structure_brief(ob: OrderBrief, raw_input: str | None = None) -> dict:
    validation = validate_order_brief(ob)
    sector = ob.industry_sector or "FMCG"
    kb_hits = db.search_knowledge(
        query=f"{ob.campaign_type} {ob.sub_type_pop} {ob.reward_type}",
        sector=sector,
        limit=5,
    )
    return {
        "client": ob.client_name,
        "sector": sector,
        "so_number": ob.so_number,
        "campaign_type": ob.campaign_type,
        "duration": ob.campaign_duration,
        "pop_mechanic": ob.sub_type_pop,
        "delivery_mechanic": ob.delivery_mechanic,
        "tech_type": ob.tech_type,
        "reward_type": ob.reward_type,
        "go_live": ob.go_live_date,
        "assets": ob.assets_to_deliver,
        "guardrails": ob.campaign_rules_guardrails,
        "notes": ob.important_points,
        "validation": validation.model_dump(),
        "kb_references": [{"id": k["id"], "title": k["title"], "layer": k["layer"]} for k in kb_hits],
        "raw_input_excerpt": (raw_input or "")[:500] or None,
    }
