"""Multi-tenant data model. Every business row carries org_id (tenant key)."""
import datetime as dt
import enum
import uuid

from sqlalchemy import (JSON, Boolean, Column, DateTime, Enum, Float,
                        ForeignKey, Integer, String, Text)
from sqlalchemy.orm import relationship

from .database import Base


def uid() -> str:
    return uuid.uuid4().hex


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


# ---------------------------------------------------------------- enums
class Role(str, enum.Enum):
    owner = "owner"        # agency owner (full access)
    manager = "manager"    # agency manager
    agent_operator = "agent_operator"  # runs AI agents
    viewer = "viewer"


class LeadStatus(str, enum.Enum):
    new = "new"
    contacted = "contacted"
    qualified = "qualified"
    proposal = "proposal"
    won = "won"
    lost = "lost"


class ProjectStatus(str, enum.Enum):
    planning = "planning"
    in_progress = "in_progress"
    review = "review"
    delivered = "delivered"
    maintenance = "maintenance"


class TaskStatus(str, enum.Enum):
    todo = "todo"
    doing = "doing"
    blocked = "blocked"
    done = "done"


class ApprovalStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class MessageRole(str, enum.Enum):
    user = "user"
    agent = "agent"
    system = "system"


# ---------------------------------------------------------------- tenancy
class Org(Base):
    __tablename__ = "orgs"
    id = Column(String, primary_key=True, default=uid)
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, nullable=False, index=True)
    industry = Column(String, default="")
    city = Column(String, default="")
    plan = Column(String, default="starter")  # starter | growth | transformation
    monthly_fee_inr = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), default=now)

    users = relationship("User", back_populates="org", foreign_keys="User.org_id")


class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, ForeignKey("orgs.id"), index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, default="")
    password_hash = Column(String, nullable=False)
    role = Column(Enum(Role), default=Role.viewer)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=now)

    org = relationship("Org", back_populates="users", foreign_keys=[org_id])


# ---------------------------------------------------------------- revenue engine
class Lead(Base):
    __tablename__ = "leads"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)  # owning agency org
    business_name = Column(String, nullable=False)
    contact_name = Column(String, default="")
    phone = Column(String, default="")
    email = Column(String, default="")
    city = Column(String, default="")
    industry = Column(String, default="")  # retail | school | restaurant | clinic | ...
    source = Column(String, default="manual")  # walk-in | whatsapp | maps | instagram | referral
    status = Column(Enum(LeadStatus), default=LeadStatus.new)
    notes = Column(Text, default="")
    expected_value_inr = Column(Float, default=0.0)
    score = Column(Integer, default=0)  # AI lead score 0-100
    next_followup_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=now)


class ServicePackage(Base):
    __tablename__ = "service_packages"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)
    code = Column(String, nullable=False)          # starter | automation | transformation | custom-agent | maintenance
    name = Column(String, nullable=False)
    division = Column(String, default="A")         # A..E
    price_min_inr = Column(Float, default=0)
    price_max_inr = Column(Float, default=0)
    recurring_monthly_inr = Column(Float, default=0)
    description = Column(Text, default="")
    deliverables = Column(JSON, default=list)
    is_active = Column(Boolean, default=True)


class Project(Base):
    __tablename__ = "projects"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)      # agency org
    client_org_id = Column(String, index=True, nullable=False)  # client org
    lead_id = Column(String, nullable=True)
    name = Column(String, nullable=False)
    package_code = Column(String, default="starter")
    status = Column(Enum(ProjectStatus), default=ProjectStatus.planning)
    price_inr = Column(Float, default=0.0)
    progress = Column(Integer, default=0)  # 0-100
    started_at = Column(DateTime(timezone=True), default=now)
    delivered_at = Column(DateTime(timezone=True), nullable=True)


class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)
    client_org_id = Column(String, index=True, nullable=False)
    project_id = Column(String, nullable=True)
    number = Column(String, unique=True, nullable=False)
    amount_inr = Column(Float, nullable=False)
    kind = Column(String, default="one_time")  # one_time | monthly
    status = Column(String, default="draft")   # draft | sent | paid | overdue
    issued_at = Column(DateTime(timezone=True), default=now)
    paid_at = Column(DateTime(timezone=True), nullable=True)


class Task(Base):
    __tablename__ = "tasks"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)
    project_id = Column(String, nullable=True)
    title = Column(String, nullable=False)
    detail = Column(Text, default="")
    status = Column(Enum(TaskStatus), default=TaskStatus.todo)
    assignee_agent_id = Column(String, nullable=True)  # AI employee assignment
    due_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=now)


# ---------------------------------------------------------------- AI workforce
class Agent(Base):
    __tablename__ = "agents"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)
    key = Column(String, nullable=False)     # e.g. ai_receptionist
    name = Column(String, nullable=False)
    department = Column(String, default="automation")  # sales|development|automation|marketing|customer_success|management
    role = Column(Text, default="")          # responsibilities
    system_instructions = Column(Text, default="")
    tools = Column(JSON, default=list)       # tool names the agent may use
    requires_approval = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=now)


class AgentRun(Base):
    __tablename__ = "agent_runs"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)
    agent_id = Column(String, index=True, nullable=False)
    task_id = Column(String, nullable=True)
    input_text = Column(Text, default="")
    output_text = Column(Text, default="")
    status = Column(String, default="succeeded")  # running|succeeded|failed|awaiting_approval
    tokens_used = Column(Integer, default=0)
    latency_ms = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=now)


class Approval(Base):
    __tablename__ = "approvals"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)
    agent_id = Column(String, nullable=True)
    action_type = Column(String, nullable=False)  # payment | publish | send_message | delete | deploy
    summary = Column(Text, nullable=False)
    payload = Column(JSON, default=dict)
    status = Column(Enum(ApprovalStatus), default=ApprovalStatus.pending)
    decided_by = Column(String, nullable=True)
    decided_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=now)


class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)
    agent_id = Column(String, index=True, nullable=False)
    client_org_id = Column(String, nullable=True)   # end-business tenant (isolation)
    channel = Column(String, default="dashboard")   # dashboard | whatsapp | web | email
    external_ref = Column(String, default="")       # wa phone / email / session id
    title = Column(String, default="")
    created_at = Column(DateTime(timezone=True), default=now)
    messages = relationship("Message", back_populates="conversation",
                            cascade="all, delete-orphan", order_by="Message.created_at")


class Message(Base):
    __tablename__ = "messages"
    id = Column(String, primary_key=True, default=uid)
    conversation_id = Column(String, ForeignKey("conversations.id"), index=True, nullable=False)
    role = Column(Enum(MessageRole), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=now)

    conversation = relationship("Conversation", back_populates="messages")


class Workflow(Base):
    __tablename__ = "workflows"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)
    key = Column(String, nullable=False)             # enquiry_to_crm etc.
    name = Column(String, nullable=False)
    description = Column(Text, default="")
    n8n_workflow_id = Column(String, default="")
    is_active = Column(Boolean, default=False)
    last_run_at = Column(DateTime(timezone=True), nullable=True)
    run_count = Column(Integer, default=0)
    success_count = Column(Integer, default=0)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String, primary_key=True, default=uid)
    org_id = Column(String, index=True, nullable=False)
    actor = Column(String, nullable=False)           # user email or agent key
    action = Column(String, nullable=False)
    entity = Column(String, default="")
    entity_id = Column(String, default="")
    meta = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=now)
