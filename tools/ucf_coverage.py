#!/usr/bin/env python3
"""Coverage statistics, charts and a static dashboard for a unified control framework.

Reads three CSV files:
  ucf_controls.csv       one row per common control, with one column per framework
  framework_catalog.csv  every requirement of every framework, with its scope
  frameworks.csv         framework names and how each identifier list was verified
  evidence.csv           (optional) names of the evidence items

Writes, into --out:
  coverage_summary.csv, requirement_coverage.csv, gaps.csv, evidence_reuse.csv,
  control_leverage.csv, coverage.json, four PNG charts and, with --html, a
  self-contained dashboard page.

Usage:
  python tools/ucf_coverage.py --data 08-unified-control-framework/data \
      --out 08-unified-control-framework/output --html 08-unified-control-framework/dashboard/index.html

Only the standard library is needed for the statistics. Charts need matplotlib.
"""
import argparse
import csv
import html
import json
from collections import Counter, defaultdict
from pathlib import Path

SCORE = {"Implemented": 1.0, "Partially implemented": 0.5, "Planned": 0.0}
STATES = ["Operating", "In progress", "On paper only", "Not covered"]
COLORS = {"Operating": "#0F5C6E", "In progress": "#7FB3BF", "On paper only": "#E3A63B", "Not covered": "#C4553B"}
INK, MUTED, RULE, TINT = "#16242C", "#52616B", "#C9D6DB", "#E8F1F3"
DISCLAIMER = "Sample engagement — fictional company, prepared for portfolio purposes."


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def split(value):
    return [v.strip() for v in value.split(";") if v.strip()]


def requirement_state(statuses):
    """State of one framework requirement, from the statuses of the controls mapped to it."""
    if not statuses:
        return "Not covered"
    if all(s == "Implemented" for s in statuses):
        return "Operating"
    if all(s == "Planned" for s in statuses):
        return "On paper only"
    return "In progress"


