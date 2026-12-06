# Vídeo diario de la bolsa española (IBEX 35): 1080p, locución Piper es_ES davefx, logo AIAcciones España.
# Uso: AUD=<scratch> python3 make_video.py <carpeta del día> [preview]
#   La carpeta del día tiene mercado.json (de datos/mercado-<fecha>.json) y video.json (textos y locución; ver ejemplo-2026-11-09/).
#   Escribe <carpeta>/youtube-bolsa-espana-<fecha>.mp4 y AUD/times.json (capítulos).
import subprocess, os, sys, wave, json, textwrap, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import imageio_ffmpeg
from PIL import Image
plt.rcParams['text.parse_math']=False
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from tecnico import calc, MESES
DIR=os.path.abspath(sys.argv[1]); PREVIEW=len(sys.argv)>2 and sys.argv[2]=="preview"
W,H,FPS=1920,1080,30
MAXDUR=300  # hasta 5 minutos, con más peso del análisis técnico (Daniel, 10-nov-2026)
BG="#0B1E3A"; FG="#FFFFFF"; MUTED="#9FB3CC"; ACC="#2FB7A3"; ACC2="#4C8DF0"; NEG="#F2A541"; DIM="#3A5378"; PUR="#C38BF2"; PANEL="#142B4D"
COLS={"acc":ACC,"acc2":ACC2,"neg":NEG,"fg":FG,"muted":MUTED,"pur":PUR}
LOGO=os.environ.get("LOGO","/mnt/project-files/espana/marca/logo-aiacciones-espana.png")
VOICE=os.environ.get("VOICE","/mnt/project-files/espana/voz/vits-piper-es_ES-davefx-medium/es_ES-davefx-medium.onnx")
AUD=os.environ.get("AUD","aud"); SILENT=os.path.join(AUD,"video-silent.mp4")
M=json.load(open(f"{DIR}/mercado.json")); VJ=json.load(open(f"{DIR}/video.json"))
R,A=calc(M); TV=M["tv"]
# Llamada a comentar y suscribirse (Daniel, 8-nov-2026): en todos los vídeos nuevos hasta el 22-nov-2026 incluido.
CTA_HASTA="2026-11-22"
CTA=R["fecha"]<=CTA_HASTA
CTA_VOZ=" Déjanos en los comentarios qué te ha parecido y qué te gustaría ver, y suscríbete al canal para no perderte el resumen de cada día."
if CTA and "comentarios" not in VJ["voz"]["s_fin"]: VJ["voz"]["s_fin"]+=CTA_VOZ
# Afiliados (Daniel, 6-dic-2026): se nombra solo la herramienta de afiliado que de verdad usamos (aquí TradingView: cotizaciones y
# volumen del día), breve y sin que suene a recomendación. Si el guion no la nombra, se añade antes del aviso final.
TV_VOZ="Las cotizaciones de este resumen las seguimos en TradingView; tienes el enlace en la descripción. "
if "TradingView" not in VJ["voz"]["s_fin"]:
    _v=VJ["voz"]["s_fin"]; _i=_v.find("Contenido informativo")
    VJ["voz"]["s_fin"]=(_v[:_i]+TV_VOZ+_v[_i:]) if _i>=0 else _v.rstrip()+" "+TV_VOZ.strip()
# Arranque corto (Daniel, 5-dic-2026; antes 15 s y 45 palabras): la apertura dice el cierre y 3 cifras clave en unos 10 s, es decir,
# ≤35 palabras y sin «veamos por qué»; las 3 cifras salen también en pantalla (`cifras` en video.json: [cifra, qué es] x3).
# Las noticias van después y cortas (≤3, voz ≤70 palabras): la retención del 1-dic caía al 46 % en el primer cuarto del vídeo.
_AP=VJ["voz"]["s_title"]; _NP=len(_AP.split()); _NN=len(VJ["voz"]["s_news"].split())
if not PREVIEW and (_NP>35 or "veamos" in _AP.lower() or len(VJ.get("cifras") or [])!=3):
    sys.exit(f"Apertura (s_title) con {_NP} palabras y {len(VJ.get('cifras') or [])} cifras: deja el cierre y 3 cifras clave en ≤35 palabras, "
             "sin «veamos», y `cifras` con 3 [cifra, qué es] (ver README, «Arranque corto»).")
if not PREVIEW and (_NN>70 or len(VJ["noticias"]["items"])>3):
    sys.exit(f"Noticias con {_NN} palabras y {len(VJ['noticias']['items'])} titulares: como mucho 3 y ≤70 palabras de voz (README, «Arranque corto»).")
