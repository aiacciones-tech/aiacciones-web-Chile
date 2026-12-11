# Video exprés horizontal en árabe de @AIStocksUAE: la caída de Wall Street y su efecto en los mercados de EAU (DFM y ADX).
# Reutiliza la voz Piper, el logo, los colores y el render del diario (eau/diario/comun.py).
# Uso: AUD=<scratch> python3 make_expres.py <carpeta> [preview]
#   <carpeta> tiene mercado.json (datos/mercado-<fecha>.json de la rama datos-diario-eau) y guion.json (locución).
#   Escribe <carpeta>/video-expres-wallstreet-<fecha>-UAE.mp4 y times.json.
import os, sys, json, datetime as dt, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "diario"))
from comun import *
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

DIR = os.path.abspath(sys.argv[1]); PREVIEW = len(sys.argv) > 2 and sys.argv[2] == "preview"
W, H, FPS = 1920, 1080, 30
AUD = os.environ.get("AUD", "aud")
M = json.load(open(f"{DIR}/mercado.json")); G = json.load(open(f"{DIR}/guion.json")); FECHA = G["fecha"]
OUT = f"{DIR}/video-expres-wallstreet-{FECHA}-UAE.mp4"
TV, AC = M["tv"], M["acciones"]
ch = lambda k: (TV.get(k) or AC.get(k))["change"]
pp = lambda k: f"({pct(ch(k))})"  # cambio entre paréntesis dentro de texto árabe, como en el diario
cl = lambda k: (TV.get(k) or AC.get(k))["close"]
LG = load_logo(130); LGS = load_logo(95); LGB = load_logo(230)
AVISO = "محتوى تعليمي وليس توصية استثمارية"
MAX_SEG = 240  # Daniel: máximo 4 minutos

# Serie diaria del DFM en 2026 (pico de febrero, mínimo de marzo y hoy), calculada de las velas de TradingView
DV = [v for v in M["dfm_diario"]["velas"] if dt.datetime.fromtimestamp(v["t"], dt.timezone.utc).year == 2026]
DD = [dt.datetime.fromtimestamp(v["t"], dt.timezone.utc).date() for v in DV]; DC = np.array([v["c"] for v in DV])
i_min = int(np.argmin(DC)); i_pk = int(np.argmax(DC[:i_min + 1]))
CAIDA = (DC[i_min] / DC[i_pk] - 1) * 100; REBOTE = (DC[-1] / DC[i_min] - 1) * 100
assert DC[-1] >= DC[:-1].max(), "el DFM ya no cierra en máximo del año: revisa el guion"


def T(f, x, y, s, c=FG, fs=24, w="normal", ha="right", **k):
    return f.text(x, y, ar(s), color=c, fontsize=fs, weight=w, ha=ha, **k)


def caja(f, x, y, w, h, c=DIM, al=1.0, lw=2, fill=None):
    f.patches.append(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012", transform=f.transFigure,
                                    facecolor=fill or BG, edgecolor=c, lw=lw, alpha=al, figure=f))


def pie(f, fuente):
    T(f, 0.94, 0.035, fuente, MUTED, 15)
    T(f, 0.06, 0.035, AVISO, GOLD, 16, "bold", ha="left")


def cabecera(f, kicker, titulo):
    T(f, 0.94, 0.905, kicker, GOLD, 25, "bold")
    T(f, 0.94, 0.815, titulo, FG, 42 if len(titulo) <= 55 else 36, "bold")


def barras(f, rect, filas, t, fs=19):
    """Barras horizontales (nombre, cambio %, color o None)."""
    ax = f.add_axes(rect); clean(ax); e = ease(t)
    y = np.arange(len(filas))[::-1]; v = [x[1] for x in filas]; lim = max(abs(x) for x in v) * 1.45 or 1
    ax.barh(y, [x * e for x in v], color=[c or (TEAL if x >= 0 else NEG) for _, x, c in filas], height=0.6)
    ax.set_yticks(y, [ar(n) for n, _, _ in filas]); ax.tick_params(colors=FG, labelsize=fs); ax.set_xticks([])
    ax.yaxis.tick_right(); ax.tick_params(axis="y", pad=14); ax.axvline(0, color=DIM, lw=1.5)
    ax.set_xlim(-lim if min(v) < 0 else -lim * 0.08, lim if max(v) > 0 else lim * 0.08)
    if t >= 0.6:
        for yy, x in zip(y, v):
            ax.text(x * e + (lim * 0.03 if x >= 0 else -lim * 0.03), yy, pct(x), va="center", ha="left" if x >= 0 else "right", color=FG, fontsize=fs, weight="bold")
    return ax


