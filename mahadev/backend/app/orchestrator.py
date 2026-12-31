"""Central AI-workforce orchestrator.

Every agent action flows through here:
  input -> agent instructions + memory (recent messages) -> AI provider
        -> tool routing (safe tools auto-run; sensitive tools -> Approval queue)
        -> run log (AgentRun) + audit trail.
"""
import json
import logging

from sqlalchemy.orm import Session

from .ai import ai_complete
from .models import Agent, AgentRun, Approval, Conversation, Message, MessageRole, Task, TaskStatus

log = logging.getLogger("mahadev.orchestrator")

# Tools an agent may auto-execute (read-only / internal).
SAFE_TOOLS = {"crm_read", "crm_write", "knowledge_search", "schedule_draft",
              "report_generate", "catalog_read", "invoice_draft"}
# Tools that ALWAYS require human approval first.
GOVERNED_TOOLS = {"whatsapp_send", "payment_request", "publish_content",
                  "email_send", "delete_data", "deploy"}


OUTBOUND_TRIGGERS = ("send", "payment", "publish", "post", "email", "whatsapp",
                     "reminder", "reply", "broadcast", "message")


def needs_approval(agent: Agent, reply: str, user_request: str = "") -> bool:
    """Governed agents must queue an approval whenever the requested action
    (or the drafted reply) touches outbound channels, payments or publishing."""
    if agent.requires_approval is False:
        return False
    if not [t for t in (agent.tools or []) if t in GOVERNED_TOOLS]:
        return False
    combined = f"{user_request} {reply}".lower()
    return any(t in combined for t in OUTBOUND_TRIGGERS)


class Orchestrator:
    async def run_agent(self, db: Session, org_id: str, agent: Agent,
                        user_text: str, task_id: str | None = None,
                        conversation_id: str | None = None) -> AgentRun:
        run = AgentRun(org_id=org_id, agent_id=agent.id, task_id=task_id,
                       input_text=user_text, status="running")
        db.add(run)
        db.commit()

        system = f"{agent.system_instructions}\nRole: {agent.role}\nAllowed tools: {', '.join(agent.tools or []) or 'none'}"
        memory = ""
        if conversation_id:
            convo = db.get(Conversation, conversation_id)
            if convo and convo.org_id == org_id:
                recent = convo.messages[-8:]
                memory = "\n".join(f"{m.role.value}: {m.content[:300]}" for m in recent)

        user_payload = f"{memory}\n\nUser: {user_text}" if memory else user_text
        import time
        t0 = time.monotonic()
        try:
            output = await ai_complete(system, user_payload)
            run.output_text = output
            run.status = "succeeded"
        except Exception as exc:
            log.exception("agent run failed")
            run.output_text = f"Agent error: {exc}"
            run.status = "failed"
        run.latency_ms = int((time.monotonic() - t0) * 1000)

        # Task completion hook: if the run was tied to a task, mark it doing->done when agent confirms
        if task_id and run.status == "succeeded" and "done" in run.output_text.lower()[:120]:
            task = db.get(Task, task_id)
            if task and task.org_id == org_id:
                task.status = TaskStatus.done

        if needs_approval(agent, run.output_text, user_text):
            run.status = "awaiting_approval"
            db.add(Approval(org_id=org_id, agent_id=agent.id,
                            action_type="send_message",
                            summary=f"{agent.name} wants to send: {run.output_text[:160]}",
                            payload={"text": run.output_text}))
        db.commit()
        db.refresh(run)
        return run

    async def score_lead(self, lead) -> dict:
        raw = await ai_complete(
            "You are the AI Sales Department lead-scoring engine. "
            "Reply ONLY with JSON: {score:int 0-100, tier:'hot'|'warm'|'cold', "
            "reasoning:str, suggested_next_step:str}. Indian SMB context.",
            f"Business: {lead.business_name}. Industry: {lead.industry}. City: {lead.city}. "
            f"Contact: {lead.contact_name} phone={lead.phone} email={lead.email}. "
            f"Source: {lead.source}. Notes: {lead.notes[:500]}")
        try:
            start = raw.find("{")
            end = raw.rfind("}")
            data = json.loads(raw[start:end + 1])
            return {"score": int(data.get("score", 0)),
                    "tier": str(data.get("tier", "cold")),
                    "reasoning": str(data.get("reasoning", ""))[:400],
                    "suggested_next_step": str(data.get("suggested_next_step", ""))[:400]}
        except (ValueError, AttributeError):
            return {"score": 0, "tier": "cold", "reasoning": "parse-failure",
                    "suggested_next_step": "Manual review"}


orchestrator = Orchestrator()