FIN_MIN=20.0  # la última escena dura al menos 20 s: hueco para la pantalla final de YouTube (fuera del límite de MAXDUR)
OUT=f"{DIR}/youtube-bolsa-espana-{R['fecha']}.mp4"
FECHA_TXT=VJ["fecha_txt"].upper()
SECS=["Noticias","Por qué se movió","Valores","Técnico","Agenda"]; NS=len(SECS)
es=lambda v,d=1:f"{v:,.{d}f}".replace(",","X").replace(".",",").replace("X",".")
pc=lambda v:f"{v:+.2f}%".replace(".",",")
col=lambda c:COLS.get(c,c)

def ease(t): t=min(max(t,0),1); return 1-(1-t)**3
def fig():
    f=plt.figure(figsize=(W/100,H/100),dpi=100); f.patch.set_facecolor(BG); return f
def to_arr(f):
    f.canvas.draw(); a=np.asarray(f.canvas.buffer_rgba())[:,:,:3].copy(); plt.close(f); return a
def load_logo(w):
    im=Image.open(LOGO).convert("RGBA"); h=int(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS)
    a=np.asarray(im).astype(np.float32)/255.0; return a[:,:,:3]*255.0,a[:,:,3:4]
LG=load_logo(290); LGB=load_logo(560)
def with_logo(arr,lg=LG,x=None,y=None):
    rgb,al=lg; h,w=al.shape[:2]; x=W-w-40 if x is None else x; y=H-h-30 if y is None else y
    reg=arr[y:y+h,x:x+w].astype(np.float32); arr[y:y+h,x:x+w]=(reg*(1-al)+rgb*al).astype(np.uint8); return arr
def base_fig(n,kicker,title,sub):
    f=fig()
    f.text(0.06,0.90,kicker.upper(),color=ACC,fontsize=22,weight="bold")
    f.text(0.06,0.81,title,color=FG,fontsize=46 if len(title)<=48 else 40,weight="bold")
    f.text(0.94,0.92,f"{n}/{NS} · {SECS[n-1].upper()}",color=MUTED,fontsize=18,ha="right",weight="bold")
    f.text(0.94,0.885,"IBEX 35 · "+FECHA_TXT,color=DIM,fontsize=15,ha="right",weight="bold")
    for i in range(NS):
        f.patches.append(plt.Rectangle((0.06+i*(0.88/NS),0.975),0.88/NS-0.008,0.008,transform=f.transFigure,color=ACC if i<n else DIM,figure=f))
    if len(sub)>=115: sub="\n".join(textwrap.wrap(sub,112))
    f.text(0.06,0.045,sub,color=MUTED,fontsize=18 if len(sub)<115 else 16,style="italic",linespacing=1.4); return f
