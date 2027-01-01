# Vídeo especial de Año Nuevo 2027 de @AIStocksUAE (pedido de Daniel, 1-ene-2027): saludo, balance de 2026 y qué se espera de la bolsa de EAU en 2027.
# Reutiliza la voz Piper, el logo, los colores y el render del diario (eau/diario/comun.py), y la foto libre de eau/fotos/.
# Uso: AUD=<scratch> python3 make_anionuevo.py <carpeta> [preview]
#   <carpeta> tiene mercado.json (datos/mercado-2026-12-31.json de la rama datos-diario-eau) y guion.json (locución).
#   Escribe <carpeta>/video-anio-nuevo-2027-UAE.mp4 y times.json.
import os, sys, json, datetime as dt, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "diario"))
from comun import *
from comun import _CTA_SUB
from matplotlib.patches import FancyBboxPatch

DIR = os.path.abspath(sys.argv[1]); PREVIEW = len(sys.argv) > 2 and sys.argv[2] == "preview"
W, H, FPS = 1920, 1080, 30
AUD = os.environ.get("AUD", "aud")
M = json.load(open(f"{DIR}/mercado.json")); G = json.load(open(f"{DIR}/guion.json"))
OUT = f"{DIR}/video-anio-nuevo-2027-UAE.mp4"
TV, AC = M["tv"], M["acciones"]
q = lambda k: TV.get(k) or AC.get(k)
ytd = lambda k: q(k)["Perf.YTD"]
LG = load_logo(130); LGS = load_logo(95); LGB = load_logo(230)
AVISO = "محتوى تعليمي وليس توصية استثمارية"
MAX_SEG = 300  # regla del canal: vídeo largo máx. 5 min


def serie(k):
    V = M[k]["velas"]; d = [dt.datetime.fromtimestamp(v["t"], dt.timezone.utc).date() for v in V]
    base = [v["c"] for v, x in zip(V, d) if x.year == 2025][-1]
    Y = [(x, v["c"]) for v, x in zip(V, d) if x.year == 2026]
    return base, [x for x, _ in Y], np.array([c for _, c in Y])


DB, DD, DC = serie("dfm_diario"); AB, AD, ACl = serie("adx_diario")
assert DD[-1] == dt.date(2026, 12, 31) and AD[-1] == dt.date(2026, 12, 31), "faltan datos del 31-dic-2026"
i_min = int(np.argmin(DC)); i_pk = int(np.argmax(DC[:i_min + 1])); i_max = int(np.argmax(DC))
CAIDA = (DC[i_min] / DC[i_pk] - 1) * 100; REBOTE = (DC[-1] / DC[i_min] - 1) * 100
Y_DFM = (DC[-1] / DB - 1) * 100; Y_ADX = (ACl[-1] / AB - 1) * 100
assert abs(Y_DFM - ytd("DFM:DFMGI")) < 0.05 and abs(Y_ADX - ytd("ADX:FADGI")) < 0.05
assert 21 < -CAIDA < 23 and REBOTE > 30 and DD[i_max] == dt.date(2026, 12, 14) and DD[i_min] == dt.date(2026, 3, 16), "revisa el guion"

GAN = [("إي آند", "ADX:ETISALAT"), ("الإمارات دبي الوطني", "DFM:EMIRATESNBD"), ("أبوظبي التجاري", "ADX:ADCB"), ("بنك أبوظبي الأول", "ADX:FAB"),
       ("بنك دبي الإسلامي", "DFM:DIB")]
PER = [("تو بوينت زيرو", "ADX:2POINTZERO"), ("ألفا ظبي", "ADX:ALPHADHABI"), ("العالمية القابضة", "ADX:IHC")]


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


RNG = np.random.default_rng(2027); EST = RNG.random((70, 3))  # "estrellas" doradas fijas del fondo del saludo


