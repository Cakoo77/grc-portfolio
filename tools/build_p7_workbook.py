#!/usr/bin/env python3
"""Build the Project 7 continuity and incident response workbook: BIA, recovery capability, notifications, exercise and actions."""
import json
import sys
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Alignment, PatternFill
from openpyxl.utils import get_column_letter as L

sys.path.insert(0, str(Path(__file__).parent))
import p7_data as D
from build_p1_workbook import BOX, F, INPUT, TINTED, WRAP, header, title
from build_p2_workbook import ROLE_LOOKUP, list_validation, write_rows
from doc_template import ACCENT, DISCLAIMER, MUTED, ROOT

MASTER = json.loads((ROOT / "00-company-profile/data/orvanta_master.json").read_text(encoding="utf-8"))
BP = {p["id"]: p for p in MASTER["processes"]}
OUT = ROOT / "07-business-continuity-incident-response/deliverables/Orvanta-Continuity-and-Incident-Workbook.xlsx"
GREEN, AMBER, ORANGE, RED, GREY = "CFE6D8", "FBE9B0", "F6C08F", "F3B9A3", "E3E8EA"
day = lambda text: datetime.strptime(text, "%d %b %Y").date()


def fills(ws, rng, mapping):
    for label, color in mapping.items():
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{label}"'], fill=PatternFill("solid", bgColor=color)))


