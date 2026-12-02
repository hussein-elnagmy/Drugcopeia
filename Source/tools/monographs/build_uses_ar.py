#!/usr/bin/env python3
"""Builds webapp/assets/egyptian-uses-ar.json: one-line Arabic "uses" per Egyptian brand.
Source: eg-drugs by Mahmoud Mohamed, CC BY 4.0 (https://github.com/mahmoudfalous/eg-drugs).
A line is attached ONLY when the normalised English brand name (incl. strength and pack)
is identical to the catalog brand and the first active ingredient agrees. Nothing is generated."""
import json,re,sys
cat=json.load(open('webapp/assets/egyptian-drugs.json',encoding='utf-8'))
src=json.load(open(sys.argv[1],encoding='utf-8'))
n=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
first=lambda s:re.sub(r'[^a-z]','',re.split(r'[+(]',s.lower())[0])[:6]
by={}
for r in src:
    if r['uses'].strip(): by.setdefault(n(r['name']),[]).append(r)
out={}
for c in cat:
    k=n(c['commercial_name_en'])
    rs=by.get(k)
    if not rs: continue
    r=next((x for x in rs if first(x['active'])==first(c['scientific_name'])),None)
    if r: out[k]=r['uses'].strip()
json.dump({"source":"eg-drugs (Mahmoud Mohamed), CC BY 4.0","url":"https://github.com/mahmoudfalous/eg-drugs","reviewed":False,"uses":out},open('webapp/assets/egyptian-uses-ar.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(out),'brands matched of',len(cat))
