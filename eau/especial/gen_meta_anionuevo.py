# Título, descripción, posts y miniatura del vídeo y el Short de Año Nuevo 2027 de @AIStocksUAE.
# Uso: python3 gen_meta_anionuevo.py <carpeta>   (lee mercado.json y times.json). Todo archivo entregado termina en -UAE.
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "diario"))
from comun import *
D = os.path.abspath(sys.argv[1]); M = json.load(open(f"{D}/mercado.json")); TM = dict(json.load(open(f"{D}/times.json")))
TV, AC = M["tv"], M["acciones"]; q = lambda k: TV.get(k) or AC.get(k); y = lambda k: q(k)["Perf.YTD"]
SLUG = "anio-nuevo-2027"
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
NABD = "https://www.youtube.com/@NabdWallStreet"
dfm, adx = y("DFM:DFMGI"), y("ADX:FADGI")
titulo = f"أسهم الإمارات 2027: ماذا ينتظر السوق بعد صعود دبي {dfm:.1f}% في 2026؟ كل عام وأنتم بخير"
titulo_s = f"{dfm:.1f}% لسوق دبي في 2026… فماذا ينتظر أسهم الإمارات في 2027؟ #Shorts"
resumen = (f"كل عام وأنتم بخير! الخلاصة: أنهى مؤشر سوق دبي المالي العام 2026 عند {num(q('DFM:DFMGI')['close'])} نقطة (صعود {dfm:.1f}%)، "
           f"وفوتسي سوق أبوظبي العام عند {num(q('ADX:FADGI')['close'])} (صعود {adx:.1f}%)، والمحللون يدخلون 2027 بتفاؤل حذر: "
           "نمو اقتصادي متوقع 7.3% وتقييمات دون متوسطها، مقابل فائدة أعلى ونفط أرخص ومعروض عقاري كبير.")
cap = [("s_gancho", "الخلاصة: 2026 في رقمين"), ("s_hasad", "حصاد 2026: الصدمة ثم الارتداد"), ("s_ashum", "الشركات الكبرى: الرابحون والخاسرون"),
       ("s_dafaa", "2027: ثلاثة عوامل داعمة"), ("s_riyah", "2027: أربعة مخاطر"), ("s_muraqaba", "ماذا نراقب؟ مواعيد وقطاعات"), ("s_fin", "اشترك")]
caps = "\n".join(f"{mmss(TM[k])} {t}" for k, t in cap)
claves = [
    f"2026: دبي {num(q('DFM:DFMGI')['close'])} (صعود {dfm:.1f}%)، أبوظبي {num(q('ADX:FADGI')['close'])} (صعود {adx:.1f}%). هبط مؤشر دبي 21.9% من قمة 9 فبراير إلى قاع 16 مارس مع صدمة الحرب في المنطقة، ثم ارتد 31.4% وسجل أعلى إغلاق في العام يوم 14 ديسمبر (محسوب من إغلاقات TradingView).",
    f"الشركات الكبرى في 2026: إي آند {pct(y('ADX:ETISALAT'), 1)}، الإمارات دبي الوطني {pct(y('DFM:EMIRATESNBD'), 1)}، أبوظبي التجاري {pct(y('ADX:ADCB'), 1)}، بنك أبوظبي الأول {pct(y('ADX:FAB'), 1)}؛ العالمية القابضة {pct(y('ADX:IHC'), 1)}، ألفا ظبي {pct(y('ADX:ALPHADHABI'), 1)}.",
    "داعم 1: صندوق النقد الدولي يتوقع نمو اقتصاد الإمارات 7.3% في 2027 بعد 0.2% في 2026، والاقتصاد غير النفطي 5.4% (مشاورات المادة الرابعة، نوفمبر 2026).",
    "داعم 2: جي بي مورغان ومورغان ستانلي رفعا نظرتهما للأسهم الإماراتية إلى «زيادة الوزن» (نوفمبر 2026)، ومكرر الربحية المتوقع لمؤشر MSCI الإمارات 9.4 مرة، أقل 7.9% من متوسط 10 سنوات.",
    "داعم 3: المصرفيون يتوقعون عودة الطروحات العامة من الربع الثاني 2027، بعد طرح واحد فقط في 2026 (ديب القابضة في سوق دبي).",
    f"المخاطر: الفيدرالي رفع الفائدة إلى 4.00%-4.25% يوم 9 ديسمبر ووسيط توقعاته 4.6% نهاية 2027، والدرهم مربوط بالدولار؛ استطلاع رويترز (31 ديسمبر) يتوقع متوسط برنت 82.33 دولارًا في 2027 مقابل إغلاق {num(q('ICEEUR:BRN1!')['close'])} اليوم؛ معروض سكني كبير حتى 2030؛ توترات إقليمية وتحذير فني من التشبع الشرائي.",
]
fuentes = ("TradingView (الأسعار والأداء)؛ صندوق النقد الدولي (مشاورات المادة الرابعة، نوفمبر 2026)؛ J.P. Morgan وMorgan Stanley عبر Zawya وKhaleej Times؛ "
           "الاحتياطي الفيدرالي (قرار 9 ديسمبر 2026)؛ استطلاع رويترز للنفط (31 ديسمبر 2026)؛ The National وEnterprise (الطروحات)؛ Khaleej Times وGulf News (آراء المحللين)")
