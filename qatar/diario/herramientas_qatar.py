"""Enlace a la landing de herramientas de Qatar AI Stocks (https://aiacciones.es/qatar/, afiliados de TradingView) en las descripciones
de YouTube. Regla de Daniel (11-dic-2026): cada vídeo nuevo del canal (largo o Short) lleva este enlace con el aviso de que es de afiliado.
Solo biblioteca estándar: lo importan qatar/diario/comun.py (y con él fundamental/ y educativo/), gen_meta_calendario.py y el pipeline
de resultados por empresa. En la locución y en pantalla, TradingView se nombra solo si el dato salió de ahí y nunca como recomendación."""
URL = "https://aiacciones.es/qatar/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas"
HERR = f"🛠️ الأدوات التي نستخدمها في إعداد الفيديو (رابط تسويق بالعمولة: قد نحصل على عمولة دون أي تكلفة إضافية عليك): {URL}"
_ANCLAS = ("اشترك في القناة:", "تابع القناة")


def con_herramientas(texto):
    """Pone HERR en su propia línea antes del enlace final al canal («اشترك في القناة: …»), o al final si no lo hay. No duplica."""
    if "aiacciones.es/qatar" in texto:
        return texto
    lineas = texto.split("\n")
    for ancla in _ANCLAS:
        idx = [i for i, l in enumerate(lineas) if l.startswith(ancla)]
        if idx:
            lineas.insert(idx[-1], HERR)
            break
    else:
        lineas.append(HERR)
    out = "\n".join(lineas)
    assert len(out) < 5000 and "youtube.com/@QatarAIStocks" in out, len(out)
    return out


if __name__ == "__main__":  # uso: python3 herramientas_qatar.py meta.json [...]  (añade el enlace a la descripción, si falta)
    import json, sys
    for p in sys.argv[1:]:
        m = json.load(open(p, encoding="utf-8"))
        m["description"] = con_herramientas(m["description"])
        json.dump(m, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
