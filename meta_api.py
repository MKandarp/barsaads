"""Thin client for the Meta (Facebook/Instagram) Marketing API."""
import os
import time
import requests

GRAPH = "https://graph.facebook.com"

INSIGHT_FIELDS = ",".join([
    "ad_id", "ad_name", "adset_id", "adset_name", "campaign_id", "campaign_name",
    "spend", "impressions", "reach", "frequency", "clicks", "inline_link_clicks",
    "ctr", "cpc", "cpm", "actions", "action_values",
    "video_thruplay_watched_actions", "video_p25_watched_actions",
])


class MetaAPI:
    def __init__(self, api_version: str, token: str | None = None):
        self.base = f"{GRAPH}/{api_version}"
        self.token = token or os.environ.get("META_ACCESS_TOKEN")
        if not self.token:
            raise RuntimeError("META_ACCESS_TOKEN is not set.")

    # ---------- low level ----------
    def _req(self, method, path, params=None, data=None, retries=4):
        params = dict(params or {})
        params["access_token"] = self.token
        url = path if path.startswith("http") else f"{self.base}/{path}"
        for attempt in range(retries):
            r = requests.request(method, url, params=params, data=data, timeout=60)
            if r.status_code < 400:
                return r.json()
            err = r.json().get("error", {}) if r.headers.get("content-type", "").startswith("application/json") else {}
            # 17/4/32/613 = rate limits -> back off and retry
            if err.get("code") in (4, 17, 32, 613) and attempt < retries - 1:
                time.sleep(2 ** attempt * 5)
                continue
            raise RuntimeError(f"Meta API {r.status_code}: {err.get('message', r.text[:300])}")

    def _paged(self, path, params):
        out, data = [], self._req("GET", path, params)
        while True:
            out.extend(data.get("data", []))
            nxt = data.get("paging", {}).get("next")
            if not nxt:
                return out
            data = self._req("GET", nxt)

    # ---------- reads ----------
    def ad_insights(self, account_id: str, days: int):
        return self._paged(f"{account_id}/insights", {
            "level": "ad",
            "fields": INSIGHT_FIELDS,
            "date_preset": {7: "last_7d", 14: "last_14d", 30: "last_30d"}.get(days, "last_7d"),
            "filtering": '[{"field":"ad.effective_status","operator":"IN","value":["ACTIVE","PAUSED"]}]',
            "limit": 500,
        })

    def creatives(self, ad_ids: list[str]):
        """Copy + media for each ad, keyed by ad_id."""
        result = {}
        for i in range(0, len(ad_ids), 50):
            chunk = ad_ids[i:i + 50]
            data = self._req("GET", "", {
                "ids": ",".join(chunk),
                "fields": "effective_status,creative{title,body,call_to_action_type,"
                          "image_url,thumbnail_url,video_id,object_type,"
                          "object_story_spec,asset_feed_spec}",
            })
            for ad_id, ad in data.items():
                c = ad.get("creative", {})
                spec = c.get("object_story_spec", {})
                link = spec.get("link_data", {}) or {}
                video = spec.get("video_data", {}) or {}
                feed = c.get("asset_feed_spec", {}) or {}
                result[ad_id] = {
                    "status": ad.get("effective_status"),
                    "format": "video" if (c.get("video_id") or video) else
                              ("carousel" if link.get("child_attachments") else "image"),
                    "primary_text": c.get("body") or link.get("message") or video.get("message")
                                    or "; ".join(b.get("text", "") for b in feed.get("bodies", [])),
                    "headline": c.get("title") or link.get("name") or video.get("title")
                                or "; ".join(t.get("text", "") for t in feed.get("titles", [])),
                    "cta": c.get("call_to_action_type"),
                    "thumbnail": c.get("thumbnail_url") or c.get("image_url"),
                }
        return result

    def adset_budget(self, adset_id: str):
        d = self._req("GET", adset_id, {"fields": "daily_budget,name"})
        return int(d["daily_budget"]) if d.get("daily_budget") else None  # minor units (paise)

    # ---------- writes ----------
    def pause_ad(self, ad_id: str):
        return self._req("POST", ad_id, data={"status": "PAUSED"})

    def set_adset_budget(self, adset_id: str, daily_budget_minor: int):
        return self._req("POST", adset_id, data={"daily_budget": str(daily_budget_minor)})
