# Process methods reference

## Core measures

| Measure | Definition |
|---|---|
| Cycle time (lead time) | Elapsed time from start trigger to end state, per case; report p50 and p90, not only the average |
| Touch time (processing time) | Time someone or something actually works on the case |
| Waiting time | Cycle time - touch time |
| Process cycle efficiency (PCE) | Value-add time / cycle time |
| Throughput | Cases completed per period |
| Work in progress (WIP) | Cases started but not finished |
| Little's law | WIP = throughput x cycle time (so cutting WIP cuts cycle time at the same throughput) |
| First-pass yield (FPY) | Share of cases completed without rework or exception |
| Rolled throughput yield | Product of FPY across steps |
| Cost per transaction | Fully loaded cost of the process / cases |
| Automation rate | Share of volume completed without human touch |
| SLA attainment | Share of cases completed within the promised time |

## Value-add classification
- **Value-add:** changes the case in a way the customer cares about and would pay for, done right the first time.
- **Business-required non-value-add:** required by law, regulation or a control that is still needed.
- **Waste:** everything else: waiting, rework, re-keying, unneeded approvals, searching, chasing.

## The eight wastes (DOWNTIME)
Defects, Overproduction, Waiting, Non-utilised talent, Transport (handoffs), Inventory (queues,
backlogs), Motion (system switching, searching), Extra processing.

## Process mining basics
An event log needs three columns: **case ID**, **activity**, **timestamp** (plus optional
resource, case type, amount). From it:
- **Variants:** unique sequences of activities; the share of cases on the top variant shows standardisation.
- **Rework:** an activity occurring more than once in a case.
- **Handoffs:** changes of resource or team between consecutive activities.
- **Conformance:** cases that skip required steps (e.g. approval after payment).
Tools: pandas for most of it; pm4py for discovery algorithms and conformance checking.

## Root-cause tools
- **5 whys:** ask why until you reach a cause someone can act on; test each answer with data.
- **Fishbone:** people, process, policy, systems, data, environment.
- **Pareto:** sort causes by impact; act on the vital few.

## Re-engineering principles
Organise around outcomes; let users of the output do the work; capture data once at the
source; put decisions where the work is; parallelise; pool dispersed resources; triage simple
vs complex; design the exception path. Sequence: eliminate → simplify → standardise →
digitise → automate.

## Process frameworks for scoping
Use a recognised process classification (a cross-industry process hierarchy from level 1
categories down to level 4 activities) to name and bound the process and to compare with
benchmarks. Always cite the benchmark source, date and definition.
