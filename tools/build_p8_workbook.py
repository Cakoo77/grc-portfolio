#!/usr/bin/env python3
"""Build the Project 8 Unified Control Framework workbook.

The workbook recalculates coverage with its own formulas and compares the result
with the figures from tools/ucf_coverage.py, so the two methods check each other.
"""
import csv
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, DataBarRule
from openpyxl.styles import Alignment, PatternFill
from openpyxl.utils import get_column_letter as L

sys.path.insert(0, str(Path(__file__).parent))
import p8_data as D
from build_p1_workbook import BOX, CENTER, F, INPUT, TINTED, WRAP, header, title
from build_p2_workbook import ROLE_LOOKUP, list_validation, write_rows
from doc_template import ACCENT, DISCLAIMER, MUTED, ROOT

OUT = D.PROJECT / "deliverables" / "Orvanta-Unified-Control-Framework.xlsx"
OUTPUT = D.PROJECT / "output"
GREEN, AMBER, RED, GREY, TEAL = "CFE6D8", "FBE9B0", "F3B9A3", "E3E8EA", "CFE3E8"
FIRST = 5
STATES = ["Operating", "In progress", "On paper only", "Not covered"]


def fills(ws, rng, mapping):
    for label, color in mapping.items():
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{label}"'], fill=PatternFill("solid", bgColor=color)))


def fmt(ws, rng, number_format):
    for row in ws[rng]:
        for cell in row:
            cell.number_format = number_format


