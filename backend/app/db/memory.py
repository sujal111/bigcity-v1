from __future__ import annotations

import uuid
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, TypeVar

T = TypeVar("T")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _id() -> str:
    return str(uuid.uuid4())


class InMemoryStore:
    """Thread-unsafe in-memory store for MVP development."""

    def __init__(self) -> None:
        self.campaigns: dict[str, dict[str, Any]] = {}
        self.approvals: dict[str, dict[str, Any]] = {}
        self.knowledge: dict[str, dict[str, Any]] = {}
        self.agent_runs: dict[str, dict[str, Any]] = {}
        self._seed_knowledge()

    def _seed_knowledge(self) -> None:
        seeds = [
            {
                "layer": "templates",
                "sector": "FMCG",
                "title": "Assured Cashback – Overview",
                "content": (
                    "Every eligible participant receives fixed cashback after valid POP. "
                    "No luck factor. Mediums: microsite, WhatsApp. POP: unique code (≥12 alphanumeric) "
                    "or bill upload with OCR validation."
                ),
                "tags": ["assured", "cashback", "campaign_type"],
            },
            {
                "layer": "execution_playbook",
                "sector": "FMCG",
                "title": "Assured Cashback – CS Managed Playbook Phase 1",
                "content": (
                    "PHASE 1: Validate complete OB at handover. Schedule initiation call. "
                    "Align on medium, validation method (code OR bill), flow and deliverables. "
                    "Missing details → RED FLAG to Sales."
                ),
                "tags": ["playbook", "handover", "cs"],
            },
            {
                "layer": "legal",
                "sector": "FMCG",
                "title": "Assured Cashback T&C Rules",
                "content": (
                    "Draft from T&C dossier. Customize dates, mechanics, per-user and campaign caps. "
                    "Deviations require Delivery Team approval. Closure TAT 2–3 days."
                ),
                "tags": ["legal", "tnc"],
            },
            {
                "layer": "financial",
                "sector": "FMCG",
                "title": "Finance Guardrails – Assured Cashback",
                "content": (
                    "Lock budget cap pre-launch. One payout per mobile/UPI/account. "
                    "No duplicate payouts (same bill/code/user). TDS/PAN if cashback > ₹10k. "
                    "Daily reconciliation: entries vs payouts vs budget."
                ),
                "tags": ["finance", "budget", "caps"],
            },
            {
                "layer": "guardrails",
                "sector": "FMCG",
                "title": "Unique Code Validation",
                "content": (
                    "Code must exist in master DB, single-use, mapped to active campaign/SKU. "
                    "Minimum 12 alphanumeric characters. Reject special chars. "
                    "Flag same code from multiple IPs/regions as leakage."
                ),
                "tags": ["pop", "unique_code", "validation"],
            },
            {
                "layer": "guardrails",
                "sector": "FMCG",
                "title": "Bill Upload Validation",
                "content": (
                    "Accept JPG/PNG/PDF. Bill must show brand, date, retailer. "
                    "Within campaign period. Duplicate check via image hash and bill number. "
                    "Low confidence → manual review."
                ),
                "tags": ["pop", "bill_upload", "validation"],
            },
        ]
        for item in seeds:
            kid = _id()
            self.knowledge[kid] = {
                "id": kid,
                **item,
                "created_at": _now(),
            }

    # --- Campaigns ---

    def create_campaign(self, order_brief: dict, raw_input: str | None = None) -> dict:
        cid = _id()
        now = _now()
        record = {
            "id": cid,
            "status": "draft",
            "order_brief": deepcopy(order_brief),
            "raw_input": raw_input,
            "ob_validation": None,
            "structured_brief": None,
            "program_design": None,
            "validation_result": None,
            "agent_run_id": None,
            "created_at": now,
            "updated_at": now,
        }
        self.campaigns[cid] = record
        return deepcopy(record)

    def get_campaign(self, campaign_id: str) -> dict | None:
        rec = self.campaigns.get(campaign_id)
        return deepcopy(rec) if rec else None

    def list_campaigns(self) -> list[dict]:
        items = sorted(
            self.campaigns.values(),
            key=lambda c: c["updated_at"],
            reverse=True,
        )
        return [deepcopy(c) for c in items]

    def update_campaign(self, campaign_id: str, **fields: Any) -> dict | None:
        rec = self.campaigns.get(campaign_id)
        if not rec:
            return None
        for key, value in fields.items():
            if value is not None:
                rec[key] = value
        rec["updated_at"] = _now()
        return deepcopy(rec)

    # --- Approvals ---

    def create_approval(
        self,
        campaign_id: str,
        approval_type: str,
        notes: str = "",
    ) -> dict | None:
        if campaign_id not in self.campaigns:
            return None
        aid = _id()
        now = _now()
        record = {
            "id": aid,
            "campaign_id": campaign_id,
            "approval_type": approval_type,
            "status": "pending",
            "notes": notes,
            "decided_by": None,
            "created_at": now,
            "updated_at": now,
        }
        self.approvals[aid] = record
        return deepcopy(record)

    def list_approvals(self, campaign_id: str | None = None) -> list[dict]:
        items = self.approvals.values()
        if campaign_id:
            items = [a for a in items if a["campaign_id"] == campaign_id]
        items = sorted(items, key=lambda a: a["created_at"], reverse=True)
        return [deepcopy(a) for a in items]

    def decide_approval(
        self,
        approval_id: str,
        status: str,
        decided_by: str,
        notes: str,
    ) -> dict | None:
        rec = self.approvals.get(approval_id)
        if not rec:
            return None
        rec["status"] = status
        rec["decided_by"] = decided_by
        if notes:
            rec["notes"] = notes
        rec["updated_at"] = _now()
        return deepcopy(rec)

    # --- Knowledge ---

    def list_knowledge(
        self,
        sector: str | None = None,
        layer: str | None = None,
        query: str | None = None,
    ) -> list[dict]:
        items = list(self.knowledge.values())
        if sector:
            items = [k for k in items if k["sector"].lower() == sector.lower()]
        if layer:
            items = [k for k in items if k["layer"].lower() == layer.lower()]
        if query:
            q = query.lower()
            items = [
                k
                for k in items
                if q in k["title"].lower() or q in k["content"].lower() or q in " ".join(k["tags"]).lower()
            ]
        items = sorted(items, key=lambda k: k["created_at"], reverse=True)
        return [deepcopy(k) for k in items]

    def create_knowledge(self, data: dict) -> dict:
        kid = _id()
        record = {"id": kid, **data, "created_at": _now()}
        self.knowledge[kid] = record
        return deepcopy(record)

    def search_knowledge(self, query: str, sector: str | None = None, limit: int = 5) -> list[dict]:
        return self.list_knowledge(sector=sector, query=query)[:limit]

    # --- Agent runs ---

    def save_agent_run(self, run_id: str, data: dict) -> dict:
        record = {"run_id": run_id, **data, "updated_at": _now()}
        self.agent_runs[run_id] = record
        return deepcopy(record)

    def get_agent_run(self, run_id: str) -> dict | None:
        rec = self.agent_runs.get(run_id)
        return deepcopy(rec) if rec else None


db = InMemoryStore()