def s_gancho(t):
    f = fig(W, H); a = ease(t / 0.5)
    T(f, 0.94, 0.90, "فيديو سريع · هبوط وول ستريت وأسهم الإمارات", GOLD, 28, "bold", alpha=a)
    f.patches.append(plt.Rectangle((0, 0.71), 1.0, 0.13, transform=f.transFigure, color=GOLD, alpha=a, figure=f))
    T(f, 0.94, 0.775, f"داو جونز يهبط {abs(ch('DJ:DJI')):.1f}% … ودبي عند أعلى إغلاق في 2026", BG, 50, "bold", va="center", alpha=a)
    # Derecha: EAU (viernes 11 dic). Izquierda: Wall Street (jueves 10 dic)
    T(f, 0.94, 0.63, "الإمارات · الجمعة 11 ديسمبر", MUTED, 24, "bold", alpha=a)
    T(f, 0.46, 0.63, "وول ستريت · الخميس 10 ديسمبر", MUTED, 24, "bold", alpha=a)
    der = [("مؤشر سوق دبي المالي العام", num(cl("DFM:DFMGI")), ch("DFM:DFMGI"), "أعلى إغلاق في 2026"),
           ("فوتسي سوق أبوظبي العام", num(cl("ADX:FADGI")), ch("ADX:FADGI"), ""),
           ("الدولار / الدرهم", "3.6725", None, "سعر الربط الثابت")]
    izq = [("داو جونز", num(cl("DJ:DJI")), ch("DJ:DJI")), ("إس آند بي 500", num(cl("SP:SPX")), ch("SP:SPX")),
           ("ناسداك 100", num(cl("NASDAQ:NDX")), ch("NASDAQ:NDX"))]
    for i, (n_, v_, c_, nota) in enumerate(der):
        b = ease((t - 0.15 - i * 0.12) / 0.4); y = 0.535 - i * 0.12
        T(f, 0.94, y, n_, FG, 25, "bold", alpha=b)
        f.text(0.56, y, v_, color=FG, fontsize=27, weight="bold", ha="left", alpha=b)
        if c_ is not None: f.text(0.66, y, pct(c_), color=TEAL if c_ >= 0 else NEG, fontsize=27, weight="bold", ha="left", alpha=b)
        if nota: T(f, 0.94, y - 0.045, nota, GOLD if c_ else MUTED, 18, alpha=b)
    for i, (n_, v_, c_) in enumerate(izq):
        b = ease((t - 0.15 - i * 0.12) / 0.4); y = 0.535 - i * 0.12
        T(f, 0.46, y, n_, FG, 25, "bold", alpha=b)
        f.text(0.06, y, v_, color=FG, fontsize=27, weight="bold", ha="left", alpha=b)
        f.text(0.19, y, pct(c_), color=NEG, fontsize=27, weight="bold", ha="left", alpha=b)
    f.lines.append(plt.Line2D([0.5, 0.5], [0.22, 0.66], transform=f.transFigure, color=DIM, lw=1, figure=f))
    b = ease((t - 0.55) / 0.4)
    T(f, 0.94, 0.14, "لماذا يصلنا الهبوط؟ و4 طرق لحماية المحفظة", BLUE, 32, "bold", alpha=b)
    pie(f, "البيانات: TradingView (إغلاق 10 و11 ديسمبر 2026). سعر الربط: مصرف الإمارات المركزي.")
    return with_logo(to_arr(f), LG, x=60, y=40)


