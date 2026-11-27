"""Writes the HTML dashboard + CSV + JSON for each run."""
import csv
import html
import json
from datetime import datetime
from pathlib import Path

COLORS = {"WINNER": "#1a7f37", "PROMISING": "#2f6feb", "TESTING": "#6e7781",
          "FATIGUED": "#bf8700", "LOSER": "#cf222e"}


def _fmt(v, prefix=""):
    if v is None:
        return "–"
    return f"{prefix}{v:,.0f}" if isinstance(v, (int, float)) and abs(v) >= 100 else f"{prefix}{v}"


def write(ads, summary, plan, brief, cfg, out_dir="output", sample=False):
    out = Path(out_dir)
    out.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    e = html.escape

    with open(out / f"ads_{stamp}.csv", "w", newline="", encoding="utf-8") as f:
        cols = ["verdict", "score", "ad_name", "campaign_name", "adset_name", "format", "spend", "revenue",
                "roas", "purchases", "cpa", "ctr_pct", "hook_rate_pct", "hold_rate_pct", "frequency",
                "reason", "headline", "primary_text", "ad_id"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(ads)

    (out / f"run_{stamp}.json").write_text(json.dumps({
        "summary": summary, "actions": plan, "ads": ads,
        "brief": brief.model_dump() if brief else None}, indent=2, ensure_ascii=False), encoding="utf-8")

    rows = "".join(f"""<tr>
      <td><span class="pill" style="background:{COLORS[a['verdict']]}">{a['verdict']}</span></td>
      <td><b>{a['score']}</b></td>
      <td>{e(a['ad_name'] or '')}<div class="sub">{e(a.get('format') or '')} · {e(a['campaign_name'] or '')}</div></td>
      <td>{_fmt(a['spend'], '₹')}</td><td><b>{a['roas']}</b></td><td>{a['purchases']}</td>
      <td>{_fmt(a['cpa'], '₹')}</td><td>{a['ctr_pct']}%</td>
      <td>{_fmt(a['hook_rate_pct'])}{'%' if a['hook_rate_pct'] is not None else ''}</td>
      <td>{a['frequency']}</td><td class="sub">{e(a['reason'])}</td></tr>""" for a in ads)

    acts = "".join(f"<li><b>{p['type']}</b> – {e(p['name'] or '')}<div class='sub'>{e(p['why'])} → "
                   f"<i>{e(p.get('result', ''))}</i></div></li>" for p in plan) or "<li>No actions needed.</li>"

    brief_html = "<p class='sub'>Creative engine skipped (set ANTHROPIC_API_KEY to enable).</p>"
    if brief:
        pat = lambda ps: "".join(f"<li><b>{e(p.pattern)}</b><div class='sub'>{e(p.evidence)}</div>"
                                 f"<div>→ {e(p.action)}</div></li>" for p in ps)
        concepts = "".join(f"""<div class="card">
          <div class="sub">{e(c.format)} · {e(c.angle)} · iterates on “{e(c.based_on_winner)}”</div>
          <h4>{e(c.concept_name)}</h4>
          <p><b>Hook:</b> {e(c.hook)}</p>
          <p><b>Primary text:</b><br>{e(c.primary_text).replace(chr(10), '<br>')}</p>
          <p><b>Headline:</b> {e(c.headline)} · <b>Description:</b> {e(c.description)} · <b>CTA:</b> {e(c.cta)}</p>
          <p><b>Visual brief:</b> {e(c.visual_brief)}</p>
          {f"<details><summary>Video script</summary><pre>{e(c.video_script)}</pre></details>" if c.video_script else ""}
          <p class="sub"><b>Why:</b> {e(c.why_it_should_work)}</p></div>""" for c in brief.new_concepts)
        brief_html = f"""<p>{e(brief.executive_summary)}</p>
          <div class="two"><div><h3>✅ What winners do</h3><ul>{pat(brief.winning_patterns)}</ul></div>
          <div><h3>❌ What losers do</h3><ul>{pat(brief.losing_patterns)}</ul></div></div>
          <h3>🔁 Fatigue fixes</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in brief.fatigue_fixes)}</ul>
          <h3>🎬 New ad concepts to launch</h3><div class="grid">{concepts}</div>
          <h3>🧪 Next week's test plan</h3><ol>{''.join(f'<li>{e(x)}</li>' for x in brief.next_week_test_plan)}</ol>"""

    s = summary
    kpi = lambda label, val: f"<div class='kpi'><div class='sub'>{label}</div><div class='big'>{val}</div></div>"
    page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Winning Ads Report</title><style>
:root{{--bg:#fff;--fg:#1f2328;--mute:#656d76;--line:#d0d7de;--card:#f6f8fa}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0d1117;--fg:#e6edf3;--mute:#8d96a0;--line:#30363d;--card:#161b22}}}}
body{{background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,sans-serif;margin:0;padding:24px 16px;max-width:1200px;margin:auto}}
.sub{{color:var(--mute);font-size:12px}} .pill{{color:#fff;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600}}
.kpis{{display:flex;flex-wrap:wrap;gap:12px}} .kpi{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 16px;min-width:130px}}
.big{{font-size:22px;font-weight:700}} .tbl{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;min-width:900px}}
td,th{{border-bottom:1px solid var(--line);padding:8px;text-align:left;vertical-align:top}} th{{font-size:12px;color:var(--mute)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px}} .card h4{{margin:4px 0}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}} pre{{white-space:pre-wrap}}
.warn{{background:#bf870022;border:1px solid #bf8700;padding:10px;border-radius:8px}}
</style></head><body>
<h1>{e(cfg['brand']['name'])} – Winning Ads Report</h1>
<div class="sub">Generated {datetime.now():%d %b %Y %H:%M} · last {cfg['meta']['lookback_days']} days ·
mode: {'DRY RUN' if cfg['actions']['dry_run'] else 'LIVE'}</div>
{"<p class='warn'>⚠️ DEMO: this report uses made-up sample data, not your account.</p>" if sample else ""}
<h2>Account health</h2><div class="kpis">
{kpi('Spend', _fmt(s['spend'], '₹'))}{kpi('Revenue', _fmt(s['revenue'], '₹'))}{kpi('ROAS', s['roas'])}
{kpi('Purchases', s['purchases'])}{kpi('CPA', _fmt(s['cpa'], '₹'))}
{kpi('Spend on winners', str(s['winner_spend_share_pct']) + '%')}{kpi('Wasted on losers', _fmt(s['wasted_on_losers'], '₹'))}</div>
<p class="sub">{' · '.join(f"{k}: {v}" for k, v in s['verdicts'].items())}</p>
<h2>Automated actions</h2><ul>{acts}</ul>
<h2>Creative intelligence</h2>{brief_html}
<h2>All ads ranked</h2><div class="tbl"><table><tr><th>Verdict</th><th>Score</th><th>Ad</th><th>Spend</th><th>ROAS</th>
<th>Purch.</th><th>CPA</th><th>CTR</th><th>Hook</th><th>Freq</th><th>Why</th></tr>{rows}</table></div>
</body></html>"""
    path = out / f"report_{stamp}.html"
    path.write_text(page, encoding="utf-8")
    (out / "latest_report.html").write_text(page, encoding="utf-8")
    return path