def analyze(data_dir):
    data_dir = Path(data_dir)
    controls = read_csv(data_dir / "ucf_controls.csv")
    catalog = read_csv(data_dir / "framework_catalog.csv")
    frameworks = read_csv(data_dir / "frameworks.csv")
    evidence_file = data_dir / "evidence.csv"
    evidence_names = {r["evidence_id"]: r["name"] for r in read_csv(evidence_file)} if evidence_file.exists() else {}
    keys = [f["framework"] for f in frameworks]

    known = {(r["framework"], r["requirement_id"]) for r in catalog}
    mapped = defaultdict(list)
    errors = []
    for c in controls:
        if c["status"] not in SCORE:
            errors.append(f"{c['control_id']}: unknown status {c['status']!r}")
        for k in keys:
            for ref in split(c[k]):
                if (k, ref) not in known:
                    errors.append(f"{c['control_id']}: {k} {ref} is not in the catalog")
                mapped[(k, ref)].append(c)
    if errors:
        raise SystemExit("Mapping errors:\n  " + "\n  ".join(errors))

    requirements = []
    for r in catalog:
        linked = mapped[(r["framework"], r["requirement_id"])]
        statuses = [c["status"] for c in linked]
        in_scope = r["scope"] == "In scope"
        requirements.append({
            "framework": r["framework"], "requirement_id": r["requirement_id"], "group": r["group"], "topic": r["topic"],
            "scope": r["scope"], "note": r["note"], "controls": len(linked),
            "control_ids": "; ".join(c["control_id"] for c in linked),
            "state": requirement_state(statuses) if in_scope else ("Scope to confirm" if r["scope"] == "To confirm" else "Out of scope"),
            "readiness": round(sum(SCORE[s] for s in statuses) / len(statuses), 4) if statuses and in_scope else "",
        })

    summary = []
    for f in frameworks:
        rows = [r for r in requirements if r["framework"] == f["framework"]]
        scoped = [r for r in rows if r["scope"] == "In scope"]
        count = Counter(r["state"] for r in scoped)
        covered = len(scoped) - count["Not covered"]
        ready = [r["readiness"] for r in scoped if r["readiness"] != ""]
        summary.append({
            "framework": f["framework"], "short_name": f["short_name"], "full_name": f["full_name"], "unit": f["unit"],
            "total": len(rows), "in_scope": len(scoped), "out_of_scope": len(rows) - len(scoped),
            "operating": count["Operating"], "in_progress": count["In progress"], "on_paper_only": count["On paper only"],
            "not_covered": count["Not covered"],
            "mapped_pct": round(100 * covered / len(scoped), 1) if scoped else 0,
            "operating_pct": round(100 * count["Operating"] / len(scoped), 1) if scoped else 0,
            "readiness_pct": round(100 * sum(ready) / len(scoped), 1) if scoped else 0,
            "controls_used": sum(1 for c in controls if split(c[f["framework"]])),
            "verification": f["verification"],
        })

    gaps = [r for r in requirements if r["state"] in ("Not covered", "On paper only")]
    to_confirm = [r for r in requirements if r["scope"] == "To confirm"]

    leverage = []
    for c in controls:
        served = [k for k in keys if split(c[k])]
        leverage.append({"control_id": c["control_id"], "name": c["name"], "domain": c["domain"], "status": c["status"],
                         "frameworks": len(served), "framework_list": "; ".join(served),
                         "requirements": sum(len(split(c[k])) for k in keys)})

    reuse = defaultdict(lambda: {"controls": [], "requirements": set()})
    for c in controls:
        for ev in split(c["evidence"]):
            reuse[ev]["controls"].append(c["control_id"])
            for k in keys:
                reuse[ev]["requirements"].update((k, ref) for ref in split(c[k]))
    evidence = []
    for ev, d in sorted(reuse.items()):
        by_fw = Counter(k for k, _ in d["requirements"])
        row = {"evidence_id": ev, "name": evidence_names.get(ev, ""), "controls": len(d["controls"]),
               "frameworks": len(by_fw), "requirements": len(d["requirements"])}
        row.update({k: by_fw[k] for k in keys})
        evidence.append(row)
    evidence.sort(key=lambda r: (-r["requirements"], r["evidence_id"]))

    domains = []
    for name in dict.fromkeys(c["domain"] for c in controls):
        rows = [c for c in controls if c["domain"] == name]
        entry = {"domain": name, "controls": len(rows), "implemented": sum(c["status"] == "Implemented" for c in rows),
                 "partial": sum(c["status"] == "Partially implemented" for c in rows), "planned": sum(c["status"] == "Planned" for c in rows)}
        entry.update({k: sum(len(split(c[k])) for c in rows) for k in keys})
        domains.append(entry)

    return {"controls": controls, "frameworks": frameworks, "keys": keys, "requirements": requirements, "summary": summary,
            "gaps": gaps, "to_confirm": to_confirm, "leverage": leverage, "evidence": evidence, "domains": domains,
            "status": dict(Counter(c["status"] for c in controls))}


