from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class CampaignStatus(str, Enum):
    DRAFT = "draft"
    STRUCTURED = "structured"
    PROGRAM_DESIGNED = "program_designed"
    VALIDATED = "validated"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    SETUP = "setup"
    LIVE = "live"
    CLOSING = "closing"
    CLOSED = "closed"


class ApprovalType(str, Enum):
    PROGRAM_DESIGN = "program_design"
    BUDGET = "budget"
    GO_LIVE = "go_live"
    POST_LAUNCH_CHANGE = "post_launch_change"
    SETTLEMENT = "settlement"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class OrderBrief(BaseModel):
    client_name: str = ""
    industry_sector: str = ""
    so_number: str = ""
    so_copy: str = ""
    campaign_type: str = ""
    campaign_duration: str = ""
    sub_type_pop: str = ""
    assets_to_deliver: str = ""
    campaign_rules_guardrails: str = ""
    go_live_date: str = ""
    important_points: str = ""
    delivery_mechanic: str = ""
    tech_type: str = ""
    reward_type: str = ""
    cap_limits: str = ""


MANDATORY_OB_FIELDS = [
    "client_name",
    "industry_sector",
    "so_number",
    "so_copy",
    "campaign_type",
    "campaign_duration",
    "sub_type_pop",
    "assets_to_deliver",
    "campaign_rules_guardrails",
    "go_live_date",
    "important_points",
]


class OrderBriefValidation(BaseModel):
    is_complete: bool
    missing_fields: list[str]
    red_flags: list[str]


class CampaignCreate(BaseModel):
    order_brief: OrderBrief
    raw_input: str | None = None


class CampaignUpdate(BaseModel):
    order_brief: OrderBrief | None = None
    status: CampaignStatus | None = None


class CampaignResponse(BaseModel):
    id: str
    status: CampaignStatus
    order_brief: OrderBrief
    ob_validation: OrderBriefValidation | None = None
    structured_brief: dict[str, Any] | None = None
    program_design: dict[str, Any] | None = None
    validation_result: dict[str, Any] | None = None
    agent_run_id: str | None = None
    created_at: datetime
    updated_at: datetime


class ApprovalCreate(BaseModel):
    campaign_id: str
    approval_type: ApprovalType
    notes: str = ""


class ApprovalDecision(BaseModel):
    status: ApprovalStatus
    decided_by: str = "user"
    notes: str = ""


class ApprovalResponse(BaseModel):
    id: str
    campaign_id: str
    approval_type: ApprovalType
    status: ApprovalStatus
    notes: str
    decided_by: str | None
    created_at: datetime
    updated_at: datetime


class KnowledgeChunkCreate(BaseModel):
    layer: str
    sector: str = "FMCG"
    title: str
    content: str
    tags: list[str] = Field(default_factory=list)


class KnowledgeChunkResponse(BaseModel):
    id: str
    layer: str
    sector: str
    title: str
    content: str
    tags: list[str]
    created_at: datetime


class AgentRunRequest(BaseModel):
    campaign_id: str


class AgentRunResponse(BaseModel):
    run_id: str
    campaign_id: str
    status: str
    state: dict[str, Any]
    messages: list[str]


class HealthResponse(BaseModel):
    status: str
    app: str
