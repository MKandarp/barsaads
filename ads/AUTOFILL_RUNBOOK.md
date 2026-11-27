# Barsa sheet autofill – runbook

This is for the scheduled "Barsa sheet autofill" run. For every product link in the sheet whose ad columns are empty, the run builds **4 different winning ads** (feed + story each) and fills in the row.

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
   3. **Look at the photos** (Read the jpgs). Note which indexes are model / on-body shots and which are product shots.
   4. **Plan 4 different ads.** Each ad needs a different layout **and** a different hook pattern. Never make 4 versions of the same idea. The mix:

      | Ad | Layout (`--layout`) | Hook pattern | `--l1` / `--l2` |
      |---|---|---|---|
      | 1 | `hero` (dark, best model shot) | Bold statement or occasion | "Basic outfit?" / "Not with these." |
      | 2 | `bigtype` | Pattern interrupt | Big words split with `\|`, e.g. "WAIT.\|₹399?" / one supporting sentence |
      | 3 | `triptych` if the product has 3+ photos, otherwise `hero-light` | Styling / demonstration, or price anchor | "One pair." / "Every outfit." or "Looks like you splurged." / "You didn't." |
      | 4 | `chat` (UGC-style) or `checklist` (reassurance) | UGC / social or reassurance | chat: friend's message / your reply; checklist: "What comes with" / "every Barsa piece" |

      In Dec–Jan, make at least one of the four an occasion ad (Christmas, Secret Santa, New Year's Eve, wedding season).
   5. **Render each ad.** Run `python ads/autofill.py render <handle> --variant N --layout L --l1 "..." --l2 "..." --img I` for N = 1..4.
      - Add `--badge "Bestseller"` (hero layouts only) when the tags contain `tag__Bestseller`.
      - Read each PNG and check that the text doesn't cover the product. Fix and re-render if it does.
   6. **Upload all 8 PNGs** (4 feed + 4 story) to the Drive folder above with `create_file`:
      - Use `contentMimeType: image/png` and `disableConversionToGoogleType: true`.
      - Pass the file reference `sha256:<hash>:<abs path>`.
      - Title them `Barsa – <Title> – Ad N – Feed 4x5.png` and `Barsa – <Title> – Ad N – Story 9x16.png`.
   7. **Write the copy.** Each of the 4 ads gets its own primary text and headline, matching its hook.
      - **Primary text:** 4–6 short lines in this order:
        1. a hook line with one emoji;
        2. what the piece is, taken from the product description;
        3. the price, as "₹<price> (was ₹<mrp>)", plus "– NN% off" when the discount is 40% or more;
        4. a styling or occasion line;
        5. the offer line.
      - **Offer line:** if the price is ₹899 or more, use `✔ Anti-tarnish brass ✔ Free delivery above ₹899 ✔ 10% off your first order above ₹499`. If it's below ₹899, say "Add another piece to unlock free delivery (₹899+)" instead of promising free delivery.
      - **Headline:** 40 characters or fewer, product name + price or the main benefit.
   8. **Write the row** with `update_values` on `Sheet1!B<row>:E<row>`. Each cell holds all 4 ads, numbered:
      - **B:** `Ad 1 (<hook pattern>): <feed link 1>` + newline + `Ad 2 (...): <feed link 2>` … through Ad 4
      - **C:** `AD 1` + newline + primary text 1 + blank line + `AD 2` + newline + primary text 2 … through AD 4
      - **D:** `Ad 1: <headline 1>` + newline + `Ad 2: <headline 2>` … through Ad 4
      - **E:** `Ad 1: <story link 1>` + newline + `Ad 2: <story link 2>` … through Ad 4

      Write the links as `https://drive.google.com/file/d/<id>/view`.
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