aviso = ("إخلاء مسؤولية: هذا الفيديو تعليمي وإعلامي فقط، ولا يُعد توصية استثمارية أو دعوة لشراء أو بيع أي ورقة مالية أو استشارة مالية شخصية، ولا يراعي وضعك أو أهدافك أو مدى تحملك للمخاطر. "
         "استشر جهة مرخصة من هيئة الأوراق المالية والسلع قبل أي قرار. التوقعات المذكورة لمؤسسات ومحللين وقد لا تتحقق، وليست آراءنا. الأسهم المذكورة أمثلة توضيحية وليست ترشيحات. "
         "لا نملك مراكز في الأسهم المذكورة ولا نتلقى أي مقابل من الشركات. الاستثمار ينطوي على مخاطر قد تصل إلى خسارة رأس المال، والأداء السابق لا يضمن النتائج المستقبلية. "
         "النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي ومراجعة مع المصادر.")
hashtags = "#أسهم_الإمارات #سوق_دبي_المالي #سوق_أبوظبي #عام_2027 #كل_عام_وأنتم_بخير #توقعات_2027"
FOT = FOTOS.creditos_desc(["ADX:ETISALAT"])
desc = (f"{resumen}\n\n{cta('2027-01-01')[2]}\n\n" + "\n\n".join("• " + x for x in claves) +
        f"\n\n📌 للأسهم الأمريكية بالعربية تابع قناة نبض وول ستريت: {NABD}\n\nالفصول\n{caps}\n\nالمصادر: {fuentes}.\n\n"
        f"❓ سؤال للتعليقات: أي قطاع تتوقع أن يقود أسهم الإمارات في 2027؟\n\n{HERR_LINEA}\n{FOT}\n\n{aviso}\n\n{hashtags}\n\nاشترك في القناة: {CANAL}")
assert len(titulo) <= 100 and len(titulo_s) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(titulo), len(titulo_s), len(desc))
tags0 = ["أسهم الإمارات 2027", "توقعات سوق دبي 2027", "توقعات سوق أبوظبي 2027", "حصاد 2026", "كل عام وأنتم بخير", "سوق دبي المالي",
         "سوق أبوظبي", "الاقتصاد الإماراتي", "صندوق النقد الدولي", "الفيدرالي", "النفط", "AI Stocks UAE"] + TAGS_BUSQUEDA
def etq(lst):
    out = []
    for t in lst:
        if t not in out and sum(len(x) + 3 for x in out) + len(t) + 3 <= 480: out.append(t)
    return out
json.dump({"title": titulo, "description": desc, "tags": etq(tags0), "privacy": "public"}, open(f"{D}/meta-youtube-{SLUG}-UAE.json", "w"), ensure_ascii=False, indent=1)
sd = (f"▶️ التحليل الكامل: ماذا ينتظر أسهم الإمارات في 2027؟ {{video:{SLUG}}}\n{resumen}\n{cta('2027-01-01')[2]}\n"
      f"المصادر: TradingView، صندوق النقد الدولي، J.P. Morgan وMorgan Stanley، الاحتياطي الفيدرالي، رويترز. محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. "
      f"التوقعات لمؤسسات ومحللين وقد لا تتحقق. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n{HERR_LINEA}\nاشترك في القناة: {CANAL}\n#Shorts #أسهم_الإمارات #سوق_دبي_المالي #سوق_أبوظبي #عام_2027")
assert len(sd) < 5000 and "<" not in sd and ">" not in sd
json.dump({"title": titulo_s, "description": sd, "tags": etq(tags0[:6] + ["Shorts"]), "privacy": "public"}, open(f"{D}/meta-short-{SLUG}-UAE.json", "w"), ensure_ascii=False, indent=1)

