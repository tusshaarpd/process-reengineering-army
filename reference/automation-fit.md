# Automation-fit scoring

Score each to-be step 1 (poor fit) to 5 (strong fit). Total out of 35.

| Factor | 1 | 3 | 5 |
|---|---|---|---|
| Volume | A few cases a month | Hundreds a month | Thousands a month or more |
| Rules vs judgement | Mostly judgement | Mixed | Clear rules |
| Input structure | Unstructured (free text, calls) | Semi-structured (emails, PDFs) | Structured (fields, files) |
| Process stability | Changes monthly | Changes yearly | Stable |
| Exception rate | Over 40% | 10-40% | Under 10% |
| Error risk if automated | High impact, hard to detect | Medium | Low impact or easy to catch |
| Systems | Many, no APIs | Some APIs | One system or good APIs |

**Tiers:** 28-35 automate end to end; 20-27 automate with human review of exceptions;
12-19 assist the person (pre-fill, suggest, draft); under 12 leave manual and simplify.

## Technology ladder (pick the lowest rung that works)
1. Remove or change the policy.
2. Configure the existing system.
3. Workflow / BPM (forms, rules, queues, SLAs).
4. API integration.
5. RPA (only without an API and with stable screens).
6. Document AI / OCR with confidence thresholds.
7. LLM step (classify, extract, summarise, draft) with structured output and an eval set.
8. AI agent with tool limits and human-in-the-loop approval for consequential decisions.

## AI readiness checklist
- A labelled test set of 50-200 real cases and an accuracy target agreed with the process owner.
- Confidence thresholds: high → straight through; medium → human review; low → manual.
- Fallback when the model or service is unavailable.
- Prompt-injection defence for content from customers and suppliers.
- Cost per transaction and latency measured.
- Monitoring of accuracy and drift after go-live; a named owner.
- Human accountability for decisions with legal, financial or customer impact.
