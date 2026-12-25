"""Bouw de fun facts in de meegeleverde database.

Gebruik: python tools/fun_facts/build.py            (schrijft de database)
         python tools/fun_facts/build.py --check    (controleert alleen)

Per nummer hooguit drie: een of twee over het nummer zelf (liedjes.txt) en een
over de lijst, gemaakt uit de historie. Zie AGENTS.md voor de werkwijze.
"""
# ruff: noqa: E701, E702, E741
import collections
import json
import pathlib
import re
import sqlite3
import sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent / "custom_components/npo_top2000"
DB = ROOT / "data/top2000.db"
MAX = 180

c = sqlite3.connect(DB)
IDS = {p: i for p, i in c.execute("select position,id from songs where position<=2000")}
RAW = {p: (a, t) for p, a, t in c.execute("select position,artist,title from songs where position<=2000")}
S = {p: (a, re.sub(r"\s*\((Albumversie|Albumversion|Live|Single Versie|Radio Edit).*?\)", "", t, flags=re.I)) for p, (a, t) in RAW.items()}
H = collections.defaultdict(dict)
for p, y, q in c.execute("select s.position,h.year,h.position from songs s join position_history h on h.song_id=s.id where s.position<=2000 and h.year<2026"):
    H[p][y] = q
_hist = json.loads((HERE / "historie.json").read_text())
good = {int(p): {int(y): q for y, q in v["jaren"].items()} for p, v in _hist.items()}
sp = {p: v["zeker"] for p, v in _hist.items()}
W = dict(enumerate("één twee drie vier vijf zes zeven acht negen tien elf twaalf".split(), 1))
w = lambda n: W.get(n, str(n))
cnt = collections.defaultdict(list)
for p in sorted(S):
    cnt[S[p][0]].append(p)

used = {}  # wording -> last position it was used at
def pick(key,p,opts):
  opts=[(i,o) for i,o in enumerate(opts) if o]
  i,o=max(opts,key=lambda x:(used.get((key,x[0]),99999)-p,-x[0])); used[(key,i)]=p
  return o
