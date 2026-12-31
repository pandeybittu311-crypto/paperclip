"""Pydantic request/response schemas (input validation layer)."""
import datetime as dt
from typing import Any

from pydantic import BaseModel, EmailStr, Field, field_validator


def rid() -> str:
    import uuid
    return uuid.uuid4().hex


# ---- auth
class SignupIn(BaseModel):
    org_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    name: str = Field(default="", max_length=120)
    city: str = Field(default="", max_length=80)

    @field_validator("org_name")
    @classmethod
    def strip_org(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("org_name cannot be blank")
        return v


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    org_id: str
    role: str
    name: str


class UserOut(BaseModel):
    id: str
    email: str
    name: str
    role: str
    org_id: str

    class Config:
        from_attributes = True


# ---- leads
class LeadIn(BaseModel):
    business_name: str = Field(min_length=1, max_length=160)
    contact_name: str = ""
    phone: str = Field(default="", max_length=20)
    email: str = ""
    city: str = ""
    industry: str = ""
    source: str = "manual"
    notes: str = ""
    expected_value_inr: float = Field(default=0, ge=0)
    next_followup_at: dt.datetime | None = None


class LeadScoreOut(BaseModel):
    score: int
    tier: str
    reasoning: str
    suggested_next_step: str


# ---- services / projects / invoices / tasks
class ServicePackageIn(BaseModel):
    code: str
    name: str
    division: str = "A"
    price_min_inr: float = 0
    price_max_inr: float = 0
    recurring_monthly_inr: float = 0
    description: str = ""
    deliverables: list[str] = []


class ProjectIn(BaseModel):
    client_org_id: str
    name: str
    package_code: str = "starter"
    price_inr: float = Field(default=0, ge=0)
    lead_id: str | None = None


class InvoiceIn(BaseModel):
    client_org_id: str
    project_id: str | None = None
    amount_inr: float = Field(gt=0)
    kind: str = "one_time"


class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=240)
    detail: str = ""
    project_id: str | None = None
    assignee_agent_id: str | None = None
    due_at: dt.datetime | None = None


class TaskStatusIn(BaseModel):
    status: str


# ---- agents
class AgentIn(BaseModel):
    key: str
    name: str
    department: str = "automation"
    role: str = ""
    system_instructions: str = ""
    tools: list[str] = []
    requires_approval: bool = True


class AgentRunIn(BaseModel):
    input_text: str = Field(min_length=1, max_length=8000)
    task_id: str | None = None


class AgentRunOut(BaseModel):
    id: str
    agent_id: str
    output_text: str
    status: str
    latency_ms: int
    needs_approval: bool


class ApprovalIn(BaseModel):
    action_type: str
    summary: str
    payload: dict[str, Any] = {}


class ApprovalDecisionIn(BaseModel):
    decision: str  # approved | rejected


# ---- chat
class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    channel: str = "dashboard"
    external_ref: str = ""


class MessageOut(BaseModel):
    id: str
    role: str
    content: str
    created_at: dt.datetime

    class Config:
        from_attributes = True


class ConversationOut(BaseModel):
    id: str
    agent_id: str
    channel: str
    title: str
    created_at: dt.datetime
    messages: list[MessageOut] = []

    class Config:
        from_attributes = True


# ---- workflows / dashboard
class WorkflowToggleIn(BaseModel):
    is_active: bool


class DashboardOut(BaseModel):
    revenue_this_month_inr: float
    pipeline_value_inr: float
    active_clients: int
    leads_by_status: dict[str, int]
    projects_by_status: dict[str, int]
    agent_runs_today: int
    pending_approvals: int
    mrr_inr: float
    recent_invoices: list[dict[str, Any]]
