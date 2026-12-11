# Título, descripción, posts y miniatura del video exprés (caída de Wall Street) de @AIStocksUAE.
# Uso: python3 gen_meta_expres.py <carpeta>   (lee mercado.json y times.json). Todo archivo entregado termina en -UAE.
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "diario"))
from comun import *
D = os.path.abspath(sys.argv[1]); M = json.load(open(f"{D}/mercado.json")); TM = dict(json.load(open(f"{D}/times.json")))
F = "2026-12-11"; TV, AC = M["tv"], M["acciones"]
c = lambda k: (TV.get(k) or AC.get(k))
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
NABD = "https://www.youtube.com/@NabdWallStreet"
titulo = "هبوط وول ستريت 3%: لماذا صمد سوق دبي عند أعلى إغلاق في 2026؟ و4 طرق لحماية محفظتك"
resumen = (f"الخلاصة: هبطت وول ستريت يوم الخميس 10 ديسمبر 2026 (داو جونز {pct(c('DJ:DJI')['change'])}، إس آند بي 500 {pct(c('SP:SPX')['change'])}، "
           f"ناسداك 100 {pct(c('NASDAQ:NDX')['change'])}) بعد تضخم سنوي 3.7% في أمريكا ورفع الفيدرالي الفائدة إلى 4.00%-4.25% مع توقع رفعتين في 2027 "
           f"وشكوك في تمويل مشاريع الذكاء الاصطناعي. لكن مؤشر سوق دبي المالي العام صعد يوم الجمعة 11 ديسمبر إلى {num(c('DFM:DFMGI')['close'])} نقطة "
           f"({pct(c('DFM:DFMGI')['change'])})، أعلى إغلاق في 2026، وتراجع فوتسي سوق أبوظبي العام إلى {num(c('ADX:FADGI')['close'])} ({pct(c('ADX:FADGI')['change'])}). "
           f"في هذا الفيديو التعليمي: قنوات انتقال الهبوط إلى الإمارات، وأربع طرق لحماية المحفظة، والخطأ الذي يجب تجنبه.")
cap = [("s_gancho", "الخلاصة: وول ستريت تهبط ودبي عند قمة 2026"), ("s_contagio", "ثلاث قنوات للعدوى: الفائدة والعملة والنفط"),
       ("s_m1", "الطريقة 1: القطاعات الدفاعية"), ("s_m2", "الطريقة 2: السيولة 15%-25% بالدرهم"),
       ("s_m3", "الطريقة 3: التحوط من النفط لا من الدولار"), ("s_m4", "الطريقة 4: وقف الخسارة والمشتقات"),
       ("s_error", "الخطأ القاتل: البيع في ذروة الذعر"), ("s_fin", "اشترك")]
