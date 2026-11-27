"""Decides and (optionally) executes budget actions: pause losers, scale winners."""


def plan_actions(ads: list[dict], cfg: dict) -> list[dict]:
    act = cfg["actions"]
    plan = []
    for a in ads:
        if a["verdict"] == "LOSER" and act["pause_losers"] and a.get("status", "ACTIVE") == "ACTIVE":
            plan.append({"type": "PAUSE_AD", "ad_id": a["ad_id"], "name": a["ad_name"], "why": a["reason"]})
        if a["verdict"] == "FATIGUED":
            plan.append({"type": "REFRESH_CREATIVE", "ad_id": a["ad_id"], "name": a["ad_name"],
                         "why": a["reason"] + " (new variations are in the creative brief)"})

    # Scale each ad set at most once, and only if its best ad is a WINNER
    if act["scale_winners"]:
        seen = set()
        for a in ads:
            if a["verdict"] == "WINNER" and a["adset_id"] not in seen:
                seen.add(a["adset_id"])
                plan.append({"type": "SCALE_ADSET", "adset_id": a["adset_id"], "name": a["adset_name"],
                             "pct": act["scale_up_pct"],
                             "why": f"Contains winner '{a['ad_name']}' ({a['reason']})"})
    return plan


def execute(plan: list[dict], cfg: dict, api) -> list[dict]:
    """Runs the plan against Meta. Returns plan items annotated with result."""
    act = cfg["actions"]
    cap_minor = int(act["max_daily_budget"] * 100)
    for p in plan:
        if act["dry_run"] or api is None:
            p["result"] = "DRY RUN - not executed"
            continue
        try:
            if p["type"] == "PAUSE_AD":
                api.pause_ad(p["ad_id"])
                p["result"] = "Paused"
            elif p["type"] == "SCALE_ADSET":
                cur = api.adset_budget(p["adset_id"])
                if cur is None:
                    p["result"] = "Skipped - ad set uses campaign budget (CBO); scale the campaign instead"
                    continue
                new = min(int(cur * (1 + p["pct"] / 100)), cap_minor)
                if new <= cur:
                    p["result"] = f"Skipped - already at cap ₹{cur / 100:.0f}"
                    continue
                api.set_adset_budget(p["adset_id"], new)
                p["result"] = f"Budget ₹{cur / 100:.0f} → ₹{new / 100:.0f}/day"
            else:
                p["result"] = "Manual - upload a new creative"
        except Exception as e:  # keep going; report the failure
            p["result"] = f"FAILED: {e}"
    return plan
