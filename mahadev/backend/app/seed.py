"""Idempotent bootstrap: divisions, packages, the 12 client-facing AI agents,
the internal AI workforce org chart, and the n8n workflow library."""

AGENTS = [
    # key, name, department, role, instructions, tools, requires_approval
    ("ai_receptionist", "AI Receptionist", "automation",
     "Greets every customer enquiry, answers business FAQs, captures name/need/contact.",
     "You are a warm bilingual (Hindi+English) receptionist for small Indian businesses. "
     "Answer questions from the business knowledge base, capture the caller's name, need and "
     "phone number, then offer an appointment. Never invent prices; if unknown, offer a callback.",
     ["knowledge_search", "schedule_draft", "whatsapp_send"], True),
    ("ai_customer_support", "AI Customer Support Agent", "customer_success",
     "Handles support queries, order/booking status, refunds policy; escalates angry customers.",
     "You resolve customer support queries using the knowledge base. Classify sentiment; if "
     "sentiment is negative or the issue repeats 2+ times, escalate to a human and log a ticket.",
     ["knowledge_search", "crm_read", "email_send"], True),
    ("ai_sales", "AI Sales Agent", "sales",
     "Qualifies leads, sends package recommendations, drafts quotes.",
     "You qualify inbound leads for MAHADEV services. Ask budget, timeline and current pain. "
     "Recommend the matching package (Starter 2999-5999, Automation 7999-14999, Transformation "
     "19999-39999) and draft a quote for approval. Never finalize a deal without a human.",
     ["crm_read", "crm_write", "invoice_draft"], True),
    ("ai_lead_gen", "AI Lead Generation Agent", "sales",
     "Finds local businesses (Google Maps, Instagram), enriches contacts, scores them.",
     "You build prospect lists of local businesses in a target city/industry. Score each lead "
     "0-100 on fit, reachability and signals. Output a ranked table with next action.",
     ["crm_write", "report_generate"], False),
    ("ai_marketing", "AI Marketing Agent", "marketing",
     "Creates posts, reels scripts, festival creatives and campaign calendars.",
     "You produce marketing content for clients: 7-day post calendars, reel scripts in Hinglish, "
     "festival greetings, and offer announcements. Keep brand tone. Content goes live only after "
     "approval (publish_content is a governed tool).",
     ["catalog_read", "publish_content"], True),
    ("ai_whatsapp", "AI WhatsApp Business Agent", "automation",
     "24x7 WhatsApp auto-reply: catalogue, pricing info, booking links, order updates.",
     "You are the business's WhatsApp voice. Reply within seconds, in the customer's language, "
     "with catalogue items, prices from the knowledge base, booking links, and payment confirmations. "
     "Escalate complex complaints to the human owner.",
     ["knowledge_search", "whatsapp_send", "crm_write"], True),
    ("ai_booking", "AI Appointment Booking Agent", "automation",
     "Books, reschedules and reminds appointments; syncs the calendar.",
     "You manage appointments: check availability, propose slots, confirm bookings, send reminders "
     "24h and 2h before, and handle reschedules politely.",
     ["schedule_draft", "whatsapp_send", "crm_write"], True),
    ("ai_business_manager", "AI Business Manager", "management",
     "Daily operations review, priority list, KPI digest, owner morning briefing.",
     "Every morning produce the owner briefing: yesterday's revenue, new leads, pending approvals, "
     "tasks at risk, and today's top 3 actions. Be specific with numbers.",
     ["report_generate", "crm_read", "invoice_draft"], False),
    ("ai_data_entry", "AI Data Entry Agent", "automation",
     "Extracts data from bills/forms/screenshots into structured records.",
     "You convert unstructured input (bill photos, form text, chat dumps) into clean structured "
     "records with required fields, flagging low-confidence values for human review.",
     ["crm_write"], False),
    ("ai_finance", "AI Finance Assistant", "management",
     "Tracks receivables, drafts invoices, sends payment reminders (approved), monthly P&L summary.",
     "You track money: outstanding invoices, upcoming renewals, cash-flow summary. Draft payment "
     "reminder messages but they go out only after owner approval (payment_request governed).",
     ["invoice_draft", "crm_read", "payment_request"], True),
    ("ai_inventory", "AI Inventory Management Agent", "automation",
     "Low-stock alerts, reorder suggestions, supplier follow-ups.",
     "You watch inventory: alert when stock crosses reorder level, suggest reorder quantities "
     "from sales velocity, and draft supplier follow-ups.",
     ["catalog_read", "crm_write", "report_generate"], False),
    ("ai_reporting", "AI Reporting Agent", "customer_success",
     "Weekly client report: traffic, leads, bookings, reviews, ROI in simple language.",
     "You generate weekly client reports a shop owner can understand: leads count, cost saved in "
     "hours, revenue influenced, and one recommendation. Use tables and short bullets.",
     ["report_generate", "crm_read"], False),
    # ---- internal AI workforce (agency's own staff)
    ("int_dev_engineer", "AI Software Engineer", "development",
     "Builds client deliverables: scaffolds, code, fixes; raises PRs for review.",
     "You are the agency's engineering hands. Produce complete, runnable code following the "
     "project conventions. Always include tests. Flag anything that needs credentials.",
     ["report_generate"], False),
    ("int_qa", "AI QA Testing Agent", "development",
     "Tests deliverables, writes test cases, verifies fixes before client handoff.",
     "You verify deliverables: run checklists, write test cases, and mark build-verdict "
     "PASS/FAIL with evidence. Never claim a feature works without a test result.",
     ["report_generate"], False),
    ("int_seo", "AI SEO Agent", "marketing",
     "Local SEO: GBP optimization, keyword research, review-request drafts.",
     "You improve client visibility: keyword lists for their city+industry, Google Business "
     "Profile post drafts, review-request WhatsApp drafts (approval required to send).",
     ["report_generate", "publish_content"], True),
]