caps = "\n".join(f"{mmss(TM[k])} {t}" for k, t in cap)
claves = [
    f"وول ستريت (الخميس 10 ديسمبر): داو جونز {num(c('DJ:DJI')['close'])} ({pct(c('DJ:DJI')['change'])})، إس آند بي 500 {num(c('SP:SPX')['close'])} ({pct(c('SP:SPX')['change'])})، ناسداك 100 ({pct(c('NASDAQ:NDX')['change'])}).",
    "الأسباب: تضخم سنوي 3.7% في الولايات المتحدة، ورفع الاحتياطي الفيدرالي الفائدة ربع نقطة إلى 4.00%-4.25% يوم 9 ديسمبر مع توقع رفعتين في 2027، وشكوك في تمويل مشاريع مراكز بيانات الذكاء الاصطناعي (CNN، CNBC).",
    f"الإمارات (الجمعة 11 ديسمبر): دبي {num(c('DFM:DFMGI')['close'])} ({pct(c('DFM:DFMGI')['change'])})، أعلى إغلاق في 2026؛ أبوظبي {num(c('ADX:FADGI')['close'])} ({pct(c('ADX:FADGI')['change'])}). الدرهم مربوط بالدولار عند 3.6725.",
    f"النفط والذهب (الخميس): برنت {num(c('ICEEUR:BRN1!')['close'])} دولار ({pct(c('ICEEUR:BRN1!')['change'])})، الذهب ({pct(c('TVC:GOLD')['change'])}). أدنوك للغاز ({pct(c('ADX:ADNOCGAS')['change'])})، أدنوك للإمداد ({pct(c('ADX:ADNOCLS')['change'])}).",
    "صكوك وسندات الخزينة الاتحادية بالدرهم، مزاد أكتوبر 2026: عائد 4.95% للصكوك (2029) و5.05% للسندات (2031) (وزارة المالية عبر Khaleej Times).",
    "مؤشر دبي في 2026: هبط 21.9% من قمة 9 فبراير (6,774.38) إلى قاع 16 مارس (5,288.70)، ثم ارتد 30.1% حتى اليوم (محسوب من إغلاقات TradingView).",
]
fuentes = "TradingView (الأسعار)؛ CNN وCNBC (التضخم وقرار الفيدرالي)؛ وزارة المالية الإماراتية عبر Khaleej Times (مزاد الصكوك والسندات)؛ سوق دبي المالي وسوق أبوظبي للأوراق المالية (العقود الآجلة)؛ Trading Economics (سياسة المصرف المركزي)"
aviso = ("إخلاء مسؤولية: هذا الفيديو تعليمي وإعلامي فقط، ولا يُعد توصية استثمارية أو دعوة لشراء أو بيع أي ورقة مالية أو استشارة مالية شخصية، ولا يراعي وضعك أو أهدافك أو مدى تحملك للمخاطر. "
         "استشر جهة مرخصة من هيئة الأوراق المالية والسلع قبل أي قرار. الأسهم المذكورة أمثلة توضيحية وليست ترشيحات، ونسبة 15%-25% للسيولة مثال تعليمي وليست نصيحة شخصية. "
         "المشتقات وصناديق المؤشرات العكسية أدوات معقدة وعالية المخاطر. لا نملك مراكز في الأسهم المذكورة ولا نتلقى أي مقابل من الشركات. "
         "الاستثمار ينطوي على مخاطر قد تصل إلى خسارة رأس المال، والأداء السابق لا يضمن النتائج المستقبلية. النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي ومراجعة مع المصادر.")
hashtags = "#أسهم_الإمارات #سوق_دبي_المالي #سوق_أبوظبي #وول_ستريت #الفيدرالي #النفط #إدارة_المخاطر"
desc = f"{resumen}\n\n{cta(F)[2]}\n\n" + "\n\n".join("• " + x for x in claves) + \
       f"\n\n📌 للأسهم الأمريكية بالعربية تابع قناة نبض وول ستريت: {NABD}\n\nالفصول\n{caps}\n\nالمصادر: {fuentes}.\n\n❓ سؤال للتعليقات: ما نسبة السيولة في محفظتك اليوم، وأي سهم تراه الأكثر صمودًا؟\n\n{HERR_LINEA}\n\n{aviso}\n\n{hashtags}\n\nاشترك في القناة: {CANAL}"
assert len(titulo) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(titulo), len(desc))
tags = ["وول ستريت", "هبوط الأسهم الأمريكية", "الفيدرالي", "أسهم الإمارات", "سوق دبي المالي", "سوق أبوظبي", "مؤشر سوق دبي", "حماية المحفظة",
        "التحوط", "إدارة المخاطر", "النفط", "AI Stocks UAE"] + TAGS_BUSQUEDA
out = []
for t in tags:
    if t not in out and sum(len(x) + 3 for x in out) + len(t) + 3 <= 480: out.append(t)
