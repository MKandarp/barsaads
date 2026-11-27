"""Generates FAKE demo data in the exact shape the Meta API returns."""
import json, random
random.seed(7)
ads = [  # name, format, spend, ctr%, cvr%, aov, freq, hook%
 ("SAMPLE UGC Reel - unboxing + styling", "video", 18500, 1.9, 3.2, 2400, 2.1, 38),
 ("SAMPLE Founder story - handmade process", "video", 14200, 1.6, 2.8, 2600, 1.8, 33),
 ("SAMPLE Carousel - bestsellers under 1999", "carousel", 11800, 1.4, 2.5, 1800, 2.4, None),
 ("SAMPLE Static - festive gifting offer", "image", 9600, 1.2, 2.0, 2200, 4.1, None),
 ("SAMPLE Reel - customer reviews montage", "video", 7300, 1.3, 1.9, 2300, 1.6, 29),
 ("SAMPLE Static - plain product on white", "image", 6400, 0.6, 0.5, 2000, 2.0, None),
 ("SAMPLE Video - brand film 60s", "video", 8900, 0.5, 0.4, 2500, 1.9, 14),
 ("SAMPLE Static - 'New collection' text only", "image", 5200, 0.7, 0.0, 0, 2.2, None),
 ("SAMPLE Reel - trending audio try-on", "video", 900, 1.1, 1.0, 2100, 1.2, 31),
]
copy = {
 0: ("Unboxed my order and I'm obsessed 😍 Here's how I styled it 3 ways…", "Loved by 10,000+ customers"),
 1: ("Every piece is made by hand by artisans. Here's what goes into one…", "Handmade. Not mass-made."),
 2: ("Our bestsellers, all under ₹1,999. Free shipping + COD.", "Bestsellers under ₹1,999"),
 3: ("Gift something they'll actually keep. Festive offer ends Sunday.", "Festive Gifting Edit"),
 4: ("Don't take our word for it - here's what our customers say ⭐⭐⭐⭐⭐", "Rated 4.8/5"),
 5: ("Shop our latest collection.", "Shop Now"),
 6: ("Our story. Our craft. Our heritage.", "The Brand Film"),
 7: ("New collection is live.", "New Arrivals"),
 8: ("POV: you found your new favourite 👀", "Try it on"),
}
insights, creatives = [], {}
for i, (name, fmt, spend, ctr, cvr, aov, freq, hook) in enumerate(ads):
    ad_id = f"12000000000000{i:02d}"
    imps = int(spend / random.uniform(160, 220) * 1000)
    clicks = int(imps * ctr / 100); purch = int(clicks * cvr / 100)
    actions = [{"action_type": "link_click", "value": str(clicks)},
               {"action_type": "omni_add_to_cart", "value": str(int(clicks * 0.09))},
               {"action_type": "omni_purchase", "value": str(purch)}]
    if hook: actions.append({"action_type": "video_view", "value": str(int(imps * hook / 100))})
    row = {"ad_id": ad_id, "ad_name": name, "adset_id": f"23000{i // 2}", "adset_name": f"SAMPLE Adset {i // 2 + 1}",
           "campaign_id": "2400", "campaign_name": "SAMPLE Sales - Advantage+", "spend": str(spend),
           "impressions": str(imps), "frequency": str(freq), "inline_link_clicks": str(clicks),
           "clicks": str(int(clicks * 1.4)), "actions": actions,
           "action_values": [{"action_type": "omni_purchase", "value": str(purch * aov)}]}
    if hook: row["video_thruplay_watched_actions"] = [{"action_type": "video_view", "value": str(int(imps * hook / 100 * random.uniform(.2, .35)))}]
    insights.append(row)
    creatives[ad_id] = {"status": "ACTIVE", "format": fmt, "primary_text": copy[i][0], "headline": copy[i][1],
                        "cta": "SHOP_NOW", "thumbnail": None}
json.dump({"_note": "FAKE DEMO DATA", "insights": insights, "creatives": creatives},
          open("sample_data/sample_account.json", "w"), indent=1, ensure_ascii=False)
print("wrote", len(insights), "sample ads")
