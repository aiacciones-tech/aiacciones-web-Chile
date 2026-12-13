# Textos del Short «توزيعات الأسبوع» (nabd/dividendos/): meta de YouTube (con el crédito de las fotos y el enlace de herramientas), posts de X,
# Telegram, TikTok, Instagram y LinkedIn (Facebook y Threads fuera hasta nuevo aviso, Daniel 22-nov-2026) y el guion legible
# (guion-<base>-Nabd.md). Todo sale de video.json; se escriben en la misma carpeta con nombres que terminan en -Nabd.
# Uso: python3 meta_dividendos.py <carpeta>/video.json
import os, sys, json, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_dividendos as M  # noqa: E402  (mismas fechas que el vídeo)
from comun import HERRAMIENTAS_CORTA, CANAL  # noqa: E402
import fotos  # noqa: E402
AVISO = "محتوى إعلامي، وليس توصية استثمارية."
TAGS_X = "#وول_ستريت #توزيعات_الأرباح"


def largo_x(t):  # como scripts/buffer.py: en X el árabe cuenta doble y un enlace 23
    import re
    t2 = re.sub(r"https?://\S+", "x" * 23, t)
    return sum(2 if ord(c) > 0x10FF else 1 for c in t2)


def linea_pago(e, corta=False):
    lab = M.SEC[e["seccion"]][0]
    s = f"• {e['nombre']} ({e['ticker']}): {M.monto_txt(e['monto'])} للسهم، {e['tipo_div']}"
    if e.get("nota") and not corta: s += f" ({e['nota']})"
    u = M.ultimo_dia(e); a = M.D(M.S["semana"][0])
    if u and u >= a: s += f" · آخر يوم للشراء {M.fecha_ar(u)}"
    if e.get("pago"): s += f" · الصرف {M.fecha_ar(e['pago'], True, M.D(e['pago']).year != a.year)}"
    return f"[{lab}] " + s[2:] if not corta else s


def main():
    P = os.path.abspath(sys.argv[1]); B = os.path.dirname(P); M.S.update(json.load(open(P))); S = M.S; base = S["base"]; M.validar(S)
    E = S["escenas"]; G = E[0]; PG = [e for e in E if e["tipo"] == "pago"]; LS = [e for e in E if e["tipo"] == "lista"]
    sem = M.semana_txt()
    cab = f"💵 {M.TITULO} ({sem}): {G['destacada']} {G.get('linea1', 'تصرف توزيعاتها هذا الأسبوع')}."
    cuerpo = "\n".join("• " + linea_pago(e) for e in PG)
    for l in LS:
        cuerpo += f"\n\n{l['titulo']}" + (f" ({l['subtitulo']})" if l.get("subtitulo") else "") + ":\n"
        cuerpo += "\n".join(f"• {r['nombre']} ({r['ticker']})" + (f" {r['derecha']}" if r.get("derecha") else "") + f": {M.detalle(r)}" for r in l["filas"])
    nombres = [e["nombre"] for e in PG]
    titulo = f"{M.TITULO}: {G['destacada']} تصرف، و{'، '.join(n for n in nombres if n != G['destacada'])} · {sem}"
    if S.get("titulo"): titulo = S["titulo"]  # título con gancho escrito a mano en video.json (preferible)
    if len(titulo) > 88: titulo = f"{M.TITULO} في وول ستريت · {sem}"
    titulo += " #Shorts"; assert len(titulo) <= 100, titulo
    fuentes = S["fuentes"].replace("\n", " ")
    tk = [e.get("foto") for e in E if e.get("foto")] + [r.get("foto") for l in LS for r in l["filas"] if r.get("foto")]
    cred = fotos.creditos_desc(tk)
    nota = ("«آخر يوم للشراء» = آخر جلسة لشراء السهم والحصول على التوزيع (اليوم السابق لتاريخ الاستحقاق، مع تسوية T+1). "
            "كل رقم مأخوذ من مصدرين على الأقل؛ ما لم يتأكد حُذف.")
    desc = (f"{cab}\n\n{cuerpo}\n\n{nota}\n{fuentes}\n{AVISO}\n" + (cred + "\n" if cred else "") +
            f"{HERRAMIENTAS_CORTA}\nتابع القناة لتوزيعات كل أسبوع: {CANAL}\n#Shorts #وول_ستريت #توزيعات_الأرباح #الأسهم_الأمريكية")
    meta = {"title": titulo, "description": desc[:4900],
            "tags": ["توزيعات الأرباح", "توزيعات الأسبوع", "وول ستريت", "الأسهم الأمريكية", "صناديق المؤشرات", "dividends"] + nombres
                    + [e["ticker"] for e in PG] + ["Shorts"],
            "privacy": "public", "language": "ar", "categoryId": "27"}
    out = lambda n, t: open(os.path.join(B, f"{n}-{base}-Nabd.{'json' if n.startswith('meta') else 'txt'}"), "w", encoding="utf-8").write(t)
    out("meta-short", json.dumps(meta, ensure_ascii=False, indent=1))
    largo = f"{cab}\n\n{cuerpo}\n\n{AVISO}"
    x = f"💵 {S.get('titulo') or M.TITULO + ': ' + G['destacada'] + ' تصرف هذا الأسبوع'}\n▶️ {{youtube}}\n{AVISO}"
    if largo_x(x + "\n" + TAGS_X) <= 280: x += "\n" + TAGS_X
    assert largo_x(x) <= 280, (largo_x(x), x)
    out("post-x", x)
    out("post-telegram", f"{largo}\n\n▶️ الفيديو: {{youtube}}")
    out("post-tiktok", f"{cab}\n\n" + "\n".join(linea_pago(e, True) for e in PG) + f"\n\n{AVISO}\nتابعنا لتوزيعات كل أسبوع.\n#وول_ستريت #توزيعات_الأرباح #الأسهم_الأمريكية #استثمار")
    out("post-instagram", f"{largo[:1900]}\n\nتابعنا لتوزيعات كل أسبوع.\n#وول_ستريت #توزيعات_الأرباح #الأسهم_الأمريكية #استثمار")
    out("post-linkedin", f"{largo}\n\n▶️ {{youtube}}\n#وول_ستريت #توزيعات_الأرباح")
    g = [f"# {M.TITULO} · {sem}\n", f"Base: {base}\n", "| Escena | Locución |", "|---|---|"]
    g += [f"| {e['tipo']} {e.get('ticker', '')} | {e['voz']} |" for e in E]
    g += ["", "## Datos", "", cuerpo, "", "## Fuentes por dato", ""]
    g += [f"- {x.get('ticker')}: " + "; ".join(x["fuentes_dato"]) for x in PG + [r for l in LS for r in l["filas"]] if x.get("fuentes_dato")]
    g += ["", fuentes, "", cred]
    open(os.path.join(B, f"guion-{base}-Nabd.md"), "w", encoding="utf-8").write("\n".join(g) + "\n")
    print(titulo, "| X:", largo_x(x))


if __name__ == "__main__":
    main()
