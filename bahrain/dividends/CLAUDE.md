# Bahrain AI Stocks · «توزيعات الأرباح هذا الأسبوع» (weekly dividends Short)

Daniel's request (13-dic-2026, same spec as the Chile channel's «Dividendos de la semana»). These instructions prevail over the
scheduled task text. Reply to Daniel in Spanish; everything the viewer sees or hears is in Arabic.

## When
- **Every Sunday, out between 12:00 and 14:00 Manama, automatic, without review.** `enqueue-dividends-bahrain.sh` waits until 12:02
  and refuses after 13:58 (then tell Daniel it was not published).
- The week is the Bahrain trading week that starts that Sunday (**Sunday–Thursday**; the generic spec said Monday–Friday).
- **No payment in the week → nothing is published** (Daniel's rule). Bahraini dividends cluster in March–April (final, after the AGMs)
  and August–September (half-year interims), with a few in November–December: most weeks have none. Say so in the thread in one line.

## Content (9:16, 45–60 s, Azure ar-BH-AliNeural +15%, ~90 voice words; numbers in words in the voice, exact on screen)
1. `hook`: «هذا الأسبوع توزع [the biggest] أرباحًا، و[N] شركات أخرى.» with the days and tickers; `foto` = that company.
2. `pay`, one per company paying Sunday–Thursday: biggest companies first (Bahrain All Share constituents, by market cap), then by
   payment date. Amount per share in fils (`"10 فلس"`, from the BD amount ×1000), type (نقدية مرحلية / نهائية / أسهم منحة), % of nominal,
   last day to buy (cum-dividend date) and payment date on cards; record and ex dates in the small line; `foto` = the ticker.
3. `list` «أُعلنت حديثًا»: new announcements (board recommendation or AGM approval) published since last Sunday, with their dates (max 4).
4. `list` «دُفعت الأسبوع الماضي»: what was paid the previous Sunday–Thursday (max 4). Leave out a list that would be empty.
5. `outro`: «تابع القناة لتوزيعات كل أسبوع.» + disclaimer «محتوى إعلامي، وليس توصية استثمارية.»
- **Only Bahraini stocks** of Bahrain Bourse. KFH (Kuwaiti cross-listing) and other non-Bahraini listings are excluded.
- No dividend yield, no "still time to buy": data, not recommendations.
- **Photos** (Daniel, 13-dic-2026): every company scene shows a photo of that company, free licence only, credit on screen
  (see `../photos/README.md`). No free photo → the scene goes out without one. Never a press, stock or company-site picture.

## Verify (two sources or it is dropped; never invent)
- Source 1: the Bahrain Bourse «AGM / Dividends Distribution» table. `dividends-data-bahrain.yml` reads it every Sunday 09:30 Manama
  into `dividends-<date>-bahrain.json` on branch `datos-dividendos-bahrain` (run it by hand if missing). Each row: record, cum, ex and
  payment dates, cash %, BD amount, bonus.
- Source 2: the company's disclosure on Bahrain Bourse (PDF under bahrainbourse.com/NewAttachments/...) or the financial press
  (Mubasher, Argaam, Zawya, Al Ayam, Akhbar Al Khaleej, GDN, Daily Tribune). Amount and payment date must agree.
- Write `script-<week>-bahrain.md` with the voice lines and a source table (company, amount, dates, source 1, source 2).

## Steps (week = the Sunday, e.g. 2026-12-20)
1. Read the JSON of the day (`git fetch origin datos-dividendos-bahrain`). Payments in the week? None → stop and tell Daniel in one line.
2. Folder `<week>-bahrain/`: `short-<week>-bahrain.json` (slide types in `make-dividends-bahrain.py`; `"out": "short-dividends-<week>-bahrain.mp4"`),
   `meta-short-<week>-bahrain.json` (title ≤100, description with the 📺 channel line and «ليس توصية استثمارية»; the affiliate tools
   line is added by the enqueue script), `post-{x,threads,tiktok,instagram,telegram,linkedin}-<week>-bahrain.txt` (each with the channel
   link or `{youtube}`; Telegram plain text; LinkedIn = 3–4 facts with figures + conclusion + «🎥 فيديو من إعداد قناة أسهم البحرين بالذكاء الاصطناعي (Bahrain AI Stocks)» + disclaimer, last line https://www.youtube.com/@BahrainAIStocks), `script-…md`.
3. Photos: every company of the Short should be in `../photos/photos-bahrain.json`; if one is missing, try to add it (README) before rendering.
4. Preview: `python3 make-dividends-bahrain.py <week>-bahrain/short-<week>-bahrain.json --preview --outdir /mnt/project-files/bahrain-pipeline/dividends-bahrain/<week>`; look at the PNGs.
5. Commit and push to the claude/** branch: `voz-dividends-bahrain.yml` makes the wavs; `bash get-voice-dividends-bahrain.sh <week> <scratch>/voz`.
6. Render: `VOZ_DIR=<scratch>/voz/<week>-bahrain python3 make-dividends-bahrain.py … --outdir /mnt/project-files/bahrain-pipeline/dividends-bahrain/<week>`.
   Outside 45–60 s: adjust the voice lines. No Azure voice: everything with `--piper`, never mixed.
7. Publish: `bash enqueue-dividends-bahrain.sh <week>` (YouTube, then X, Threads, TikTok, Instagram, LinkedIn and Telegram). Open a PR
   with the week folder and merge it yourself (Daniel's standing rule). Tell Daniel: companies, length, links.