def build():
    wb = Workbook()
    readme = wb.active
    readme.title = "README"
    title(readme, "Continuity and Incident Response Workbook")
    readme.column_dimensions["A"].width = 24
    readme.column_dimensions["B"].width = 100
    notes = [("Client", "Orvanta Payments UAB (fictional)"), ("Document ID", f"ORV-BCM-002, version 1.0, {D.AS_OF}"), ("Prepared by", "Jahangir Shukurov"), ("Classification", "Confidential (sample)"),
             ("Evidence basis", "Impact ratings, recovery estimates, the exercise and its results are simulated. No real organization was assessed."),
             ("", ""), ("How to use", ""),
             ("1. Dashboard", "Live counts: critical processes, recovery gaps by scenario, notification duties, exercise score and action status."),
             ("2. BIA", "Twelve processes. Enter the impact rating at each point in time and the tolerable downtime and criticality are calculated."),
             ("3. Recovery Capability", "Estimated recovery time for each process in six scenarios, compared with its recovery time objective."),
             ("4. Notification Matrix", "Eleven notification duties with trigger, deadline, owner, basis and verification status."),
             ("5. Exercise", "Ten timed injects for the tabletop exercise, with expected responses and discussion questions."),
             ("6. Evaluation", "Six exercise objectives scored from 1 to 4."),
             ("7. Improvement Actions", "Ten actions from the exercise, with owners, dates and schedule status."),
             ("8. Roles", "Named role-holders from the Company Fact Sheet."),
             ("", ""), ("Editing", "Yellow cells are inputs. Tolerances, criticality, gap checks, statuses and counts are formulas."),
             ("Impact scale", "Ratings 1 to 5 use the impact scale in the Risk Management Methodology (ORV-RISK-001). A rating of 4 is Major."),
             ("Regulatory deadlines", "Deadlines marked Verified were checked against official sources in November 2026. Items marked [verify] must be confirmed before use. This is not legal advice.")]
    for i, (a, b) in enumerate(notes, start=4):
        readme.cell(row=i, column=1, value=a).font = F(bold=True, size=10)
        cell = readme.cell(row=i, column=2, value=b)
        cell.font, cell.alignment = F(size=10), WRAP

    ro = wb.create_sheet("Roles")
    title(ro, "Role-holders (from Company Fact Sheet)")
    header(ro, 4, ["Role ID", "Name", "Title", "Location"], [12, 24, 48, 10])
    write_rows(ro, [[r["id"], r["name"], r["title"], r["location"]] for r in MASTER["roles"]], [12, 24, 48, 10])

    # BIA -----------------------------------------------------------------------------------
    b = wb.create_sheet("BIA")
    title(b, "Business impact analysis")
    b["A3"] = "Rate the impact of an outage at each point in time, from 1 to 5. The maximum tolerable period of disruption is the first point where impact reaches 4 (Major)."
    b["A3"].font = F(color=MUTED)
    cols = ["ID", "Process", "Owner ID", "Owner", "Systems", "Suppliers", "Peak or deadline"] + [D.BUCKET_LABEL[x] for x in D.BUCKETS] + \
           ["MTPD (hours)", "Criticality", "RTO (hours)", "RPO (minutes)", "RTO check", "Fact Sheet view", "Agrees"]
    widths = [8, 30, 11, 20, 24, 22, 28] + [8] * 6 + [9, 11, 8, 9, 12, 11, 9]
    header(b, 4, cols, widths)
    rows = []
    for i, (pid, (impact, rto, rpo, suppliers, peak)) in enumerate(D.BIA.items(), start=5):
        p = BP[pid]
        rows.append([pid, p["name"], p["owner"], "=" + ROLE_LOOKUP.format(cell=f"C{i}"), ", ".join(p["systems"]), suppliers, peak, *impact,
                     f'=IF(H{i}>=4,1,IF(I{i}>=4,4,IF(J{i}>=4,8,IF(K{i}>=4,24,IF(L{i}>=4,72,IF(M{i}>=4,168,999))))))',
                     f'=IF(N{i}<=24,"Critical",IF(N{i}<=168,"High","Medium"))', rto, rpo, f'=IF(P{i}<N{i},"OK","Too long")', p["criticality"], f'=IF(O{i}=S{i},"Yes","No")'])
    b_last = write_rows(b, rows, widths, center=tuple(range(8, 21)) + (1, 3), inputs=(8, 9, 10, 11, 12, 13, 16, 17))
    list_validation(b, f"H5:M{b_last}", '"1,2,3,4,5"')
    b.conditional_formatting.add(f"H5:M{b_last}", ColorScaleRule(start_type="num", start_value=1, start_color="CFE6D8", mid_type="num", mid_value=3, mid_color="FBE3A8", end_type="num", end_value=5, end_color="E9805F"))
    fills(b, f"O5:O{b_last}", {"Critical": RED, "High": AMBER, "Medium": GREEN})
    fills(b, f"R5:R{b_last}", {"Too long": RED})
    b.freeze_panes = "C5"
    b.auto_filter.ref = f"A4:T{b_last}"
    bia = lambda col: f"BIA!${col}$5:${col}${b_last}"

    # Recovery capability -------------------------------------------------------------------
    rc = wb.create_sheet("Recovery Capability")
    title(rc, "Recovery capability against objectives")
    rc["A3"] = "Hours are estimates of recovery time with today's arrangements. A dash means the scenario does not affect the process."
    rc["A3"].font = F(color=MUTED)
    names = [s[1] for s in D.SCENARIOS]
    cols = ["ID", "Process", "RTO (hours)"] + [f"{s[0]} hours" for s in D.SCENARIOS] + [f"{s[0]} result" for s in D.SCENARIOS] + ["Gaps"]
    widths = [8, 32, 8] + [9] * 6 + [9] * 6 + [7]
    header(rc, 4, cols, widths)
    rows = []
    for i, (pid, hours) in enumerate(D.CAPABILITY.items(), start=5):
        row = [pid, BP[pid]["name"], f"=INDEX({bia('P')},MATCH(A{i},{bia('A')},0))"] + ["-" if h is None else h for h in hours]
        row += [f'=IF({L(4 + k)}{i}="-","-",IF({L(4 + k)}{i}<=$C{i},"Meets","Gap"))' for k in range(6)]
        row.append(f'=COUNTIF(J{i}:O{i},"Gap")')
        rows.append(row)
    rc_last = write_rows(rc, rows, widths, center=tuple(range(3, 17)) + (1,), inputs=tuple(range(4, 10)))
    fills(rc, f"J5:O{rc_last}", {"Gap": RED, "Meets": GREEN})
    for k, name in enumerate(names):
        cell = rc.cell(row=rc_last + 2 + k, column=1, value=f"{D.SCENARIOS[k][0]}: {name}")
        cell.font = F(color=MUTED)
    rc.freeze_panes = "C5"
    cap = lambda col: f"'Recovery Capability'!${col}$5:${col}${rc_last}"

    # Notification matrix -------------------------------------------------------------------
    nm = wb.create_sheet("Notification Matrix")
    title(nm, "Regulatory and contractual notification matrix")
    nm["A3"] = "Deadlines marked Verified were checked against official sources in November 2026. Confirm anything marked [verify] before use. This is not legal advice."
    nm["A3"].font = F(color=MUTED)
    widths = [7, 30, 26, 38, 54, 11, 20, 34, 46, 11]
    header(nm, 4, ["ID", "Obligation", "Recipient", "Trigger", "Deadline", "Owner ID", "Owner", "Basis", "Verification", "Status"], widths)
    rows = [[n[0], n[1], n[2], n[3], n[4], n[5], "=" + ROLE_LOOKUP.format(cell=f"F{i}"), n[6], n[7],
             f'=IF(ISNUMBER(SEARCH("[verify",I{i})),IF(LEFT(I{i},8)="Verified","Part verified","To verify"),IF(LEFT(I{i},8)="Verified","Verified","Not fixed"))'] for i, n in enumerate(D.NOTIFICATIONS, start=5)]
    n_last = write_rows(nm, rows, widths, center=(1, 6, 10))
    fills(nm, f"J5:J{n_last}", {"Verified": GREEN, "Part verified": AMBER, "To verify": ORANGE, "Not fixed": GREY})
    nm.freeze_panes = "C5"

    # Exercise ------------------------------------------------------------------------------
    ex = wb.create_sheet("Exercise")
    title(ex, f"{D.EXERCISE['name']}: timed injects")
    ex["A3"] = f"Tabletop exercise held on {D.EXERCISE['date']}, {D.EXERCISE['time']}. The facilitator reads each inject at the minute shown."
    ex["A3"].font = F(color=MUTED)
    widths = [8, 9, 12, 70, 46, 46]
    header(ex, 4, ["ID", "Minute", "Scenario clock", "Inject", "Expected response", "Question for discussion"], widths)
    write_rows(ex, [list(x) for x in D.INJECTS], widths, center=(1, 2, 3))
    ex.freeze_panes = "D5"

    ev = wb.create_sheet("Evaluation")
    title(ev, "Exercise evaluation")
    ev["A3"] = "Scores: 1 not met, 2 partly met, 3 largely met, 4 met."
    ev["A3"].font = F(color=MUTED)
    widths = [7, 54, 8, 14, 80]
    header(ev, 4, ["ID", "Objective", "Score", "Result", "Evaluator's comment"], widths)
    rows = [[o[0], o[1], o[2], f'=INDEX({{"Not met","Partly met","Largely met","Met"}},C{i})', o[3]] for i, o in enumerate(D.OBJECTIVES, start=5)]
    e_last = write_rows(ev, rows, widths, center=(1, 3, 4), inputs=(3,))
    list_validation(ev, f"C5:C{e_last}", '"1,2,3,4"')
    fills(ev, f"D5:D{e_last}", {"Met": GREEN, "Largely met": "DCEFE5", "Partly met": AMBER, "Not met": RED})
    ev.cell(row=e_last + 2, column=2, value="Average score").font = F(bold=True)
    cell = ev.cell(row=e_last + 2, column=3, value=f"=AVERAGE(C5:C{e_last})")
    cell.font, cell.number_format, cell.alignment = F(bold=True), "0.0", Alignment(horizontal="center")

    ia = wb.create_sheet("Improvement Actions")
    title(ia, "Improvement actions from the exercise")
    ia["A3"] = "Status as of the date on the Dashboard. Lessons addressed and schedule are formulas."
    ia["A3"].font = F(color=MUTED)
    widths = [8, 74, 11, 20, 13, 12, 10, 11]
    header(ia, 4, ["ID", "Action", "Owner ID", "Owner", "Due date", "Status", "Lessons addressed", "Schedule"], widths)
    lesson_col = "Lessons!$D$5:$D$40"
    rows = [[a[0], a[1], a[2], "=" + ROLE_LOOKUP.format(cell=f"C{i}"), day(a[3]), a[4], f"=COUNTIF({lesson_col},A{i})",
             f'=IF(F{i}="Done","Done",IF(E{i}<Dashboard!$B$4,"Overdue","On time"))'] for i, a in enumerate(D.IMPROVEMENTS, start=5)]
    ia_last = write_rows(ia, rows, widths, center=(1, 3, 5, 6, 7, 8), inputs=(3, 5, 6))
    for r in range(5, ia_last + 1):
        ia.cell(row=r, column=5).number_format = "DD MMM YYYY"
    list_validation(ia, f"F5:F{ia_last}", '"Planned,In progress,Done"')
    fills(ia, f"H5:H{ia_last}", {"Overdue": RED, "On time": AMBER, "Done": GREEN})
    ia.freeze_panes = "C5"

    ls = wb.create_sheet("Lessons")
    title(ls, "Lessons from the exercise")
    widths = [7, 48, 90, 9]
    header(ls, 4, ["ID", "Lesson", "What happened", "Action"], widths)
    write_rows(ls, [list(x) for x in D.LESSONS], widths, center=(1, 4))

    # Dashboard -----------------------------------------------------------------------------
    ds = wb.create_sheet("Dashboard")
    title(ds, "Dashboard")
    for col, width in zip("ABCD", (48, 16, 16, 16)):
        ds.column_dimensions[col].width = width
    ds["A4"], ds["B4"] = "As-of date (input)", datetime.strptime(D.AS_OF, "%d %B %Y").date()
    ds["A4"].font = F(bold=True)
    ds["B4"].font, ds["B4"].fill, ds["B4"].number_format, ds["B4"].alignment = F(bold=True, size=11, color=ACCENT), INPUT, "DD MMM YYYY", Alignment(horizontal="right")
    facts = [("Processes analyzed", f"=COUNTA({bia('A')})"), ("Critical processes", f'=COUNTIF({bia("O")},"Critical")'),
             ("Processes where the BIA agrees with the Fact Sheet", f'=COUNTIF({bia("T")},"Yes")'), ("Recovery gaps across all scenarios", f"=SUM({cap('P')})"),
             ("Notification duties", f"=COUNTA('Notification Matrix'!$A$5:$A${n_last})"), ("Notification duties fully verified", f"=COUNTIF('Notification Matrix'!$J$5:$J${n_last},\"Verified\")"),
             ("Exercise average score, of 4", f"=Evaluation!C{e_last + 2}"), ("Improvement actions done", f"=COUNTIF('Improvement Actions'!$F$5:$F${ia_last},\"Done\")"),
             ("Improvement actions overdue", f"=COUNTIF('Improvement Actions'!$H$5:$H${ia_last},\"Overdue\")")]
    for i, (label, formula) in enumerate(facts, start=5):
        ds.cell(row=i, column=1, value=label).font = F(bold=True)
        cell = ds.cell(row=i, column=2, value=formula)
        cell.font, cell.fill, cell.alignment = F(bold=True, size=11, color=ACCENT), TINTED, Alignment(horizontal="right")
    ds["B11"].number_format = "0.0"
    header(ds, 16, ["Scenario", "Processes affected", "Meet objective", "Gap"])
    for k, (sid, name) in enumerate(D.SCENARIOS):
        i, col = 17 + k, L(10 + k)
        values = [f"{sid} {name}", f'=COUNTIF({cap(col)},"Meets")+COUNTIF({cap(col)},"Gap")', f'=COUNTIF({cap(col)},"Meets")', f'=COUNTIF({cap(col)},"Gap")']
        for c, v in enumerate(values, start=1):
            cell = ds.cell(row=i, column=c, value=v)
            cell.font, cell.border = F(), BOX
            cell.alignment = Alignment(horizontal="center") if c > 1 else Alignment()
    ds.conditional_formatting.add("D17:D22", CellIsRule(operator="greaterThan", formula=["0"], fill=PatternFill("solid", bgColor=RED)))
    header(ds, 25, ["Criticality", "Processes"])
    for i, level in enumerate(("Critical", "High", "Medium"), start=26):
        for c, v in enumerate((level, f"=COUNTIF({bia('O')},A{i})"), start=1):
            cell = ds.cell(row=i, column=c, value=v)
            cell.font, cell.border = F(), BOX
            cell.alignment = Alignment(horizontal="center") if c > 1 else Alignment()
    ds.cell(row=30, column=1, value="Totals check").font = F(bold=True, color=MUTED)
    ds.cell(row=30, column=2, value='=IF(AND(SUM(B26:B28)=B5,SUM(D17:D22)=B8,COUNTIF(BIA!$R$5:$R$40,"Too long")=0),"OK","CHECK")').font = F(bold=True, color=MUTED)
    ds.freeze_panes = "A4"

    wb["Dashboard"].sheet_properties.tabColor = ACCENT
    wb._sheets = [wb[n] for n in ["README", "Dashboard", "BIA", "Recovery Capability", "Notification Matrix", "Exercise", "Evaluation", "Lessons", "Improvement Actions", "Roles"]]
    for ws in wb.worksheets:
        ws.oddFooter.left.text = DISCLAIMER
        ws.oddFooter.right.text = "Page &P of &N"
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    for name in ("Dashboard", "BIA", "Recovery Capability"):
        wb[name].page_setup.fitToHeight = 1
    props = wb.properties
    props.creator, props.title, props.subject = "Jahangir Shukurov", "Continuity and Incident Response Workbook", DISCLAIMER
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print("Saved", OUT.name)


if __name__ == "__main__":
    build()