def s_contagio(t):
    f = fig(W, H)
    cabecera(f, "كيف ينتقل الهبوط إلى أسهم الإمارات؟", "ثلاث قنوات للعدوى")
    a = ease(t / 0.4)
    caja(f, 0.70, 0.17, 0.24, 0.55, NEG, a)
    T(f, 0.925, 0.665, "وول ستريت", NEG, 30, "bold", alpha=a)
    causas = [("التضخم السنوي", "3.7%"), ("الفيدرالي رفع الفائدة", "4.00%-4.25%"), ("توقع رفعتين في", "2027"),
              ("شكوك تمويل", "الذكاء الاصطناعي")]
    for i, (x_, y_) in enumerate(causas):
        T(f, 0.925, 0.585 - i * 0.1, x_, MUTED, 20, alpha=a); T(f, 0.925, 0.545 - i * 0.1, y_, FG, 25, "bold", alpha=a)
    canales = [("1 · الفائدة والتدفقات", "البنوك الأكثر حساسية: أبوظبي الأول " + pp("ADX:FAB") + " · التجاري " + pp("ADX:ADCB") +
                " · الإمارات دبي الوطني " + pp("DFM:EMIRATESNBD"), GOLD),
               ("2 · العملة", "الدرهم مربوط بالدولار (3.6725): لا هامش من العملة، والمصرف المركزي يتبع الفيدرالي عادة", BLUE),
               ("3 · النفط وشهية المخاطرة", "برنت " + pp("ICEEUR:BRN1!") + " · أدنوك للغاز " + pp("ADX:ADNOCGAS") +
                " · أدنوك للإمداد " + pp("ADX:ADNOCLS"), TEAL)]
    for i, (tit, txt, cc) in enumerate(canales):
        b = ease((t - 0.2 - i * 0.18) / 0.35)
        if b <= 0: continue
        y = 0.58 - i * 0.175
        f.patches.append(FancyArrowPatch((0.695, 0.445), (0.555, y + 0.03), transform=f.transFigure, arrowstyle="-|>", mutation_scale=34,
                                         color=cc, lw=4, alpha=b, connectionstyle="arc3,rad=0.0", figure=f))
        caja(f, 0.06, y - 0.045, 0.485, 0.135, cc, b)
        T(f, 0.535, y + 0.04, tit, cc, 26, "bold", alpha=b)
        T(f, 0.535, y - 0.015, txt, FG, 18, alpha=b)
    pie(f, "المصادر: CNN وCNBC (التضخم والفيدرالي، 9 و10 ديسمبر 2026)؛ TradingView (الأسعار)؛ Trading Economics (سياسة المصرف المركزي).")
    return to_arr(f)


def s_m1(t):
    f = fig(W, H); cabecera(f, "الطريقة الأولى من أربع", "التدوير نحو القطاعات الدفاعية")
    pts = [("ما هي؟", "مرافق واتصالات وأغذية: الطلب عليها يبقى في الأزمات"), ("الفكرة", "تقليل وزن الأسهم الأكثر حساسية للدورة الاقتصادية"),
           ("تنبيه", "الدفاعي لا يعني بلا مخاطر، والتقييم مهم")]
    for i, (k, v) in enumerate(pts):
        b = ease((t - i * 0.12) / 0.4); y = 0.66 - i * 0.15
        T(f, 0.94, y, k, GOLD, 26, "bold", alpha=b); T(f, 0.94, y - 0.05, v, FG, 22, alpha=b)
    filas = [("دو", ch("DFM:DU"), None), ("أغذية", ch("ADX:AGTHIA"), None), ("إمباور", ch("DFM:EMPOWER"), None),
             ("إي آند", ch("ADX:ETISALAT"), None), ("ديوا", ch("DFM:DEWA"), None)]
    T(f, 0.46, 0.70, "أمثلة على أسهم دفاعية · جلسة 11 ديسمبر", MUTED, 20)
    barras(f, [0.10, 0.16, 0.26, 0.50], filas, t)
    pie(f, "البيانات: TradingView (إغلاق 11 ديسمبر 2026). أمثلة توضيحية وليست ترشيحات.")
    return to_arr(f)


