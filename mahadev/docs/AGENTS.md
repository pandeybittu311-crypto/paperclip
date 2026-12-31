# AI AGENT CATALOGUE — MAHADEV AI TECHNOLOGIES

15 agents are seeded automatically (`backend/app/seed.py`). Every agent = role +
system instructions + tools + approval flag. Governed tools queue a human approval
before anything leaves the building.

## Client-facing agents (12) — बेचने वाले products

| # | Key | Name | Dept | Tools | Approval gate |
|---|-----|------|------|-------|---------------|
| 1 | ai_receptionist | AI Receptionist | automation | knowledge_search, schedule_draft, whatsapp_send | ON |
| 2 | ai_customer_support | AI Customer Support | customer_success | knowledge_search, crm_read, email_send | ON |
| 3 | ai_sales | AI Sales Agent | sales | crm_read, crm_write, invoice_draft | ON |
| 4 | ai_lead_gen | AI Lead Generation | sales | crm_write, report_generate | off |
| 5 | ai_marketing | AI Marketing Agent | marketing | catalog_read, publish_content | ON |
| 6 | ai_whatsapp | AI WhatsApp Business | automation | knowledge_search, whatsapp_send, crm_write | ON |
| 7 | ai_booking | AI Appointment Booking | automation | schedule_draft, whatsapp_send, crm_write | ON |
| 8 | ai_business_manager | AI Business Manager | management | report_generate, crm_read, invoice_draft | off |
| 9 | ai_data_entry | AI Data Entry | automation | crm_write | off |
| 10 | ai_finance | AI Finance Assistant | management | invoice_draft, crm_read, payment_request | ON |
| 11 | ai_inventory | AI Inventory Management | automation | catalog_read, crm_write, report_generate | off |
| 12 | ai_reporting | AI Reporting | customer_success | report_generate, crm_read | off |

## Internal workforce (3) — agency के अपने कर्मचारी
| Key | Name | Job |
|-----|------|-----|
| int_dev_engineer | AI Software Engineer | client deliverables का code, tests, PRs |
| int_qa | AI QA Testing | हर deliverable पर PASS/FAIL evidence के साथ |
| int_seo | AI SEO | local keywords, GBP posts, review-request drafts |

## Per-agent contract (हर agent का structure)
1. **Role & responsibilities** — one line in the DB `role` column.
2. **System instructions** — full prompt in `system_instructions`.
3. **Knowledge base** — per-client data (Supabase tables / files) read via `knowledge_search`.
4. **Tools** — allow-list; governed ones never auto-execute.
5. **Memory** — last 8 messages of the conversation (orchestrator injects).
6. **Task execution** — runs tied to tasks can close them (`doing → done`).
7. **Approval & permissions** — `requires_approval` flag + governed tool list.
8. **Error handling** — provider failure → local engine fallback, run marked failed.
9. **Activity logs** — every run in `agent_runs` + `audit_logs`.
10. **Metrics** — success rate + avg latency per agent (Agents page).