def write_csv(path, rows, fields=None):
    fields = fields or (list(rows[0].keys()) if rows else [])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def write_outputs(result, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(out_dir / "coverage_summary.csv", result["summary"])
    write_csv(out_dir / "requirement_coverage.csv", result["requirements"])
    write_csv(out_dir / "gaps.csv", result["gaps"])
    write_csv(out_dir / "evidence_reuse.csv", result["evidence"])
    write_csv(out_dir / "control_leverage.csv", result["leverage"])
    payload = {k: result[k] for k in ("summary", "gaps", "to_confirm", "evidence", "domains", "status")}
    payload["controls"] = len(result["controls"])
    (out_dir / "coverage.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")


def charts(result, out_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.edgecolor": RULE, "text.color": INK,
                         "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK})
    out_dir = Path(out_dir)
    summary = result["summary"]

    # 1. Coverage by framework, as a share of in-scope requirements
    fig, ax = plt.subplots(figsize=(8.2, 3.5))
    labels = [f"{s['short_name']}  ({s['in_scope']})" for s in summary][::-1]
    left = [0.0] * len(summary)
    for state, key in zip(STATES, ("operating", "in_progress", "on_paper_only", "not_covered")):
        values = [100 * s[key] / s["in_scope"] for s in summary][::-1]
        counts = [s[key] for s in summary][::-1]
        ax.barh(labels, values, left=left, color=COLORS[state], label=state, height=0.62, edgecolor="white", linewidth=0.8)
        for i, (v, n) in enumerate(zip(values, counts)):
            if v >= 6:
                ax.text(left[i] + v / 2, i, str(n), ha="center", va="center", fontsize=8, color="white" if state != "In progress" else INK)
        left = [a + b for a, b in zip(left, values)]
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of in-scope requirements (%). Numbers in the bars are counts.")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.16), frameon=False, fontsize=8.5, handlelength=1.2)
    fig.tight_layout()
    fig.savefig(out_dir / "coverage.png", dpi=220)
    plt.close(fig)

    # 2. Where the mappings sit: domain by framework
    domains, keys = result["domains"], result["keys"]
    short = {s["framework"]: s["short_name"] for s in summary}
    grid = [[d[k] for k in keys] for d in domains]
    cmap = LinearSegmentedColormap.from_list("teal", ["#FFFFFF", "#CFE3E8", "#0F5C6E"])
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    top = max(max(r) for r in grid)
    ax.imshow(grid, cmap=cmap, vmin=0, vmax=top, aspect="auto")
    ax.set_xticks(range(len(keys)), [short[k] for k in keys])
    ax.set_yticks(range(len(domains)), [f"{d['domain']}  ({d['controls']})" for d in domains])
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for i, row in enumerate(grid):
        for j, v in enumerate(row):
            ax.text(j, i, str(v) if v else "-", ha="center", va="center", fontsize=8.5, color="white" if v > top * 0.55 else (INK if v else "#9AA7AE"))
    ax.set_xticks([x - 0.5 for x in range(1, len(keys))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(domains))], minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.tight_layout()
    fig.savefig(out_dir / "domain_heatmap.png", dpi=220)
    plt.close(fig)

    # 3. Evidence reuse: requirements supported by each evidence item
    top_items = result["evidence"][:12][::-1]
    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    def clip(text, limit=44):
        return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0].rstrip(",:") + "..."
    names = [f"{e['evidence_id']}  {clip(e['name'])}" for e in top_items]
    ax.barh(names, [e["requirements"] for e in top_items], color=COLORS["Operating"], height=0.62)
    for i, e in enumerate(top_items):
        ax.text(e["requirements"] + 0.4, i, f"{e['requirements']} requirements, {e['controls']} controls", va="center", fontsize=8, color=MUTED)
    ax.set_xlim(0, max(e["requirements"] for e in top_items) * 1.5)
    ax.set_xlabel("Framework requirements supported by one evidence item")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    fig.savefig(out_dir / "evidence_reuse.png", dpi=220)
    plt.close(fig)

    # 4. Leverage: how many frameworks one control serves
    spread = Counter(l["frameworks"] for l in result["leverage"])
    xs = list(range(1, len(keys) + 1))
    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    bars = ax.bar([str(x) for x in xs], [spread.get(x, 0) for x in xs], color=COLORS["Operating"], width=0.62)
    for b in bars:
        if b.get_height():
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6, str(int(b.get_height())), ha="center", fontsize=8.5, color=INK)
    ax.set_xlabel("Number of frameworks one control serves")
    ax.set_ylabel("Controls")
    ax.set_ylim(0, max(spread.values()) * 1.18)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(out_dir / "leverage.png", dpi=220)
    plt.close(fig)


