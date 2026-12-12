![Jahangir Shukurov: threat-informed GRC portfolio](assets/banner.png)

# GRC Portfolio

I am a final-year Information Security student in Baku with GRC and red-team internship experience. This portfolio shows the full range of Governance, Risk and Compliance work through eight connected projects for one fictional client, built to the standard of a professional consulting engagement.

> **Sample engagement — fictional company, prepared for portfolio purposes.** Orvanta Payments UAB does not exist. These are not real clients, audits or certifications. ISO/IEC 27001 Lead Auditor training is in progress.

## What makes it different

- **Threat-informed.** Every gap is tested against one question: would this control prevent or detect a real attack? Gaps are chained into attack paths and mapped to MITRE ATT&CK.
- **One client, one source of truth.** People, systems, vendors, risks and IDs stay consistent across all projects, as they must in a real engagement.
- **Working files, not screenshots.** Excel workbooks recalculate, documents come with source files, and scripts in `tools/` rebuild and validate the deliverables.
- **Written for decision makers.** Each report opens with a one-page summary: situation, findings, business risk and decisions needed.

## The client

[Orvanta Payments UAB](00-company-profile/README.md) is a fictional EU payment institution: 120 people, headquarters in Vilnius, engineering hub in Baku, EUR 3.2 billion in annual payment volume. Enterprise merchants require ISO/IEC 27001:2022 certification by November 2027, and GDPR and PCI DSS also shape the work.

## Projects

| | Project | What it shows | Status |
|---|---|---|---|
| <a href="00-company-profile/README.md"><img src="00-company-profile/cover.png" width="170" alt="Company Fact Sheet cover"></a> | **[0. Company Fact Sheet](00-company-profile/README.md)** | Client baseline: organization, 26 systems, 20 vendors, data flows, regulatory landscape and 12 baseline observations | Complete |
| <a href="01-gap-assessment/README.md"><img src="01-gap-assessment/cover.png" width="170" alt="Gap Assessment cover"></a> | **[1. ISO/IEC 27001:2022 Gap Assessment and Roadmap](01-gap-assessment/README.md)** | 123 requirements scored, attack path analysis, top 10 gaps, quick wins and a 12-month route to certification | Complete |
| <a href="02-risk-assessment/README.md"><img src="02-risk-assessment/cover.png" width="170" alt="Risk Assessment cover"></a> | **[2. Threat-Informed Risk Assessment](02-risk-assessment/README.md)** | 30 risks scored at three stages, MITRE ATT&CK threat mapping, three kill-chain scenarios, treatment plan and risk acceptance | Complete |
| <a href="03-isms-documentation/README.md"><img src="03-isms-documentation/cover.png" width="170" alt="ISMS Documentation cover"></a> | **[3. ISMS Documentation Suite](03-isms-documentation/README.md)** | ISMS manual, 12 policies and 2 procedures: 156 numbered requirements mapped to all 93 Annex A controls | Complete |
| <a href="04-statement-of-applicability/README.md"><img src="04-statement-of-applicability/cover.png" width="170" alt="Statement of Applicability cover"></a> | **[4. Statement of Applicability](04-statement-of-applicability/README.md)** | All 93 Annex A controls with applicability, status, owner, evidence and links to risks and policy requirements | Complete |
| <a href="05-internal-audit-management-review/README.md"><img src="05-internal-audit-management-review/cover.png" width="170" alt="Internal Audit cover"></a> | **[5. Internal Audit and Management Review](05-internal-audit-management-review/README.md)** | Three-year audit programme, 46-question audit with graded findings, root cause analysis, KPI dashboard and management review | Complete |
| <a href="06-third-party-risk/README.md"><img src="06-third-party-risk/cover.png" width="170" alt="Third-Party Risk cover"></a> | **[6. Third-Party Risk Management](06-third-party-risk/README.md)** | 20 suppliers tiered, an original 60-question due diligence set, three scored assessments with remediation, and a register of ICT suppliers | Complete |
| <a href="07-business-continuity-incident-response/README.md"><img src="07-business-continuity-incident-response/cover.png" width="170" alt="Continuity and Incident Response cover"></a> | **[7. Business Continuity and Incident Response](07-business-continuity-incident-response/README.md)** | Impact analysis, continuity plan, two attack playbooks, verified notification matrix, and a scored tabletop exercise with after-action report | Complete |
| <a href="08-unified-control-framework/README.md"><img src="08-unified-control-framework/cover.png" width="170" alt="Unified Control Framework cover"></a> | **[8. Unified Control Framework](08-unified-control-framework/README.md)** | 102 controls mapped to six frameworks, with coverage and gap analysis, an evidence plan and a Python coverage tool | Complete |

## How the projects connect

```mermaid
flowchart LR
    P0[0 Company Fact Sheet] --> P1[1 Gap Assessment]
    P1 --> P2[2 Risk Assessment]
    P2 --> P3[3 ISMS Documentation]
    P2 --> P4[4 Statement of Applicability]
    P3 --> P4
    P4 --> P5[5 Internal Audit]
    P2 --> P6[6 Third-Party Risk]
    P2 --> P7[7 Continuity and Incident Response]
    P4 --> P8[8 Unified Control Framework]
```

A gap found in Project 1 becomes a risk in Project 2, is treated by a control in Project 4, governed by a policy in Project 3 and tested by the audit in Project 5.

## A look inside

| Executive summary | Attack path analysis |
|---|---|
| ![Gap assessment executive summary](01-gap-assessment/previews/report-summary.png) | ![Attack path through current gaps](01-gap-assessment/previews/report-attack-path.png) |

## Repository layout

| Path | Contents |
|---|---|
| `NN-project-name/` | Case study README, `deliverables/` (source files and PDFs), `previews/` and `cover.png` |
| `assets/` | Brand mark and the reusable Word template |
| `tools/` | Python scripts that build and validate the deliverables |

## Main frameworks covered

ISO/IEC 27001:2022 with Amendment 1:2024, ISO/IEC 27005:2022, ISO 19011:2018, GDPR, PCI DSS v4.0.1, NIST CSF 2.0, SOC 2 Trust Services Criteria, MITRE ATT&CK, and NIS2 at scoping level. Standards are referenced by clause number, control ID and short name only; all descriptions are written in my own words.