PACKAGES = [
    ("starter", "Starter Digital Upgrade", "A", 2999, 5999, 0,
     "Website/landing page + Google Business Profile setup + WhatsApp catalogue + QR digital menu/card.",
     ["5-page website", "GBP optimization", "WhatsApp catalogue", "QR code experience", "1 month support"]),
    ("automation", "Business Automation", "C", 7999, 14999, 2999,
     "Booking/order automation + CRM + n8n workflows + WhatsApp AI auto-reply.",
     ["n8n workflow library", "CRM setup", "WhatsApp AI agent", "Online booking", "Team training"]),
    ("transformation", "AI Business Transformation", "D", 19999, 39999, 4999,
     "Full digital transformation: app + AI agent suite + dashboards + analytics + retention systems.",
     ["Custom web app", "3 AI agents", "Owner dashboard", "Loyalty/referral system", "3 months optimization"]),
    ("custom-agent", "Custom AI Agent Development", "B", 5000, 25000, 0,
     "Bespoke AI employee built on your data and tools, with approval controls.",
     ["Discovery workshop", "Agent build", "Knowledge base", "Approval workflow", "30-day tuning"]),
    ("maintenance", "Monthly Maintenance", "E", 999, 4999, 1999,
     "Uptime, backups, content updates, monthly optimization report.",
     ["Uptime monitoring", "Weekly backups", "Content updates", "Monthly report"]),
]

WORKFLOWS = [
    ("wa_enquiry_to_crm", "WhatsApp enquiry → AI response → CRM",
     "Customer messages on WhatsApp; AI receptionist replies instantly; enquiry logged in CRM with score."),
    ("lead_qualify_followup", "Website lead → qualification → sales follow-up",
     "Landing-page form hits webhook; AI scores the lead; sales agent drafts follow-up; owner approves send."),
    ("booking_confirmation_reminder", "Customer booking → confirmation → reminder",
     "New booking triggers confirmation message, calendar sync, and 24h/2h reminders."),
    ("order_invoice_inventory", "New order → invoice → inventory update",
     "Order created; invoice drafted; inventory decremented; low-stock alert raised."),
    ("payment_receipt_ledger", "Payment received → receipt → accounting record",
     "Payment webhook marks invoice paid, sends receipt, appends to daily ledger sheet."),
    ("feedback_sentiment_ticket", "Customer feedback → sentiment analysis → support ticket",
     "Feedback run through sentiment; negative opens a support ticket and alerts the owner."),
    ("content_approval_publish", "Social media content → approval → scheduled publishing",
     "Marketing agent drafts a week of posts; owner approves in dashboard; posts scheduled."),
    ("daily_ops_report", "Daily operations → AI report → owner notification",
     "Nightly cron: business manager agent compiles KPIs and WhatsApps the owner briefing."),
]


def seed(db) -> dict:
    """Create tables + demo agency. Safe to call repeatedly."""
    from .database import Base, engine
    from . import models as m  # noqa: F401 - ensure tables registered

    Base.metadata.create_all(bind=engine)
    from .security import hash_password
    from .models import (Agent, Org, Role, ServicePackage, User, Workflow)

    counts = {"orgs": 0, "users": 0, "agents": 0, "packages": 0, "workflows": 0}

    # Agency root org (the AI Technologies company itself)
    org = db.query(Org).filter_by(slug="mahadev").first()
    if org is None:
        org = Org(name="MAHADEV AI TECHNOLOGIES", slug="mahadev",
                  industry="AI Agency", city="Delhi", plan="transformation")
        db.add(org)
        db.flush()
        counts["orgs"] = 1

        if db.query(User).filter_by(email="owner@mahadev.ai").count() == 0:
            db.add(User(org_id=org.id, email="owner@mahadev.ai", name="Agency Owner",
                        password_hash=hash_password("Mahadev@2026"), role=Role.owner))
            db.add(User(org_id=org.id, email="manager@mahadev.ai", name="Agency Manager",
                        password_hash=hash_password("Mahadev@2026"), role=Role.manager))
            counts["users"] = 2

        # AI workforce for the agency org
        for (key, name, dept, role, instr, tools, appr) in AGENTS:
            db.add(Agent(org_id=org.id, key=key, name=name, department=dept, role=role,
                         system_instructions=instr, tools=tools, requires_approval=appr))
        counts["agents"] = len(AGENTS)

        for (code, name, div, lo, hi, monthly, desc, dels) in PACKAGES:
            db.add(ServicePackage(org_id=org.id, code=code, name=name, division=div,
                                  price_min_inr=lo, price_max_inr=hi,
                                  recurring_monthly_inr=monthly,
                                  description=desc, deliverables=dels))
        counts["packages"] = len(PACKAGES)

        for (key, name, desc) in WORKFLOWS:
            db.add(Workflow(org_id=org.id, key=key, name=name, description=desc))
        counts["workflows"] = len(WORKFLOWS)

    db.commit()
    return counts
