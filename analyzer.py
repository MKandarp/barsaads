"""Turns raw Meta insights into per-ad metrics and a verdict for each ad."""

PURCHASE_KEYS = ("omni_purchase", "purchase", "offsite_conversion.fb_pixel_purchase")


def _action(rows, keys):
    rows = rows or []
    for k in keys:  # first matching key wins (avoids double counting)
        for r in rows:
            if r.get("action_type") == k:
                return float(r.get("value", 0))
    return 0.0


def compute_metrics(row: dict) -> dict:
    spend = float(row.get("spend", 0))
    imps = int(row.get("impressions", 0))
    link_clicks = float(row.get("inline_link_clicks") or 0)
    purchases = _action(row.get("actions"), PURCHASE_KEYS)
    revenue = _action(row.get("action_values"), PURCHASE_KEYS)
    atc = _action(row.get("actions"), ("omni_add_to_cart", "add_to_cart"))
    views_3s = _action(row.get("actions"), ("video_view",))
    thruplays = _action(row.get("video_thruplay_watched_actions"), ("video_view",))
    pct = lambda a, b: round(100 * a / b, 2) if b else 0.0
    return {
        "ad_id": row.get("ad_id"),
        "ad_name": row.get("ad_name"),
        "adset_id": row.get("adset_id"),
        "adset_name": row.get("adset_name"),
        "campaign_name": row.get("campaign_name"),
        "spend": round(spend, 2),
        "impressions": imps,
        "frequency": round(float(row.get("frequency") or 0), 2),
        "link_clicks": int(link_clicks),
        "ctr_pct": pct(link_clicks, imps),
        "cpm": round(1000 * spend / imps, 2) if imps else 0,
        "add_to_carts": int(atc),
        "purchases": int(purchases),
        "revenue": round(revenue, 2),
        "roas": round(revenue / spend, 2) if spend else 0.0,
        "cpa": round(spend / purchases, 2) if purchases else None,
        "aov": round(revenue / purchases, 2) if purchases else None,
        "hook_rate_pct": pct(views_3s, imps) if views_3s else None,
        "hold_rate_pct": pct(thruplays, views_3s) if views_3s else None,
        "click_to_purchase_pct": pct(purchases, link_clicks),
    }


def classify(m: dict, rules: dict) -> tuple[str, str]:
    """Return (verdict, reason). Verdicts: WINNER, PROMISING, FATIGUED, LOSER, TESTING."""
    w, l, f = rules["winner"], rules["loser"], rules["fatigue"]
    if m["spend"] < rules["min_spend_to_judge"] or m["impressions"] < rules["min_impressions"]:
        return "TESTING", f"Only ₹{m['spend']:.0f} spent - not enough data yet"

    if m["purchases"] == 0 and m["spend"] >= l["zero_purchase_spend_multiple"] * rules["target_cpa"]:
        return "LOSER", f"₹{m['spend']:.0f} spent with zero purchases"
    if m["roas"] < l["max_roas"]:
        return "LOSER", f"ROAS {m['roas']} is below kill line {l['max_roas']}"

    is_winner = m["roas"] >= w["min_roas"] and m["purchases"] >= w["min_purchases"]
    tired = m["frequency"] > f["max_frequency"] or m["ctr_pct"] < f["min_ctr_pct"]
    if tired and m["roas"] >= rules["target_roas"]:
        return "FATIGUED", (f"Performing (ROAS {m['roas']}) but frequency {m['frequency']} / "
                            f"CTR {m['ctr_pct']}% shows fatigue - refresh creative")
    if is_winner:
        return "WINNER", f"ROAS {m['roas']} with {m['purchases']} purchases, CPA ₹{m['cpa']}"
    if m["roas"] >= rules["target_roas"]:
        return "PROMISING", f"ROAS {m['roas']} above target - needs more purchases to confirm"
    return "TESTING", f"ROAS {m['roas']} between kill line and target - keep watching"


def score(m: dict, rules: dict) -> float:
    """0-100 composite score for ranking creatives. Video-only metrics are used when present,
    and the result is normalised so image and video ads are comparable."""
    b = rules["creative_benchmarks"]
    parts = [  # (achieved points, max points)
        (min(m["roas"] / rules["target_roas"], 2) * 25, 50),
        (min(m["ctr_pct"] / b["good_ctr_pct"], 1.5) * 10, 15),
        (min(m["purchases"] / max(rules["winner"]["min_purchases"], 1), 3) * 5, 15),
    ]
    if m["hook_rate_pct"] is not None:
        parts.append((min(m["hook_rate_pct"] / b["good_hook_rate_pct"], 1.5) * 10, 15))
    if m["hold_rate_pct"] is not None:
        parts.append((min(m["hold_rate_pct"] / b["good_hold_rate_pct"], 1.5) * 10 / 3, 5))
    got, best = sum(p[0] for p in parts), sum(p[1] for p in parts)
    return round(100 * got / best, 1)


def analyze(insights: list[dict], creatives: dict, rules: dict) -> list[dict]:
    ads = []
    for row in insights:
        m = compute_metrics(row)
        m["verdict"], m["reason"] = classify(m, rules)
        m["score"] = score(m, rules)
        m.update(creatives.get(m["ad_id"], {}))
        ads.append(m)
    return sorted(ads, key=lambda a: a["score"], reverse=True)


def account_summary(ads: list[dict]) -> dict:
    spend = sum(a["spend"] for a in ads)
    rev = sum(a["revenue"] for a in ads)
    purch = sum(a["purchases"] for a in ads)
    counts = {}
    for a in ads:
        counts[a["verdict"]] = counts.get(a["verdict"], 0) + 1
    winner_spend = sum(a["spend"] for a in ads if a["verdict"] == "WINNER")
    return {
        "spend": round(spend, 2), "revenue": round(rev, 2), "purchases": purch,
        "roas": round(rev / spend, 2) if spend else 0,
        "cpa": round(spend / purch, 2) if purch else None,
        "ads": len(ads), "verdicts": counts,
        "winner_spend_share_pct": round(100 * winner_spend / spend, 1) if spend else 0,
        "wasted_on_losers": round(sum(a["spend"] for a in ads if a["verdict"] == "LOSER"), 2),
    }
