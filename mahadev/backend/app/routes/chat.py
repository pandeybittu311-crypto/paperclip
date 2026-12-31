"""Conversations with AI agents (dashboard / WhatsApp / web channels)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Agent, AuditLog, Conversation, Message, MessageRole, User
from ..orchestrator import orchestrator
from ..schemas import ChatIn, ConversationOut
from ..security import get_current_user

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("/conversations")
def list_conversations(agent_id: str | None = None,
                       user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(Conversation).filter_by(org_id=user.org_id)
    if agent_id:
        q = q.filter(Conversation.agent_id == agent_id)
    convos = q.order_by(Conversation.created_at.desc()).limit(100).all()
    return [{"id": c.id, "agent_id": c.agent_id, "channel": c.channel, "title": c.title,
             "created_at": c.created_at, "message_count": len(c.messages)} for c in convos]


@router.post("/conversations", response_model=ConversationOut, status_code=201)
def create_conversation(agent_id: str, channel: str = "dashboard", title: str = "",
                        user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    agent = db.query(Agent).filter_by(id=agent_id, org_id=user.org_id).first()
    if not agent:
        raise HTTPException(404, "Agent not found")
    convo = Conversation(org_id=user.org_id, agent_id=agent.id, channel=channel,
                         title=title or f"Chat with {agent.name}")
    db.add(convo)
    db.commit()
    db.refresh(convo)
    return convo


@router.get("/conversations/{conversation_id}", response_model=ConversationOut)
def get_conversation(conversation_id: str, user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    convo = db.query(Conversation).filter_by(id=conversation_id, org_id=user.org_id).first()
    if not convo:
        raise HTTPException(404, "Conversation not found")
    return convo


@router.post("/conversations/{conversation_id}/messages")
async def send_message(conversation_id: str, payload: ChatIn,
                       user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    convo = db.query(Conversation).filter_by(id=conversation_id, org_id=user.org_id).first()
    if not convo:
        raise HTTPException(404, "Conversation not found")
    agent = db.get(Agent, convo.agent_id)
    if not agent or not agent.is_active:
        raise HTTPException(409, "Agent unavailable")

    db.add(Message(conversation_id=convo.id, role=MessageRole.user, content=payload.message))
    db.commit()

    run = await orchestrator.run_agent(db, user.org_id, agent, payload.message,
                                       conversation_id=convo.id)
    reply_role = MessageRole.agent if run.status == "succeeded" else MessageRole.system
    reply = Message(conversation_id=convo.id, role=reply_role, content=run.output_text)
    db.add(reply)
    db.add(AuditLog(org_id=user.org_id, actor=f"agent:{agent.key}", action="chat.reply",
                    entity="conversation", entity_id=convo.id))
    db.commit()
    db.refresh(reply)
    return {"message_id": reply.id, "role": reply.role.value, "content": reply.content,
            "status": run.status, "needs_approval": run.status == "awaiting_approval"}
