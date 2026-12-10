# Business Continuity and Incident Response

> **Sample engagement — fictional company, prepared for portfolio purposes.** Impact ratings, recovery estimates, the exercise and the incident described are simulated. Regulatory deadlines are marked as verified or flagged for verification inside the documents. Nothing here is legal advice.

![Cover](cover.png)

## Client situation

Orvanta Payments UAB had resilient technology and an untested 2023 incident plan with no reporting deadlines. Nobody had decided how long each part of the business could be down, so nobody could say whether recovery was fast enough. As a financial entity under DORA, it also faces strict incident reporting clocks.

## Objectives

- Set recovery objectives for every business process and test today's arrangements against them.
- Give leaders a continuity plan that says what it covers and what it does not.
- Replace the old incident plan with one that has clear authority, and write playbooks for the two most likely attacks.
- Put every notification duty in one place, with verified deadlines.
- Test the plan with a realistic exercise, and act on what it shows.

## Approach

- **Calculated tolerances:** owners rate impact at six points in time. The workbook derives the tolerable downtime and the criticality, which matched the earlier working view for all 12 processes.
- **Honest gap analysis:** recovery time is estimated for six scenarios and compared with each objective. Nine gaps are shown, not hidden.
- **Attacker's view in the playbooks:** each playbook follows a kill chain from the [risk assessment](../02-risk-assessment/README.md), maps the signs to MITRE ATT&CK, and explains why the steps come in that order.
- **Verified deadlines:** GDPR and DORA reporting times were checked against official sources. Contract-based deadlines are flagged for verification.
- **Exercise, then improve:** a ten-inject tabletop, scored by an evaluator, led to ten actions and to version 1.1 of the plan.

## Deliverables

| Deliverable | Files |
|---|---|
| Business Impact Analysis | [PDF](deliverables/ORV-BCM-001-Business-Impact-Analysis.pdf), [Word](deliverables/ORV-BCM-001-Business-Impact-Analysis.docx) |
| Continuity and incident workbook: BIA, recovery capability, notification matrix, exercise, actions | [Excel](deliverables/Orvanta-Continuity-and-Incident-Workbook.xlsx) |
| Business Continuity Strategy and Plan | [PDF](deliverables/ORV-BCM-003-Business-Continuity-Plan.pdf), [Word](deliverables/ORV-BCM-003-Business-Continuity-Plan.docx) |
| Incident Response Plan | [PDF](deliverables/ORV-IR-001-Incident-Response-Plan.pdf), [Word](deliverables/ORV-IR-001-Incident-Response-Plan.docx) |
| Ransomware Playbook | [PDF](deliverables/ORV-IR-002-Ransomware-Playbook.pdf), [Word](deliverables/ORV-IR-002-Ransomware-Playbook.docx) |
| Cloud Credential Compromise Playbook | [PDF](deliverables/ORV-IR-003-Cloud-Credential-Compromise-Playbook.pdf), [Word](deliverables/ORV-IR-003-Cloud-Credential-Compromise-Playbook.docx) |
| Regulatory Notification Matrix | [PDF](deliverables/ORV-IR-004-Regulatory-Notification-Matrix.pdf), [Word](deliverables/ORV-IR-004-Regulatory-Notification-Matrix.docx) |
| Tabletop Exercise Pack | [PDF](deliverables/ORV-EX-001-Tabletop-Exercise-Pack.pdf), [Word](deliverables/ORV-EX-001-Tabletop-Exercise-Pack.docx) |
| After-Action Report | [PDF](deliverables/ORV-EX-002-After-Action-Report.pdf), [Word](deliverables/ORV-EX-002-After-Action-Report.docx) |

## Key findings

- Six of twelve processes are critical. The shortest recovery time objective is four hours.
- Everyday failures and ransomware recovery meet their objectives. Tested restores took 3 hours 20 minutes against a 4-hour objective.
- Nine gaps remain: loss of the cloud region for six critical processes, and loss of the card processor or the bank for three.
- The exercise scored 2.7 out of 4. Detection worked, but authority, regulatory timing and communication did not.
- Twelve minutes were lost deciding who could suspend the bank connection. The plan now gives that authority in writing.

## Skills and frameworks

Business impact analysis, RTO, RPO and MTPD, continuity strategy, incident response planning, playbook writing, MITRE ATT&CK, tabletop exercise design and facilitation, after-action reporting, GDPR Articles 33 and 34, DORA incident reporting, ISO/IEC 27001:2022 controls A.5.24 to A.5.30, ISO 22301 concepts.

## Preview

| Impact over time | Recovery capability |
|---|---|
| ![Impact over time](previews/bia-impact.png) | ![Recovery capability](previews/bia-recovery.png) |

| Playbook: first hour | Playbook: attacker's view |
|---|---|
| ![First hour](previews/playbook-first-hour.png) | ![Attacker's view](previews/playbook-attacker-view.png) |

| Exercise injects | After-action results |
|---|---|
| ![Exercise injects](previews/exercise-injects.png) | ![After-action results](previews/after-action-results.png) |

![Notification matrix](previews/notification-matrix.png)
