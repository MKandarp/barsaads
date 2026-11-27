# Barsa sheet autofill – runbook

This is for the scheduled "Barsa sheet autofill" run. For every product link in the sheet whose ad columns are empty, the run builds a winning ad and fills in the row.

- **Sheet:** "Barsa Ad", id `1EI3M5g-xNdzU4_BX_WV01mFFhdVpeJu3Y8H8lDbB07o`, tab `Sheet1`
  - A = Product Link
  - B = Winning Ad (feed 4:5 link)
  - C = Primary Text
  - D = Headline
  - E = Story / Reel Ad (9:16 link)
- **Drive folder for images:** "Barsa Ads – Winning Creatives", id `1BQAQOWySPJ6bLbLo-hUXhND943yOrsbv`

## Steps

1. **Read the sheet.** Read `Sheet1!A1:E500` with the Google Sheets connector (`get_values`).
   - A row needs work when column A has a `barsabykcg.com/products/...` link **and column B is empty**.
   - Never change a row that already has something in B. Never touch other cells or tabs.
   - If no rows need work, stop here. There is nothing to report.
2. **Set up.** Do this only when rows need work.
   - Attach the repo `MKandarp/barsaads` and clone it.
   - Run `pip install -q playwright pyyaml`.
   - Set `export CHROME_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` (use any Chromium the machine has).
3. **For each row that needs work:**
   1. Run `python ads/autofill.py fetch <link>`. It prints the title, price, MRP, availability, description and local photo paths.
   2. **If `available` is false**, write only B = `OUT OF STOCK – no ad made (<date>)` and move on to the next row.
   3. **Look at the photos** (Read the jpgs) and pick the best one, preferring a model / on-body shot. Its index is the number at the end of the filename.
   4. **Write the hook.** It is two short lines: `--l1` is a plain statement and `--l2` is the italic payoff. Use a proven pattern and vary it from row to row. The patterns, with examples:
      - Bold statement: "Basic outfit?" / "Not with these."
      - Price anchor: "Looks like you splurged." / "You didn't."
      - Occasion: "Mehendi night." / "Main character." In Dec–Jan, use Christmas, New Year's Eve or wedding season.
      - Self-gifting: "For no reason" / "at all."
      - Styling: "Desk to dinner." / "One piece."
   5. Run `python ads/autofill.py render <handle> --l1 "..." --l2 "..." --img N`.
      - Add `--badge "Bestseller"` only if the tags contain `tag__Bestseller`.
      - Read the PNGs it writes and check that the text doesn't cover the product.
   6. **Upload both PNGs** to the Drive folder above with `create_file`:
      - Use `contentMimeType: image/png` and `disableConversionToGoogleType: true`.
      - Pass the file reference `sha256:<hash>:<abs path>`.
      - Title them `Barsa – <Title> – Feed 4x5.png` and `Barsa – <Title> – Story 9x16.png`.
   7. **Write the copy.**
      - **Primary text:** 4–6 short lines in this order:
        1. a hook line with one emoji;
        2. what the piece is, taken from the product description;
        3. the price, as "₹<price> (was ₹<mrp>)", plus "– NN% off" when the discount is 40% or more;
        4. a styling or occasion line;
        5. the offer line.
      - **Offer line:** if the price is ₹899 or more, use `✔ Anti-tarnish brass ✔ Free delivery above ₹899 ✔ 10% off your first order above ₹499`. If it's below ₹899, say "Add another piece to unlock free delivery (₹899+)" instead of promising free delivery.
      - **Headline:** 40 characters or fewer, product name + price or the main benefit.
   8. **Write the row** with `update_values` on `Sheet1!B<row>:E<row>`: `[feed view link, primary text, headline, story view link]`. Use the links as `https://drive.google.com/file/d/<id>/view`.
4. **Check the sheet.** Read the rows back and confirm each one is filled correctly.

## Copy rules (never break)
- Use only facts from the product page and these site-wide offers:
  - 10% off first order above ₹499
  - free delivery above ₹899
  - free gift on orders above ₹2,499
  - anti-tarnish plated brass
  - metro delivery in 2–4 days
  - ships across India
- **There is no COD and no returns.** Never imply them.
- Never invent reviews, ratings, customer counts, celebrity use or "limited stock" urgency.
- Keep the tone warm, premium and Indian-rooted, in English with light Hinglish at most.
