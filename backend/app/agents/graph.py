from __future__ import annotations

import operator
import uuid
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, StateGraph

from app.db.memory import db
from app.models.schemas import OrderBrief
from app.services.ob_validator import structure_brief, validate_order_brief
from app.services.program_designer import design_program
from app.services.risk_validator import validate_program


class AgentState(TypedDict):
    campaign_id: str
    order_brief: dict
    raw_input: str | None
    messages: Annotated[list[str], operator.add]
    ob_validation: dict | None
    structured_brief: dict | None
    program_design: dict | None
    validation_result: dict | None
    status: str
    error: str | None


def _ob_from_state(state: AgentState) -> OrderBrief:
    return OrderBrief(**state["order_brief"])


def input_structuring_node(state: AgentState) -> dict:
    ob = _ob_from_state(state)
    validation = validate_order_brief(ob)
    structured = structure_brief(ob, state.get("raw_input"))
    msgs = [
        f"[Input Structuring] OB validation: {'complete' if validation.is_complete else 'INCOMPLETE'}",
    ]
    if validation.missing_fields:
        msgs.append(f"  Missing: {', '.join(validation.missing_fields)}")
    if validation.red_flags:
        msgs.append(f"  Flags: {'; '.join(validation.red_flags)}")
    return {
        "ob_validation": validation.model_dump(),
        "structured_brief": structured,
        "status": "structured" if validation.is_complete else "draft",
        "messages": msgs,
    }


def program_design_node(state: AgentState) -> dict:
    ob = _ob_from_state(state)
    structured = state.get("structured_brief") or {}
    program = design_program(ob, structured)
    return {
        "program_design": program,
        "status": "program_designed",
        "messages": [
            f"[Program Design] Created {program.get('program_type')} via {program.get('medium')}",
            f"  POP: {program.get('validation_method')} | Tasks: {len(program.get('workflow_tasks', []))}",
        ],
    }


def validation_risk_node(state: AgentState) -> dict:
    ob = _ob_from_state(state)
    program = state.get("program_design") or {}
    structured = state.get("structured_brief") or {}
    result = validate_program(ob, program, structured)
    status = "pending_approval" if result["passed"] else "validated"
    if not result["passed"]:
        status = "draft"
    return {
        "validation_result": result,
        "status": "pending_approval" if result["passed"] else "draft",
        "messages": [
            f"[Validation & Risk] {'PASSED' if result['passed'] else 'BLOCKED'} – score {result['health_score']}",
            f"  Issues: {len(result['issues'])} | Warnings: {len(result['warnings'])}",
        ],
    }


def knowledge_retrieval_node(state: AgentState) -> dict:
    ob = _ob_from_state(state)
    query = f"{ob.campaign_type} {ob.sub_type_pop}"
    hits = db.search_knowledge(query, sector=ob.industry_sector or None, limit=3)
    titles = ", ".join(h["title"] for h in hits) or "none"
    return {
        "messages": [f"[Knowledge Retrieval] Referenced: {titles}"],
    }


def route_after_input(state: AgentState) -> str:
    v = state.get("ob_validation") or {}
    if v.get("is_complete"):
        return "program_design"
    return "end_incomplete"


def build_campaign_graph():
    graph = StateGraph(AgentState)

    graph.add_node("knowledge_retrieval", knowledge_retrieval_node)
    graph.add_node("input_structuring", input_structuring_node)
    graph.add_node("program_design", program_design_node)
    graph.add_node("validation_risk", validation_risk_node)

    graph.set_entry_point("knowledge_retrieval")
    graph.add_edge("knowledge_retrieval", "input_structuring")
    graph.add_conditional_edges(
        "input_structuring",
        route_after_input,
        {"program_design": "program_design", "end_incomplete": END},
    )
    graph.add_edge("program_design", "validation_risk")
    graph.add_edge("validation_risk", END)

    return graph.compile()


campaign_graph = build_campaign_graph()


def run_campaign_pipeline(campaign_id: str) -> dict[str, Any]:
    campaign = db.get_campaign(campaign_id)
    if not campaign:
        raise ValueError(f"Campaign {campaign_id} not found")

    run_id = str(uuid.uuid4())
    initial: AgentState = {
        "campaign_id": campaign_id,
        "order_brief": campaign["order_brief"],
        "raw_input": campaign.get("raw_input"),
        "messages": [],
        "ob_validation": None,
        "structured_brief": None,
        "program_design": None,
        "validation_result": None,
        "status": "draft",
        "error": None,
    }

    final = campaign_graph.invoke(initial)
    messages = list(final.get("messages", []))

    status = final.get("status", "draft")
    db.update_campaign(
        campaign_id,
        status=status,
        ob_validation=final.get("ob_validation"),
        structured_brief=final.get("structured_brief"),
        program_design=final.get("program_design"),
        validation_result=final.get("validation_result"),
        agent_run_id=run_id,
    )

    if final.get("validation_result", {}).get("passed"):
        for atype in ["program_design", "budget"]:
            db.create_approval(campaign_id, atype, notes="Auto-created after agent validation")

    run_record = {
        "campaign_id": campaign_id,
        "status": "completed",
        "state": {
            "ob_validation": final.get("ob_validation"),
            "structured_brief": final.get("structured_brief"),
            "program_design": final.get("program_design"),
            "validation_result": final.get("validation_result"),
            "status": status,
        },
        "messages": messages,
    }
    db.save_agent_run(run_id, run_record)

    return {
        "run_id": run_id,
        "campaign_id": campaign_id,
        "status": "completed",
        "state": run_record["state"],
        "messages": messages,
    }