def s_m2(t):
    f = fig(W, H); cabecera(f, "الطريقة الثانية من أربع", "رفع السيولة إلى 15%-25% بأدوات محلية بالدرهم")
    ins = [("الودائع بالدرهم", "لدى البنوك المحلية"), ("صناديق سوق النقد", "سيولة يومية تقريبًا"),
           ("صكوك وسندات الخزينة الاتحادية", "مزاد أكتوبر 2026: عائد 4.95% للصكوك (2029) و5.05% للسندات (2031)")]
    for i, (k, v) in enumerate(ins):
        b = ease((t - i * 0.12) / 0.4); y = 0.66 - i * 0.15
        T(f, 0.94, y, k, GOLD, 26, "bold", alpha=b); T(f, 0.94, y - 0.05, v, FG, 22, alpha=b)
    # barra de la cartera: 75-85 % acciones, 15-25 % liquidez
    b = ease((t - 0.3) / 0.5); x0, x1, y = 0.06, 0.46, 0.42
    T(f, 0.46, 0.62, "مثال توضيحي لتوزيع المحفظة", MUTED, 20, alpha=b)
    f.patches.append(plt.Rectangle((x0, y), (x1 - x0) * 0.80 * b, 0.09, transform=f.transFigure, color=DIM, figure=f))
    f.patches.append(plt.Rectangle((x0 + (x1 - x0) * 0.75, y), (x1 - x0) * 0.25 * b, 0.09, transform=f.transFigure, color=TEAL, alpha=0.85, figure=f))
    T(f, x0 + (x1 - x0) * 0.72, y + 0.03, "أسهم 75%-85%", FG, 22, "bold", alpha=b)
    T(f, x1 - 0.005, y + 0.03, "سيولة", BG, 20, "bold", alpha=b)
    T(f, x1, y - 0.06, "15%-25%", TEAL, 26, "bold", alpha=b)
    T(f, 0.46, 0.25, "السيولة = قدرة على الشراء بعد الهبوط", BLUE, 26, "bold", alpha=ease((t - 0.5) / 0.4))
    pie(f, "المصادر: وزارة المالية الإماراتية عبر Khaleej Times (مزاد أكتوبر 2026). العوائد تتغير في كل مزاد.")
    return to_arr(f)


def s_m3(t):
    f = fig(W, H); cabecera(f, "الطريقة الثالثة من أربع", "في الإمارات التحوط من النفط لا من الدولار")
    pts = [("لماذا ليس الدولار؟", "الدرهم مربوط بالدولار عند 3.6725 منذ 1997"), ("المتغير الحقيقي", "أسعار النفط والغاز"),
           ("الفكرة", "موازنة أسهم الطاقة بقطاعات غير نفطية أو بالذهب")]
    for i, (k, v) in enumerate(pts):
        b = ease((t - i * 0.12) / 0.4); y = 0.66 - i * 0.15
        T(f, 0.94, y, k, GOLD, 26, "bold", alpha=b); T(f, 0.94, y - 0.05, v, FG, 22, alpha=b)
    filas = [("برنت (الخميس)", ch("ICEEUR:BRN1!"), NEG), ("الذهب (الخميس)", ch("TVC:GOLD"), GOLD), ("أدنوك للإمداد", ch("ADX:ADNOCLS"), None),
             ("أدنوك للغاز", ch("ADX:ADNOCGAS"), None), ("إعمار العقارية", ch("DFM:EMAAR"), None)]
    T(f, 0.46, 0.70, "النفط والذهب وأسهم مختارة", MUTED, 20)
    barras(f, [0.12, 0.16, 0.24, 0.50], filas, t)
    pie(f, f"البيانات: TradingView (برنت {num(cl('ICEEUR:BRN1!'))} دولار والذهب {num(cl('TVC:GOLD'), 0)} دولار يوم 10 ديسمبر؛ الأسهم 11 ديسمبر 2026).")
    return to_arr(f)