def s_gancho(t):
    f = fig(W, H); a = ease(t / 0.5)
    f.patches.append(plt.Rectangle((0, 0), 1, 1, transform=f.transFigure, color=BG, figure=f))
    for x, y, s in EST:
        if y > 0.55: f.patches.append(plt.Circle((0.04 + x * 0.92, y), 0.0012 + s * 0.0025, transform=f.transFigure, color=GOLD,
                                                 alpha=a * (0.25 + 0.5 * s), figure=f))
    f.text(0.5, 0.70, "2027", color=GOLD, fontsize=150, weight="bold", ha="center", va="center", alpha=a)
    T(f, 0.5, 0.52, "كل عام وأنتم بخير · سنة سعيدة", FG, 48, "bold", ha="center", va="center", alpha=a)
    # Conclusión primero: los dos índices en 2026
    for i, (nom, v, c, nota) in enumerate([("مؤشر سوق دبي المالي العام", Y_DFM, TEAL, f"إغلاق {num(DC[-1])}"),
                                           ("فوتسي سوق أبوظبي العام", Y_ADX, TEAL, f"إغلاق {num(ACl[-1])}")]):
        b = ease((t - 0.25 - i * 0.12) / 0.4); x0 = 0.52 - i * 0.46
        caja(f, x0, 0.19, 0.42, 0.22, c, b)
        T(f, x0 + 0.40, 0.355, nom + " · 2026", MUTED, 22, "bold", alpha=b)
        f.text(x0 + 0.40, 0.235, pct(v, 1), color=c, fontsize=60, weight="bold", ha="right", alpha=b)
        T(f, x0 + 0.02, 0.245, nota, FG, 22, ha="left", alpha=b)
    T(f, 0.5, 0.11, "ماذا ينتظر أسهم الإمارات في 2027؟ تفاؤل حذر", BLUE, 32, "bold", ha="center", alpha=ease((t - 0.55) / 0.4))
    pie(f, "البيانات: TradingView (إغلاق 31 ديسمبر 2026، محسوب من إغلاق 2025).")
    return with_logo(to_arr(f), LG, x=60, y=40)


def s_hasad(t):
    f = fig(W, H); cabecera(f, "حصاد 2026", f"صعود دبي {Y_DFM:.1f}% وأبوظبي {Y_ADX:.1f}%: سنة الارتداد بعد الصدمة")
    ax = f.add_axes([0.07, 0.15, 0.56, 0.58]); clean(ax)
    x = np.arange(len(DC)); xa = np.arange(len(ACl))
    rd, ra = DC / DB * 100, ACl / AB * 100; n = max(2, int(len(x) * ease(t / 0.8)))
    ax.plot(x[:n], rd[:n], color=GOLD, lw=2.8); ax.plot(xa[:min(n, len(xa))], ra[:min(n, len(xa))], color=BLUE, lw=2.4)
    ax.axhline(100, color=DIM, lw=1.2, ls=":")
    lo, hi = min(rd.min(), ra.min()) * 0.97, max(rd.max(), ra.max()) * 1.03
    ax.set_xlim(0, len(x) - 1 + 14); ax.set_ylim(lo, hi); ax.set_xticks([]); ax.set_yticks([])
    b = ease((t - 0.75) / 0.25)
    ax.text(len(x) + 1, rd[-1], ar("دبي"), color=GOLD, fontsize=20, weight="bold", va="center", ha="left", alpha=b)
    ax.text(len(xa) + 1, ra[-1], ar("أبوظبي"), color=BLUE, fontsize=20, weight="bold", va="center", ha="left", alpha=b)
    for i, txt, c_, dy in ((i_pk, f"قمة {DD[i_pk].day} فبراير", FG, 3.2), (i_min, f"قاع {DD[i_min].day} مارس\nصدمة الحرب", NEG, -4.5),
                           (i_max, f"أعلى إغلاق\n{DD[i_max].day} ديسمبر", TEAL, 0)):
        ax.plot([i], [rd[i]], "o", color=c_, ms=9, alpha=b)
        ax.text(i - (5 if dy == 0 else 0), rd[i] + dy, ar(txt), color=c_, fontsize=16, weight="bold", ha="right" if dy == 0 else "center", va="center", alpha=b)
    T(f, 0.62, 0.755, "الأداء منذ بداية 2026 (100 = إغلاق 2025)", MUTED, 18)
    st = [("من القمة إلى القاع (دبي)", pct(CAIDA, 1), NEG), ("الارتداد من القاع (دبي)", pct(REBOTE, 1), TEAL),
          ("إغلاق دبي 31 ديسمبر", num(DC[-1]), GOLD), ("إغلاق أبوظبي 31 ديسمبر", num(ACl[-1]), BLUE)]
    for i, (k, v, c_) in enumerate(st):
        b2 = ease((t - 0.2 - i * 0.12) / 0.4); y = 0.66 - i * 0.135
        T(f, 0.94, y, k, MUTED, 22, alpha=b2); f.text(0.94, y - 0.065, v, color=c_, fontsize=40, weight="bold", ha="right", alpha=b2)
    pie(f, "البيانات: TradingView، إغلاقات يومية 2026 (محسوب). الأداء السابق لا يضمن النتائج المستقبلية.")
    return to_arr(f)