def dashboard(result, path):
    """Write one self-contained HTML page: no external scripts, fonts or data."""
    esc = html.escape
    summary, keys = result["summary"], result["keys"]
    short = {s["framework"]: s["short_name"] for s in summary}
    total = len(result["controls"])
    status = result["status"]

    def bar(s):
        parts = []
        for state, key in zip(STATES, ("operating", "in_progress", "on_paper_only", "not_covered")):
            if s[key]:
                parts.append(f'<span title="{state}: {s[key]}" style="width:{100 * s[key] / s["in_scope"]:.2f}%;background:{COLORS[state]}"></span>')
        return '<div class="bar">' + "".join(parts) + "</div>"

    def plural(unit):
        unit = unit.lower()
        return {"category": "categories", "criterion": "criteria"}.get(unit, unit + "s")

    cards = "".join(
        f'<div class="card"><h3>{esc(s["short_name"])}</h3><p class="big">{s["readiness_pct"]:.0f}%<small> readiness</small></p>'
        f'{bar(s)}<p class="note">{s["in_scope"] - s["not_covered"]} of {s["in_scope"]} in-scope {esc(plural(s["unit"]))} mapped, '
        f'{s["operating"]} operating{", " + str(s["out_of_scope"]) + " outside scope" if s["out_of_scope"] else ""}.</p></div>'
        for s in summary)
    legend = "".join(f'<span><i style="background:{COLORS[s]}"></i>{s}</span>' for s in STATES)
    gap_rows = "".join(
        f'<tr><td>{esc(short[g["framework"]])}</td><td>{esc(g["requirement_id"])}</td><td>{esc(g["topic"])}</td>'
        f'<td><b style="color:{COLORS[g["state"]]}">{g["state"]}</b></td><td>{esc(g["control_ids"]) or "-"}</td></tr>' for g in result["gaps"])
    confirm_rows = "".join(
        f'<tr><td>{esc(short[g["framework"]])}</td><td>{esc(g["requirement_id"])}</td><td>{esc(g["topic"])}</td><td>{esc(g["note"])}</td></tr>'
        for g in result["to_confirm"])
    evidence_rows = "".join(
        f'<tr><td>{esc(e["evidence_id"])}</td><td>{esc(e["name"])}</td><td class="n">{e["controls"]}</td><td class="n">{e["frameworks"]}</td>'
        f'<td class="n">{e["requirements"]}</td></tr>' for e in result["evidence"][:12])
    control_rows = "".join(
        "<tr data-status='{st}' data-fw='{fw}'><td>{id}</td><td><b>{name}</b><br><span class='d'>{desc}</span></td><td>{dom}</td>"
        "<td><span class='pill p{cls}'>{st}</span></td><td>{owner}</td>{cells}</tr>".format(
            id=esc(c["control_id"]), name=esc(c["name"]), desc=esc(c["description"]), dom=esc(c["domain"]), st=esc(c["status"]),
            cls=c["status"][:2], owner=esc(c["owner"]), fw=" ".join(k for k in keys if split(c[k])),
            cells="".join(f"<td class='m'>{esc(', '.join(split(c[k])))}</td>" for k in keys))
        for c in result["controls"])
    verification = "".join(f"<li><b>{esc(f['short_name'])}.</b> {esc(f['verification'])}</li>" for f in result["frameworks"])
    options = "".join(f'<option value="{k}">{esc(short[k])}</option>' for k in keys)

    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Orvanta Unified Control Framework</title>
