#!/usr/bin/env python3
"""Build the Project 8 report: Unified Control Framework, coverage and gap analysis.

Numbers are read from the recalculated workbook, so the report cannot disagree with it.
Charts come from tools/ucf_coverage.py.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).parent))
import doc_template as T
import p8_data as D

P8 = D.PROJECT
OUT, CHARTS = P8 / "deliverables", P8 / "output"
WORKBOOK = OUT / "Orvanta-Unified-Control-Framework.xlsx"
WHO = {r["id"]: r["name"] for r in D.MASTER["roles"]}
TITLE = {r["id"]: r["title"] for r in D.MASTER["roles"]}
FILLS = {"Implemented": "E1F0E7", "Partially implemented": "FCF3D2", "Planned": "F9DCCF", "Operating": "E1F0E7", "In progress": "E3EFF2",
         "On paper only": "FCF3D2", "Not covered": "F9DCCF", "Gap": "F9DCCF", "Scope decision": "FCF3D2", "Verified": "E1F0E7", "To verify": "FAD9B8",
         "Part verified": "FCF3D2"}
NOTE = "Implementation status is taken from the Statement of Applicability and was not assessed again. The company, its controls and its results are fictional."
pct = lambda v: f"{round(v * 100):d}%"


def person(role_id, short=None):
    return f"{WHO[role_id]}, {short or TITLE[role_id]}"


def load():
    wb = load_workbook(WORKBOOK, data_only=True)
    rows = lambda name: [r for r in wb[name].iter_rows(min_row=5, values_only=True) if r[0]]
    cov = [dict(key=r[0], name=r[1], unit=r[2], total=r[3], scope=r[4], operating=r[5], progress=r[6], paper=r[7], none=r[8], mapped=r[9],
                op_pct=r[10], ready=r[11], used=r[12], check=r[15], verification=r[16]) for r in rows("Coverage")]
    controls = [dict(id=r[0], domain=r[1], name=r[2], desc=r[3], status=r[4], owner=r[6], source=r[7], evidence=r[9], test=r[10], freq=r[11],
                     maps=list(r[12:18]), served=r[18], links=r[19], tests=r[21]) for r in rows("Controls")]
    gaps = [dict(fw=r[0], rid=r[1], topic=r[2], kind=r[3], state=r[4], controls=r[5], action=r[6], owner=r[8], due=r[9]) for r in rows("Gaps and Scope")]
    evidence = [dict(id=r[0], name=r[1], source=r[2], owner=r[4], controls=r[5], links=r[6], per_year=r[7]) for r in rows("Evidence Plan")]
    reqs = [dict(fw=r[0], rid=r[1], group=r[2], topic=r[3], scope=r[4], note=r[5], state=r[10]) for r in rows("Requirements")]
    dash = {r[0]: r[1] for r in wb["Dashboard"].iter_rows(min_row=4, max_row=60, values_only=True) if r[0]}
    domains = [r for r in wb["Dashboard"].iter_rows(min_row=4, max_row=60, values_only=True) if r[0] in dict(D.DOMAINS).values()]
    if any(c["check"] != "OK" for c in cov) or any(v != "OK" for k, v in dash.items() if str(k).startswith("Check")):
        raise SystemExit("Workbook checks are not all OK. Recalculate the workbook first.")
    return cov, controls, gaps, evidence, reqs, dash, domains


def build_factory(cov, controls, gaps, evidence, reqs, dash, domains):
    short = {f[0]: f[1] for f in D.FRAMEWORKS}
    n = len(controls)
    status = Counter(c["status"] for c in controls)
    in_scope = sum(c["scope"] for c in cov)
    not_covered = sum(c["none"] for c in cov)
    real_gaps = [g for g in gaps if g["kind"] == "Gap"]
    scope_open = [g for g in gaps if g["kind"] == "Scope decision"]
    links = dash["Mapping links"]
    four_plus = dash["Controls that serve four or more frameworks"]
    once, separate = dash["Tests per year when each control is tested once"], dash["Tests per year if each framework were tested separately"]
    low, high = min(cov, key=lambda c: c["ready"]), max(cov, key=lambda c: c["ready"])
    extensions = [c for c in controls if c["source"].endswith("extension")]
    clause_based = [c for c in controls if c["source"].startswith("Clause")]
    freq = Counter(c["freq"] for c in controls)
    weakest = sorted(domains, key=lambda d: d[5])[:3]

    def build(toc):
        d = T.BrandDoc(title="Unified Control Framework", subtitle="One control library for six frameworks: coverage, gaps and evidence plan",
                       label="Project 8  |  Multi-framework mapping", doc_id="ORV-UCF-001", version="1.0", date=D.DOC_DATE, author="Jahangir Shukurov",
                       reviewer=person("R-RISK"), approver=person("R-CISO", "CISO"), classification="Confidential (sample)", client="Orvanta Payments UAB",
                       history=[["1.0", D.DOC_DATE, "Jahangir Shukurov", "First issue, on Statement of Applicability v1.1"]], toc_pages=toc)

        d.h1("Executive summary", new_page=True)
        d.p("Orvanta answers to six sets of security requirements at once: ISO/IEC 27001 for its merchants, DORA for its supervisor, GDPR, the card "
            "program's PCI DSS, and customer questionnaires built on NIST CSF and SOC 2. Until now each was read separately. This framework replaces "
            f"that with one library of {n} controls, each written once and mapped to every framework it serves.", bold_lead="Situation.")
        d.stat_row([(str(n), "Common controls"), (str(len(cov)), "Frameworks mapped"), (str(in_scope), "Requirements in scope"), (str(len(real_gaps)), "Requirements with a gap")])
        d.p("", bold_lead="Key findings.", after=0)
        d.bullets([
            ("One control serves many frameworks.", f"{four_plus} of {n} controls serve four or more frameworks, through {links} mapping links."),
            ("Almost everything has a control mapped.", f"{in_scope - not_covered} of {in_scope} in-scope requirements are mapped. The exception is fraud risk under SOC 2."),
            ("Mapped is not the same as working.", f"Only {status['Implemented']} of {n} controls are fully implemented. Readiness runs from {pct(low['ready'])} for {short[low['key']]} to {pct(high['ready'])} for {short[high['key']]}."),
            ("Six requirements rest on plans alone.", "Supplier monitoring, security during disruption, independent review, data leakage prevention, ICT concentration risk and card data scope."),
            ("ISO/IEC 27001 does not cover everything.", f"{len(extensions)} controls had to be added for DORA and PCI DSS. None of them is in place yet."),
        ])
        d.p(f"The framework with a supervisor behind it, DORA, has the lowest readiness at {pct(low['ready'])}. Certification to ISO/IEC 27001 will not "
            "close that gap by itself. Separately, without one library the same question gets different answers from different teams, and customers and "
            "auditors notice.", bold_lead="Risk in business terms.")
        d.p("", bold_lead="Decisions needed.", after=0)
        d.table(["#", "Decision", "Owner", "By"], [
            ["1", "Adopt this library as the single control set for audits, supervision and customer questionnaires", WHO["R-CEO"], "4 Jun 2027"],
            ["2", f"Assign owners and dates to the {len(extensions)} extension controls", WHO["R-CISO"], "4 Jun 2027"],
            ["3", "Obtain legal confirmation of the open DORA scope questions", WHO["R-GC"], "30 Jun 2027"],
            ["4", "Agree the card data scope and responsibility matrix with the processor", WHO["R-CISO"], "31 Aug 2027"],
        ], [0.05, 0.6, 0.2, 0.15], size=8.5, keep=True)

        d.h1("Method", new_page=True)
        d.p("The library starts from the controls Orvanta already runs. Each common control is one thing Orvanta does, described in plain words, with an "
            "owner, a test and a piece of evidence. It is then mapped to the requirements it helps to meet.")
        d.bullets([
            ("Baseline.", f"{n - len(extensions) - len(clause_based)} controls are anchored to Annex A controls in the Statement of Applicability, and {len(clause_based)} to the management system clauses."),
            ("Extensions.", f"{len(extensions)} controls were added where DORA or PCI DSS asks for something ISO/IEC 27001 does not."),
            ("Status is inherited.", f"A control's status is the weakest status among its Annex A controls, as of {D.STATUS_DATE}. It was not assessed again."),
            ("One source.", "The mapping is held in one CSV file. The workbook, this report and the dashboard are generated from it."),
        ])
        d.h2("Unit of mapping and verification")
        d.table(["Framework", "Unit", "In scope", "How far the identifier list was verified"],
                [[c["name"], c["unit"], f"{c['scope']} of {c['total']}", c["verification"]] for c in cov], [0.25, 0.12, 0.1, 0.53], size=8, first_bold=True, keep=True)
        d.h2("How a requirement is rated")
        d.table(["State", "Meaning"], [
            ["Operating", "Every control mapped to the requirement is implemented"],
            ["In progress", "At least one mapped control is implemented or partly implemented, but not all are implemented"],
            ["On paper only", "Every mapped control is still planned"],
            ["Not covered", "No control is mapped"],
        ], [0.2, 0.8], size=8.5, fills=FILLS, zebra=False, keep=True)
        d.p("Readiness is the average score of the mapped controls, where implemented counts 1, partly implemented 0.5 and planned 0.")
        d.callout("The mapping is the author's judgment at the level of controls, categories, criteria, articles and requirement sections. It is not an official "
                  "crosswalk, a legal opinion or an assessor's conclusion. " + NOTE, lead="Reading note.")

        d.h1("Coverage by framework", new_page=True)
        d.p("The bars show the state of every in-scope requirement. Dark means the requirement is met by controls that all work today.", keep_next=True)
        d.figure(CHARTS / "coverage.png", "State of in-scope requirements, by framework.")
        d.table(["Framework", "In scope", "Operating", "In progress", "On paper only", "Not covered", "Readiness", "Controls"],
                [[short[c["key"]], c["scope"], c["operating"], c["progress"], c["paper"], c["none"], pct(c["ready"]), c["used"]] for c in cov],
                [0.19, 0.09, 0.11, 0.12, 0.14, 0.12, 0.12, 0.11], size=8.5, first_bold=True, keep=True)
        d.h2("How to read these numbers")
        d.bullets([
            ("Broad units hide detail.", "NIST CSF categories and the elements of GDPR Article 32 are wide. Each one is served by many controls, and one unfinished control keeps the whole unit in progress. Readiness is the fairer measure there."),
            ("Coverage is designed, readiness is earned.", "Mapping a control costs nothing. The readiness figures move only when a control owner finishes the work."),
            ("The workbook and the tool agree.", "The workbook recalculates every figure with formulas and compares it with the Python tool. All six checks pass."),
        ])

        d.h1("Where the controls sit", new_page=True)
        d.p("Each cell counts the links between the controls of a domain and the requirements of a framework. Darker means more of that framework rests on that domain.", keep_next=True)
        d.figure(CHARTS / "domain_heatmap.png", "Mapping links by control domain and framework. The number of controls is in brackets.", 0.9)
        d.table(["Domain", "Controls", "Implemented", "Partly", "Planned", "Average score"],
                [[r[0], r[1], r[2], r[3], r[4], pct(r[5])] for r in domains], [0.36, 0.12, 0.14, 0.12, 0.12, 0.14], size=8.5, first_bold=True, keep=True)
        d.p("The three weakest domains are " + ", ".join(f"{r[0]} ({pct(r[5])})" for r in weakest[:-1]) + f" and {weakest[-1][0]} ({pct(weakest[-1][5])}). "
            "They are also the ones DORA leans on most, which explains its low readiness.")

        d.h1("Gaps and open scope decisions", new_page=True)
        d.h2("Requirements with a gap")
        d.table(["Framework", "ID", "Topic", "State", "Action", "Owner", "Due"],
                [[short[g["fw"]], g["rid"], g["topic"], g["state"], g["action"], g["owner"], g["due"]] for g in real_gaps],
                [0.11, 0.07, 0.19, 0.1, 0.27, 0.15, 0.11], size=7.5, first_bold=True, fills=FILLS, keep=True)
        d.h2("What ISO/IEC 27001 alone does not give")
        d.p("These controls have no Annex A anchor. They exist because another framework asks for them.", keep_next=True)
        d.table(["ID", "Control", "Needed for", "Status", "Where it stands"],
                [[c["id"], c["name"], ", ".join(f"{short[k]} {v}" for k, v in zip(D.FW_KEYS, c["maps"]) if v and k in ("DORA", "PCI")), c["status"], D.NO_ANCHOR[c["id"]][4]] for c in extensions],
                [0.08, 0.25, 0.2, 0.1, 0.37], size=8, first_bold=True, fills=FILLS, keep=True)
        d.h2("Scope decisions still open")
        d.p("These requirements are outside the figures above until someone with authority decides whether they apply.", keep_next=True)
        d.table(["Framework", "ID", "Topic", "What must be decided", "Owner", "Due"],
                [[short[g["fw"]], g["rid"], g["topic"], g["action"], g["owner"], g["due"]] for g in scope_open],
                [0.12, 0.07, 0.22, 0.33, 0.15, 0.11], size=7.5, first_bold=True, keep=True)

        d.h1("Test once, comply many")
        d.p("Because one control serves several frameworks, it needs to be tested once, and one piece of evidence can answer several auditors. "
            f"The library needs {once} control tests a year. Testing each framework separately would need up to {separate:,}.")
        d.stat_row([(str(once), "Tests a year, once per control"), (f"{separate:,}", "If each framework were tested alone"), (pct(1 - once / separate), "Effort avoided, at most"),
                    (str(len(evidence)), "Evidence items")])
        d.callout("The comparison is an upper bound. It assumes every framework would otherwise be tested in full and separately, which few organizations do. "
                  "The practical saving is smaller, but the direction holds.", lead="Caution.")
        d.figure(CHARTS / "evidence_reuse.png", "The twelve evidence items that support the most framework requirements.", 0.92)
        top = sorted(evidence, key=lambda e: -e["links"])[:8]
        d.table(["Evidence", "What it is", "Owner", "Controls", "Most frequent use"],
                [[e["id"], e["name"], e["owner"], e["controls"], {12: "Monthly", 4: "Quarterly", 2: "Twice a year", 1: "Yearly"}[e["per_year"]]] for e in top],
                [0.1, 0.46, 0.18, 0.1, 0.16], size=8, first_bold=True, keep=True)
        d.h2("Test calendar")
        d.table(["Frequency", "Controls", "Tests a year"], [[k, freq[k], freq[k] * m] for k, m in (("Monthly", 12), ("Quarterly", 4), ("Twice a year", 2), ("Yearly", 1))]
                + [["Total", n, once]], [0.4, 0.3, 0.3], size=8.5, first_bold=True, last_bold=True, keep=True)

        d.h1("Keeping the library current")
        d.bullets([
            ("One owner.", "The CISO owns the library. Control owners own their controls and their tests."),
            ("One file.", "A change is made in the mapping file and reviewed like code. The workbook, charts and dashboard are rebuilt from it with one command."),
            ("Status follows the Statement of Applicability.", "When the Statement of Applicability is updated, the library is rebuilt. Status is never edited in two places."),
            ("New frameworks are added as columns.", "A new customer standard or regulation becomes one more column and one more catalog, not a new control set."),
            ("Reviewed every six months.", "And whenever a framework changes version, or a scope decision is made."),
        ])
        d.h2("How the tool is run")
        d.table(["Step", "Command", "Result"], [
            ["1", "python tools/p8_data.py", "Validates the mapping and writes the CSV files"],
            ["2", "python tools/ucf_coverage.py --data ... --out ... --html ...", "Coverage statistics, gap list, four charts and the dashboard page"],
            ["3", "python tools/build_p8_workbook.py", "Workbook with live formulas and a check against the tool"],
        ], [0.08, 0.5, 0.42], size=8.5, keep=True)
        d.p("The tool stops with an error if a control points to a requirement that is not in the catalog, so a typing mistake cannot become a false claim of coverage.")

        d.section(landscape=True)
        d.h1("Appendix A: control library")
        d.p(f"All {n} common controls with their mappings. Descriptions, tests and evidence are in the workbook.", keep_next=True)
        d.table(["ID", "Control", "Status", "Owner", "ISO/IEC 27001", "NIST CSF 2.0", "SOC 2", "GDPR Art. 32", "DORA", "PCI DSS"],
                [[c["id"], c["name"], c["status"].replace("Partially implemented", "Partly"), c["owner"]] + [m or "-" for m in c["maps"]] for c in controls],
                [0.06, 0.2, 0.08, 0.12, 0.09, 0.1, 0.1, 0.09, 0.08, 0.08], size=7, first_bold=True, fills={"Implemented": "E1F0E7", "Partly": "FCF3D2", "Planned": "F9DCCF"})
        outside = [r for r in reqs if r["scope"] in ("Not applicable", "Processor")]
        d.h1("Appendix B: requirements outside scope", new_page=True)
        d.p("These requirements are not counted. The reason is recorded so that the decision can be challenged.", keep_next=True)
        d.table(["Framework", "ID", "Topic", "Scope", "Reason"], [[short[r["fw"]], r["rid"], r["topic"], r["scope"], r["note"]] for r in outside],
                [0.12, 0.1, 0.26, 0.12, 0.4], size=8, first_bold=True)
        d.save(OUT / "ORV-UCF-001-Unified-Control-Framework-Report.docx")
        return d

    return build


def main():
    data = load()
    T.build_two_pass(build_factory(*data), OUT / "ORV-UCF-001-Unified-Control-Framework-Report.docx")
    print("Built ORV-UCF-001")
    for keep in (OUT / ".gitkeep", P8 / "previews/.gitkeep"):
        keep.unlink(missing_ok=True)
    cov, controls, gaps, *_ = data
    T.make_cover_image(P8 / "cover.png", "Project 8: Unified control framework", "Unified Control Framework",
                       "One control library mapped to six frameworks, including ISO/IEC 27001, NIST CSF 2.0 and SOC 2, with a Python coverage tool",
                       [(str(len(controls)), "common controls"), (str(len(cov)), "frameworks mapped"), (str(sum(c["scope"] for c in cov)), "requirements in scope"),
                        (str(sum(1 for g in gaps if g["kind"] == "Gap")), "gaps found")])


if __name__ == "__main__":
    main()