def fact(p,first=True):
  a,t=S[p];k=cnt[a];n=good.get(p,{});d=H[p];sure=sp.get(str(p),False);A=''
  if len(k)>1:
    N=w(len(k));top=S[k[0]][1];q=k[0];r=k.index(p)
    nxt=k[r-1] if r else None
    if p==q: A=pick('hoog',p,[f"De hoogste van de {N} nummers van {a}.",f"Van de {N} nummers van {a} staat deze het hoogst.",f"{a} heeft er {N} in de lijst, en dit is de favoriet.",f"Beter doet {a} het dit jaar niet. Er staan er {N} in.",f"Van {a} hoor je er {N}. Deze komt als laatste."])
    elif p==k[-1]: A=pick('laag',p,[f"Van {a} hoor je er dit jaar {N}. Dit is de eerste.",f"{a} trapt hier af. Er staan er {N} in de lijst.",f"Nog lang niet klaar met {a}: '{top}' komt op {q}.",f"Vind je {a} leuk? Op {q} volgt '{top}'.",f"De eerste van {N} keer {a}. De volgende staat op {nxt}."])
    else: A=pick('mid',p,[f"Eén van de {N} nummers van {a}. '{top}' staat het hoogst, op {q}.",f"{a} staat er {N} keer in. De hoogste is '{top}', op {q}.",f"De volgende van {a} hoor je op {nxt}.",f"Hierna komt {a} nog {'één keer' if r==1 else w(r)+' keer'} langs.",f"De favoriet van {a} is dit jaar '{top}', op {q}.",f"Van de {N} van {a} is dit de nummer {r+1}."])
  if not d and not n: B=pick('nieuw',p,["Staat er dit jaar voor het eerst in.","Debuut! Dit nummer stond nog nooit in de lijst.","Nieuw in de lijst. Welkom.","Een nieuwkomer. Doe even aardig."])
  elif not sure:
    if A: return '',A
    B=pick('vj',p,[f"Vorig jaar stond dit nummer op {d[2025]}.",f"Komt van plek {d[2025]} vorig jaar.",f"Een jaar geleden was dit nog nummer {d[2025]}."]) if 2025 in d and d[2025]!=p else f"Stond ook in {max(d or n)} in de lijst."
  else:
    n=n or d;b=min(n.values());by=min(y for y in n if n[y]==b);ones=[y for y in sorted(n) if n[y]==1];m=len(n)+1;v=n.get(2025);M=w(m)
    beste=pick('beste',p,[f"Beste plek: {b}, in {by}.",f"Het hoogst was plek {b}, in {by}.",f"In {by} haalde het plek {b}.",f"Het topjaar was {by}, met plek {b}.",f"Hoger dan {b} kwam het nooit. Dat was in {by}."]) if b<p else ''
    if ones: B=f"Stond al {w(len(ones))} keer op nummer 1." if len(ones)>1 else f"Stond in {ones[0]} op nummer 1."
    elif max(n)<2025:
      g=2026-max(n)-1
      B=pick('terug',p,[f"Terug van weggeweest: de vorige keer was in {max(n)}.",f"Een comeback, na {g} jaar afwezigheid." if g>1 else "Was er vorig jaar even niet bij, maar is weer terug.",f"Vorige keer dat je dit hier hoorde: {max(n)}.",f"Sinds {max(n)} niet meer gezien, en ineens weer terug."])
    elif p<b and len(n)>=2: B=pick('record',p,[f"Stond nog nooit zo hoog. Het oude record was plek {b}, in {by}.",f"Persoonlijk record! Hoger dan plek {b} kwam dit nummer nog niet.",f"Beter dan ooit. Tot nu toe was {b} het hoogst haalbare.",f"Het oude record uit {by} is gesneuveld: dat was plek {b}."])
    elif v and v-p>=250: B=pick('op',p,[f"Wat een sprong: {v-p} plaatsen hoger dan vorig jaar.",f"Vorig jaar nog op {v}. Dat is dus {v-p} plaatsen winst.",f"{v-p} plaatsen omhoog. Iemand heeft flink gestemd."])
    elif v and p-v>=250: B=pick('neer',p,[f"Flink gezakt: vorig jaar stond dit nummer nog op {v}.",f"Vorig jaar nog op {v}. Het was een zwaar jaar.",f"{p-v} plaatsen omlaag. Volgend jaar beter.",f"Kwam van plek {v}, en is hard gevallen.",f"Auw: {p-v} plaatsen verlies."])
    elif v==p: B=pick('gelijk',p,["Precies dezelfde plek als vorig jaar.",f"Net als vorig jaar op {p}. Wie doet dat na?","Geen plek verschoven sinds vorig jaar."])
    elif m==28: B=pick('altijd',p,["Staat er sinds 1999 elk jaar in.","Sinds de eerste Top 2000 in 1999 nog nooit gemist.","Al 28 jaar een vaste gast.","Was er bij alle 28 edities bij.","Geen enkele Top 2000 overgeslagen."])+' '+beste
    elif m==27: B=pick('bijna',p,["Miste sinds 1999 maar één editie.","Op één jaar na altijd van de partij.","Eén keer gespijbeld in 28 jaar."])+' '+beste
    elif m==2: B=pick('twee',p,["Staat er voor de tweede keer in.","Zit in zijn tweede jaar.","Vorig jaar kwam het binnen, en het mocht blijven." if set(n)=={2025} else ''])
    else: B=pick('keer',p,[f"Staat er voor de {m}e keer in.",f"Al {M} keer in de lijst.",f"Dit is keer nummer {m}.",f"Haalde {M} van de 28 edities.",f"Nummer {m} op de teller."])+' '+beste
  B=B.strip()
  return B,A


def liedjes():
    """Read the hand-written facts: position|artist|title|fact|fact."""
    o = {}
    for l in (HERE / "liedjes.txt").read_text().splitlines():
        p, a, t, *f = l.split("|"); p = int(p)
        assert RAW[p] == (a, t), f"{p}: {a} - {t} is niet {RAW[p]}"
        assert p not in o and 1 <= len(f) <= 2 and all(0 < len(x) <= MAX and x == x.strip() for x in f), l
        o[p] = f
    return o


def alles():
    song = liedjes(); o = {}
    for p in sorted(S, reverse=True):  # the order of broadcast, so wordings alternate
        b, a = fact(p); both = f"{b} {a}".strip()
        if p in song: o[p] = song[p] + [both if len(both) <= 150 else b]
        else: o[p] = [x for x in (b, a) if x]
        assert 1 <= len(o[p]) <= 3 and len(set(o[p])) == len(o[p]), (p, o[p])
    return o


if __name__ == "__main__":
    facts = alles()
    if "--check" not in sys.argv:
        version = int(re.search(r"DATABASE_VERSION = (\d+)", (ROOT / "const.py").read_text())[1])
        with c:
            c.execute("delete from fun_facts")
            c.executemany("insert into fun_facts (song_id,fact_text,fact_order) values (?,?,?)", [(IDS[p], f, n) for p in sorted(facts) for n, f in enumerate(facts[p], 1)])
            c.execute(f"pragma user_version={version}")
        c.execute("vacuum")
    print(len(facts), "nummers,", sum(map(len, facts.values())), "fun facts,", collections.Counter(map(len, facts.values())))
