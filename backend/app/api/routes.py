from fastapi import APIRouter, HTTPException

from app.agents.graph import run_campaign_pipeline
from app.db.memory import db
from app.models.schemas import (
    AgentRunRequest,
    AgentRunResponse,
    ApprovalCreate,
    ApprovalDecision,
    ApprovalResponse,
    CampaignCreate,
    CampaignResponse,
    CampaignUpdate,
    HealthResponse,
    KnowledgeChunkCreate,
    KnowledgeChunkResponse,
    OrderBrief,
)
from app.services.ob_validator import validate_order_brief

router = APIRouter()


def _campaign_response(rec: dict) -> CampaignResponse:
    return CampaignResponse(
        id=rec["id"],
        status=rec["status"],
        order_brief=OrderBrief(**rec["order_brief"]),
        ob_validation=rec.get("ob_validation"),
        structured_brief=rec.get("structured_brief"),
        program_design=rec.get("program_design"),
        validation_result=rec.get("validation_result"),
        agent_run_id=rec.get("agent_run_id"),
        created_at=rec["created_at"],
        updated_at=rec["updated_at"],
    )


@router.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", app="BigCity OS")


@router.get("/campaigns", response_model=list[CampaignResponse])
def list_campaigns():
    return [_campaign_response(c) for c in db.list_campaigns()]


@router.post("/campaigns", response_model=CampaignResponse, status_code=201)
def create_campaign(body: CampaignCreate):
    rec = db.create_campaign(
        body.order_brief.model_dump(),
        raw_input=body.raw_input,
    )
    validation = validate_order_brief(body.order_brief)
    db.update_campaign(rec["id"], ob_validation=validation.model_dump())
    rec = db.get_campaign(rec["id"])
    return _campaign_response(rec)


@router.get("/campaigns/{campaign_id}", response_model=CampaignResponse)
def get_campaign(campaign_id: str):
    rec = db.get_campaign(campaign_id)
    if not rec:
        raise HTTPException(404, "Campaign not found")
    return _campaign_response(rec)


@router.patch("/campaigns/{campaign_id}", response_model=CampaignResponse)
def update_campaign(campaign_id: str, body: CampaignUpdate):
    fields = {}
    if body.order_brief:
        fields["order_brief"] = body.order_brief.model_dump()
        fields["ob_validation"] = validate_order_brief(body.order_brief).model_dump()
    if body.status:
        fields["status"] = body.status.value
    rec = db.update_campaign(campaign_id, **fields)
    if not rec:
        raise HTTPException(404, "Campaign not found")
    return _campaign_response(rec)


@router.post("/campaigns/{campaign_id}/validate-ob")
def validate_ob(campaign_id: str):
    rec = db.get_campaign(campaign_id)
    if not rec:
        raise HTTPException(404, "Campaign not found")
    validation = validate_order_brief(OrderBrief(**rec["order_brief"]))
    db.update_campaign(campaign_id, ob_validation=validation.model_dump())
    return validation


@router.post("/agents/run", response_model=AgentRunResponse)
def run_agents(body: AgentRunRequest):
    try:
        result = run_campaign_pipeline(body.campaign_id)
    except ValueError as e:
        raise HTTPException(404, str(e)) from e
    return AgentRunResponse(**result)


@router.get("/agents/runs/{run_id}")
def get_agent_run(run_id: str):
    run = db.get_agent_run(run_id)
    if not run:
        raise HTTPException(404, "Agent run not found")
    return run


@router.get("/approvals", response_model=list[ApprovalResponse])
def list_approvals(campaign_id: str | None = None):
    return [ApprovalResponse(**a) for a in db.list_approvals(campaign_id)]


@router.post("/approvals", response_model=ApprovalResponse, status_code=201)
def create_approval(body: ApprovalCreate):
    rec = db.create_approval(
        body.campaign_id,
        body.approval_type.value,
        body.notes,
    )
    if not rec:
        raise HTTPException(404, "Campaign not found")
    return ApprovalResponse(**rec)


@router.post("/approvals/{approval_id}/decide", response_model=ApprovalResponse)
def decide_approval(approval_id: str, body: ApprovalDecision):
    rec = db.decide_approval(
        approval_id,
        body.status.value,
        body.decided_by,
        body.notes,
    )
    if not rec:
        raise HTTPException(404, "Approval not found")

    if body.status.value == "approved":
        pending = [a for a in db.list_approvals(rec["campaign_id"]) if a["status"] == "pending"]
        if not pending:
            db.update_campaign(rec["campaign_id"], status="approved")

    return ApprovalResponse(**rec)


@router.get("/knowledge", response_model=list[KnowledgeChunkResponse])
def list_knowledge(sector: str | None = None, layer: str | None = None, q: str | None = None):
    return [KnowledgeChunkResponse(**k) for k in db.list_knowledge(sector, layer, q)]


@router.post("/knowledge", response_model=KnowledgeChunkResponse, status_code=201)
def create_knowledge(body: KnowledgeChunkCreate):
    rec = db.create_knowledge(body.model_dump())
    return KnowledgeChunkResponse(**rec)