FOTO = "ADX:ETISALAT"; FX, FY, FW, FH = round(0.645 * W), round((1 - 0.70) * H), round(0.295 * W), round(0.36 * H)


def s_ashum(t):
    f = fig(W, H); cabecera(f, "الشركات الكبرى في 2026", "البنوك والاتصالات في الصدارة")
    filas = [(n, ytd(k)) for n, k in GAN] + [(n, ytd(k)) for n, k in PER]
    ax = f.add_axes([0.07, 0.13, 0.42, 0.62]); clean(ax); e = ease(t)
    y = np.arange(len(filas))[::-1]; v = [x[1] for x in filas]; lim = max(abs(x) for x in v) * 1.45
    ax.barh(y, [x * e for x in v], color=[TEAL if x >= 0 else NEG for x in v], height=0.62)
    ax.set_yticks(y, [ar(n) for n, _ in filas]); ax.tick_params(colors=FG, labelsize=20); ax.set_xticks([])
    ax.yaxis.tick_right(); ax.tick_params(axis="y", pad=14); ax.axvline(0, color=DIM, lw=1.5); ax.set_xlim(-lim, lim)
    if t >= 0.6:
        for yy, x in zip(y, v):
            ax.text(x * e + (lim * 0.03 if x >= 0 else -lim * 0.03), yy, pct(x, 1), va="center", ha="left" if x >= 0 else "right",
                    color=FG, fontsize=19, weight="bold")
    T(f, 0.50, 0.77, "أداء 2026 · أكبر الشركات قيمة", MUTED, 19)
    b = ease((t - 0.2) / 0.4); hay = FOTOS.foto(FOTO, FW, FH) is not None
    if hay: f.text(0.94, 0.315, FOTOS.credito(FOTO), color=MUTED, fontsize=15, ha="right", alpha=b)
    T(f, 0.94, 0.25, f"إي آند صعد {ytd(FOTO):.1f}% في 2026", GOLD, 30, "bold", alpha=b)
    T(f, 0.94, 0.19, "أفضل أداء بين أكبر عشر شركات قيمة", FG, 21, alpha=b)
    pie(f, "البيانات: TradingView (الأداء منذ بداية العام حتى 31 ديسمبر 2026). أمثلة توضيحية وليست ترشيحات.")
    arr = to_arr(f)
    if hay: FOTOS.pegar(arr, FOTO, FX, FY, FW, FH, radio=18, alpha=b)
    return arr


