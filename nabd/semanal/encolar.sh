#!/bin/bash
# bash nabd/semanal/encolar.sh <carpeta>: encola «قصة الأسبوع» (largo semanal de Nabd, Daniel 30-dic-2026) igual que una guía evergreen:
# vídeo el PRÓXIMO VIERNES (hora de Riad; si hoy es viernes en Riad, hoy) a las 10:00 y su Short el sábado a las 10:00.
# La sesión del jueves corre pasada la medianoche de Riad (ya es viernes); si la prepara la del miércoles, sale igual el viernes.
# HORA=HH:MM (Riad) cambia la hora del vídeo. Reutiliza nabd/evergreen/encolar.sh (espera-nabd/ + liberar-Nabd.yml).
DIA=${DIA:-$(python3 -c "import datetime as d;r=d.timezone(d.timedelta(hours=3));h=d.datetime.now(r).date();print(h+d.timedelta(days=(4-h.weekday())%7))")}
DIA=$DIA HORA=${HORA:-10:00} exec bash "$(dirname "$0")/../evergreen/encolar.sh" "$@"
