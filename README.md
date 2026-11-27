# Barsa by KCG – Winning Ads Automation

Runs every day and does what a performance marketer does by hand:

1. **Pulls** every ad's numbers from your Meta (Facebook + Instagram) ad account.
2. **Scores** each ad: ROAS, CPA, CTR, hook rate, hold rate and frequency.
3. **Labels** each ad as one of these:
   - **WINNER**: ROAS of 3 or more, with at least 3 purchases
   - **PROMISING**: above target ROAS but not enough purchases yet
   - **TESTING**: not enough spend to judge yet
   - **FATIGUED**: performing, but frequency is too high or CTR is falling
   - **LOSER**: burning money
4. **Acts** on those labels: pauses losers and raises winners' ad set budgets by 20%. It only reports these actions until you switch it to live.
5. **Learns from winners with Claude**: it works out *why* the winners win (hook, angle, offer, format, proof) and writes new ad concepts based on them. Each concept comes with copy, a visual brief and a UGC/Reel script.
6. **Writes a dashboard** to `output/latest_report.html`, plus a CSV and JSON of every run.

```
Meta Ads API ──► analyzer (score + verdict) ──► actions (pause / scale)
                         │
                         └──► Claude creative engine ──► new ad concepts + test plan
                                                    └──► HTML report
```

## What you need

| # | Item | Where to get it | Cost |
|---|------|-----------------|------|
| 1 | **Meta Business Manager** with the Barsa ad account | business.facebook.com | Free |
| 2 | **Meta App** (type: Business) with the *Marketing API* product | developers.facebook.com → My Apps → Create | Free |
| 3 | **System User access token** with `ads_read` + `ads_management` | Business Settings → Users → System users → Add → Assign ad account → Generate token | Free |
| 4 | **Ad account ID** (`act_123…`) | Ads Manager → account dropdown | – |
| 5 | **Pixel + Conversions API** sending `Purchase` events with value | Events Manager (Shopify: install the Facebook & Instagram app and set data sharing to *Maximum*) | Free |
| 6 | **Claude API key** | console.anthropic.com → API keys | Usually a few rupees per run |
| 7 | Somewhere to run it daily: **GitHub Actions** (included) or any server with cron | github.com | Free tier is enough |

> Without a working Purchase pixel, ROAS reads as 0 and every ad looks like a loser. Check Events Manager first.

## Setup (about 20 minutes)

```bash
pip install -r requirements.txt
python main.py --sample          # demo on fake data – no keys needed
```

1. Open `config.yaml` and fill in these values:
   - **`brand`**: what you sell, who it's for, your USPs and tone. Claude writes ads from this.
   - **`meta.ad_account_id`**: your ad account ID.
   - **`rules`**: set `target_roas` and `target_cpa` from your real margins.
2. Set your keys as environment variables. Never put them in the config file.
   ```bash
   export META_ACCESS_TOKEN="EAAG..."
   export ANTHROPIC_API_KEY="sk-ant-..."
   ```
3. Do a real run in **dry-run** mode, which reports actions without taking them:
   ```bash
   python main.py
   ```
   Open `output/latest_report.html` and check the verdicts against what you see in Ads Manager.
4. After 1–2 weeks of dry runs that look right, turn on live actions. Either set `actions.dry_run: false` in the config, or run:
   ```bash
   python main.py --apply
   ```

### Run it every day automatically (GitHub Actions)
1. Push this folder to a **private** GitHub repo.
2. In the repo, go to Settings → Secrets → Actions and add `META_ACCESS_TOKEN` and `ANTHROPIC_API_KEY`.
3. `.github/workflows/daily-ads.yml` runs every day at 09:07 IST. To get each day's report, open Actions → the run → Artifacts → `ads-report`.

## The weekly creative loop

1. **Daily (automatic):** losers get paused, winners get scaled and fatigued ads get flagged.
2. **Weekly (you, about 1 hour):** open the report's *New ad concepts*. Give the scripts to your UGC creators or designer and shoot 3–5 of them.
3. **Launch** the new creatives in a testing campaign: ABO, with ₹500–1,000 per day per ad set.
4. The system judges each new ad once it has spent ₹1,500. Move winners into your scaling campaign (Advantage+ / CBO).
5. Repeat. Each week the next concepts are based on the latest winners.

## Tuning

| Setting | Meaning |
|---|---|
| `min_spend_to_judge` | Raise it for expensive products, so ads aren't killed too early |
| `winner.min_roas` | The ROAS an ad needs to count as a winner |
| `loser.zero_purchase_spend_multiple` | An ad is killed when it spends this many × your target CPA with no purchases |
| `fatigue.max_frequency` | 3–4 suits prospecting. Retargeting can go higher |
| `scale_up_pct` | Keep it at 20% or below so ad sets don't drop back into the learning phase |
| `max_daily_budget` | Hard ceiling on any single ad set's daily budget |

## Safety
- The default is **dry run**. Demo data is never acted on.
- Each ad set is scaled at most once per run, and never above `max_daily_budget`.
- If an ad set uses campaign budget (CBO), the system skips it and reports that.
- Claude is told never to invent prices, offers or reviews. Where it doesn't know a detail, it writes a placeholder like `[OFFER]`.