def lista(f, t, items, y0=0.66, dy=0.165, fs2=21):
    for i, (k, v, c_, fuente) in enumerate(items):
        b = ease((t - 0.1 - i * 0.14) / 0.35); y = y0 - i * dy
        f.patches.append(plt.Rectangle((0.945, y - 0.1), 0.006, 0.135, transform=f.transFigure, color=c_, alpha=b, figure=f))
        T(f, 0.93, y, k, c_, 27, "bold", alpha=b); T(f, 0.93, y - 0.05, v, FG, fs2, alpha=b)
        if fuente: T(f, 0.93, y - 0.095, "المصدر: " + fuente, MUTED, 15, alpha=b)


def s_dafaa(t):
    f = fig(W, H); cabecera(f, "2027 · ما الذي يدعم السوق؟", "ثلاثة عوامل داعمة")
    lista(f, t, [("1 · الاقتصاد: نمو متوقع 7.3% في 2027", "بعد 0.2% فقط في 2026، والاقتصاد غير النفطي 5.4% (توقع صندوق النقد الدولي)",
                  TEAL, "صندوق النقد الدولي، مشاورات المادة الرابعة، نوفمبر 2026"),
                 ("2 · التقييمات والتدفقات الأجنبية", "جي بي مورغان ومورغان ستانلي رفعا نظرتهما إلى «زيادة الوزن» · مكرر الربحية المتوقع 9.4 مرة، أقل 7.9% من متوسط 10 سنوات",
                  GOLD, "J.P. Morgan وMorgan Stanley (نوفمبر 2026) عبر Zawya وKhaleej Times"),
                 ("3 · عودة الطروحات العامة", "المصرفيون يتوقعون الاكتتابات من الربع الثاني 2027 · طرح واحد فقط في 2026 (ديب القابضة في سوق دبي)",
                  BLUE, "The National وEnterprise، ديسمبر 2026")], y0=0.67, dy=0.19)
    pie(f, "التوقعات قد لا تتحقق. آراء المؤسسات المذكورة وليست آراءنا ولا توصيات.")
    return to_arr(f)


def s_riyah(t):
    f = fig(W, H); cabecera(f, "2027 · ما الذي يهدد السوق؟", "أربعة مخاطر")
    lista(f, t, [("1 · الفائدة", "الفيدرالي رفع إلى 4.00%-4.25% في 9 ديسمبر، ووسيط توقعاته 4.6% نهاية 2027 · الدرهم مربوط بالدولار (3.6725)",
                  NEG, "الاحتياطي الفيدرالي، ديسمبر 2026"),
                 ("2 · النفط", f"استطلاع رويترز: متوسط برنت 82.33 دولارًا في 2027 · الإغلاق اليوم {num(q('ICEEUR:BRN1!')['close'])} دولار",
                  GOLD, "رويترز (31 ديسمبر 2026)؛ TradingView"),
                 ("3 · معروض العقار", "نحو 525 ألف وحدة سكنية جديدة بين 2027 و2030 مع تأخر متوقع في التسليم (تقدير محللين)",
                  BLUE, "تقديرات محللين في الصحافة الإماراتية، ديسمبر 2026"),
                 ("4 · الجغرافيا السياسية والتشبع الشرائي", "تقلبات النفط والتوترات الإقليمية، وتحذير فني من اقتراب التشبع الشرائي",
                  MUTED, "Khaleej Times وGulf News، ديسمبر 2026")], y0=0.70, dy=0.158, fs2=20)
    pie(f, "الفائدة الأعلى تدعم هوامش البنوك عادة وتضغط على العقار والتقييمات. محتوى تعليمي.")
    return to_arr(f)