def s_m4(t):
    f = fig(W, H); cabecera(f, "الطريقة الرابعة من أربع", "وقف الخسارة والمشتقات")
    pts = [("أمر وقف الخسارة", "تحديد سعر الخروج مسبقًا قبل أن يقرر الذعر عنك"),
           ("العقود الآجلة على الأسهم", "متاحة على بعض الأسهم في سوقي أبوظبي ودبي"),
           ("صناديق المؤشرات العكسية", "في الأسواق الخارجية، تربح عند هبوط المؤشر"),
           ("تنبيه", "أدوات معقدة وعالية المخاطر ولا تناسب كل المستثمرين")]
    for i, (k, v) in enumerate(pts):
        b = ease((t - i * 0.12) / 0.4); y = 0.68 - i * 0.14
        T(f, 0.94, y, k, NEG if k == "تنبيه" else GOLD, 26, "bold", alpha=b); T(f, 0.94, y - 0.05, v, FG, 22, alpha=b)
    # esquema de stop-loss (ilustrativo)
    b = ease((t - 0.3) / 0.5); ax = f.add_axes([0.10, 0.18, 0.34, 0.46]); clean(ax)
    x = np.linspace(0, 1, 80); p = 100 + 6 * np.sin(x * 6) - 40 * np.clip(x - 0.55, 0, 1) ** 1.3
    k = int(np.argmax(p < 92)); n = max(2, int(len(x) * b))
    ax.plot(x[:min(n, k + 1)], p[:min(n, k + 1)], color=FG, lw=3)
    if n > k: ax.plot(x[k:n], p[k:n], color=DIM, lw=2, ls="--"); ax.plot([x[k]], [p[k]], "o", color=NEG, ms=12)
    ax.axhline(92, color=NEG, ls="--", lw=2); ax.axhline(100, color=MUTED, ls=":", lw=1.5)
    ax.text(0.99, 90.2, ar("مستوى وقف الخسارة: خروج تلقائي"), color=NEG, fontsize=18, weight="bold", ha="right", va="top")
    ax.text(0.99, 100.8, ar("سعر الشراء"), color=MUTED, fontsize=17, ha="right")
    ax.set_xlim(0, 1); ax.set_ylim(80, 110); ax.set_xticks([]); ax.set_yticks([])
    T(f, 0.42, 0.68, "مثال توضيحي", MUTED, 18)
    pie(f, "المصادر: سوق دبي المالي (dfm.ae) وسوق أبوظبي للأوراق المالية (العقود الآجلة على الأسهم).")
    return to_arr(f)


def s_error(t):
    f = fig(W, H); cabecera(f, "الخطأ القاتل", "البيع الكامل في ذروة الذعر")
    ax = f.add_axes([0.08, 0.22, 0.50, 0.44]); clean(ax)
    n = max(2, int(len(DC) * ease(t / 0.8))); x = np.arange(len(DC))
    ax.plot(x[:n], DC[:n], color=GOLD, lw=2.6); ax.fill_between(x[:n], DC[:n], DC.min() * 0.97, color=GOLD, alpha=0.08)
    ax.set_xlim(0, len(DC) - 1); ax.set_ylim(DC.min() * 0.97, DC.max() * 1.03)
    ax.set_yticks([]); ax.set_xticks([]); b = ease((t - 0.75) / 0.25)
    for i, txt, c_, va in ((i_pk, f"قمة {DD[i_pk].day} فبراير\n{num(DC[i_pk])}", FG, "bottom"),
                           (i_min, f"قاع {DD[i_min].day} مارس\n{num(DC[i_min])}", NEG, "top"),
                           (len(DC) - 1, f"اليوم\n{num(DC[-1])}", TEAL, "top")):
        ax.plot([i], [DC[i]], "o", color=c_, ms=10, alpha=b)
        hoy = i == len(DC) - 1
        ax.text(i - (6 if hoy else 0), DC[i] - (0 if hoy else (-40 if va == "bottom" else 40)), ar(txt), color=c_, fontsize=17, weight="bold",
                ha="right" if hoy else "center", va="center" if hoy else va, alpha=b)
    T(f, 0.58, 0.755, "مؤشر سوق دبي المالي العام · إغلاقات 2026", MUTED, 19)
    b2 = ease((t - 0.3) / 0.4)
    T(f, 0.94, 0.66, "الهبوط من القمة إلى القاع", MUTED, 22, alpha=b2); T(f, 0.94, 0.60, pct(CAIDA, 1), NEG, 46, "bold", alpha=b2)
    T(f, 0.94, 0.51, "الارتداد من القاع حتى اليوم", MUTED, 22, alpha=b2); T(f, 0.94, 0.45, pct(REBOTE, 1), TEAL, 46, "bold", alpha=b2)
    b3 = ease((t - 0.55) / 0.4)
    caja(f, 0.62, 0.13, 0.32, 0.22, BLUE, b3)
    T(f, 0.925, 0.30, "سؤال للتعليقات", BLUE, 22, "bold", alpha=b3)
    T(f, 0.925, 0.155, "ما نسبة السيولة في محفظتك اليوم؟\nوأي سهم تراه الأكثر صمودًا؟", FG, 23, "bold", alpha=b3, linespacing=1.4)
    pie(f, "البيانات: TradingView، إغلاقات يومية 2026 (محسوب). الأداء السابق لا يضمن النتائج المستقبلية.")
    return to_arr(f)