def build():
    controls, catalog = D.export()
    problems = D.validate(controls, catalog)
    if problems:
        raise SystemExit("\n".join(problems))
    tool = {r["framework"]: r for r in csv.DictReader(open(OUTPUT / "coverage_summary.csv", encoding="utf-8"))}
    tool_json = json.loads((OUTPUT / "coverage.json").read_text(encoding="utf-8"))
    links = [(c["id"], k, ref) for c in controls for k in D.FW_KEYS for ref in c[k]]
    n_c, n_l, n_r = len(controls), len(links), len(catalog)
    c_last, l_last, r_last = FIRST + n_c - 1, FIRST + n_l - 1, FIRST + n_r - 1

    wb = Workbook()
    readme = wb.active
    readme.title = "README"
    title(readme, "Unified Control Framework")
    readme.column_dimensions["A"].width = 24
    readme.column_dimensions["B"].width = 104
    notes = [("Client", "Orvanta Payments UAB (fictional)"), ("Document ID", f"ORV-UCF-002, version 1.0, {D.DOC_DATE}"),
             ("Prepared by", "Jahangir Shukurov"), ("Classification", "Confidential (sample)"),
             ("Status basis", f"Implementation status comes from the Statement of Applicability v1.1, as of {D.STATUS_DATE}. Nothing was assessed again for this workbook."),
             ("", ""), ("How to use", ""),
             ("1. Dashboard", "Live counts: controls by status, coverage of each framework, gaps, and the saving from testing each control once."),
             ("2. Controls", f"{n_c} common controls with owner, policy requirements, evidence, test and the six framework mappings. Change a status here and every other sheet follows."),
             ("3. Mapping", f"The same mappings in long form: {n_l} links between a control and a framework requirement. Formulas on other sheets count from this sheet."),
             ("4. Requirements", f"All {n_r} framework requirements with scope, number of mapped controls, state and readiness."),
             ("5. Coverage", "Coverage of each framework, calculated here and compared with the Python tool's result."),
             ("6. Gaps and Scope", "Requirements with a gap, and scope decisions that are still open, each with an action, owner and date."),
             ("7. Evidence Plan", "Each evidence item, the controls it supports and how often its most frequent test uses it."),
             ("8. Roles", "Named role-holders from the Company Fact Sheet."),
             ("", ""), ("Editing", "Yellow cells are inputs. Counts, states, percentages and checks are formulas."),
             ("States", "Operating: every mapped control is implemented. In progress: at least one mapped control is implemented or partly implemented. On paper only: every mapped control is still planned. Not covered: no control is mapped."),
             ("Readiness", "The average score of the mapped controls, where implemented counts 1, partly implemented 0.5 and planned 0."),
             ("Limits", "The mapping is the author's judgment at the level of controls, categories, criteria, articles and requirement sections. It is not an official crosswalk and not an assessor's opinion. Framework entries are identifiers and short topic labels in our own words."),
             ("Verification", "The sheet 'Coverage' states how far each list of identifiers was verified. Items marked [verify against official source] must be confirmed before they are relied on."),
             ("Source of truth", "This workbook is built from data/ucf_controls.csv and data/framework_catalog.csv. The same files feed tools/ucf_coverage.py and the HTML dashboard.")]
    for i, (a, b) in enumerate(notes, start=4):
        readme.cell(row=i, column=1, value=a).font = F(bold=True, size=10)
        cell = readme.cell(row=i, column=2, value=b)
        cell.font, cell.alignment = F(size=10), WRAP

    ro = wb.create_sheet("Roles")
    title(ro, "Role-holders (from Company Fact Sheet)")
    header(ro, 4, ["Role ID", "Name", "Title", "Location"], [12, 24, 48, 10])
    write_rows(ro, [[r["id"], r["name"], r["title"], r["location"]] for r in D.MASTER["roles"]], [12, 24, 48, 10])

    # ---- Controls
    ws = wb.create_sheet("Controls", 1)
    title(ws, "Common controls", f"{DISCLAIMER}  Status as of {D.STATUS_DATE}.")
    cols = ["ID", "Domain", "Control", "Description", "Status (input)", "Owner role", "Owner", "Status source", "Policy requirements", "Evidence",
            "How it is tested", "Test frequency", "ISO/IEC 27001 Annex A", "NIST CSF 2.0", "SOC 2", "GDPR Art. 32", "DORA", "PCI DSS v4.0.1",
            "Frameworks served", "Mapping links", "Score", "Tests per year"]
    widths = [9, 17, 26, 46, 14, 10, 18, 16, 22, 13, 30, 11, 13, 13, 14, 12, 12, 12, 10, 9, 7, 8]
    header(ws, 4, cols, widths)
    rows = []
    for i, c in enumerate(controls, start=FIRST):
        rows.append([c["id"], c["domain"], c["name"], c["description"], c["status"], c["owner"], "=" + ROLE_LOOKUP.format(cell=f"F{i}"),
                     c["source"], ", ".join(c["requirements"]) or "-", ", ".join(c["evidence"]) or "-", c["test"], c["frequency"]]
                    + [", ".join(c[k]) for k in D.FW_KEYS]
                    + [f'=SUMPRODUCT(--(M{i}:R{i}<>""))', f"=COUNTIF(Mapping!$A${FIRST}:$A${l_last},A{i})",
                       f'=IF(E{i}="Implemented",1,IF(E{i}="Partially implemented",0.5,0))',
                       f'=IF(L{i}="Monthly",12,IF(L{i}="Quarterly",4,IF(L{i}="Twice a year",2,1)))'])
    write_rows(ws, rows, widths, center=(1, 5, 6, 12, 19, 20, 21, 22), inputs=(5,))
    list_validation(ws, f"E{FIRST}:E{c_last}", '"Implemented,Partially implemented,Planned"')
    fills(ws, f"E{FIRST}:E{c_last}", {"Implemented": GREEN, "Partially implemented": AMBER, "Planned": RED})
    ws.freeze_panes = f"D{FIRST}"
    ws.auto_filter.ref = f"A4:{L(len(cols))}{c_last}"

    # ---- Mapping (long form)
    mp = wb.create_sheet("Mapping", 2)
    title(mp, "Mapping in long form", f"{DISCLAIMER}  One row per link between a control and a framework requirement.")
    mcols, mw = ["Control ID", "Framework", "Requirement ID", "Key", "Control status", "Score"], [12, 12, 16, 20, 22, 8]
    header(mp, 4, mcols, mw)
    mrows = [[cid, k, ref, f'=B{i}&"|"&C{i}', f"=INDEX(Controls!$E${FIRST}:$E${c_last},MATCH(A{i},Controls!$A${FIRST}:$A${c_last},0))",
              f"=INDEX(Controls!$U${FIRST}:$U${c_last},MATCH(A{i},Controls!$A${FIRST}:$A${c_last},0))"]
             for i, (cid, k, ref) in enumerate(links, start=FIRST)]
    write_rows(mp, mrows, mw, center=(1, 2, 3, 6))
    for i in range(FIRST, l_last + 1):
        mp.row_dimensions[i].height = 14
    fills(mp, f"E{FIRST}:E{l_last}", {"Implemented": GREEN, "Partially implemented": AMBER, "Planned": RED})
    mp.freeze_panes = f"A{FIRST}"
    mp.auto_filter.ref = f"A4:F{l_last}"

    # ---- Requirements
    rq = wb.create_sheet("Requirements", 3)
    title(rq, "Framework requirements", f"{DISCLAIMER}  Identifiers and short topic labels only.")
    rcols = ["Framework", "Requirement ID", "Group", "Topic", "Scope (input)", "Scope note", "Key", "Controls mapped", "Implemented", "Planned", "State", "Readiness"]
    rw = [11, 13, 30, 44, 14, 48, 16, 9, 11, 9, 14, 10]
    header(rq, 4, rcols, rw)
    key_rng, st_rng, sc_rng = f"Mapping!$D${FIRST}:$D${l_last}", f"Mapping!$E${FIRST}:$E${l_last}", f"Mapping!$F${FIRST}:$F${l_last}"
    rrows = []
    for i, (fw, rid, group, topic, scope, note) in enumerate(catalog, start=FIRST):
        rrows.append([fw, rid, group, topic, scope, note or "-", f'=A{i}&"|"&B{i}', f"=COUNTIF({key_rng},G{i})",
                      f'=COUNTIFS({key_rng},G{i},{st_rng},"Implemented")', f'=COUNTIFS({key_rng},G{i},{st_rng},"Planned")',
                      f'=IF(E{i}="To confirm","Scope to confirm",IF(E{i}<>"In scope","Out of scope",IF(H{i}=0,"Not covered",IF(I{i}=H{i},"Operating",IF(J{i}=H{i},"On paper only","In progress")))))',
                      f'=IF(AND(E{i}="In scope",H{i}>0),SUMIFS({sc_rng},{key_rng},G{i})/H{i},"")'])
    write_rows(rq, rrows, rw, center=(1, 2, 5, 8, 9, 10, 11, 12), inputs=(5,))
    list_validation(rq, f"E{FIRST}:E{r_last}", '"In scope,Not applicable,Processor,To confirm"')
    fills(rq, f"K{FIRST}:K{r_last}", {"Operating": GREEN, "In progress": TEAL, "On paper only": AMBER, "Not covered": RED, "Out of scope": GREY, "Scope to confirm": GREY})
    fmt(rq, f"L{FIRST}:L{r_last}", "0%")
    rq.freeze_panes = f"C{FIRST}"
    rq.auto_filter.ref = f"A4:L{r_last}"
    rA, rE, rK, rL = (f"Requirements!${c}${FIRST}:${c}${r_last}" for c in "AEKL")

    # ---- Coverage
    cv = wb.create_sheet("Coverage", 4)
    title(cv, "Coverage by framework", f"{DISCLAIMER}  Calculated here and compared with tools/ucf_coverage.py.")
    ccols = ["Key", "Framework", "Unit of mapping", "Requirements", "In scope", "Operating", "In progress", "On paper only", "Not covered", "Mapped %",
             "Operating %", "Readiness %", "Controls used", "Tool: operating", "Tool: readiness %", "Check", "How far the identifier list was verified"]
    cw = [8, 34, 16, 12, 9, 10, 10, 10, 9, 9, 10, 10, 9, 9, 10, 8, 84]
    header(cv, 4, ccols, cw)
    crow = []
    for i, (key, short, full, unit, verification) in enumerate(D.FRAMEWORKS, start=FIRST):
        col = L(13 + D.FW_KEYS.index(key))
        crow.append([key, full, unit, f"=COUNTIF({rA},A{i})", f'=COUNTIFS({rA},A{i},{rE},"In scope")']
                    + [f'=COUNTIFS({rA},A{i},{rK},"{s}")' for s in STATES]
                    + [f"=IF(E{i}=0,0,(E{i}-I{i})/E{i})", f"=IF(E{i}=0,0,F{i}/E{i})", f"=IF(E{i}=0,0,SUMIFS({rL},{rA},A{i})/E{i})",
                       f'=COUNTIF(Controls!${col}${FIRST}:${col}${c_last},"?*")', int(tool[key]["operating"]), float(tool[key]["readiness_pct"]) / 100,
                       f'=IF(AND(F{i}=N{i},ABS(L{i}-O{i})<0.001),"OK","Check")', verification])
    last = write_rows(cv, crow, cw, center=tuple(range(1, 17)))
    for i in range(FIRST, last + 1):
        cv.cell(row=i, column=2).alignment = WRAP
        cv.cell(row=i, column=17).alignment = WRAP
        cv.row_dimensions[i].height = 40
    fmt(cv, f"J{FIRST}:L{last}", "0%")
    fmt(cv, f"O{FIRST}:O{last}", "0.0%")
    fills(cv, f"P{FIRST}:P{last}", {"OK": GREEN, "Check": RED})
    cv.conditional_formatting.add(f"L{FIRST}:L{last}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color=ACCENT))
    cv.freeze_panes = f"C{FIRST}"
    cv_last = last

    # ---- Gaps and scope
    gp = wb.create_sheet("Gaps and Scope", 5)
    title(gp, "Gaps and open scope decisions", f"{DISCLAIMER}  The state column is live: it changes when a control status or scope changes.")
    gcols = ["Framework", "Requirement ID", "Topic", "Type", "State now", "Mapped controls", "Action", "Owner role", "Owner", "Due"]
    gw = [11, 13, 40, 16, 14, 16, 62, 10, 20, 13]
    header(gp, 4, gcols, gw)
    short = {f[0]: f[1] for f in D.FRAMEWORKS}
    items = [(g, "Gap") for g in tool_json["gaps"]] + [(g, "Scope decision") for g in tool_json["to_confirm"]]
    grows = []
    for i, (g, kind) in enumerate(items, start=FIRST):
        action, owner, due = D.ACTIONS[(g["framework"], g["requirement_id"])]
        due = due or D.soa_target(g["requirement_id"])
        grows.append([g["framework"], g["requirement_id"], g["topic"], kind,
                      f'=INDEX(Requirements!$K${FIRST}:$K${r_last},MATCH(A{i}&"|"&B{i},Requirements!$G${FIRST}:$G${r_last},0))',
                      g["control_ids"].replace(";", ",") or "-", action, owner, "=" + ROLE_LOOKUP.format(cell=f"H{i}"), due])
    g_last = write_rows(gp, grows, gw, center=(1, 2, 4, 5, 8, 10))
    fills(gp, f"E{FIRST}:E{g_last}", {"Operating": GREEN, "In progress": TEAL, "On paper only": AMBER, "Not covered": RED, "Out of scope": GREY, "Scope to confirm": GREY})
    gp.freeze_panes = f"C{FIRST}"
    gp.auto_filter.ref = f"A4:J{g_last}"

    # ---- Evidence plan
    ev = wb.create_sheet("Evidence Plan", 6)
    title(ev, "Evidence plan: test once, comply many", f"{DISCLAIMER}  One evidence item is collected once and reused for every framework its controls serve.")
    ecols = ["Evidence ID", "Evidence", "Where it comes from", "Owner role", "Owner", "Controls supported", "Mapping links supported", "Uses per year (most frequent test)"]
    ew = [11, 58, 34, 10, 22, 11, 11, 11]
    header(ev, 4, ecols, ew)
    ev_rng, link_rng, test_rng = (f"Controls!${c}${FIRST}:${c}${c_last}" for c in "JTV")
    import p4_data
    erows = [[e[0], e[1], e[2], e[3], "=" + ROLE_LOOKUP.format(cell=f"D{i}"), f'=COUNTIF({ev_rng},"*"&A{i}&"*")',
              f"=SUMPRODUCT(ISNUMBER(SEARCH(A{i},{ev_rng}))*{link_rng})", f"=SUMPRODUCT(MAX(ISNUMBER(SEARCH(A{i},{ev_rng}))*{test_rng}))"]
             for i, e in enumerate(p4_data.EVIDENCE, start=FIRST)]
    e_last = write_rows(ev, erows, ew, center=(1, 4, 6, 7, 8))
    ev.conditional_formatting.add(f"G{FIRST}:G{e_last}", DataBarRule(start_type="num", start_value=0, end_type="max", color=ACCENT))
    ev.freeze_panes = f"C{FIRST}"
    ev.auto_filter.ref = f"A4:H{e_last}"

    # ---- Dashboard
    db = wb.create_sheet("Dashboard", 1)
    title(db, "Unified Control Framework: dashboard", f"{DISCLAIMER}  Status as of {D.STATUS_DATE}.")
    for col, width in zip("ABCDEFGH", [58, 13, 13, 13, 13, 13, 13, 13]):
        db.column_dimensions[col].width = width
    cE, cS, cT, cU, cV, cB = (f"Controls!${c}${FIRST}:${c}${c_last}" for c in "ESTUVB")
    kpis = [("Common controls", f"=COUNTA(Controls!$A${FIRST}:$A${c_last})"), ("Implemented", f'=COUNTIF({cE},"Implemented")'),
            ("Partially implemented", f'=COUNTIF({cE},"Partially implemented")'), ("Planned", f'=COUNTIF({cE},"Planned")'),
            ("Framework requirements in scope", f'=COUNTIF({rE},"In scope")'), ("Mapping links", f"=COUNTA(Mapping!$A${FIRST}:$A${l_last})"),
            ("Requirements with a gap (not covered or on paper only)", f'=COUNTIF({rK},"Not covered")+COUNTIF({rK},"On paper only")'),
            ("Scope decisions still open", f'=COUNTIF({rE},"To confirm")'),
            ("Controls that serve four or more frameworks", f'=COUNTIF({cS},">=4")'),
            ("Tests per year when each control is tested once", f"=SUM({cV})"),
            ("Tests per year if each framework were tested separately", f"=SUMPRODUCT({cV},{cS})"),
            ("Testing effort avoided", "=1-B13/B14")]
    for i, (label, formula) in enumerate(kpis, start=4):
        a, b = db.cell(row=i, column=1, value=label), db.cell(row=i, column=2, value=formula)
        a.font, b.font = F(size=10), F(size=11, bold=True, color=ACCENT)
        a.border = b.border = BOX
        a.fill, b.alignment = TINTED, CENTER
    db["B15"].number_format = "0%"
    db["B13"].number_format = db["B14"].number_format = "#,##0"

    top = 18
    header(db, top, ["Framework", "In scope", "Operating", "In progress", "On paper only", "Not covered", "Operating %", "Readiness %"])
    for i, (key, short_name, *_rest) in enumerate(D.FRAMEWORKS):
        r, src = top + 1 + i, FIRST + i
        values = [short_name] + [f"=Coverage!{c}{src}" for c in "EFGHIKL"]
        for c, v in enumerate(values, start=1):
            cell = db.cell(row=r, column=c, value=v)
            cell.font, cell.border, cell.alignment = F(size=10), BOX, (WRAP if c == 1 else CENTER)
    f_end = top + len(D.FRAMEWORKS)
    fmt(db, f"G{top + 1}:H{f_end}", "0%")
    db.conditional_formatting.add(f"H{top + 1}:H{f_end}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color=ACCENT))

    dtop = f_end + 3
    header(db, dtop, ["Domain", "Controls", "Implemented", "Partially", "Planned", "Average score"])
    for i, (_code, name) in enumerate(D.DOMAINS):
        r = dtop + 1 + i
        values = [name, f"=COUNTIF({cB},A{r})", f'=COUNTIFS({cB},A{r},{cE},"Implemented")', f'=COUNTIFS({cB},A{r},{cE},"Partially implemented")',
                  f'=COUNTIFS({cB},A{r},{cE},"Planned")', f"=IF(B{r}=0,0,SUMIFS({cU},{cB},A{r})/B{r})"]
        for c, v in enumerate(values, start=1):
            cell = db.cell(row=r, column=c, value=v)
            cell.font, cell.border, cell.alignment = F(size=10), BOX, (WRAP if c == 1 else CENTER)
    d_end = dtop + len(D.DOMAINS)
    fmt(db, f"F{dtop + 1}:F{d_end}", "0%")
    db.conditional_formatting.add(f"F{dtop + 1}:F{d_end}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color=ACCENT))

    chk = d_end + 2
    checks = [("Check: domain totals equal the number of controls", f'=IF(SUM(B{dtop + 1}:B{d_end})=B4,"OK","Check")'),
              ("Check: statuses add up to the number of controls", '=IF(B5+B6+B7=B4,"OK","Check")'),
              ("Check: every mapping link points to a known requirement", f'=IF(SUMPRODUCT(--ISNA(MATCH(Mapping!$D${FIRST}:$D${l_last},Requirements!$G${FIRST}:$G${r_last},0)))=0,"OK","Check")'),
              ("Check: workbook agrees with the Python tool", f'=IF(COUNTIF(Coverage!$P${FIRST}:$P${cv_last},"OK")={len(D.FRAMEWORKS)},"OK","Check")')]
    for i, (label, formula) in enumerate(checks):
        a, b = db.cell(row=chk + i, column=1, value=label), db.cell(row=chk + i, column=2, value=formula)
        a.font, b.font, a.border, b.border, b.alignment = F(size=10), F(size=10, bold=True), BOX, BOX, CENTER
    fills(db, f"B{chk}:B{chk + len(checks) - 1}", {"OK": GREEN, "Check": RED})
    db.freeze_panes = "A4"

    wb.move_sheet("Roles", offset=len(wb.sheetnames))
    for sheet in wb:
        sheet.page_setup.orientation = "landscape"
        sheet.page_setup.fitToWidth = 1
        sheet.page_setup.fitToHeight = 0
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
    wb["Dashboard"].page_setup.fitToHeight = 1
    props = wb.properties
    props.creator, props.title, props.subject = "Jahangir Shukurov", "Unified Control Framework", DISCLAIMER
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print("Saved", OUT.name, f"{n_c} controls, {n_l} links, {n_r} requirements")


if __name__ == "__main__":
    build()