json.dump({"title": titulo, "description": desc, "tags": out, "privacy": "public"}, open(f"{D}/meta-youtube-expres-{F}-UAE.json", "w"), ensure_ascii=False, indent=1)
canal = f"قناتنا على يوتيوب: {CANAL}"
x = (f"وول ستريت {pct(c('DJ:DJI')['change'], 1)} الخميس، لكن مؤشر دبي صعد إلى أعلى إغلاق في 2026 ({pct(c('DFM:DFMGI')['change'])}). "
     f"لماذا يصلنا الهبوط؟ و4 طرق لحماية المحفظة في فيديو تعليمي.\n\n▶️ {{youtube}}\n{canal}\n\nليس نصيحة استثمارية.")
import re
assert len(re.sub(r"https?://\S+|\{youtube\}", "x" * 23, x)) <= 280, len(re.sub(r"https?://\S+|\{youtube\}", "x" * 23, x))
open(f"{D}/post-x-expres-{F}-UAE.txt", "w").write(x)
open(f"{D}/post-threads-expres-{F}-UAE.txt", "w").write(x)
lk = ("هبوط وول ستريت وأسهم الإمارات | فيديو تعليمي\n\n" + "\n".join("• " + k for k in claves[:4]) +
      "\n\nالخلاصة: هبوط وول ستريت يصل إلى الإمارات عبر الفائدة والنفط وشهية المخاطرة، لكن مؤشر دبي صمد عند أعلى إغلاق في 2026. "
      "في الفيديو أربع طرق تعليمية لحماية المحفظة، وأخطر خطأ: البيع الكامل في ذروة الذعر.\n\n"
      f"فيديو من إعداد قناة AI Stocks UAE. محتوى تعليمي وليس توصية استثمارية.\n\n▶️ {{youtube}}\n{CANAL}")
open(f"{D}/post-linkedin-expres-{F}-UAE.txt", "w").write(lk)
corto = (f"وول ستريت تهبط نحو 3%… ومؤشر دبي عند أعلى إغلاق في 2026 ({pct(c('DFM:DFMGI')['change'])}).\n"
         "لماذا يصلنا الهبوط؟ وما الطرق الأربع لحماية المحفظة؟ الفيديو الكامل على قناتنا.\n"
         "سؤال: ما نسبة السيولة في محفظتك اليوم؟\n\n"
         f"محتوى تعليمي وليس توصية استثمارية.\n{CANAL}\n\n{hashtags}")
for red in ("instagram", "tiktok"): open(f"{D}/post-{red}-expres-{F}-UAE.txt", "w").write(corto)
tg = (f"⚡️ فيديو سريع: هبوط وول ستريت وأسهم الإمارات\n\n{resumen}\n\n▶️ {{youtube}}\n\n{HERR_LINEA}\n\nمحتوى تعليمي وليس توصية استثمارية.\n{CANAL}")
open(f"{D}/post-telegram-expres-{F}-UAE.txt", "w").write(tg)

# Miniatura 1280x720: cifra clave grande
f = fig(1280, 720)
f.patches.append(plt.Rectangle((0, 0.60), 1.0, 0.26, transform=f.transFigure, color=GOLD, figure=f))
f.text(0.95, 0.73, ar("وول ستريت تهبط 3%"), color=BG, fontsize=64, weight="bold", ha="right", va="center")
f.text(0.95, 0.45, ar("ودبي عند أعلى إغلاق في 2026"), color=FG, fontsize=50, weight="bold", ha="right", va="center")
f.text(0.95, 0.30, ar(f"مؤشر دبي {num(c('DFM:DFMGI')['close'])}"), color=TEAL, fontsize=40, weight="bold", ha="right", va="center")
f.text(0.95, 0.13, ar("4 طرق لحماية محفظتك"), color=BLUE, fontsize=42, weight="bold", ha="right", va="center")
f.text(0.04, 0.04, ar("محتوى تعليمي"), color=MUTED, fontsize=18, ha="left")
Image.fromarray(with_logo(to_arr(f), load_logo(150), x=40, y=420)).save(f"{D}/miniatura-expres-{F}-UAE.png")
print(titulo, len(desc))
