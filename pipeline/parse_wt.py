"""Parse wikitext exports (wikithon_fast_<host>.json) into entries.json + wikithon_meta.json."""
import json,re,hashlib,sys,urllib.parse,collections
OUT=sys.argv[1]; files=sys.argv[2:]
LANG={'ban':'Balinese','bug':'Buginese','mak':'Makassarese','bjn':'Banjarese','bj':'Banjarese','sas':'Sasak','jv':'Javanese','id':'Indonesian','en':'English'}
REG={'basaibubali.org':'Bali','dictionary.basabali.org':'Bali','basasulselwiki.org':'South Sulawesi','basakalimantanwiki.org':'South Kalimantan','basantbwiki.org':'West Nusa Tenggara','basajawawiki.org':'Java'}
def region(h):
    for k,v in (('bali','Bali'),('sulsel','South Sulawesi'),('kalimantan','South Kalimantan'),('ntb','West Nusa Tenggara'),('jawa','Java')):
        if k in h: return v
    return h
def fields(wt):
    F={};cur=None
    for line in wt.split('\n'):
        m=re.match(r'^\|([^=]+)=(.*)$',line)
        if m: cur=m.group(1).strip(); F[cur]=m.group(2)
        elif cur and not line.startswith('}}') and not line.startswith('{{'): F[cur]+='\n'+line
    return {k:v.strip() for k,v in F.items()}
def clean(s): 
    s=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',s or ''); s=re.sub(r"'''?|<[^>]+>",'',s); return s.strip()
ents=[];meta={}
for f in files:
    for p in json.load(open(f)):
        h=p['host'];t=p['title'];F=fields(p['wikitext'])
        if t.startswith('Wikithon:'):
            meta[f"{region(h)}|{t.split(':',1)[1]}"]={k:clean(v)[:1500] for k,v in F.items() if k.startswith('Wikithon question') or k in('Judges','Prizes','Winner Category','Implementation','Wikithon tags','Winner')}
            continue
        loc=[k.split()[1] for k in F if k.startswith('Response ') and k.split()[1] not in('id','en')]
        lc=loc[0] if loc else None
        r={'id':hashlib.md5((h+t).encode()).hexdigest()[:10],'region':region(h),'host':h,
           'title':clean(F.get('Title en') or F.get('Title id') or t.split(':',1)[1]),
           'wikithon':(F.get('Wikithon') or '').split(':',1)[-1] or None,
           'source_url':f"https://{h}/{urllib.parse.quote(t.replace(' ','_'))}",'archived':f"https://{h}/{urllib.parse.quote(t.replace(' ','_'))}",
           'date':(p.get('ts') or '')[:10],'affiliation':F.get('affiliation_category'),'age':F.get('age') or F.get('Age'),
           'local_language':LANG.get(lc,lc),'text_local':clean(F.get(f'Response {lc}')) if lc else None,
           'text_id':clean(F.get('Response id')),'text_en':clean(F.get('Response en')),'has_media':bool(F.get('Image') or F.get('Video')),'votes':None}
        body=' '.join(x for x in (r['text_local'],r['text_id'],r['text_en']) if x)
        if len(body)<25 or re.fullmatch(r'(?i)\W*(tes|test)\W*',r['text_local'] or ''): continue
        ents.append(r)
json.dump(ents,open(f'{OUT}/entries.json','w'),ensure_ascii=False,indent=1)
json.dump(meta,open(f'{OUT}/wikithon_meta.json','w'),ensure_ascii=False,indent=1)
c=collections.Counter((e['region'],e['wikithon']) for e in ents)
print(len(ents),'entries'); [print(n,k) for k,n in c.most_common(25)]
print(collections.Counter(e['local_language'] for e in ents))
