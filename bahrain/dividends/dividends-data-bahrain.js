// Bahrain Bourse «AGM / Dividends Distribution» table (official source 1 for the weekly dividends Short of @BahrainAIStocks).
// The table is drawn by the page's own JavaScript, so the page is opened in a headless browser like a visitor would, and the rendered
// rows of the latest periods in the "Year" list are read. Runs in GitHub Actions (dividends-data-bahrain.yml): the Claude container
// cannot reach bahrainbourse.com. Usage: node dividends-data-bahrain.js <out.json> [n_periods=3]
const { chromium } = require("playwright");
const fs = require("fs");
const URL = "https://bahrainbourse.com/en/Quotes%20and%20Market/Stocks/Pages/DividendsDistributionSummary.aspx";
(async () => {
  const out = process.argv[2] || "dividends-bahrain.json", N = +(process.argv[3] || 3);
  const b = await chromium.launch();
  const p = await (await b.newContext({ userAgent: "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36", locale: "en-US" })).newPage();
  p.on("response", x => { if (/GetDividendSummary/i.test(x.url())) console.log("API", x.status(), x.url().replace(/\?.*/, "")); });
  const r = await p.goto(URL, { waitUntil: "domcontentloaded", timeout: 90000 });
  console.log("HTTP", r && r.status(), await p.title());
  // The period list comes first; a period without dividends draws no table at all (e.g. a new quarter just added), so the
  // table is not required on load: each period is read on its own and an empty one gives [].
  await p.waitForFunction(() => [...document.querySelectorAll("select option")].some(o => /\d{4} Q\d/.test(o.text)), null, { timeout: 90000 });
  await p.waitForTimeout(5000);
  const periods = await p.evaluate(() => { const s = [...document.querySelectorAll("select")].find(x => [...x.options].some(o => /\d{4} Q\d/.test(o.text)));
    return s ? [...s.options].map(o => o.value) : []; });
  const res = { source: URL, fetched_utc: new Date().toISOString(), periods: {} };
  console.log("periods", periods.slice(0, N).join(", "));
  for (const per of periods.slice(0, N)) {
    await p.evaluate(v => { const s = [...document.querySelectorAll("select")].find(x => [...x.options].some(o => o.value === v));
      s.value = v; s.dispatchEvent(new Event("change", { bubbles: true })); }, per);
    await p.waitForTimeout(6000);
    for (let k = 0; k < 4 && !(await p.$("table.dyn-table tbody tr")); k++) await p.waitForTimeout(5000);  // slow answer
    res.periods[per] = await p.evaluate(() => {
      if (!document.querySelector("table.dyn-table")) return [];
      const head = [...document.querySelectorAll("table.dyn-table thead th")].map(t => t.innerText.trim()); const rows = []; let sector = "";
      for (const tr of document.querySelectorAll("table.dyn-table tbody tr")) {
        const td = [...tr.querySelectorAll("td")];
        if (td.length === 1) { sector = td[0].innerText.trim(); continue; }
        const r = { sector }; td.forEach((c, i) => r[head[i] || i] = c.innerText.trim()); rows.push(r);
      }
      return rows; });
    console.log(per, res.periods[per].length, "rows");
  }
  // the latest periods are never all empty (2026 Q2 alone has 5 rows): all empty means the page did not get its data
  if (!Object.values(res.periods).some(r => r.length)) { console.error("no rows in any period: data not loaded"); process.exit(2); }
  fs.writeFileSync(out, JSON.stringify(res, null, 1)); await b.close();
})().catch(e => { console.error(e); process.exit(1); });