<style>
:root{{--ink:{INK};--muted:{MUTED};--rule:{RULE};--tint:{TINT};--accent:#0F5C6E}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.5 Arial,Helvetica,sans-serif;color:var(--ink);background:#fff}}
header{{background:var(--accent);color:#fff;padding:28px 16px}}main,header>div{{max-width:1180px;margin:0 auto}}main{{padding:8px 16px 40px}}
h1{{margin:0 0 4px;font-size:26px}}h2{{color:var(--accent);font-size:19px;margin:34px 0 10px}}h3{{margin:0;font-size:14px;color:var(--muted)}}
header p{{margin:0;opacity:.9}}.flag{{display:inline-block;margin-top:12px;padding:4px 10px;border:1px solid rgba(255,255,255,.6);border-radius:4px;font-size:13px}}
.stats,.cards{{display:grid;gap:12px}}.stats{{grid-template-columns:repeat(auto-fit,minmax(150px,1fr));margin-top:20px}}
.cards{{grid-template-columns:repeat(auto-fit,minmax(250px,1fr))}}
.stat,.card{{background:var(--tint);border-radius:6px;padding:14px}}.stat b{{display:block;font-size:26px;color:var(--accent)}}.stat span{{font-size:13px;color:var(--muted)}}
.big{{margin:2px 0 8px;font-size:30px;font-weight:700;color:var(--accent)}}.big small{{font-size:13px;font-weight:400;color:var(--muted)}}
.bar{{display:flex;height:12px;border-radius:3px;overflow:hidden;background:#fff}}.bar span{{display:block}}.note{{margin:8px 0 0;font-size:13px;color:var(--muted)}}
.legend{{font-size:13px;color:var(--muted);margin:10px 0}}.legend span{{margin-right:16px;white-space:nowrap}}.legend i{{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:5px;vertical-align:-1px}}
.wrap{{overflow-x:auto;border:1px solid var(--rule);border-radius:6px}}table{{border-collapse:collapse;width:100%;font-size:13px}}
th{{background:var(--accent);color:#fff;text-align:left;padding:8px;white-space:nowrap;position:sticky;top:0}}td{{padding:8px;border-top:1px solid var(--rule);vertical-align:top}}
tr:nth-child(even) td{{background:#F7FAFB}}td.n{{text-align:right}}td.m{{font-size:12px;color:var(--muted);min-width:76px}}.d{{color:var(--muted)}}
#lib td:nth-child(2){{min-width:280px}}#lib td:nth-child(3){{min-width:130px}}#lib td:nth-child(5){{min-width:120px}}
.pill{{display:inline-block;padding:2px 8px;border-radius:10px;font-size:12px;white-space:nowrap}}.pIm{{background:#D9EBE4}}.pPa{{background:#FCF0D6}}.pPl{{background:#F9E3DA}}
.filters{{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 10px}}select,input{{font:inherit;padding:6px 8px;border:1px solid var(--rule);border-radius:4px;min-width:0}}
input{{flex:1 1 220px}}ul{{padding-left:20px}}li{{margin-bottom:6px}}footer{{border-top:1px solid var(--rule);padding:16px;text-align:center;color:var(--muted);font-size:13px}}
</style></head><body>
<header><div><h1>Orvanta Unified Control Framework</h1>
<p>One set of {total} common controls, mapped to six frameworks. Status as of 30 April 2027.</p>
<span class="flag">{DISCLAIMER}</span></div></header>
<main>
<div class="stats">
<div class="stat"><b>{total}</b><span>Common controls</span></div>
<div class="stat"><b>{len(keys)}</b><span>Frameworks mapped</span></div>
<div class="stat"><b>{status.get("Implemented", 0)}</b><span>Controls implemented</span></div>
<div class="stat"><b>{status.get("Partially implemented", 0)}</b><span>Partially implemented</span></div>
<div class="stat"><b>{status.get("Planned", 0)}</b><span>Planned</span></div>
<div class="stat"><b>{len(result["gaps"])}</b><span>Requirements with a gap</span></div>
</div>
<h2>Coverage by framework</h2>
<p class="legend">{legend}</p>
<div class="cards">{cards}</div>
<p class="note">Operating: every mapped control is implemented. In progress: at least one mapped control is implemented or partly implemented. On paper only: every mapped control is still planned. Readiness is the average control score, where implemented counts 1 and partly implemented 0.5.</p>
<h2>Gaps</h2>
<div class="wrap"><table><tr><th>Framework</th><th>Requirement</th><th>Topic</th><th>State</th><th>Planned controls</th></tr>{gap_rows}</table></div>
<h2>Scope decisions still open</h2>
<div class="wrap"><table><tr><th>Framework</th><th>Requirement</th><th>Topic</th><th>What needs confirming</th></tr>{confirm_rows}</table></div>
<h2>Test once, comply many</h2>
<p class="note">The twelve evidence items that support the most framework requirements.</p>
<div class="wrap"><table><tr><th>Evidence</th><th>Name</th><th>Controls</th><th>Frameworks</th><th>Requirements</th></tr>{evidence_rows}</table></div>
<h2>Control library</h2>
<div class="filters"><input id="q" type="search" placeholder="Search controls" aria-label="Search controls">
<select id="st" aria-label="Status"><option value="">All statuses</option><option>Implemented</option><option>Partially implemented</option><option>Planned</option></select>
<select id="fw" aria-label="Framework"><option value="">All frameworks</option>{options}</select></div>
<p class="note" id="count"></p>
<div class="wrap"><table id="lib"><tr><th>ID</th><th>Control</th><th>Domain</th><th>Status</th><th>Owner</th>{"".join(f"<th>{esc(short[k])}</th>" for k in keys)}</tr>{control_rows}</table></div>
<h2>How far the identifiers were verified</h2>
<ul>{verification}</ul>
<p class="note">The mapping is the author's judgment at the level of controls, categories, criteria, articles and requirement sections. It is not an official crosswalk and not an assessor's opinion.</p>
</main>
<footer>{DISCLAIMER}</footer>
<script>
const rows=[...document.querySelectorAll('#lib tr[data-status]')],q=document.getElementById('q'),st=document.getElementById('st'),fw=document.getElementById('fw'),count=document.getElementById('count');
function apply(){{const t=q.value.toLowerCase();let n=0;rows.forEach(r=>{{const ok=(!t||r.textContent.toLowerCase().includes(t))&&(!st.value||r.dataset.status===st.value)&&(!fw.value||r.dataset.fw.split(' ').includes(fw.value));r.style.display=ok?'':'none';if(ok)n++;}});count.textContent=n+' of '+rows.length+' controls shown';}}
[q,st,fw].forEach(e=>e.addEventListener('input',apply));apply();
</script></body></html>"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--data", required=True, help="folder holding the CSV inputs")
    parser.add_argument("--out", required=True, help="folder for CSV, JSON and chart outputs")
    parser.add_argument("--html", help="path of the static dashboard page to write")
    parser.add_argument("--no-charts", action="store_true", help="skip the PNG charts")
    args = parser.parse_args()

    result = analyze(args.data)
    write_outputs(result, args.out)
    if not args.no_charts:
        charts(result, args.out)
    if args.html:
        dashboard(result, args.html)

    print(f"{len(result['controls'])} controls: " + ", ".join(f"{v} {k.lower()}" for k, v in result["status"].items()))
    print(f"{'Framework':<16}{'In scope':>9}{'Mapped':>8}{'Operating':>11}{'Progress':>10}{'Paper':>7}{'None':>6}{'Ready %':>9}")
    for s in result["summary"]:
        print(f"{s['short_name']:<16}{s['in_scope']:>9}{s['in_scope'] - s['not_covered']:>8}{s['operating']:>11}{s['in_progress']:>10}"
              f"{s['on_paper_only']:>7}{s['not_covered']:>6}{s['readiness_pct']:>9}")
    print(f"Gaps: {len(result['gaps'])}. Scope decisions open: {len(result['to_confirm'])}.")


if __name__ == "__main__":
    main()