canal = f"قناتنا على يوتيوب: {CANAL}"
x = (f"كل عام وأنتم بخير 🎉 دبي صعد {dfm:.1f}% في 2026 وأبوظبي {adx:.1f}%. ماذا ينتظر أسهم الإمارات في 2027؟ "
     f"عوامل داعمة ومخاطر في فيديو تعليمي.\n\n▶️ {{youtube}}\n{canal}\n\nليس نصيحة استثمارية.")
L = len(re.sub(r"https?://\S+|\{youtube\}", "x" * 23, x)); assert L <= 280, L
open(f"{D}/post-x-{SLUG}-UAE.txt", "w").write(x)
# LinkedIn: el Short como vídeo nativo, 3-4 datos + conclusión, autoría y enlace al canal al final (regla de Daniel, 8-nov-2026)
lk = ("أسهم الإمارات في 2027 | كل عام وأنتم بخير\n\n"
      f"• 2026: مؤشر دبي +{dfm:.1f}% إلى {num(q('DFM:DFMGI')['close'])}، وأبوظبي +{adx:.1f}% إلى {num(q('ADX:FADGI')['close'])}، بعد هبوط 21.9% في مارس ثم ارتداد 31.4%.\n"
      "• صندوق النقد الدولي يتوقع نمو اقتصاد الإمارات 7.3% في 2027 (بعد 0.2% في 2026).\n"
      "• جي بي مورغان ومورغان ستانلي: «زيادة الوزن» للأسهم الإماراتية، ومكرر الربحية المتوقع 9.4 مرة، دون متوسط 10 سنوات.\n"
      "• المخاطر: وسيط توقعات الفيدرالي 4.6% نهاية 2027 والدرهم مربوط بالدولار، ومتوسط برنت المتوقع 82.33 دولارًا (رويترز)، ومعروض عقاري كبير حتى 2030.\n\n"
      "الخلاصة: تفاؤل حذر. الاقتصاد والتقييمات والطروحات تدعم السوق، والفائدة والنفط والعقار أبرز المخاطر.\n\n"
      f"فيديو من إعداد قناة AI Stocks UAE. محتوى تعليمي وليس توصية استثمارية.\n{CANAL}")
assert len(lk) <= 2950 and lk.rstrip().endswith(CANAL)
open(f"{D}/post-linkedin-{SLUG}-UAE.txt", "w").write(lk)
corto = (f"كل عام وأنتم بخير 🎉\nدبي صعد {dfm:.1f}% في 2026 وأبوظبي {adx:.1f}%. ماذا ينتظر أسهم الإمارات في 2027؟\n"
         "نمو متوقع 7.3%، وتقييمات دون متوسطها، مقابل فائدة أعلى ونفط أرخص.\nسؤال: أي قطاع سيقود السوق في 2027؟\n\n"
         f"محتوى تعليمي وليس توصية استثمارية.\n{canal}\n\n{hashtags}")
for red in ("instagram", "tiktok"): open(f"{D}/post-{red}-{SLUG}-UAE.txt", "w").write(corto)
tg = f"🎉 كل عام وأنتم بخير | ماذا ينتظر أسهم الإمارات في 2027؟\n\n{resumen}\n\n▶️ {{youtube}}\n\n{HERR_LINEA}\n\nمحتوى تعليمي وليس توصية استثمارية.\n{CANAL}"
open(f"{D}/post-telegram-{SLUG}-UAE.txt", "w").write(tg)

# Miniatura 1280x720: cifra clave grande (+14.9 % de Dubái) y «2027»
f = fig(1280, 720)
f.patches.append(plt.Rectangle((0, 0.62), 1.0, 0.26, transform=f.transFigure, color=GOLD, figure=f))
f.text(0.95, 0.75, ar("ماذا ينتظر أسهم الإمارات؟"), color=BG, fontsize=50, weight="bold", ha="right", va="center")
f.text(0.30, 0.40, "2027", color=GOLD, fontsize=120, weight="bold", ha="center", va="center")
f.text(0.95, 0.47, ar(f"دبي {dfm:.1f}% في 2026"), color=TEAL, fontsize=52, weight="bold", ha="right", va="center")
f.text(0.95, 0.30, ar("تفاؤل حذر"), color=FG, fontsize=46, weight="bold", ha="right", va="center")
f.text(0.95, 0.12, ar("كل عام وأنتم بخير"), color=BLUE, fontsize=40, weight="bold", ha="right", va="center")
Image.fromarray(with_logo(to_arr(f), load_logo(150), x=40, y=540)).save(f"{D}/miniatura-{SLUG}-UAE.png")
print(titulo, "|", titulo_s, "| desc", len(desc), "| x", L)
