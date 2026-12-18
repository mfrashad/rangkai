"""Parse exports from the in-browser MediaWiki API script (wikithon_<host>.json) into entries.json."""
import json,re,html,hashlib,sys,glob,urllib.parse,collections
OUT=sys.argv[1]; files=sys.argv[2:]
REG={"basaibusulsel.org":"South Sulawesi",'basakalimantanwiki.org':'South Kalimantan','basasulselwiki.org':'South Sulawesi','basantbwiki.org':'West Nusa Tenggara','dictionary.basabali.org':'Bali'}
def lines(s):
    s=re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S)
    s=re.sub(r'<br\s*/?>','\n',s); s=re.sub(r'</(p|div|li|h\d|tr|dt|dd)>','\n',s)
    s=re.sub(r'<[^>]+>','',s); s=html.unescape(s)
    return [l.strip() for l in s.split('\n') if l.strip()]
out=[];wq={};skipped=collections.Counter()
for f in files:
    for p in json.load(open(f)):
        h=p['host'];t=p['title'];body=p.get('html') or ''
        if not body: skipped['empty']+=1; continue
        if t.startswith('Wikithon:'):
            wq[(h,t.split(':',1)[1])]=' '.join(lines(body))[:600]; continue
        if not t.startswith('WikithonResponse:'): continue
        body=body.split('What do you think about this response')[0] if 'What do you think about this response' in body else body
        wk=re.search(r'href="/(?:w/index\.php\?title=)?(Wikithon:[^"&]+)"',body)
        wk=urllib.parse.unquote(wk.group(1)).replace('_',' ').split(':',1)[1] if wk else None
        L=lines(body)
        try: k=next(j for j,l in enumerate(L) if l.endswith('wikithon')); L=L[k+1:]
        except StopIteration: pass
        buf=[];F={};pend=None
        for l in L:
            m=re.fullmatch(r'In (\w+)',l)
            if m: F[m.group(1)]='\n'.join(buf).strip(); buf=[]; continue
            if l in('Affiliation','Age','Gender','Regency','Kabupaten'): pend=l.lower(); continue
            if pend: F['_'+pend]=l; pend=None; continue
            buf.append(l)
        langs={k:v for k,v in F.items() if not k.startswith('_')}
        local=[k for k in langs if k not in('Indonesian','English')]
        v=re.search(r'vote__num-number">\s*(-?\d+)',p['html'])
        rec={'id':hashlib.md5((h+t).encode()).hexdigest()[:10],'region':REG.get(h,h),'host':h,'title':t.split(':',1)[1],
             'wikithon':wk,'source_url':f"https://{h}/{urllib.parse.quote(t.replace(' ','_'))}",'archived':f"https://{h}/{urllib.parse.quote(t.replace(' ','_'))}",
             'affiliation':F.get('_affiliation'),'age':F.get('_age'),'local_language':local[0] if local else None,
             'text_local':langs.get(local[0]) if local else None,'text_id':langs.get('Indonesian'),'text_en':langs.get('English'),
             'votes':int(v.group(1)) if v else None}
        if not (rec['text_local'] or rec['text_id'] or rec['text_en']): skipped['notext']+=1; continue
        out.append(rec)
json.dump(out,open(f'{OUT}/entries.json','w'),ensure_ascii=False,indent=1)
json.dump({f'{h}|{w}':q for (h,w),q in wq.items()},open(f'{OUT}/wikithon_pages.json','w'),ensure_ascii=False,indent=1)
c=collections.Counter((r['region'],r['wikithon']) for r in out)
print(len(out),'entries',skipped,'| wikithons',len(c),'| >=8 entries:',sum(1 for x in c.values() if x>=8))
print(collections.Counter(r['local_language'] for r in out).most_common(8)); print('votes>0:',sum(1 for r in out if (r['votes'] or 0)>0), 'max', max([r['votes'] or 0 for r in out] or [0]))
for k,n in c.most_common(15): print(n,k)
