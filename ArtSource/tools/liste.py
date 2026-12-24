"""Dünya model listesini tasarım belgesine yazar: python liste.py kar col … (varsa eskisini değiştirir)."""
import importlib.util, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R/"tools")); D = R.parent/"docs/superpowers/specs/2026-12-22-dunya-varlik-paketi-design.md"
AD = dict(pist="Yarış Pisti", kar="Kar", col="Çöl", orman="Orman", sahil="Sahil", liman="Liman", dag="Dağ", volkan="Volkan", otoyol="Otoyol", kanyon="Kanyon", sanayi="Sanayi", metropol="Metropol", maden="Maden", yeralti="Yeraltı", neon="Neon", uzay="Uzay")
CAT = dict(araç="Araçlar", bina="Binalar", sokak="Yol kenarı", taşıt="Park etmiş taşıtlar", doğa="Doğa", manzara="Manzara", pist="Pist")
s = D.read_text("utf8")
for w in sys.argv[1:]:
    g = {}
    for p in sorted((R/w/"yeni").glob("*.py")):
        if p.stem == "bulut": continue
        sp = importlib.util.spec_from_file_location(w+p.stem, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        for f in m.ALL: q = f(); g.setdefault(q.cat or "araç", []).append(q.title)
    n = sum(map(len, g.values())); T = f"### {AD[w]} listesi ({n} model)\n"+"".join(f"- **{CAT.get(k, k)} ({len(g[k])}):** {', '.join(g[k])}\n" for k in CAT if k in g)
    s = re.sub(rf"\n### {AD[w]} listesi \(.*?(?=\n###|\n## |\Z)", "", s, flags=re.S).rstrip()+"\n\n"+T; print(w, n, {k: len(v) for k, v in g.items()})
D.write_text(s, "utf8", newline="\n")
