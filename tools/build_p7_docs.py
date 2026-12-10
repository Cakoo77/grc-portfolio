#!/usr/bin/env python3
"""Build the Project 7 BIA report, continuity plan, incident response plan, two playbooks, notification matrix, exercise pack and after-action report."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Patch, Rectangle
from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).parent))
import doc_template as T
import p7_data as D
from build_p3_docs import chevrons

P7 = T.ROOT / "07-business-continuity-incident-response"
FIG, OUT = P7 / "figures", P7 / "deliverables"
WORKBOOK = OUT / "Orvanta-Continuity-and-Incident-Workbook.xlsx"
MASTER = json.loads((T.ROOT / "00-company-profile/data/orvanta_master.json").read_text(encoding="utf-8"))
WHO = {r["id"]: r["name"] for r in MASTER["roles"]}
ROLE = {r["id"]: r["title"] for r in MASTER["roles"]}
BP = {p["id"]: p for p in MASTER["processes"]}
TEAL, INK, MUTED, WARN = "#0F5C6E", "#16242C", "#52616B", "#B4541A"
IMPACT_COLOR = {1: "#CFE6D8", 2: "#E4EFC9", 3: "#FBE3A8", 4: "#F2AE72", 5: "#E9805F"}
FILLS = {"Critical": "F3B9A3", "High": "FCF3D2", "Gap": "F3B9A3", "Meets": "E1F0E7", "Met": "E1F0E7", "Largely met": "EDF6F0", "Partly met": "FCF3D2", "Not met": "F3B9A3",
         "Done": "E1F0E7", "Planned": "FCF3D2", "Verified": "E1F0E7", "Part verified": "FCF3D2", "To verify": "FAD9B8"}
NOTE = "Impact ratings, recovery estimates, the exercise and the incident described are simulated for this portfolio sample."

for face in (T.ARIAL, T.ARIAL_BOLD):
    font_manager.fontManager.addfont(face)
plt.rcParams["font.family"] = "Arial"


def load():
    wb = load_workbook(WORKBOOK, data_only=True)
    bia = [dict(id=r[0], name=r[1], owner=r[3], systems=r[4], suppliers=r[5], peak=r[6], impact=list(r[7:13]), mtpd=r[13], crit=r[14], rto=r[15], rpo=r[16])
           for r in wb["BIA"].iter_rows(min_row=5, values_only=True) if r[0]]
    cap = [dict(id=r[0], name=r[1], rto=r[2], hours=list(r[3:9]), result=list(r[9:15]), gaps=r[15]) for r in wb["Recovery Capability"].iter_rows(min_row=5, values_only=True) if r[0] and str(r[0]).startswith("BP-")]
    notes = [dict(id=r[0], what=r[1], to=r[2], trigger=r[3], deadline=r[4], owner=r[6], basis=r[7], verification=r[8], status=r[9]) for r in wb["Notification Matrix"].iter_rows(min_row=5, values_only=True) if r[0]]
    evals = [dict(id=r[0], objective=r[1], score=r[2], result=r[3], comment=r[4]) for r in wb["Evaluation"].iter_rows(min_row=5, values_only=True) if r[0]]
    acts = [dict(id=r[0], action=r[1], owner=r[3], due=r[4], status=r[5]) for r in wb["Improvement Actions"].iter_rows(min_row=5, values_only=True) if r[0]]
    return bia, cap, notes, evals, acts


def hours(value):
    if value in (None, "-"):
        return "-"
    if value < 1:
        return f"{int(value * 60)} min"
    return f"{value:g} h" if value < 72 else f"{value / 24:g} days"


def fmt(value):
    return value.strftime("%d %b %Y").lstrip("0") if hasattr(value, "strftime") else value


def doc(title, subtitle, label, doc_id, date, reviewer, approver, toc, history, version="1.0"):
    d = T.BrandDoc(title=title, subtitle=subtitle, label=label, doc_id=doc_id, version=version, date=date, author="Jahangir Shukurov", reviewer=reviewer, approver=approver,
                   classification="Confidential (sample)", client="Orvanta Payments UAB", history=history, toc_pages=toc)
    return d


def person(role_id, short=None):
    return f"{WHO[role_id]}, {short or ROLE[role_id]}"


# --- Figures ---------------------------------------------------------------------------------

def fig_impact(path, bia):
    fig = plt.figure(figsize=(7.0, 3.75))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 3.75)
    ax.axis("off")
    x0, cw, rh, top = 2.75, 0.66, 0.235, 3.35
    for k, b in enumerate(D.BUCKETS):
        ax.text(x0 + (k + 0.5) * cw, top + 0.14, D.BUCKET_LABEL[b], ha="center", va="center", fontsize=7.2, color=MUTED)
    for r, p in enumerate(bia):
        y = top - (r + 1) * rh
        ax.text(0.02, y + rh / 2, f"{p['id']}  {p['name']}", va="center", fontsize=7.4, color=INK)
        for k, rating in enumerate(p["impact"]):
            ax.add_patch(Rectangle((x0 + k * cw + 0.02, y + 0.02), cw - 0.04, rh - 0.04, fc=IMPACT_COLOR[rating], ec="none"))
            ax.text(x0 + (k + 0.5) * cw, y + rh / 2, str(rating), ha="center", va="center", fontsize=7.4, color=INK)
        idx = D.BUCKETS.index(p["mtpd"])
        ax.add_patch(Rectangle((x0 + idx * cw + 0.02, y + 0.02), cw - 0.04, rh - 0.04, fc="none", ec=INK, lw=1.3))
    ax.legend(handles=[Patch(fc=IMPACT_COLOR[i], label=f"{i}") for i in range(1, 6)] + [Patch(fc="none", ec=INK, label="Tolerable downtime ends here")],
              loc="lower center", ncol=6, frameon=False, fontsize=7.2, bbox_to_anchor=(0.62, 0.0), handlelength=1.1, title="Impact rating", title_fontsize=7.2)
    fig.savefig(path, dpi=220, facecolor="white")
    plt.close(fig)


def fig_capability(path, cap):
    fig = plt.figure(figsize=(7.0, 3.6))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 3.6)
    ax.axis("off")
    x0, cw, rh, top = 2.95, 0.66, 0.235, 3.15
    for k, (sid, name) in enumerate(D.SCENARIOS):
        short = ["Availability\nzone", "Data loss or\nransomware", "AWS region", "Critical\nsupplier", "Office", "Identity\nprovider"][k]
        ax.text(x0 + (k + 0.5) * cw, top + 0.2, short,
                ha="center", va="center", fontsize=6.5, color=MUTED, linespacing=1.1)
    ax.text(x0 - 0.12, top + 0.2, "RTO", ha="right", va="center", fontsize=6.8, color=MUTED)
    for r, p in enumerate(cap):
        y = top - (r + 1) * rh
        ax.text(0.02, y + rh / 2, f"{p['id']}  {p['name']}", va="center", fontsize=7.4, color=INK)
        ax.text(x0 - 0.12, y + rh / 2, hours(p["rto"]), ha="right", va="center", fontsize=7, color=MUTED)
        for k, (h, res) in enumerate(zip(p["hours"], p["result"])):
            color = {"Gap": "#E9805F", "Meets": "#BFDCCB", "-": "#F1F4F5"}[res]
            ax.add_patch(Rectangle((x0 + k * cw + 0.02, y + 0.02), cw - 0.04, rh - 0.04, fc=color, ec="none"))
            ax.text(x0 + (k + 0.5) * cw, y + rh / 2, hours(h), ha="center", va="center", fontsize=7, color=INK)
    ax.legend(handles=[Patch(fc="#BFDCCB", label="Recovery within the objective"), Patch(fc="#E9805F", label="Gap: slower than the objective"), Patch(fc="#F1F4F5", label="Not affected")],
              loc="lower center", ncol=3, frameon=False, fontsize=7.2, bbox_to_anchor=(0.6, 0.0), handlelength=1.1)
    fig.savefig(path, dpi=220, facecolor="white")
    plt.close(fig)


def fig_phases(path):
    fig = plt.figure(figsize=(7.0, 1.3))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 1.3)
    ax.axis("off")
    chevrons(ax, 0.02, 0.68, [p[0] for p in D.PHASES], 6.96, h=0.55, size=9)
    import textwrap
    for i, (_, note) in enumerate(D.PHASES):
        ax.text(0.02 + (i + 0.5) * 6.96 / 6, 0.57, "\n".join(textwrap.wrap(note, 21)), ha="center", va="top", fontsize=6.9, color=INK, linespacing=1.2)
    fig.savefig(path, dpi=220, facecolor="white")
    plt.close(fig)


def fig_timeline(path):
    fig = plt.figure(figsize=(7.0, 1.55))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-12, 172)
    ax.set_ylim(0, 1.55)
    ax.axis("off")
    ax.plot([0, 160], [0.75, 0.75], color=INK, lw=1.6)
    labels = ["Alert", "Admin sign-in", "Ransom note", "API errors", "Data proof", "Backups safe", "DORA clock", "Processor asks", "Second wave", "Closure"]
    for n, (inj, label) in enumerate(zip(D.INJECTS, labels)):
        x, up = inj[1], n % 2 == 0
        ax.plot([x, x], [0.75, 1.02 if up else 0.48], color=MUTED, lw=0.9)
        ax.add_patch(plt.Circle((x, 0.75), 2.3, fc=TEAL, ec="white", lw=1, zorder=3)) if False else ax.plot(x, 0.75, "o", ms=7, color=TEAL, zorder=3)
        ax.text(x, 1.08 if up else 0.42, f"{n + 1}  {label}", ha="center", va="bottom" if up else "top", fontsize=7, color=INK)
        ax.text(x, 1.3 if up else 0.2, f"{inj[1]} min", ha="center", va="bottom" if up else "top", fontsize=6.4, color=MUTED)
    fig.savefig(path, dpi=220, facecolor="white")
    plt.close(fig)


def fig_scores(path, evals):
    fig, ax = plt.subplots(figsize=(7.0, 2.1))
    fig.subplots_adjust(left=0.5, right=0.97, top=0.95, bottom=0.14)
    names = [f"{e['id']}  {e['objective']}" for e in reversed(evals)]
    scores = [e["score"] for e in reversed(evals)]
    ax.barh(names, scores, color=[TEAL if s >= 3 else WARN for s in scores], height=0.55)
    for i, s in enumerate(scores):
        ax.text(s + 0.06, i, D.SCORE_LABEL[s], va="center", fontsize=7.6, color=INK)
    ax.set_xlim(0, 5.2)
    ax.set_xticks([1, 2, 3, 4])
    ax.tick_params(axis="x", labelsize=7.4, colors=MUTED, length=0)
    ax.tick_params(axis="y", labelsize=7.6, colors=INK, length=0)
    ax.grid(axis="x", color="#E3EAED", lw=0.8)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.savefig(path, dpi=220, facecolor="white")
    plt.close(fig)


# --- Documents -------------------------------------------------------------------------------

def bia_factory(bia, cap):
    crit = [p for p in bia if p["crit"] == "Critical"]
    gaps = sum(p["gaps"] for p in cap)

    def build(toc):
        d = doc("Business Impact Analysis", "What Orvanta cannot afford to lose, and for how long", "Project 7  |  Business impact analysis", "ORV-BCM-001", D.BIA_DATE,
                person("R-HSRE"), person("R-COO"), toc, [["0.1", "14 May 2027", "Jahangir Shukurov", "Draft after owner workshops"], ["1.0", D.BIA_DATE, "Jahangir Shukurov", "Approved by the COO"]])
        d.h1("Executive summary", new_page=True)
        d.p("Orvanta had resilient technology but had never decided how long each part of the business could be down. Without that, nobody could say whether recovery was fast enough. "
            "This analysis sets those limits for all twelve business processes and tests today's recovery arrangements against them.", bold_lead="Situation.")
        d.stat_row([("12", "Processes analyzed"), (str(len(crit)), "Critical processes"), ("4 hours", "Shortest recovery objective"), (str(gaps), "Recovery gaps found")])
        d.p("", bold_lead="Key findings.", after=2, keep_next=True)
        d.bullets([
            ("Six processes are critical.", "Payment acceptance, business accounts and platform operations cause Major impact within 8 hours. Payouts, cards and safeguarding within 24 hours."),
            ("Everyday failures are covered.", "Loss of one availability zone, of an office or of the identity provider can be recovered inside every objective."),
            ("Ransomware recovery meets the objective.", "Tested restores took 3 hours 20 minutes against a 4-hour objective, from backups an attacker cannot delete."),
            ("Two scenarios leave gaps.", f"Loss of the AWS region would take about 20 hours, which is slower than the objective for all six critical processes. Loss of Tessarin or Vaskora Bank has no quick substitute."),
        ])
        d.p("A regional outage would stop payments for most of a day. At current volume that means missed payouts for merchants, a reportable incident and lasting damage to trust. The likelihood is low, which is why the risk was accepted for 2027.", bold_lead="Risk in business terms.")
        d.p("", bold_lead="Decisions needed.", after=3, keep_next=True)
        d.table(["#", "Decision", "Owner", "By"], [
            ["1", "Approve the recovery objectives in this analysis", WHO["R-COO"], D.BIA_DATE],
            ["2", "Confirm that the regional gap stays accepted under RA-01, with the runbook due 30 June", WHO["R-CEO"], "4 Jun 2027"],
            ["3", "Ask for exit options for the card processor and the bank in the continuity plan", WHO["R-COO"], "25 Jun 2027"],
        ], [0.05, 0.6, 0.2, 0.15], after=0)
        d.h1("Method")
        d.p("Each process owner rated the impact of an outage at six points in time, from one hour to one week, using the five-level impact scale in the Risk Management Methodology (ORV-RISK-001). Three values follow from those ratings.")
        d.table(["Term", "Meaning", "How it is set"], [
            ["MTPD", "Maximum tolerable period of disruption: how long the process can be down before the damage becomes Major", "Calculated: the first point in time where the impact rating reaches 4"],
            ["RTO", "Recovery time objective: the target for restoring the process", "Chosen by the owner, always shorter than the MTPD"],
            ["RPO", "Recovery point objective: how much recent data can be lost", "Chosen by the owner from the nature of the data"],
        ], [0.1, 0.52, 0.38], first_bold=True, keep=True)
        d.callout(NOTE, lead="Reading note.")
        d.h1("Impact over time")
        d.p("The outlined cell in each row is where the tolerable downtime ends. Criticality follows from it: Critical if that point comes within 24 hours.", keep_next=True)
        d.figure(FIG / "impact.png", "Impact rating of an outage over time, by process.")
        d.p("The analysis confirms the working view in the Company Fact Sheet: the same six processes are critical. The difference is that the limits are now measured, and owners have agreed them.")
        d.h1("Recovery objectives")
        d.table(["ID", "Process", "Owner", "Criticality", "MTPD", "RTO", "RPO", "Key suppliers"],
                [[p["id"], p["name"], p["owner"], p["crit"], hours(p["mtpd"]), hours(p["rto"]), f"{p['rpo']} min" if p["rpo"] < 60 else hours(p["rpo"] / 60), p["suppliers"]] for p in bia],
                [0.07, 0.22, 0.17, 0.1, 0.08, 0.08, 0.07, 0.21], size=8, first_bold=True, fills=FILLS)
        d.h1("Recovery capability", new_page=True)
        d.p("Each cell shows the estimated recovery time in a scenario, with today's arrangements. Red cells are slower than the objective.", keep_next=True)
        d.figure(FIG / "capability.png", "Estimated recovery time by scenario, compared with each recovery time objective.")
        d.h2("The gaps and what happens next")
        d.table(["Scenario", "Gap", "Response"], [
            ["Loss of the AWS region", "About 20 hours against objectives of 4 to 8 hours, for six critical processes. The estimate is untested.", "Accepted under RA-01 until 31 December 2027. Recovery runbook due 30 June. Exercise in September."],
            ["Loss of Tessarin", "No substitute card processor. Estimated four days to restore a limited service.", "Exit options in the continuity plan. Exit schedule at contract renewal."],
            ["Loss of Vaskora Bank", "No second banking partner. Estimated two days for payouts and safeguarding.", "Manual payouts through another channel are not possible today. Study a second partner in 2028."],
        ], [0.2, 0.42, 0.38], size=8.5, first_bold=True, keep=True)
        d.p("These three gaps feed the risk register: RSK-16 for the region and RSK-13 for the card processor. A new risk is raised for dependence on a single bank.")
        d.save(OUT / "ORV-BCM-001-Business-Impact-Analysis.docx")
        return d

    return build


def bcp_factory(bia):
    def build(toc):
        d = doc("Business Continuity Strategy and Plan", "How Orvanta keeps critical services running, and restores them when it cannot", "Project 7  |  Continuity plan", "ORV-BCM-003", D.BCP_DATE,
                person("R-CISO", "CISO"), person("R-CEO", "CEO"), toc, [["0.1", "11 June 2027", "Jahangir Shukurov", "Draft for crisis team review"], ["1.0", D.BCP_DATE, "Jahangir Shukurov", "Approved by the CEO"]])
        d.h1("Summary", new_page=True)
        d.p("This plan tells Orvanta's leaders what to do when a critical service is down for longer than the business can tolerate. It builds on the Business Impact Analysis (ORV-BCM-001) and works alongside the Incident Response Plan (ORV-IR-001).")
        d.bullets([
            ("When it applies.", "When a critical process has been down, or is expected to be down, beyond half its recovery time objective."),
            ("Who leads.", "The CEO leads the crisis team. The COO is deputy."),
            ("What comes first.", "The platform, then payment acceptance, then accounts, then safeguarding and payouts."),
            ("What it cannot do.", "It cannot recover from loss of the AWS region, the card processor or the bank inside the objectives. Those gaps are known, owned and stated here."),
        ])
        d.callout(NOTE, lead="Reading note.")
        d.h1("Strategy")
        d.p("Orvanta's continuity strategy is to design for the likely failures, restore from protected backups after a destructive event, and state openly what it does not yet cover.", keep_next=True)
        d.table(["Scenario", "Strategy", "Residual gap"], [[f"{sid} {name}", D.STRATEGY[sid][0], D.STRATEGY[sid][3]] for sid, name in D.SCENARIOS], [0.27, 0.36, 0.37], size=8.5, first_bold=True)
        d.h1("Activation")
        d.table(["Level", "Trigger", "Who acts"], [
            ["Incident", "A service is degraded or down, within its recovery time objective", "On-call team, under the Incident Response Plan"],
            ["Crisis", "A critical process is down, or expected to be down, beyond half its recovery time objective, or a Severity 1 security incident is declared", "Crisis team, called by the CEO or COO"],
            ["Stand-down", "Services are restored and verified, and regulators and customers have been informed", "Crisis lead"],
        ], [0.14, 0.52, 0.34], first_bold=True, keep=True)
        d.h2("Crisis team")
        d.table(["Role", "Lead", "Deputy", "Responsibility"], [[t[0], WHO[t[1]], WHO[t[2]], t[3]] for t in D.CRISIS_TEAM], [0.2, 0.17, 0.17, 0.46], size=8.5, first_bold=True)
        d.p("The team meets on the out-of-band bridge. Each member carries a printed call card, because the usual tools may be the ones that are down.")
        d.h1("Recovery")
        d.h2("Recovery order")
        d.table(["Order", "Process", "Why"], [list(x) for x in D.RECOVERY_ORDER], [0.1, 0.42, 0.48], first_bold=True, keep=True)
        d.h2("How recovery works in each scenario")
        d.table(["Scenario", "How recovery works", "Basis for the time estimate"], [[f"{sid} {name}", D.STRATEGY[sid][1], D.STRATEGY[sid][2]] for sid, name in D.SCENARIOS], [0.24, 0.46, 0.3], size=8.5, first_bold=True, keep=True)
        d.h2("Manual workarounds")
        d.table(["Process", "When", "Workaround"], [[f"{w[0]} {BP[w[0]]['name']}", w[1], w[2]] for w in D.WORKAROUNDS], [0.28, 0.24, 0.48], size=8.5, first_bold=True, keep=True)
        d.h1("Communication")
        d.bullets([
            ("Staff.", "The People lead confirms everyone is safe and informed within the first hour, by phone tree if Slack is down."),
            ("Customers.", "The Customer communication lead updates the status page every 30 minutes and uses the prepared statements."),
            ("Regulators.", "The Regulatory lead follows the Notification Matrix (ORV-IR-004). A long outage can be a major incident under DORA even with no attack."),
            ("Suppliers.", "Each supplier owner informs the supplier and asks for its incident contact."),
            ("Media.", "Only the CEO, or a person the CEO names, speaks to the press."),
        ])
        d.h1("Keeping the plan alive")
        d.table(["Activity", "When", "Owner"], [
            ["Tabletop exercise of a security scenario", "Held 13 May 2027. Next: November 2027", WHO["R-CISO"]],
            ["Continuity exercise: loss of the AWS region", "September 2027, moved from June so that it tests the regional runbook", WHO["R-COO"]],
            ["Restore test of critical databases", "Every quarter", WHO["R-HSRE"]],
            ["Break-glass account test", "Every quarter", WHO["R-HSRE"]],
            ["Review of the BIA and this plan", "Every year, and after a major change or incident", WHO["R-COO"]],
            ["Check of call cards and supplier contacts", "Every quarter", WHO["R-HCOMP"]],
        ], [0.44, 0.36, 0.2], first_bold=True, keep=True)
        d.save(OUT / "ORV-BCM-003-Business-Continuity-Plan.docx")
        return d

    return build


def build_irp(toc):
    d = doc("Incident Response Plan", "How Orvanta detects, contains and recovers from security incidents", "Project 7  |  Incident response", "ORV-IR-001", D.IR_DATE,
            person("R-HSRE"), person("R-CISO", "CISO"), toc,
            [["1.0", "16 April 2027", "Jahangir Shukurov", "First approved plan"], ["1.1", D.IR_DATE, "Jahangir Shukurov", "Decision rights, paging and closure criteria added after the May exercise"]], version="1.1")
    d.h1("Summary", new_page=True)
    d.p("This plan sets out who does what when a security incident happens. It replaces the 2023 draft, which had no severity levels, no reporting deadlines and had never been tested. "
        "Version 1.1 includes what the tabletop exercise of 13 May 2027 taught.")
    d.bullets([
        ("Anyone can report.", "Through the #security-report channel, the phishing button or the on-call number."),
        ("Severity sets the pace.", "Four levels, each with a response time and a list of who must be told."),
        ("One incident lead.", "With written authority to isolate systems, including the bank connection, without waiting for approval."),
        ("Clocks start early.", "The Head of Compliance and the DPO are paged at every Severity 1 and 2 declaration, and a scribe records the time of awareness."),
    ])
    d.callout(NOTE, lead="Reading note.")
    d.h1("Severity levels")
    d.table(["Level", "Name", "What it means", "Respond", "Tell"], [list(s) for s in D.SEVERITY], [0.12, 0.09, 0.44, 0.14, 0.21], size=8.5, first_bold=True, keep=True)
    d.h1("Roles")
    d.table(["Role", "Who", "Responsibility"], [list(r) for r in D.ROLES_IR], [0.18, 0.4, 0.42], size=8.5, first_bold=True, keep=True)
    d.h2("Decision rights")
    d.p("In the May exercise, twelve minutes were lost on who could suspend the bank connection. This table removes that question.", keep_next=True)
    d.table(["Decision", "Who decides", "Condition"], [list(x) for x in D.DECISIONS], [0.4, 0.26, 0.34], size=8.5, first_bold=True)
    d.h1("Response phases")
    d.figure(FIG / "phases.png", "The six phases of incident response.")
    d.table(["Phase", "What must happen", "Record"], [
        ["Detect", "Any report or alert is logged in the security project in Jira within 15 minutes.", "Incident ticket"],
        ["Triage", "The on-call engineer rates severity, names the incident lead and scribe, and pages the people listed for that level.", "Severity, time of awareness"],
        ["Contain", "Stop the spread first: isolate devices, revoke sessions, block the path. Preserve evidence before changing anything else.", "Timeline, evidence log"],
        ["Eradicate", "Find and remove the cause and every foothold. Rotate exposed credentials.", "Findings in the ticket"],
        ["Recover", "Restore from clean sources, verify with service owners, reconnect and monitor.", "Verification sign-off"],
        ["Review", "Hold a post-incident review within 10 working days for Severity 1 and 2. Track actions to closure.", "Review report"],
    ], [0.12, 0.64, 0.24], size=8.5, first_bold=True, keep=True)
    d.h2("Playbooks")
    d.p("Two playbooks give step-by-step guidance for the scenarios that matter most: ransomware (ORV-IR-002) and cloud credential compromise (ORV-IR-003). Both follow the attack scenarios in the risk assessment.")
    d.h1("Evidence, notification and closure")
    d.bullets([
        ("Evidence.", "Image at least one affected system before rebuilding. Keep a log of who handled each item and when. Do not power off a system before memory is captured."),
        ("Notification.", "Deadlines are in the Notification Matrix (ORV-IR-004). The Regulatory lead owns the clock, starting from the time of awareness the scribe recorded."),
        ("Communication.", "Use the prepared statements. Nothing goes outside Orvanta without the CEO's approval."),
        ("Closure.", "An incident closes when the cause is known and removed, affected credentials are rotated, recovery is verified and notifications are filed or recorded as not required."),
    ])
    d.h2("Measures")
    d.table(["Measure", "Target"], [["Time from report to triage", "Under 1 hour"], ["Severity 1 and 2 incidents with a review inside 10 working days", "100%"], ["Tabletop exercises held", "At least 1 a year"],
                                    ["Review actions closed by their due date", "At least 90%"]], [0.7, 0.3], first_bold=True, keep=True)
    d.save(OUT / "ORV-IR-001-Incident-Response-Plan.docx")
    return d


def playbook_factory(pb):
    def build(toc):
        d = doc(pb["title"], f"Step-by-step response, based on attack scenario {pb['scenario']}", f"Project 7  |  Incident playbook", f"ORV-IR-00{pb['num']}", D.IR_DATE,
                person("R-SECENG"), person("R-CISO", "CISO"), toc,
                [["1.0", "16 April 2027", "Jahangir Shukurov", "First approved playbook"], ["1.1", D.IR_DATE, "Jahangir Shukurov", "Evidence step and closure criteria added after the May exercise"]], version="1.1")
        d.h1("When to use this playbook", new_page=True)
        d.p(pb["summary"] + f" It follows attack scenario {pb['scenario']} in the risk assessment and supports risks {pb['risks']}.")
        d.h2("Signs to look for")
        d.table(["What you see", "MITRE ATT&CK technique"], [list(i) for i in pb["indicators"]], [0.6, 0.4], size=8.5, first_bold=True, keep=True)
        d.callout("Technique IDs and names were checked against attack.mitre.org in November 2026. " + NOTE, lead="Reading note.")
        d.h1("The first hour")
        d.p("Times are from the moment the incident is declared. Steps in the same time band run in parallel.", keep_next=True)
        d.table(["When", "Action", "Who"], [list(s) for s in pb["first_hour"]], [0.14, 0.62, 0.24], size=8.5, first_bold=True)
        d.h2("What not to do in the first hour")
        d.bullets(pb["avoid"])
        d.h1("Think like the attacker", new_page=True)
        d.p("These points come from the attacker's side of the same scenario. They explain why the steps are in this order.", keep_next=True)
        d.bullets(pb["attacker"])
        d.h1("Contain, eradicate and recover")
        d.h2("Contain and eradicate")
        d.bullets(pb["contain"])
        d.h2("Recover")
        d.bullets(pb["recover"])
        d.h1("Decisions and notifications")
        d.table(["Question", "Who decides", "Reference"], [
            ["Is this a major incident under DORA?", "Head of Compliance", "Notification Matrix N-03 to N-06"],
            ["Is this a personal data breach that must be notified?", "DPO", "Notification Matrix N-01 and N-02"],
            ["Could card data be affected?", "Head of Cards and Accounts Engineering", "Notification Matrix N-07"],
            ["Do we take a production service offline?", "Incident lead, with the CTO or CEO", "Incident Response Plan, decision rights"],
        ] + ([["Do we respond to the ransom demand?", "Management Board", "Standing position: no payment"]] if pb["key"] == "ransomware" else []), [0.42, 0.28, 0.3], size=8.5, first_bold=True, keep=True)
        d.h2("Before you close the incident")
        d.bullets(pb["done"])
        d.save(OUT / f"ORV-IR-00{pb['num']}-{pb['title'].replace(' ', '-')}.docx")
        return d

    return build


def matrix_factory(notes):
    def build(toc):
        d = doc("Regulatory Notification Matrix", "Who must be told about an incident, by when and by whom", "Project 7  |  Notification matrix", "ORV-IR-004", D.IR_DATE,
                person("R-DPO", "DPO"), person("R-HCOMP", "Head of Compliance"), toc, [["1.0", "16 April 2027", "Jahangir Shukurov", "First issue"], ["1.1", D.IR_DATE, "Jahangir Shukurov", "Owners confirmed after the May exercise"]], version="1.1")
        verified = sum(1 for n in notes if n["status"] == "Verified")
        d.h1("Summary", new_page=True)
        d.p("During an incident, several clocks start at once and each belongs to a different person. This matrix lists every notification duty Orvanta has identified, with its trigger, deadline and owner.")
        d.stat_row([(str(len(notes)), "Notification duties"), ("72 hours", "GDPR, where feasible"), ("4 hours", "DORA, from classification"), (f"{verified} of {len(notes)}", "Fully verified")])
        d.callout("This is a working tool, not legal advice. Each entry states how far it was verified against an official source in November 2026. Anything marked [verify] must be confirmed before it is relied on.", lead="Reading note.")
        d.h2("How to use it in an incident")
        d.bullets([
            ("Record awareness.", "The scribe writes down the time Orvanta became aware. Most clocks start there."),
            ("Classify early.", "The Head of Compliance classifies the incident under DORA as soon as the facts allow, because one deadline runs from classification."),
            ("One owner per duty.", "The owner files the notification and records the time in the incident ticket."),
            ("Notify in phases.", "Where the rules allow, send what is known and follow up. Waiting for full facts is the usual cause of a late report."),
        ])
        d.h1("What was verified, and what was not")
        d.table(["Item", "Status", "Source"], [
            ["GDPR Articles 33 and 34: 72 hours where feasible, and without undue delay to individuals at high risk", "Verified", "European Data Protection Board, Guidelines 9/2022 on personal data breach notification"],
            ["DORA: initial notification within 4 hours of classification and no later than 24 hours from awareness; intermediate report within 72 hours of the initial notification; final report within one month", "Verified", "Commission Delegated Regulation (EU) 2025/301"],
            ["DORA classification criteria and thresholds for a major incident", "To verify", "[verify against official source]"],
            ["Name and reporting channel of the Lithuanian data protection authority; reporting channel at the Bank of Lithuania", "To verify", "[verify against official source]"],
            ["Card scheme deadlines and the processor's notification terms", "To verify", "[verify against the Tessarin contract and card scheme rules]"],
            ["Merchant, bank and insurance notification terms", "To verify", "[verify against each contract and the policy]"],
        ], [0.5, 0.12, 0.38], size=8.5, fills=FILLS, zebra=False, keep=True)
        d.p("The Head of Compliance reviews this matrix every six months and whenever a rule or contract changes. The next review is due in December 2027.")
        d.section(landscape=True)
        d.h1("Notification matrix")
        d.table(["ID", "Obligation", "Recipient", "Trigger", "Deadline", "Owner", "Basis", "Verification"],
                [[n["id"], n["what"], n["to"], n["trigger"], n["deadline"], n["owner"], n["basis"], n["verification"]] for n in notes],
                [0.05, 0.12, 0.11, 0.15, 0.2, 0.09, 0.12, 0.16], size=7.5, first_bold=True)
        d.save(OUT / "ORV-IR-004-Regulatory-Notification-Matrix.docx")
        return d

    return build


def build_exercise(toc):
    e = D.EXERCISE
    d = doc("Tabletop Exercise Pack", f"{e['name']}: a ransomware scenario for Orvanta's leaders and responders", "Project 7  |  Exercise pack", "ORV-EX-001", "6 May 2027",
            person("R-CISO", "CISO"), person("R-CEO", "CEO"), toc, [["1.0", "6 May 2027", "Jahangir Shukurov", "Issued to the facilitator and evaluator only"]])
    d.h1("Exercise overview", new_page=True)
    d.table(["Item", "Detail"], [
        ["Exercise", e["name"]], ["Date and place", f"{e['date']}, {e['time']}, {e['place']}"], ["Aim", e["aim"]],
        ["Participants", ", ".join(WHO[r] for r in e["participants"])], ["Facilitator", "Jahangir Shukurov"], ["Evaluator", person(e["evaluator"])],
        ["Type", "Discussion-based tabletop. No systems are touched."], ["Plans under test", "Incident Response Plan ORV-IR-001 and Ransomware Playbook ORV-IR-002, both version 1.0"],
    ], [0.2, 0.8], first_bold=True, keep=True)
    d.callout("The exercise, its participants and its results are fictional. " + NOTE, lead="Reading note.")
    d.h2("Objectives")
    d.table(["ID", "Objective"], [[o[0], o[1]] for o in D.OBJECTIVES], [0.12, 0.88], first_bold=True, keep=True)
    d.h1("Scenario")
    d.p(e["scenario"])
    d.figure(FIG / "timeline.png", "The ten injects across the exercise, in minutes from the start.")
    d.h1("Timed injects", new_page=True)
    d.p("The facilitator reads each inject at the minute shown. Participants see only the inject, not the expected response.", keep_next=True)
    d.table(["ID", "Minute", "Scenario clock", "Inject", "Expected response", "Question for discussion"], [list(i) for i in D.INJECTS], [0.08, 0.08, 0.1, 0.31, 0.22, 0.21], size=8, first_bold=True)
    d.h1("Facilitator guide", new_page=True)
    d.h2("Before the exercise")
    d.bullets(["Send the invitation with the aim and the rules, and nothing about the scenario.", "Give the evaluator the objectives and the scoring guide.", "Ask participants to bring the plan and playbook as they would in a real incident.",
               "Agree a safe word that pauses the exercise if a real incident starts."])
    d.h2("Rules to read out at the start")
    d.bullets(["This is a test of the plan, not of the people.", "Treat the scenario as real. Do not fight it.", "Say what you would do, who you would call and what you would need.", "If the plan does not answer a question, say so. That is a finding, not a failure."])
    d.h2("Running it")
    d.bullets(["Keep to the clock. Move on at each inject time, even if the discussion is unfinished: real incidents do not wait.", "Ask the discussion question only if the group does not reach it alone.",
               "Do not solve problems for the group. Note where they hesitate.", "Stop at minute 170 for a 20-minute hot wash."])
    d.h2("Hot wash questions")
    d.bullets(["What worked well?", "Where did we hesitate, and why?", "What did the plan not tell us?", "What is the one change each of us would make tomorrow?"])
    d.h2("Scoring guide for the evaluator")
    d.table(["Score", "Result", "Meaning"], [["4", "Met", "Done correctly and without prompting"], ["3", "Largely met", "Done, with small delays or gaps"], ["2", "Partly met", "Done only after prompting, or with a significant gap"],
                                             ["1", "Not met", "Not done, or done wrongly"]], [0.1, 0.2, 0.7], first_bold=True, fills=FILLS, keep=True)
    d.save(OUT / "ORV-EX-001-Tabletop-Exercise-Pack.docx")
    return d


def aar_factory(evals, acts):
    avg = sum(e["score"] for e in evals) / len(evals)
    done = sum(1 for a in acts if a["status"] == "Done")

    def build(toc):
        d = doc("After-Action Report", f"{D.EXERCISE['name']}, held on {D.EXERCISE_DATE}", "Project 7  |  After-action report", "ORV-EX-002", D.AAR_DATE,
                person(D.EXERCISE["evaluator"]), person("R-CISO", "CISO"), toc, [["1.0", D.AAR_DATE, "Jahangir Shukurov", "Issued to participants and the Management Board"]])
        d.h1("Executive summary", new_page=True)
        d.p(f"On {D.EXERCISE_DATE}, ten of Orvanta's leaders and responders worked through a three-hour ransomware scenario. It was the first test of the incident response plan approved in April.", bold_lead="Situation.")
        d.stat_row([(f"{avg:.1f} of 4", "Average score"), ("1 of 6", "Objectives fully met"), (str(len(D.LESSONS)), "Lessons"), (str(len(acts)), "Improvement actions")])
        d.p("", bold_lead="Key findings.", after=2, keep_next=True)
        d.bullets([
            ("Detection and escalation worked.", "The team used the report channel and severity matrix correctly and without prompting."),
            ("Authority was unclear at the critical moment.", "Twelve minutes passed before anyone decided to suspend the bank connection, because nobody knew who could."),
            ("The regulatory clock started late.", "Compliance and the DPO joined an hour in, and the time of awareness had to be reconstructed."),
            ("Nothing was ready to send.", "Every external message was written from scratch during the exercise."),
            ("The backups changed the conversation.", "Knowing the backups were intact, the team never discussed paying."),
        ])
        d.p("In a real attack, twelve minutes of hesitation over the bank connection is twelve minutes in which client money could move. A late regulatory report would add supervisory consequences to the incident itself.", bold_lead="Risk in business terms.")
        d.p("", bold_lead="Decisions needed.", after=3, keep_next=True)
        d.table(["#", "Decision", "Owner", "By"], [
            ["1", "Approve the ten improvement actions", WHO["R-CEO"], "21 May 2027"],
            ["2", "Give the incident lead written authority to suspend the bank connection", WHO["R-CEO"], "21 May 2027"],
            ["3", "Hold the closure of the legacy AWS account at 28 May, with no extension", WHO["R-CTO"], "28 May 2027"],
        ], [0.05, 0.6, 0.2, 0.15], after=0)
        d.h1("Results against objectives", new_page=True)
        d.figure(FIG / "scores.png", "Evaluator's score for each objective. Orange marks an objective that was only partly met.")
        d.table(["ID", "Objective", "Result", "Evaluator's comment"], [[e["id"], e["objective"], e["result"], e["comment"]] for e in evals], [0.08, 0.3, 0.13, 0.49], size=8.5, first_bold=True, fills=FILLS, zebra=False, keep=True)
        d.callout(NOTE, lead="Reading note.")
        d.h1("Lessons")
        d.table(["ID", "Lesson", "What happened", "Action"], [list(x) for x in D.LESSONS], [0.07, 0.27, 0.56, 0.1], size=8.5, first_bold=True)
        d.h1("Improvement actions", new_page=True)
        d.p(f"Status is as of {D.AS_OF}. {done} of {len(acts)} actions are complete.", keep_next=True)
        d.table(["ID", "Action", "Owner", "Due", "Status"], [[a["id"], a["action"], a["owner"], fmt(a["due"]), a["status"]] for a in acts], [0.08, 0.52, 0.17, 0.12, 0.11], size=8.5, first_bold=True, fills=FILLS, zebra=False)
        d.h1("Postscript: the plan was needed five days later")
        d.p(D.POSTSCRIPT)
        d.p("The exercise did not prevent that attack. It meant that when the attack came, the people involved had already practiced the first hour once.")
        d.save(OUT / "ORV-EX-002-After-Action-Report.docx")
        return d

    return build


def main():
    bia, cap, notes, evals, acts = load()
    FIG.mkdir(parents=True, exist_ok=True)
    fig_impact(FIG / "impact.png", bia)
    fig_capability(FIG / "capability.png", cap)
    fig_phases(FIG / "phases.png")
    fig_timeline(FIG / "timeline.png")
    fig_scores(FIG / "scores.png", evals)
    jobs = [("ORV-BCM-001-Business-Impact-Analysis", bia_factory(bia, cap)), ("ORV-BCM-003-Business-Continuity-Plan", bcp_factory(bia)), ("ORV-IR-001-Incident-Response-Plan", build_irp)]
    jobs += [(f"ORV-IR-00{pb['num']}-{pb['title'].replace(' ', '-')}", playbook_factory(pb)) for pb in D.PLAYBOOKS]
    jobs += [("ORV-IR-004-Regulatory-Notification-Matrix", matrix_factory(notes)), ("ORV-EX-001-Tabletop-Exercise-Pack", build_exercise), ("ORV-EX-002-After-Action-Report", aar_factory(evals, acts))]
    for name, fn in jobs:
        T.build_two_pass(fn, OUT / f"{name}.docx")
        print("Built", name)
    for keep in (OUT / ".gitkeep", P7 / "previews/.gitkeep"):
        keep.unlink(missing_ok=True)
    gaps = sum(p["gaps"] for p in cap)
    T.make_cover_image(P7 / "cover.png", "Project 7: Continuity and incident response", "Business Continuity and Incident Response",
                       "Impact analysis, continuity plan, two attack playbooks, a notification matrix and a tested tabletop exercise",
                       [("12", "processes analyzed"), (str(gaps), "recovery gaps found"), ("2", "attack playbooks"), (str(len(D.INJECTS)), "exercise injects")])
    (P7 / "data").mkdir(exist_ok=True)
    (P7 / "data/continuity_results.json").write_text(json.dumps(dict(bia=bia, capability=cap, notifications=notes, evaluation=evals), indent=1, ensure_ascii=False, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