def s_fin(t):
    f = fig(W, H); a = ease(t / 0.5)
    T(f, 0.94, 0.80, "أسهم الإمارات · AI Stocks UAE", FG, 50, "bold", alpha=a)
    T(f, 0.94, 0.70, _CTA_SUB[1], GOLD, 30, "bold", alpha=a)
    f.text(0.94, 0.625, CANAL.replace("https://www.", ""), color=BLUE, fontsize=27, ha="right", weight="bold", alpha=a)
    T(f, 0.94, 0.53, "عن الأسهم الأمريكية بالعربية: قناة نبض وول ستريت", MUTED, 24, alpha=a)
    f.text(0.94, 0.475, "youtube.com/@NabdWallStreet", color=BLUE, fontsize=23, ha="right", alpha=a)
    aviso = ("إخلاء مسؤولية: هذا المحتوى تعليمي وإعلامي فقط، ولا يُعد توصية استثمارية أو دعوة لشراء أو بيع أي ورقة مالية أو استشارة مالية شخصية، "
             "ولا يراعي وضعك أو أهدافك أو مدى تحملك للمخاطر. استشر جهة مرخصة من هيئة الأوراق المالية والسلع قبل أي قرار استثماري. "
             "الأسهم المذكورة أمثلة توضيحية وليست ترشيحات. المشتقات والصناديق العكسية أدوات عالية المخاطر. "
             "الاستثمار في الأسهم ينطوي على مخاطر قد تصل إلى خسارة رأس المال، والأداء السابق لا يضمن النتائج المستقبلية. "
             "النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي ومراجعة مع المصادر المذكورة.")
    T(f, 0.94, 0.07, "\n".join(textwrap.wrap(aviso, 125)), MUTED, 17, linespacing=1.3, alpha=a)
    return with_logo(to_arr(f), LGB, x=110, y=90)


from comun import _CTA_SUB
G["voz"]["s_fin"] = _CTA_SUB[0]
SEQ = [s_gancho, s_contagio, s_m1, s_m2, s_m3, s_m4, s_error, s_fin]; BIG = {s_gancho, s_fin}
def frame(fn, t):
    arr = fn(t); return arr if fn in BIG else with_logo(arr, LGS, x=60, y=48)


if __name__ == "__main__":
    os.makedirs(AUD, exist_ok=True)
    if PREVIEW:
        for fn in SEQ: Image.fromarray(frame(fn, 1.0)).save(os.path.join(AUD, "prev_" + fn.__name__ + ".png"))
        sys.exit()
    clips = [voz(G["voz"][fn.__name__], os.path.join(AUD, fn.__name__ + ".wav")) for fn in SEQ]; sr = clips[0][1]
    LEAD, TAIL = 0.12, 0.45
    durs = [LEAD + len(a) / sr + TAIL for a, _ in clips]; durs[0] += 0.4; durs[-1] += 2.5
    print("duración prevista", round(sum(durs), 1), [round(d, 1) for d in durs])
    if sum(durs) > MAX_SEG: sys.exit(f"Video demasiado largo: {sum(durs):.1f} s (máx. {MAX_SEG}). Acorta la locución.")
    leads = [LEAD + (0.4 if j == 0 else 0) for j in range(len(SEQ))]
    times, t0 = render([lambda t, fn=fn: frame(fn, t) for fn in SEQ], durs, ([a for a, _ in clips], leads), sr, W, H, FPS, OUT,
                       os.path.join(AUD, "video-silent.mp4"), os.path.join(AUD, "full.wav"))
    json.dump([(fn.__name__, tt) for fn, tt in zip(SEQ, times)], open(os.path.join(DIR, "times.json"), "w")); print("listo", round(t0, 1), "s", OUT)
