cd /home/claude/trap
for s in $(python3 -c "import json;print(*json.load(open('j/order.json')))"); do python3 j/make.py $s /home/claude/voice/j/$s.json /home/claude/voice/j/$s.wav j/cfg/$s.py >/dev/null || echo FAIL $s; done
python3 - <<'P'
import runpy,json
ds=[]
for s in json.load(open("/home/claude/trap/j/order.json")):
    c=runpy.run_path(f"/home/claude/trap/j/cfg/{s}.py"); b=[]; ds.append(c["END_T"])
    if c["GUESS"] or not c["RIGHT_SAID"] or not c["QKEYS"]: b.append("unheard")
    if min(c["MATCH"])<.6: b.append([(round(m,2),l[1]) for m,l in zip(c["MATCH"],c["LINES"]) if m<.6])
    if b: print(s,b)
print("length",min(ds),max(ds))
P
