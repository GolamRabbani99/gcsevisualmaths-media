import json; from newdata import *
F=dict(de="🇩🇪",fr="🇫🇷",es="🇪🇸",ja="🇯🇵",pl="🇵🇱",it="🇮🇹")
def pc(q,l):                                            # "16% of 25" in each language
    if "% of " not in q: return q
    a,b=q.split("% of "); return dict(de=f"{a} % von {b}",fr=f"{a} % de {b}",es=f"{a} % de {b}",ja=f"{b}の{a}%",pl=f"{a}% z {b}",it=f"{a}% di {b}")[l]
TL=dict(de="Kopfrechen-Trick: {q} ohne Taschenrechner",fr="Astuce de calcul mental : {q} sans calculatrice",es="Truco de cálculo mental: {q} sin calculadora",ja="暗算テクニック：{q} 電卓なしで",pl="Trik do liczenia w pamięci: {q} bez kalkulatora",it="Trucco di calcolo mentale: {q} senza calcolatrice")
TW=dict(de="Schulweg oder schneller Weg? {q} im Kopf rechnen",fr="Méthode de l'école ou méthode rapide ? {q} de tête",es="¿Método de la escuela o método rápido? {q} mentalmente",ja="学校のやり方 vs 速いやり方：{q} を暗算",pl="Sposób szkolny czy szybki? {q} w pamięci",it="Metodo scolastico o metodo veloce? {q} a mente")
SLOT=dict(zip("mul-85sq misc-triangle alg-xp3sq pow-5neg1 dec-06div02 mul-52sq bid-24d4x2 mul-46x11 frac-23of60 mul-999x7 mul-1000m387 bid-3p6d3 mul-48x5 frac-23v35 mul-16x25 misc-m2cm2".split(),
 "x5 98x94 54sq x9 x11 16x35 25x36 x25 pct10 198p376 49x32 x99 sq5 500m268 16pct25 d5".split()))
TRYW={"98x94":"97 × 95","54sq":"53²","25x36":"25 × 44","16x35":"14 × 45","49x32":"49 × 21","500m268":"700 − 346","16pct25":"12% of 50","198p376":"297 + 458"}
ids={l.split()[0]:l.split()[1] for l in open("/home/claude/gcsevisualmaths-media/jan2/vidiq-drafts.txt")}
out={}
for old,s in SLOT.items():
    li=s in LISTS; D=LISTS[s] if li else WAYS[s]; q=D["rows"][0][0] if li else D["expr"]; t=(D["rows"][-1][0] if li else TRYW[s])
    top=(f"{q} in your head? 🧠 One easy trick, three examples." if li else f"{q}: school way or fast way? Which one do you use? 🤔")
    ex="\n".join(f"{r[0]} = {a}" for r,a in list(zip(D["rows"],D["ans"]))[:3]) if li else ""
    tr="\n".join(f"{F[l]} {(TL if li else TW)[l].format(q=pc(q,l))}" for l in F)
    desc=f"{top}\n\n💡 {D['rule']}\n"+(ex+"\n" if ex else "")+f"\nYour turn 👀 {t} = ? Comment your answer below!\n\nFollow @GCSEVisualMaths for a new maths trick every day.\n\n{tr}\n\n#maths #mathstricks #mentalmaths #shorts #gcsemaths"
    tags=["math tricks","maths tricks","mental maths","math shorts","no calculator","multiplication trick" if "×" in q or "²" in q else "percentage trick" if "%" in q else "fast maths","learn maths"]
    assert len(D["title"])<=100 and D["title"].startswith("How"); out[s]=dict(old=old,postId=ids[old],title=D["title"],desc=desc,tags=tags,comment=f"Your turn 👀 {t} = ? Comment your answer!")
json.dump(out,open("meta.json","w"),ensure_ascii=False,indent=1); print(len(out)); print(out["16pct25"]["desc"]); print(out["x11"]["desc"])
