import json, sys
sys.path.insert(0, '.')
from data import D, HDR
TR = {
 "trap": {"de": "Mathe-Falle: {q} Die meisten liegen falsch", "fr": "Piège de maths : {q} La plupart se trompent",
          "es": "Trampa matemática: {q} Casi todos fallan", "ja": "数学のひっかけ問題：{q} ほとんどの人が間違える",
          "pl": "Matematyczna pułapka: {q} Większość się myli", "it": "Trappola di matematica: {q} Quasi tutti sbagliano"},
 "trick": {"de": "Kopfrechen-Trick: {q} ohne Taschenrechner", "fr": "Astuce de calcul mental : {q} sans calculatrice",
           "es": "Truco de cálculo mental: {q} sin calculadora", "ja": "暗算テクニック：{q} 電卓なしで",
           "pl": "Trik do liczenia w pamięci: {q} bez kalkulatora", "it": "Trucco di calcolo mentale: {q} senza calcolatrice"}}
FLAG = {"de": "🇩🇪", "fr": "🇫🇷", "es": "🇪🇸", "ja": "🇯🇵", "pl": "🇵🇱", "it": "🇮🇹"}
TAGS = {"dec": ["decimals", "multiplying decimals", "dividing decimals"], "neg": ["negative numbers", "integers"],
        "bid": ["bidmas", "order of operations", "pemdas"], "pct": ["percentages", "percentage trick"],
        "frac": ["fractions", "fraction trick"], "pow": ["powers", "indices"], "root": ["square root trick", "how to find square root"],
        "mul": ["multiplication trick", "vedic maths"], "alg": ["algebra", "expanding brackets"], "misc": ["maths puzzle", "brain teaser"]}
out = {}
for d in D:
    slug, cat, Q, opts, ring, sq, sw, steps, sa, tl, ts, title = d
    right = [o for o, ok in opts if ok][0]; wrong = [o for o, ok in opts if not ok][0]
    kind = "trick" if cat in ("root", "mul") else "trap"
    hook = f"{Q.replace(' = ?','').replace('= ?','')} — {opts[0][0]} or {opts[1][0]}? " + ("Can you do it without a calculator? 🧠" if kind == "trick" else "Most people get this wrong 👀")
    expl = "\n".join(t for _, t in steps)
    try_q = tl.replace("Try: ", "")
    trl = "\n".join(f"{FLAG[l]} {TR[kind][l].format(q=Q)}" for l in ["de", "fr", "es", "ja", "pl", "it"])
    desc = (f"{hook}\n\n{expl}\n✅ Answer: {right}\n\nYour turn 👀 {try_q} Comment your answer below!\n\n"
            f"GCSE-style maths question. Follow @GCSEVisualMaths for a new maths trap every day.\n\n{trl}\n\n"
            f"#maths #mathstricks #mentalmaths #shorts #gcsemaths")
    tags = ["math shorts", "maths tricks", "maths trap", "mental maths", "no calculator"] + TAGS[cat]
    out[slug] = dict(title=title, desc=desc, tags=tags, comment=f"Your turn 👀 {try_q} Comment your answer!")
json.dump(out, open("meta.json", "w"), ensure_ascii=False, indent=1)
print(out["root-5329"]["desc"]); print(max(len(v["title"]) for v in out.values()))
