# Playbook: getting real value from the Process Re-engineering Army

For COOs, heads of operations and shared services, process excellence and transformation
teams, and CIOs. It covers which processes to pick, how to run a re-engineering wave with the
army, how to govern AI and automation safely, and how to prove the value.

## 1. What it changes

Most re-engineering programmes spend months on discovery workshops and as-is maps before a
single change is made, then automate the old process. The army compresses discovery and
diagnosis into days using the organisation's own documents and system event logs, and forces
the order that creates value: **remove and simplify first, automate last.**

| Typical programme | With the army |
|---|---|
| 6-10 weeks of workshops to map the as-is | Event logs mined in days; workshops validate instead of discover |
| The map shows the official process | The map shows every real variant, rework loop and wait |
| Ideas come from the loudest stakeholder | Root causes are tested against data; Pareto picks the vital few |
| "Put a bot on it" | Technology ladder: policy, configuration, workflow, API, then RPA and AI |
| Business case built at the end | Every benefit traces to a baseline KPI, a design change and an owner |
| Change management as an afterthought | Impact by role, ADKAR plan, pilot with go / no-go rules from the start |

## 2. Which processes to pick first

Score candidate processes on four questions; start with the highest total.

| Question | High score when |
|---|---|
| Is it big? | High volume, many FTEs, or large cash, revenue or risk exposure |
| Is it painful? | Long or unpredictable cycle time, rework, complaints, SLA misses |
| Is there data? | System event logs or ticket histories exist (ERP, CRM, ticketing, workflow) |
| Can we change it? | A single accountable owner, and policies within the company's control |

Processes where the army typically finds large value:

| Function | Process | Common value levers |
|---|---|---|
| Finance | Procure-to-pay, invoice processing | Approval policy, e-invoicing, automatic matching, discount capture, duplicate prevention |
| Finance | Order-to-cash, collections | Billing accuracy, dispute resolution, cash application, DSO |
| Finance | Record-to-report | Close calendar, reconciliations, journal automation |
| HR | Hire-to-retire, onboarding | Offer-to-start time, access provisioning, document collection |
| Customer service | Complaints, service requests | First-contact resolution, triage, self-service, knowledge |
| Insurance / banking | Claims, loan origination, KYC | Straight-through processing, fast lane for simple cases, fraud checks |
| Supply chain | Order fulfilment, returns | Order exceptions, inventory accuracy, returns cycle time |
| IT | Incident and access management | Ticket routing, automation of standard requests |

## 3. Running a re-engineering wave (8-12 weeks per process)

| Week | Activity | Agents | Human role |
|---|---|---|---|
| 0 | Pick the process, name the owner, request data (event logs, volumes, FTEs, documents) | - | Sponsor, process owner |
| 1-2 | Discovery: scope, SIPOC, mining, baseline KPIs | process-discovery | Validate the map in one workshop with performers |
| 2 | **Gate 1:** owner approves scope, baseline and target | - | Process owner |
| 3 | Diagnosis: waste, bottleneck, root causes, opportunity size | process-analyst | Test root causes with the team |
| 4 | Clean-sheet design and policy decisions | process-redesigner | Owner decides policy changes |
| 5 | Automation plan and change plan | automation-architect, change-lead | IT and HR review |
| 6 | Business case, deck, steering committee | bpr-review | **Gate 2:** steering committee decides |
| 7-12 | Pilot on one team or region, measure against baseline | (re-run discovery on pilot logs) | Pilot team, super-users |
| 12+ | Rollout waves, control plan, benefits tracking | change-lead tracker | Process owner |

After the pilot, run `process-discovery` again on the new event logs: the same metrics,
before and after, prove the change with the organisation's own data.

## 4. Operating model

A small **process excellence hub** (2-5 people) runs the army across the organisation:

| Role | Responsibility |
|---|---|
| Executive sponsor (COO or CFO) | Picks priorities, chairs the steering committee, unblocks policy decisions |
| Process owner (one per process) | Accountable for the end-to-end outcome; owns both gates |
| Hub lead | Runs waves, reviews every agent output, keeps the method consistent |
| Process analysts | Data extraction, validation with performers, workshop facilitation |
| IT / automation team | Feasibility, build, operations of automations |
| HR and change partners | Role changes, training, redeployment |
| Risk and internal audit | Review control changes; independent assurance (with the audit army) |

## 5. Guardrails

1. **Read-only discovery.** Agents read exports and logs; they never change systems. Prototypes use sample data only.
2. **Privacy.** Anonymise people in event logs and notes; comply with the DPDP Act, GDPR or local law; never use process data to rate individuals.
3. **Controls are not removed silently.** Every removed or changed control has a risk justification and approval from the control owner, and audit is informed.
4. **Humans own consequential decisions.** AI steps that affect money, customers or legal outcomes have confidence thresholds and human review.
5. **People decisions belong to leadership**, within law and agreements. The army presents capacity and options, not layoff lists.
6. **Two gates per wave.** Nothing is redesigned without the owner's agreement, nothing is built without the steering committee's.

## 6. Measuring value

| Measure | Source |
|---|---|
| Cycle time p50 / p90 | Event logs, before vs after |
| Effort and capacity freed | Touch time x volume; realised only when redeployed or not backfilled |
| Cost per transaction | Fully loaded process cost / volume |
| First-pass yield, rework | Event logs |
| Automation rate | Share of volume with no human touch |
| Working-capital or revenue effects | e.g. discounts captured, faster billing |
| Customer and employee measures | Complaints, satisfaction, effort score |
| Control coverage | Share of transactions checked automatically |

**Rule of thumb:** report identified, validated and realised value separately. Only realised
value goes into the annual results. The sample deck in this repo shows the full chain for a
fictional invoice process: 42 → 15 FTE, 11 → 3 days, payback about 11 months.

## 7. Maturity path

| Level | What it looks like |
|---|---|
| 1. Project | One process re-engineered with the army, results measured |
| 2. Programme | A pipeline of processes, a hub team, standard data requests |
| 3. Continuous | Monthly mining of key processes; drift alerts when cycle time or rework rises |
| 4. Self-improving | Process owners run their own diagnostics; redesign is routine, not a project |

## 8. Pitfalls

1. Automating before simplifying.
2. Mapping without data: insist on event logs or at least ticket exports.
3. No single owner: cross-functional processes stall without one.
4. Counting freed hours as savings before they are redeployed.
5. Ignoring the exception path: most cost hides there.
6. Skipping the pilot or measuring it without a baseline.

## 9. Works with the other armies

- **Audit Agent Army:** audit findings point to broken processes; re-engineering fixes them; audit retests.
- **Finance Agent Army:** sizes the value in the P&L and tracks realised savings.
- **Consulting Agent Army:** decides which processes matter most to strategy.
- **SDLC Agent Army:** builds the workflows, integrations and AI components the design needs.
