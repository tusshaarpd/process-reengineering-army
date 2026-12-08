# Process Re-engineering Army

**Six AI agents that re-engineer a business process end to end: mine what really happens from your event logs, find the root causes, redesign the process from first principles, choose the simplest automation (including AI with a human in the loop), plan the change, and prove the business case with an executive deck.**

Built as a [Claude Code](https://docs.claude.com/en/docs/claude-code) plugin: plain Markdown agents, one orchestrator command, a reference library and a tested deck builder.

![agents](https://img.shields.io/badge/agents-6-00A862)
![license](https://img.shields.io/badge/license-MIT-blue)

**New here? Read the [playbook](docs/playbook.md): which processes to pick, a week-by-week wave plan, operating model, guardrails and how to measure value.**

---

## The army

| # | Agent | Plays the role of | What it produces | Model |
|---|---|---|---|---|
| 1 | [`process-discovery`](agents/process-discovery.md) | Process discovery and mining lead, 30 years | Scope, **SIPOC**, as-is swimlane map, **process mining** from event logs (variants, happy-path share, cycle time p50 / p90, rework, handoffs), baseline KPIs | Opus |
| 2 | [`process-analyst`](agents/process-analyst.md) | Lean Six Sigma Master Black Belt, 30 years | **Value-add analysis** and process cycle efficiency, the 8 wastes, **bottleneck** (Theory of Constraints, Little's law), Pareto, **root causes** (5 whys, fishbone) tested with data, control findings, opportunity sizing | Opus |
| 3 | [`process-redesigner`](agents/process-redesigner.md) | Re-engineering architect, 30 years | **Clean-sheet to-be process** from first principles: eliminate, simplify, standardise, digitise, automate; to-be swimlanes, change table, RACI, controls by design, target KPIs, quick-win and full options | Opus |
| 4 | [`automation-architect`](agents/automation-architect.md) | Intelligent automation architect, 30 years | **Automation-fit scoring** per step, technology ladder (policy → configuration → workflow → API → RPA → document AI → LLM → agent with **human-in-the-loop**), build vs buy, architecture, AI eval design, estimates, optional prototype on sample data | Opus |
| 5 | [`change-lead`](agents/change-lead.md) | Change and implementation lead, 30 years | Impact by role, stakeholder map, **ADKAR** plan, communications, training, **pilot design with go / no-go rules**, rollout waves, **control plan**, benefits tracker | Sonnet |
| 6 | [`bpr-review`](agents/bpr-review.md) | Transformation director + finance partner, 30+ years | **Business case** (capacity, cost, cycle time, quality, cash; NPV, payback), tie-out of every benefit, steering-committee challenge, **PowerPoint deck** | Opus |

## How it flows

```mermaid
flowchart LR
    P[Process + goal] --> D[1 Discovery<br/>SIPOC, mining, baseline]
    D --> G1{{GATE 1<br/>Owner approves scope,<br/>baseline, target}}
    G1 --> A[2 Analyst<br/>waste, bottleneck,<br/>root causes]
    A --> R[3 Redesigner<br/>clean-sheet to-be]
    R --> AU[4 Automation architect]
    R --> CH[5 Change lead]
    AU --> B[6 Review<br/>business case + deck]
    CH --> B
    B -- REWORK --> R
    B --> G2{{GATE 2<br/>Steering committee}}
    G2 --> PI[Pilot, then re-mine<br/>logs to prove it]
```

| File | Written by |
|---|---|
| `bpr/01-as-is.md` + `mining/` | process-discovery (`BASELINE: COMPLETE`) |
| `bpr/02-diagnosis.md` | process-analyst (`DIAGNOSIS: COMPLETE`) |
| `bpr/03-to-be.md` | process-redesigner (`DESIGN: READY`) |
| `bpr/04-automation.md` | automation-architect (`AUTOMATION: PLANNED`) |
| `bpr/05-change-plan.md` | change-lead (`CHANGE: READY`) |
| `bpr/06-business-case.md`, `06-deck.pptx`, `07-review.md` | bpr-review (`BPR: APPROVED` / `REWORK`) |

## What the steering-committee deck looks like

An 8-slide sample for a **fictional** retailer's invoice process with made-up numbers ([spec](examples/sample-deck.json), [pptx](examples/sample-deck.pptx)):

| | |
|---|---|
| ![Executive summary](docs/preview/slide-02.png) | ![Where time goes](docs/preview/slide-03.png) |
| ![Root causes](docs/preview/slide-04.png) | ![Capacity waterfall](docs/preview/slide-05.png) |

## Install

**As a plugin**
```
/plugin marketplace add tusshaarpd/process-reengineering-army
/plugin install process-reengineering-army@process-reengineering-army
```
Then `pip install python-pptx` (and optionally `pip install pm4py` for advanced process mining).

**Or copy into a project or your user config**
```bash
git clone https://github.com/tusshaarpd/process-reengineering-army
bash process-reengineering-army/scripts/install.sh --user
```
```powershell
.\process-reengineering-army\scripts\install.ps1 -User
```

## Use

Put procedures, interview notes, an event-log export (case ID, activity, timestamp) and volume / FTE data in `bpr/inputs/`, then:
```
/reengineer Invoice processing: cut cycle time from 11 days to 3 and cost per invoice by half
/reengineer Employee onboarding: new joiners wait 9 days for laptops and access
/reengineer Motor claims: settle 80% of simple claims within 48 hours
```
Or call one agent:
```
Use the process-discovery agent to mine bpr/inputs/ticket_log.csv
Use the automation-architect agent to score the to-be steps for automation fit
```

## Guardrails

1. Read-only discovery; prototypes on sample data only, never production.
2. People in logs and notes are anonymised; process data is never used to rate individuals.
3. No control is removed without a risk justification and the control owner's approval.
4. AI steps with financial, legal or customer impact keep a human in the loop.
5. Decisions about jobs belong to leadership, within law and agreements.

## Repository layout

```
agents/          process-discovery  process-analyst  process-redesigner  automation-architect  change-lead  bpr-review
commands/        reengineer.md          (the /reengineer orchestrator)
reference/       process-methods.md  automation-fit.md  slide-standards.md
scripts/         build_deck.py  validate.py  install.sh  install.ps1
examples/        sample-deck.json  sample-deck.pptx   (fictional data)
docs/            playbook.md  preview/
```

`python scripts/validate.py` checks agents, the command, references, manifests, and builds the sample deck with a clean lint. The sample deck was rendered in Microsoft PowerPoint and checked slide by slide.

## The agent armies

| Army | For |
|---|---|
| [Consulting](https://github.com/tusshaarpd/consulting-agent-army) | Strategy problems: research, first-principles diagnosis, recommendation and deck |
| [Finance](https://github.com/tusshaarpd/finance-agent-army) | CFO office: close, forecast, cash, cost, capital, board pack |
| **Process Re-engineering** (this repo) | Redesign and automate end-to-end processes |
| [Audit](https://github.com/tusshaarpd/audit-agent-army) | Risk-based internal audit, controls testing, analytics, ITGC, fraud |
| [SDLC](https://github.com/tusshaarpd/sdlc-agent-army) | Build software: PM, architect, data engineer, developer, QA, DevOps, security |

## Author

**Tushar Prasad**, AI product leader. [GitHub](https://github.com/tusshaarpd) · [LinkedIn](https://linkedin.com/in/tusharprasad6a15315a)

MIT licensed.