def clean(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(colors=MUTED,labelsize=18,length=0)

dates,o,hi,lo,c=A["dates"],A["o"],A["hi"],A["lo"],A["c"]; S50,S200,RSI,K,Dl=A["S50"],A["S200"],A["RSI"],A["K"],A["D"]
import datetime as dt
NB=126
I=[v for v in M["ibex_intradia"]["velas"] if dt.datetime.fromtimestamp(v["t"],dt.timezone.utc).date()==dates[-1]]
IC=np.array([v["c"] for v in I]); PREV=c[-2]

def s_title(t):
    f=fig(); a=ease(t/0.6); up=c[-1]>=PREV
    f.patches.append(plt.Rectangle((0,0.585),1.0,0.105,transform=f.transFigure,color=ACC,alpha=a,figure=f))
    f.text(0.06,0.637,"IBEX 35 · SESIÓN DEL "+FECHA_TXT,color=BG,fontsize=50 if len(FECHA_TXT)<=22 else 44,weight="bold",va="center",alpha=a)
    f.text(0.06,0.47,"Cierre: "+es(c[-1]),color=FG,fontsize=72,weight="bold",alpha=a)
    f.text(0.06,0.40,f"{pc(R['var_pct'])} ({'+' if up else ''}{es(R['var_pts'])} puntos)",color=ACC if up else NEG,fontsize=44,weight="bold",alpha=a)
    if VJ.get("titular"): f.text(0.06,0.33,VJ["titular"],color=ACC2,fontsize=32,weight="bold",alpha=ease((t-0.3)/0.5))
    if VJ.get("cifras"):  # las 3 cifras clave del día, una tras otra en los primeros segundos
        for i,(cif,que) in enumerate(VJ["cifras"][:3]):
            b=ease((t-0.15-i*0.12)/0.3)
            if b<=0: continue
            x0=0.06+i*0.185
            f.patches.append(plt.Rectangle((x0,0.13),0.175,0.13,transform=f.transFigure,color=PANEL,alpha=b,figure=f))
            f.text(x0+0.012,0.205,cif,color=NEG if cif.strip().startswith(("-","−")) else ACC,fontsize=34 if len(cif)<=9 else 27,weight="bold",alpha=b)
            f.text(x0+0.012,0.155,que,color=MUTED,fontsize=19 if len(que)<=22 else 16,alpha=b)
    else:
        f.text(0.06,0.26,"Noticias · Por qué se movió · Análisis técnico · Agenda",color=MUTED,fontsize=26,alpha=a)
    if len(IC)>2:
        ax=f.add_axes([0.62,0.17,0.33,0.30]); clean(ax)
        n=max(2,int(len(IC)*ease(t))); x=np.arange(len(IC))
        ax.plot(x[:n],IC[:n],color=ACC if up else NEG,lw=3); ax.axhline(PREV,color=DIM,lw=1.5,ls="--")
        ax.set_xlim(0,len(IC)-1); ax.set_ylim(min(IC.min(),PREV)-40,max(IC.max(),PREV)+40); ax.set_xticks([]); ax.set_yticks([])
        f.text(0.62,0.50,"Evolución durante la sesión (5 min)",color=MUTED,fontsize=18)
        f.text(0.955,0.475,"Cierre anterior "+es(PREV),color=MUTED,fontsize=15,ha="right")
    f.text(0.06,0.06,VJ.get("title_fuente",f"Datos: Yahoo Finance y TradingView (cierre {R['fecha']}). Variación semanal: calculado."),color=MUTED,fontsize=17,style="italic")
    return with_logo(to_arr(f),LGB,x=110,y=90)

def s_news(t):
    N_=VJ["noticias"]; f=base_fig(1,"Noticias del día",N_["titulo"],N_["fuente"]); pal=[ACC2,ACC,PUR,NEG,FG]
    for i,(tag,txt) in enumerate(N_["items"]):
        b=ease((t-i*0.15)/0.4)
        if b<=0: continue
        y=0.66-i*0.135; cc=pal[i%5]
        f.patches.append(plt.Rectangle((0.06,y-0.025),0.006,0.075,transform=f.transFigure,color=cc,alpha=b,figure=f))
        f.text(0.08,y+0.02,tag,color=cc,fontsize=28,weight="bold",alpha=b)
        f.text(0.08,y-0.025,txt,color=FG,fontsize=25 if len(txt)<=95 else 22,alpha=b)
    return to_arr(f)

def s_fact(t):
    F=VJ["factores"]; f=base_fig(2,"Por qué se movió",F["titulo"],F["fuente"])
    L=[(n,(TV[v]["change"] if isinstance(v,str) else v)) for n,v in F["bolsas"] if not isinstance(v,str) or (v in TV and TV[v].get("change") is not None)]
    ax=f.add_axes([0.20,0.13,0.30,0.60]); clean(ax); e=ease(t)
    y=np.arange(len(L))[::-1]; v=[x[1] for x in L]; lim=max(abs(min(v)),abs(max(v)))*1.6
    ax.barh(y,[x*e for x in v],color=[(ACC2 if n=="IBEX 35" else (ACC if x>0 else NEG)) for n,x in L],height=0.6)
    ax.set_yticks(y,[n for n,_ in L]); ax.tick_params(colors=FG,labelsize=20); ax.set_xticks([]); ax.set_xlim(-lim if min(v)<0 else -lim*0.35,lim*0.6 if max(v)>0 else lim*0.35); ax.axvline(0,color=DIM,lw=1.5)
    if t>=0.6:
        for yy,x in zip(y,v): ax.text(x*e+(lim*0.02 if x>0 else -lim*0.02),yy,pc(x),va="center",ha="left" if x>0 else "right",color=FG,fontsize=19,weight="bold")
    f.text(0.06,0.745,F.get("bolsas_titulo","Bolsas en la sesión"),color=MUTED,fontsize=20)
    for i,(a_,b_,cc) in enumerate(F["items"]):
        b=ease((t-0.2-i*0.12)/0.4)
        if b<=0: continue
        yy=0.67-i*0.135
        f.text(0.57,yy,a_,color=col(cc),fontsize=29 if len(a_)<=34 else 25,weight="bold",alpha=b); f.text(0.57,yy-0.045,b_,color=MUTED,fontsize=22 if len(b_)<=44 else 19,alpha=b)
    return to_arr(f)

def s_movers(t):
    V_=VJ["valores"]; MOT=V_.get("motivos",{})
    f=base_fig(3,"Valores del IBEX 35",(lambda n,v1,v2: f"{n} {v1 if n==1 else v2}")(R['bajan'],"baja","bajan")+" y "+(lambda n,v1,v2: f"{n} {v1 if n==1 else v2}")(R['suben'],"sube","suben") if R['bajan']>=R['suben'] else (lambda n,v1,v2: f"{n} {v1 if n==1 else v2}")(R['suben'],"sube","suben")+" y "+(lambda n,v1,v2: f"{n} {v1 if n==1 else v2}")(R['bajan'],"baja","bajan"),V_["fuente"])
    t2="MÁS BAJAN" if all(x[2]<0 for x in R["peores"]) else ("LOS MÁS FLOJOS" if any(x[2]<0 for x in R["peores"]) else "LOS QUE MENOS SUBEN")
    for col_x,lst,cc,title in [(0.06,R["mejores"],ACC,"MÁS SUBEN"),(0.52,R["peores"],NEG,t2)]:
        f.text(col_x,0.72,title,color=cc,fontsize=24,weight="bold"); mx=max(abs(x[2]) for x in R["mejores"]+R["peores"])
        for i,(nom,tk,ch) in enumerate(lst):
            b=ease((t-i*0.08)/0.4)
            if b<=0: continue
            y=0.645-i*0.095; bw=0.13*abs(ch)/mx*b
            f.patches.append(plt.Rectangle((col_x+0.19,y-0.004),bw,0.035,transform=f.transFigure,color=ACC if ch>0 else (NEG if ch<0 else DIM),figure=f))
            f.text(col_x,y,nom,color=FG,fontsize=25,weight="bold",alpha=b)
            f.text(col_x+0.19+bw+0.008,y,pc(ch) if ch else "0,00%",color=FG,fontsize=23,weight="bold",alpha=b)
            if tk in MOT: f.text(col_x,y-0.035,MOT[tk],color=MUTED,fontsize=17,alpha=b)
    if V_.get("extra"): f.text(0.06,0.14,V_["extra"],color=ACC2,fontsize=25,weight="bold",alpha=ease((t-0.5)/0.4))
    return to_arr(f)

def s_tech1(t):
    T=VJ["tecnico"]; f=base_fig(4,"Análisis técnico",T["titulo1"],"Velas diarias, últimos 6 meses. Datos: Yahoo Finance. Medias móviles simples y niveles (máximos y mínimos recientes): calculado. Son datos, no señales de compra o venta.")
    ax=f.add_axes([0.06,0.16,0.70,0.58]); clean(ax)
    n=len(c); idx=np.arange(n-NB,n); x=np.arange(NB); m=max(1,int(NB*ease(t/0.8)))
    for j in range(m):
        i=idx[j]; cc=ACC if c[i]>=o[i] else NEG
        ax.vlines(j,lo[i],hi[i],color=cc,lw=1.2); ax.add_patch(plt.Rectangle((j-0.35,min(o[i],c[i])),0.7,max(abs(c[i]-o[i]),3),color=cc))
    ax.plot(x[:m],S50[idx][:m],color=ACC2,lw=2.5,label=f"Media 50 sesiones ({es(S50[-1],0)})")
    ax.plot(x[:m],S200[idx][:m],color=PUR,lw=2.5,label=f"Media 200 sesiones ({es(S200[-1],0)})")
    a=ease((t-0.6)/0.4); LEV=T["niveles"]
    for lv,lab,tipo in LEV:
        cc=NEG if tipo=="res" else (ACC if tipo=="sop" else MUTED)
        ax.axhline(lv,color=cc,lw=1.2,ls="--",alpha=a); ax.text(NB+1,lv,lab,color=cc,fontsize=17,va="center",alpha=a)
    ax.set_xlim(-1,NB); ax.set_ylim(min(lo[idx].min(),np.nanmin(S200[idx]),*[l[0] for l in LEV])-200,max(hi[idx].max(),*[l[0] for l in LEV])+200)
    tk=[j for j in range(NB) if j==0 or dates[idx[j]].month!=dates[idx[j-1]].month]
    ax.set_xticks(tk,[MESES[dates[idx[j]].month-1] for j in tk]); ax.set_yticks([])
    ax.legend(frameon=False,labelcolor=FG,fontsize=18,loc=T.get("leyenda","lower right"))
    f.text(0.06,0.76,f"Cierre: {es(c[-1])}",color=FG,fontsize=22,weight="bold")
    return to_arr(f)

def s_tech2(t):
    T=VJ["tecnico"]; f=base_fig(4,"Análisis técnico",T["titulo2"],"RSI de 14 sesiones (Wilder) y estocástico lento (14, 3, 3) con datos de Yahoo Finance: calculado. Volumen: TradingView, frente a la media de 10 sesiones. Son datos, no señales.")
    n=len(c); idx=np.arange(n-NB,n); x=np.arange(NB); m=max(2,int(NB*ease(t/0.8)))
    for rect,title,series,bands in [([0.06,0.45,0.66,0.25],f"RSI 14: {es(R['rsi14'],0)}",[(RSI,ACC2,"RSI")],(70,30)),
                                     ([0.06,0.13,0.66,0.25],f"Estocástico (14,3,3): %K {es(R['estoc_k'],0)} · %D {es(R['estoc_d'],0)}",[(K,ACC,"%K"),(Dl,NEG,"%D")],(80,20))]:
        ax=f.add_axes(rect); clean(ax)
        ax.axhspan(bands[0],100,color=NEG,alpha=0.08); ax.axhspan(0,bands[1],color=ACC,alpha=0.08)
        ax.axhline(bands[0],color=DIM,lw=1,ls="--"); ax.axhline(bands[1],color=DIM,lw=1,ls="--")
        for s_,cc,lab in series: ax.plot(x[:m],s_[idx][:m],color=cc,lw=2.5,label=lab)
        ax.set_xlim(0,NB-1); ax.set_ylim(0,100); ax.set_xticks([]); ax.set_yticks([bands[1],50,bands[0]])
        f.text(rect[0],rect[1]+rect[3]+0.012,title,color=FG,fontsize=22,weight="bold")
        if len(series)>1: ax.legend(frameon=False,labelcolor=FG,fontsize=16,loc="lower left",ncol=2)
    a=ease((t-0.4)/0.4); vr=R["volumen_vs_media10_pct"]
    for i,(big,lab,cc) in enumerate([(es(R['rsi14'],0),T["rsi_txt"],ACC2),(f"{es(R['estoc_k'],0)} / {es(R['estoc_d'],0)}",T["estoc_txt"],ACC),
                                      ((("+" if vr>0 else "")+es(vr,0)+"%") if vr is not None else "—","Volumen frente a\nsu media de 10 sesiones",MUTED)]):
        f.text(0.77,0.64-i*0.17,big,color=cc,fontsize=44,weight="bold",alpha=a); f.text(0.77,0.60-i*0.17-0.04,lab,color=MUTED,fontsize=18,alpha=a)
    return to_arr(f)

def s_tech3(t):
    T=VJ["tecnico"]; f=base_fig(4,"Análisis técnico",T.get("titulo3","Bandas de Bollinger y MACD"),"Bandas de Bollinger (20 sesiones, 2 desviaciones) y MACD (12, 26, 9) con datos diarios de Yahoo Finance: calculado. Son datos, no señales de compra o venta.")
    NB3=90; n=len(c); idx=np.arange(n-NB3,n); x=np.arange(NB3); m=max(2,int(NB3*ease(t/0.8)))
    BU,BL,BM,MACD,SIG,HIST=A["BU"],A["BL"],A["BM"],A["MACD"],A["SIG"],A["HIST"]
    ax=f.add_axes([0.06,0.40,0.66,0.36]); clean(ax)
    ax.fill_between(x[:m],BL[idx][:m],BU[idx][:m],color=ACC2,alpha=0.12)
    ax.plot(x[:m],BU[idx][:m],color=ACC2,lw=1.5); ax.plot(x[:m],BL[idx][:m],color=ACC2,lw=1.5); ax.plot(x[:m],BM[idx][:m],color=ACC2,lw=1.2,ls="--")
    for j in range(m):
        i=idx[j]; cc=ACC if c[i]>=o[i] else NEG
        ax.vlines(j,lo[i],hi[i],color=cc,lw=1.2); ax.add_patch(plt.Rectangle((j-0.35,min(o[i],c[i])),0.7,max(abs(c[i]-o[i]),3),color=cc))
    ax.set_xlim(-1,NB3); ax.set_yticks([]); ax.set_xticks([])
    ax.set_ylim(min(lo[idx].min(),np.nanmin(BL[idx]))-100,max(hi[idx].max(),np.nanmax(BU[idx]))+100)
    f.text(0.06,0.77,f"Bollinger (20, 2): banda superior {es(R['boll_sup'],0)} · inferior {es(R['boll_inf'],0)}",color=FG,fontsize=22,weight="bold")
    ax2=f.add_axes([0.06,0.13,0.66,0.20]); clean(ax2)
    hv=HIST[idx]; ax2.bar(x[:m],hv[:m],color=[ACC if v>=0 else NEG for v in hv[:m]],width=0.8,alpha=0.7)
    ax2.plot(x[:m],MACD[idx][:m],color=ACC2,lw=2.2,label="MACD"); ax2.plot(x[:m],SIG[idx][:m],color=NEG,lw=2.2,label="Señal")
    ax2.axhline(0,color=DIM,lw=1); ax2.set_xlim(-1,NB3); ax2.set_xticks([]); ax2.set_yticks([])
    ax2.legend(frameon=False,labelcolor=FG,fontsize=16,loc="upper left",ncol=2)
    f.text(0.06,0.345,f"MACD (12, 26, 9): {es(R['macd'],0)} · señal {es(R['macd_senal'],0)} · histograma {es(R['macd_hist'],0)}",color=FG,fontsize=22,weight="bold")
    a=ease((t-0.4)/0.4); cr=R.get("macd_cruce")
    pos="por encima de la banda superior" if c[-1]>R["boll_sup"] else ("por debajo de la banda inferior" if c[-1]<R["boll_inf"] else "dentro de las bandas")
    items=[(es(R["boll_ancho_pct"],1)+"%","Ancho de las bandas\n(volatilidad)",ACC2),("Cierre",pos[0].upper()+pos[1:].replace(" de las bandas","\nde las bandas").replace(" de la banda","\nde la banda"),FG)]
    if cr: items.append(("Cruce "+cr["tipo"],"del MACD,\nel "+dt.date.fromisoformat(cr["fecha"]).strftime("%-d")+"-"+MESES[dt.date.fromisoformat(cr["fecha"]).month-1],ACC if cr["tipo"]=="alcista" else NEG))
    for i,(big,lab,cc) in enumerate(items):
        f.text(0.77,0.64-i*0.17,big,color=cc,fontsize=38 if len(big)<12 else 30,weight="bold",alpha=a); f.text(0.77,0.60-i*0.17-0.04,lab,color=MUTED,fontsize=18,alpha=a)
    return to_arr(f)

def s_tech4(t):
    T=VJ["tecnico"]; f=base_fig(4,"Análisis técnico",T.get("titulo4","La tendencia por plazos"),"Cierres diarios del IBEX 35 (Yahoo Finance), últimos 2 años, y variación por plazos: calculado. Son datos, no señales de compra o venta.")
    ax=f.add_axes([0.06,0.15,0.50,0.58]); clean(ax); n=len(c); m=max(2,int(n*ease(t/0.8)))
    ax.plot(np.arange(m),c[:m],color=FG,lw=2); ax.plot(np.arange(m),S200[:m],color=PUR,lw=2.5,label=f"Media 200 sesiones ({es(S200[-1],0)})")
    ax.set_xlim(0,n-1); ax.set_yticks([])
    yt=[j for j in range(1,n) if dates[j].year!=dates[j-1].year]
    ax.set_xticks(yt,[str(dates[j].year) for j in yt]); ax.legend(frameon=False,labelcolor=FG,fontsize=17,loc="upper left")
    f.text(0.06,0.75,"IBEX 35, últimos 2 años",color=FG,fontsize=22,weight="bold")
    P=R["plazos"]; lim=max(abs(v) for _,v in P)*1.25; a=ease((t-0.3)/0.5)
    for i,(lab,v) in enumerate(P):
        y=0.66-i*0.11; f.text(0.62,y,lab,color=FG,fontsize=26,weight="bold",alpha=a)
        bw=0.11*abs(v)/lim*a; x0=0.79
        f.patches.append(plt.Rectangle((x0 if v>=0 else x0-bw,y-0.005),bw,0.04,transform=f.transFigure,color=ACC if v>=0 else NEG,figure=f))
        f.text(x0+(bw+0.008 if v>=0 else 0.008),y,pc(v),color=FG,fontsize=24,weight="bold",alpha=a)
    return to_arr(f)

def s_tech5(t):
    T=VJ["tecnico"]; VT=R["valores_tecnico"]
    f=base_fig(4,"Análisis técnico",T.get("titulo5",f"{R['sobre_sma50']} de {R['con_datos']} valores, sobre su media de 50"),"Velas diarias de los últimos 3 meses (Yahoo Finance). Distancia a la media de 50 sesiones, RSI 14 y estocástico %K (14,3): calculado. Son datos, no señales.")
    sel=T.get("valores") or ["SAN","BBVA","IBE","ITX","CABK","TEF","AMS","REP"]
    sel=[k for k in sel if k in VT][:8]
    hdr=[(0.06,"Valor"),(0.30,"Día"),(0.45,"Frente a media 50"),(0.66,"RSI 14"),(0.80,"Estocástico")]
    for x,h in hdr: f.text(x,0.70,h,color=MUTED,fontsize=20,weight="bold")
    for i,k in enumerate(sel):
        b=ease((t-i*0.07)/0.4); y=0.635-i*0.061; v=VT[k]; ch=R["todos"].get(k)
        f.text(0.06,y,v["nombre"],color=FG,fontsize=25,weight="bold",alpha=b)
        if ch is not None: f.text(0.30,y,pc(ch),color=ACC if ch>0 else (NEG if ch<0 else MUTED),fontsize=25,weight="bold",alpha=b)
        d=v["vs_sma50_pct"]; f.text(0.45,y,pc(d),color=ACC if d>0 else NEG,fontsize=25,weight="bold",alpha=b)
        rr=round(v["rsi14"]); f.text(0.66,y,es(rr,0),color=NEG if rr>70 else (ACC2 if rr<30 else FG),fontsize=25,weight="bold",alpha=b)
        kk=round(v["estoc_k"]); f.text(0.80,y,es(kk,0)+(" · sobrecompra" if kk>80 else (" · sobreventa" if kk<20 else "")),color=NEG if kk>80 else (ACC2 if kk<20 else FG),fontsize=25 if 20<=kk<=80 else 21,weight="bold",alpha=b)
    f.text(0.06,0.125,"RSI: sobrecompra > 70, sobreventa < 30 · Estocástico: sobrecompra > 80, sobreventa < 20",color=ACC2,fontsize=20,alpha=ease((t-0.6)/0.4))
    return to_arr(f)

def s_agenda(t):
    G=VJ["agenda"]; f=base_fig(5,"Agenda",G["titulo"],G["fuente"]); a=ease(t/0.6)
    for i,(d_,e_,s_) in enumerate(G["filas"]):
        b=ease((t-i*0.12)/0.4); y=0.64-i*0.10
        cc=MUTED if s_ in ("estimada","estimado") else FG
        f.text(0.06,y,d_,color=ACC,fontsize=28,weight="bold",alpha=b); f.text(0.23,y,e_,color=cc,fontsize=28 if len(e_)<=40 else 24,alpha=b); f.text(0.82,y,s_,color=MUTED,fontsize=22,style="italic",alpha=b)
    f.text(0.06,0.13,"Calendarios: aiacciones.es/dividendos y aiacciones.es/hechos",color=ACC2,fontsize=24,alpha=a)
    return to_arr(f)

def s_fin(t):
    Fn=VJ["fin"]; f=fig(); a=ease(t/0.5)
    f.text(0.06,0.56,f"IBEX 35 · {VJ['fecha_txt']}",color=FG,fontsize=56,weight="bold",alpha=a)
    f.text(0.06,0.47,Fn["titular"],color=ACC,fontsize=32,alpha=a)
    f.text(0.06,0.39,"Cada día de bolsa, este resumen · YouTube: @AIAccionesEspaña · aiacciones.es",color=MUTED,fontsize=28,alpha=a)
    if CTA: f.text(0.06,0.29,"Déjanos tu comentario  ·  Suscríbete al canal",color=ACC2,fontsize=34,weight="bold",alpha=ease((t-0.3)/0.5))
    else: f.text(0.06,0.30,"Cotizaciones: TradingView  ·  Herramientas: aiacciones.es/herramientas (enlace de afiliado)",color=ACC2,fontsize=28,alpha=ease((t-0.3)/0.5))
    f.text(0.06,0.07,"Fuentes: "+Fn["fuentes"]+". Indicadores técnicos: calculados.\nContenido informativo: no es una recomendación de inversión ni asesoramiento personalizado. AIAcciones España no tiene posiciones en los valores citados.\nInvertir en bolsa conlleva riesgo de pérdida; las rentabilidades pasadas no garantizan las futuras. Aviso completo en la descripción.",color=MUTED,fontsize=17,linespacing=1.5)
    return with_logo(to_arr(f),LGB,x=110,y=110)

SEQ=[s_title,s_news,s_fact,s_movers,s_tech1,s_tech3,s_tech2,s_tech4,s_tech5,s_agenda,s_fin]; BIG={s_title,s_fin}
def frame(fn,t):
    arr=fn(t); return arr if fn in BIG else with_logo(arr)

if __name__=="__main__":
    os.makedirs(AUD,exist_ok=True)
    if len(sys.argv)>2 and sys.argv[2]=="textos":  # locución final de cada escena (con la llamada a comentar), para voz.sh
        json.dump({fn.__name__:VJ["voz"][fn.__name__] for fn in SEQ},sys.stdout,ensure_ascii=False); sys.exit()
    if PREVIEW:
        for fn in SEQ: Image.fromarray(frame(fn,1.0)).save(os.path.join(AUD,"prev_"+fn.__name__+".png"))
        sys.exit()
    TTS=["--length-scale","0.97","--noise-scale","0.55","--noise-w-scale","0.6","--sentence-silence","0.1"]
    LEAD,TAIL=0.12,0.45
    VOZ_DIR=os.path.join(DIR,"voz")  # mp3 de voz neuronal (voz.sh); si falta alguno, Piper
    for fn in SEQ:
        p=os.path.join(AUD,fn.__name__+".wav"); mp=os.path.join(VOZ_DIR,fn.__name__+".mp3")
        if os.path.exists(mp): subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),"-y","-loglevel","error","-i",mp,"-ac","1","-ar","24000","-c:a","pcm_s16le",p],check=True)
        else:
            print("AVISO: sin voz neuronal para",fn.__name__,"-> Piper",flush=True)
            subprocess.run(["python3","-m","piper","-m",VOICE,"-f",p]+TTS,input=(VJ["voz"][fn.__name__]+"\n").encode(),check=True,capture_output=True)
    clips=[]
    for fn in SEQ:
        w=wave.open(os.path.join(AUD,fn.__name__+".wav")); sr=w.getframerate()
        a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)
        nz=np.where(np.abs(a)>300)[0]; a=a[max(nz[0]-int(0.03*sr),0):nz[-1]+int(0.08*sr)]
        f_in,f_out=int(0.015*sr),int(0.06*sr); a[:f_in]*=np.linspace(0,1,f_in); a[-f_out:]*=np.linspace(1,0,f_out); clips.append(a)
    durs=[LEAD+len(a)/sr+TAIL for a in clips]; durs[0]+=0.4; durs[-1]+=1.5
    if sum(durs)>MAXDUR: sys.exit(f"Vídeo demasiado largo: {sum(durs):.1f} s (máx. {MAXDUR}). Acorta la locución.")
    durs[-1]=max(durs[-1],FIN_MIN)  # pantalla final (se añade después de comprobar el límite)
    ANIM=30; XF=8; ff=imageio_ffmpeg.get_ffmpeg_exe()
    proc=subprocess.Popen([ff,"-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","medium",SILENT],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    t0=0; times=[]; audio=[]
    for j,(fn,dur,a) in enumerate(zip(SEQ,durs,clips)):
        total=int(round(dur*FPS)); last=None
        nxt=frame(SEQ[j+1],0).astype(np.float32) if j+1<len(SEQ) else np.zeros((H,W,3),np.float32)+np.array([int(BG[i:i+2],16) for i in (1,3,5)],np.float32)
        for k in range(total):
            if k<ANIM: last=frame(fn,k/(ANIM-1))
            fr=last.astype(np.float32)
            if k>=total-XF: al=(total-k)/(XF+1); fr=fr*al+nxt*(1-al)
            proc.stdin.write(fr.astype(np.uint8).tobytes())
        n=int(round(total/FPS*sr)); seg=np.zeros(n,np.float32); st=int((LEAD+(0.4 if j==0 else 0))*sr); seg[st:st+len(a)]=a[:n-st]
        audio.append(seg); times.append((fn.__name__,round(t0,2))); t0+=total/FPS; print(fn.__name__,round(t0,1),flush=True)
    proc.stdin.close(); proc.wait()
    full=np.clip(np.concatenate(audio),-32768,32767).astype(np.int16)
    w=wave.open(os.path.join(AUD,"full.wav"),"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(full.tobytes()); w.close()
    AF="highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=250,loudnorm=I=-16:TP=-1.5:LRA=9"
    subprocess.run([ff,"-y","-i",SILENT,"-i",os.path.join(AUD,"full.wav"),"-af",AF,"-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",OUT],check=True,stderr=subprocess.DEVNULL)
    json.dump(times,open(os.path.join(AUD,"times.json"),"w")); json.dump(times,open(os.path.join(DIR,"times.json"),"w")); print("done",t0,OUT)
