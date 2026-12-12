# Unified Control Framework

> **Sample engagement — fictional company, prepared for portfolio purposes.** The mapping is the author's judgment, not an official crosswalk, a legal opinion or an assessor's conclusion. Implementation status is inherited from the Statement of Applicability and was not assessed again.

![Cover](cover.png)

## Client situation

Orvanta Payments UAB answers to six sets of security requirements at once: ISO/IEC 27001 for its merchants, DORA for its supervisor, GDPR, PCI DSS through the card program, and customer questionnaires built on NIST CSF 2.0 and SOC 2. Each was being read separately, by different people, from different lists.

## Objectives

- Write each control once and map it to every framework it serves.
- Show coverage honestly: what is mapped, and what actually works today.
- Find what ISO/IEC 27001 does not give Orvanta for DORA and PCI DSS.
- Plan evidence so that one test answers several frameworks.
- Keep the mapping in one file that a tool can check.

## Approach

- **Built from what exists:** 94 of the 102 controls are anchored to Annex A controls in the [Statement of Applicability](../04-statement-of-applicability/README.md) and 4 to the management system clauses. Status, owner, policy requirements and evidence are derived from it, not typed again.
- **Extended where needed:** 4 controls were added for DORA and PCI DSS requirements that ISO/IEC 27001 does not address.
- **Two measures, not one:** a requirement can be mapped and still not working. Each requirement is rated Operating, In progress, On paper only or Not covered, with a readiness score.
- **Scope stated:** requirements that do not apply, sit with the card processor or still need a decision are listed with the reason, and kept out of the figures.
- **One source, checked twice:** the mapping lives in a CSV file. A Python tool calculates coverage from it, the workbook recalculates the same figures with formulas, and the two are compared.

## Deliverables

| Deliverable | Files |
|---|---|
| Coverage and gap report | [PDF](deliverables/ORV-UCF-001-Unified-Control-Framework-Report.pdf), [Word](deliverables/ORV-UCF-001-Unified-Control-Framework-Report.docx) |
| Control framework workbook: controls, mapping, requirements, coverage, gaps, evidence plan | [Excel](deliverables/Orvanta-Unified-Control-Framework.xlsx) |
| Mapping data | [ucf_controls.csv](data/ucf_controls.csv), [framework_catalog.csv](data/framework_catalog.csv) |
| Coverage tool | [ucf_coverage.py](../tools/ucf_coverage.py) |
| Tool outputs: statistics, gap list, charts | [output/](output/) |
| Static dashboard (download and open in a browser) | [index.html](dashboard/index.html) |

## Key findings

- 93 of 102 controls serve four or more frameworks, through 649 mapping links.
- 230 of 231 in-scope requirements have a control mapped. The exception is fraud risk under SOC 2.
- Only 46 controls are fully implemented. Readiness runs from 61% for DORA to 74% for PCI DSS.
- Six requirements rest on planned controls alone, including ICT concentration risk and card data scope.
- Testing each control once needs 368 tests a year. Testing each framework separately would need up to 1,965.

## The tool

```bash
python tools/p8_data.py
python tools/ucf_coverage.py --data 08-unified-control-framework/data --out 08-unified-control-framework/output --html 08-unified-control-framework/dashboard/index.html
```

The tool needs only the Python standard library for the statistics, and matplotlib for the charts. It stops with an error if a control points to a requirement that is not in the catalog.

## Verification of framework identifiers

| Framework | Status |
|---|---|
| NIST CSF 2.0 | Verified against the official publication (NIST CSWP 29): 22 categories |
| ISO/IEC 27001:2022 Annex A | Control numbers and short names as used in the Statement of Applicability |
| SOC 2, GDPR Article 32, DORA, PCI DSS v4.0.1 | Checked against secondary sources only, and flagged for verification in the report |

## Skills and frameworks

Control framework design, multi-framework mapping, coverage and gap analysis, evidence planning, GRC automation with Python, ISO/IEC 27001:2022, NIST CSF 2.0, SOC 2 Trust Services Criteria, GDPR Article 32, DORA, PCI DSS v4.0.1.

## Preview

| Executive summary | Coverage by framework |
|---|---|
| ![Executive summary](previews/report-summary.png) | ![Coverage](previews/report-coverage.png) |

| Where the controls sit | Gaps |
|---|---|
| ![Domains](previews/report-domains.png) | ![Gaps](previews/report-gaps.png) |

![Control library](previews/control-library.png)

![Workbook dashboard](previews/workbook-dashboard.png)
