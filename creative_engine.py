"""Uses Claude to learn WHY winners win and write new ad concepts in that mould."""
import json
from typing import Optional
from pydantic import BaseModel
import anthropic


class Pattern(BaseModel):
    pattern: str            # e.g. "Price-anchored hook in first line"
    evidence: str           # which ads / numbers show it
    action: str             # what to do with it


class AdConcept(BaseModel):
    concept_name: str
    angle: str              # e.g. gifting, festive, craftsmanship, social proof, offer
    format: str             # UGC video / static / carousel / reel
    based_on_winner: str    # ad name it iterates on
    hook: str               # first line / first 3 seconds
    primary_text: str
    headline: str
    description: str
    cta: str
    visual_brief: str       # what the designer / creator should shoot
    video_script: Optional[str] = None
    why_it_should_work: str


class CreativeBrief(BaseModel):
    executive_summary: str
    winning_patterns: list[Pattern]
    losing_patterns: list[Pattern]
    fatigue_fixes: list[str]
    new_concepts: list[AdConcept]
    next_week_test_plan: list[str]


SYSTEM = """You are a senior performance-marketing creative strategist for D2C brands in India \
running Meta (Facebook + Instagram) ads. You study real performance data, identify the specific \
creative elements that drive purchases (hook, angle, offer, format, proof, visual), and write new \
ads that iterate on proven winners. Ground every claim in the numbers provided. Never invent \
product facts, prices, offers or reviews that are not in the brand profile or the ad copy given; \
where a detail is unknown, write a clear placeholder like [PRODUCT NAME] or [OFFER]. Keep copy \
compliant with Meta ad policies (no personal-attribute targeting language, no false urgency)."""


def _slim(ad):
    keys = ["ad_name", "format", "verdict", "score", "spend", "roas", "purchases", "cpa", "ctr_pct",
            "hook_rate_pct", "hold_rate_pct", "frequency", "primary_text", "headline", "cta"]
    return {k: ad.get(k) for k in keys}


def build_brief(ads: list[dict], cfg: dict) -> CreativeBrief:
    ce, brand = cfg["creative_engine"], cfg["brand"]
    top = [a for a in ads if a["verdict"] in ("WINNER", "PROMISING", "FATIGUED")][:8]
    bottom = [a for a in ads if a["verdict"] == "LOSER"][-6:]
    if not top:
        top = ads[:5]  # nothing qualifies yet - learn from the best available

    prompt = f"""BRAND PROFILE
{json.dumps(brand, indent=2, ensure_ascii=False)}

TOP-PERFORMING ADS (last {cfg['meta']['lookback_days']} days, currency {cfg['meta']['currency']})
{json.dumps([_slim(a) for a in top], indent=2, ensure_ascii=False)}

WORST-PERFORMING ADS
{json.dumps([_slim(a) for a in bottom], indent=2, ensure_ascii=False)}

Targets: ROAS {cfg['rules']['target_roas']}, CPA {cfg['rules']['target_cpa']}.

Tasks:
1. Explain what the winners have in common that the losers lack (hooks, angles, offers, formats, proof).
2. For FATIGUED ads, give concrete refresh ideas that keep the winning core.
3. Write {ce['new_concepts']} new ad concepts, each iterating on a specific winner. Mix formats \
(at least 2 UGC/Reel video scripts with timestamps, at least 1 static, at least 1 carousel).
4. Give a 5-7 step test plan for next week (budget split, what to test first, kill/scale rules)."""

    client = anthropic.Anthropic()
    resp = client.messages.parse(
        model=ce["model"],
        max_tokens=16000,
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
        output_format=CreativeBrief,
        # Server-side fallback: if a request is declined, the API retries on a fallback model.
        extra_headers={"anthropic-beta": "server-side-fallback-2026-07-01"},
        extra_body={"fallbacks": "default"},
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError("Claude declined to generate the brief for this data.")
    if resp.stop_reason == "max_tokens":
        raise RuntimeError("Brief was cut off - lower creative_engine.new_concepts and retry.")
    return resp.parsed_output