def s_muraqaba(t):
    f = fig(W, H); cabecera(f, "ماذا نراقب في 2027؟", "أربعة مواعيد وخمسة قطاعات")
    citas = [("يناير - فبراير", "نتائج الربع الرابع 2026"), ("17 مارس", "قرار الفيدرالي وتوقعاته الجديدة"),
             ("الربع الثاني", "نافذة الطروحات العامة"), ("طوال العام", "سعر النفط")]
    for i, (k, v) in enumerate(citas):
        b = ease((t - i * 0.12) / 0.35); y = 0.66 - i * 0.12
        T(f, 0.94, y, k, GOLD, 25, "bold", alpha=b); T(f, 0.75, y, v, FG, 23, alpha=b)
    sec = ["البنوك", "المرافق", "الاتصالات", "البنية التحتية للطاقة", "التكنولوجيا"]
    T(f, 0.44, 0.70, "القطاعات الأكثر ذكرًا لدى المحللين", MUTED, 20)
    for i, s in enumerate(sec):
        b = ease((t - 0.3 - i * 0.08) / 0.35); y = 0.61 - i * 0.085
        caja(f, 0.16, y - 0.025, 0.28, 0.065, TEAL, b); T(f, 0.43, y - 0.002, s, FG, 22, "bold", alpha=b, va="center")
    b3 = ease((t - 0.6) / 0.4)
    caja(f, 0.54, 0.11, 0.40, 0.13, BLUE, b3)
    T(f, 0.925, 0.195, "سؤال للتعليقات", BLUE, 21, "bold", alpha=b3)
    T(f, 0.925, 0.135, "أي قطاع تتوقع أن يقود أسهم الإمارات في 2027؟", FG, 24, "bold", alpha=b3)
    pie(f, "المصادر: الاحتياطي الفيدرالي (مواعيد 2027)؛ Khaleej Times وGulf News (قطاعات يذكرها المحللون). ليست ترشيحات.")
    return to_arr(f)


def s_fin(t):
    f = fig(W, H); a = ease(t / 0.5)
    T(f, 0.94, 0.82, "كل عام وأنتم بخير · 2027", GOLD, 44, "bold", alpha=a)
    T(f, 0.94, 0.73, "أسهم الإمارات · AI Stocks UAE", FG, 46, "bold", alpha=a)
    T(f, 0.94, 0.64, _CTA_SUB[1], GOLD, 28, "bold", alpha=a)
    f.text(0.94, 0.575, CANAL.replace("https://www.", ""), color=BLUE, fontsize=27, ha="right", weight="bold", alpha=a)
    T(f, 0.94, 0.49, "عن الأسهم الأمريكية بالعربية: قناة نبض وول ستريت", MUTED, 24, alpha=a)
    f.text(0.94, 0.435, "youtube.com/@NabdWallStreet", color=BLUE, fontsize=23, ha="right", alpha=a)
    aviso = ("إخلاء مسؤولية: هذا المحتوى تعليمي وإعلامي فقط، ولا يُعد توصية استثمارية أو دعوة لشراء أو بيع أي ورقة مالية أو استشارة مالية شخصية، "
             "ولا يراعي وضعك أو أهدافك أو مدى تحملك للمخاطر. استشر جهة مرخصة من هيئة الأوراق المالية والسلع قبل أي قرار استثماري. "
             "التوقعات المذكورة لمؤسسات ومحللين وقد لا تتحقق، والأسهم المذكورة أمثلة توضيحية وليست ترشيحات. لا نملك مراكز في الأسهم المذكورة. "
             "الاستثمار في الأسهم ينطوي على مخاطر قد تصل إلى خسارة رأس المال، والأداء السابق لا يضمن النتائج المستقبلية. "
             "النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي ومراجعة مع المصادر المذكورة.")
    T(f, 0.94, 0.07, "\n".join(textwrap.wrap(aviso, 125)), MUTED, 17, linespacing=1.3, alpha=a)
    return with_logo(to_arr(f), LGB, x=110, y=90)


G["voz"]["s_fin"] = "كل عام وأنتم بخير، ونلقاكم في أول جلسة من العام الجديد. " + _CTA_SUB[0]
SEQ = [s_gancho, s_hasad, s_ashum, s_dafaa, s_riyah, s_muraqaba, s_fin]; BIG = {s_gancho, s_fin}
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
