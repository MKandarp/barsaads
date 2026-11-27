"""
Barsa by KCG - Winning Ads Automation

  python main.py --sample        # demo on made-up data (no keys needed)
  python main.py                 # real run on your Meta ad account (dry run per config)
  python main.py --apply         # real run AND execute pause/scale actions
"""
import argparse
import json
import os
import sys
from pathlib import Path

import yaml

import actions
import analyzer
import report

HERE = Path(__file__).parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true", help="use sample_data/ instead of Meta API")
    ap.add_argument("--apply", action="store_true", help="execute actions (overrides dry_run)")
    ap.add_argument("--no-ai", action="store_true", help="skip the Claude creative engine")
    ap.add_argument("--config", default=str(HERE / "config.yaml"))
    args = ap.parse_args()

    cfg = yaml.safe_load(open(args.config, encoding="utf-8"))
    if args.apply:
        cfg["actions"]["dry_run"] = False

    api = None
    if args.sample:
        data = json.load(open(HERE / "sample_data" / "sample_account.json", encoding="utf-8"))
        insights, creatives = data["insights"], data["creatives"]
        cfg["actions"]["dry_run"] = True  # never act on sample data
    else:
        from meta_api import MetaAPI
        api = MetaAPI(cfg["meta"]["api_version"])
        print("→ Pulling ad insights from Meta…")
        insights = api.ad_insights(cfg["meta"]["ad_account_id"], cfg["meta"]["lookback_days"])
        print(f"  {len(insights)} ads found. Fetching creatives…")
        creatives = api.creatives([r["ad_id"] for r in insights])

    ads = analyzer.analyze(insights, creatives, cfg["rules"])
    summary = analyzer.account_summary(ads)
    print(f"→ Scored {len(ads)} ads: {summary['verdicts']}  | account ROAS {summary['roas']}")

    plan = actions.execute(actions.plan_actions(ads, cfg), cfg, api)
    for p in plan:
        print(f"  [{p['type']}] {p['name']} → {p['result']}")

    brief = None
    if cfg["creative_engine"]["enabled"] and not args.no_ai:
        if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"):
            from creative_engine import build_brief
            print("→ Claude is analysing winners and writing new ad concepts…")
            try:
                brief = build_brief(ads, cfg)
            except Exception as e:
                print(f"  Creative engine failed: {e}", file=sys.stderr)
        else:
            print("  (ANTHROPIC_API_KEY not set - skipping creative engine)")

    path = report.write(ads, summary, plan, brief, cfg, out_dir=HERE / "output", sample=args.sample)
    print(f"✓ Report: {path}")


if __name__ == "__main__":
    main()
