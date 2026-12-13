#!/usr/bin/env python3
"""Bahrain AI Stocks: weekly Short «توزيعات الأرباح هذا الأسبوع» (Daniel, 13-dic-2026), 1080x1920, from a JSON spec.
Same look, voice and tooling as the weekly results-calendar Short (../calendar/make-calendar-bahrain.py).

  python3 make-dividends-bahrain.py <week>-bahrain/short-<week>-bahrain.json --preview [--outdir D]
  VOZ_DIR=<wavs> python3 make-dividends-bahrain.py <spec> [--outdir D]     # MP4 with the Azure voice (ar-BH-AliNeural +15%)
  ... --piper (Piper fallback, never mixed with Azure) · --silent (timing check)

Slide types (every slide needs "voice"; "foto" = ticker in ../photos/photos-bahrain.json, shown with its credit, no photo if missing):
  hook   title, subtitle, days [[day, [tickers]]], foto
  pay    n, name, ticker, amount ("10 فلس"), kind ("نقدية مرحلية"), pct ("10%"), cum, ex, record, pay, note, foto
  list   kicker, title, rows [{name, ticker, amount, date, foto}]   (announced / paid last week, max 4 rows)
  note   kicker, title, subtitle
  outro  title, items
"""
import html, importlib.util, json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CAL = os.path.join(HERE, "..", "calendar")
sys.path.insert(0, CAL); sys.path.insert(0, os.path.join(HERE, "..", "photos"))
_s = importlib.util.spec_from_file_location("cal", os.path.join(CAL, "make-calendar-bahrain.py")); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
import photos_bahrain as P  # noqa: E402
from voz_calendar_bahrain import clave  # noqa: E402

esc, num, W, H = C.esc, C.num, C.W, C.H
CAL_BODY = C.body
CSS = C.CSS + """
.photo { width: 100%; height: 400px; border-radius: 24px; overflow: hidden; border: 4px solid rgba(255,255,255,.85); margin-top: 34px; }
.photo img { width: 100%; height: 100%; object-fit: cover; display: block; }
.photo.ph2 { height: 360px; margin-top: 26px; }
.credit { font-size: 22px; color: #e7bcc4; margin-top: 10px; direction: ltr; font-family: Arial, sans-serif; }
.amt { font-size: 110px; font-weight: 800; line-height: 1.05; margin-top: 26px; }
.amt small { font-size: 46px; font-weight: 700; color: #f3d6db; }
.kind { font-size: 40px; color: #ffd0d7; font-weight: 700; margin-top: 10px; }
.dates { width: 100%; margin-top: 30px; display: flex; gap: 22px; }
.dates .card { flex: 1; padding: 20px 24px; }
.dates .card .v { font-size: 50px; }
.dates .card .l { font-size: 30px; }
.nt { font-size: 32px; color: #f3d6db; margin-top: 22px; line-height: 1.4; }
.name.s { font-size: 76px; margin-top: 22px; }
.rows { width: 100%; margin-top: 46px; display: flex; flex-direction: column; gap: 22px; }
.row { display: flex; align-items: center; gap: 24px; background: rgba(0,0,0,.22); border: 2px solid rgba(255,255,255,.18); border-radius: 22px; padding: 18px 24px; text-align: right; }
.row img { width: 150px; height: 150px; object-fit: cover; border-radius: 16px; flex: none; }
.row .tx { flex: 1; } .row .n { font-size: 44px; font-weight: 800; } .row .d { font-size: 32px; color: #f3d6db; margin-top: 4px; }
.row .a { font-size: 48px; font-weight: 800; flex: none; }
.credits { font-size: 19px; color: #e7bcc4; margin-top: 18px; direction: ltr; font-family: Arial, sans-serif; line-height: 1.4; }
"""


def foto(t, w, h, cls="photo"):
    u = P.data_uri(t, w, h) if t else None
    return (f'<div class="{cls}"><img src="{u}"></div><div class="credit">{esc(P.credit(t))}</div>') if u else ""


def body(sl):
    t = sl["type"]
    if t in ("hook", "note", "outro"):
        b = CAL_BODY(sl)
        return b + (foto(sl.get("foto"), 940, 400) if t == "hook" else "")
    if t == "pay":
        cards = "".join(f'<div class="card"><div class="l">{lbl}</div><div class="v">{num(sl[k])}</div></div>'
                        for k, lbl in (("cum", "آخر يوم للشراء"), ("pay", "تاريخ الدفع")) if sl.get(k))
        extra = " · ".join(x for x in (f"تاريخ الاستحقاق {sl['record']}" if sl.get("record") else "",
                                        f"بدون استحقاق من {sl['ex']}" if sl.get("ex") else "") if x)
        return (f'<div class="name s">{esc(sl["name"])}</div><div class="tk">{esc(sl["ticker"])}</div>'
                f'<div class="amt">{num(sl["amount"])} <small>للسهم</small></div>'
                f'<div class="kind">{esc(sl.get("kind", ""))}{(" · " + num(sl["pct"]) + " من القيمة الاسمية") if sl.get("pct") else ""}</div>'
                f'<div class="dates">{cards}</div>'
                + (f'<div class="nt">{num(extra)}</div>' if extra else "")
                + (f'<div class="nt">{num(sl["note"])}</div>' if sl.get("note") else "")
                + foto(sl.get("foto"), 940, 360, "photo ph2"))
    if t == "list":
        rows, creds = "", []
        for r in sl["rows"][:4]:
            u = P.data_uri(r.get("foto"), 150, 150) if r.get("foto") else None
            if u: creds.append(f'{r["ticker"]}: {P.credit(r["foto"]).replace("Photo: ", "")}')
            rows += (f'<div class="row">{f"<img src={chr(34)}{u}{chr(34)}>" if u else ""}<div class="tx"><div class="n">{esc(r["name"])}</div>'
                     f'<div class="d">{num(r.get("date", ""))}</div></div><div class="a">{num(r.get("amount", ""))}</div></div>')
        return (f'<div class="kicker">{esc(sl.get("kicker", ""))}</div><h1>{esc(sl["title"])}</h1><div class="rule"></div>'
                f'<div class="rows">{rows}</div>' + (f'<div class="credits">Photos: {esc(" | ".join(creds))}</div>' if creds else ""))
    sys.exit(f"Unknown slide type {t!r}")


def page(spec, sl):
    head = (f'<div class="head"><div class="co">توزيعات الأرباح · {esc(spec.get("range", ""))}</div>'
            f'<div class="logo"><b>AI</b><span>أسهم</span></div></div>')
    n = f'<div class="num">{esc(sl["n"])}</div>' if sl.get("n") else ""
    foot = f'<div class="foot">{esc(spec.get("source", ""))}<br>BAHRAIN AI STOCKS · {C.DISCLAIMER}</div>'
    main_cls = ' style="top:320px;bottom:380px"' if sl["type"] in ("pay", "list", "hook") else ""
    return (f'<!doctype html><html lang="ar"><head><meta charset="utf-8"><style>{CSS.replace("@FONTS@", C.FONTS)}</style></head>'
            f'<body><div class="serr"></div>{head}{n}<div class="main"{main_cls}>{body(sl)}</div>{foot}</body></html>')


def main():
    # same pipeline as the calendar Short, with this file's page()
    C.page, C.body = page, body
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    spec = json.load(open(args[0], encoding="utf-8"))
    for i, sl in enumerate(spec["slides"]):
        if sl.get("foto") and not P.entry(sl["foto"]):
            print(f"slide {i}: no free photo for {sl['foto']} in the library -> without photo")
    C.main()


if __name__ == "__main__":
    main()
