import json,re,html,hashlib,os,sys,urllib.parse
D=sys.argv[1]
it=json.load(open(f'{D}/raw/targets.json'))
REG={'basakalimantanwiki.org':'South Kalimantan','basasulselwiki.org':'South Sulawesi','basantbwiki.org':'West Nusa Tenggara','dictionary.basabali.org':'Bali'}
def text(s):
    s=re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S)
    s=re.sub(r'<br\s*/?>','\n',s); s=re.sub(r'</(p|div|li|h\d|tr)>','\n',s)
    s=re.sub(r'<[^>]+>','',s); s=html.unescape(s)
    return [l.strip() for l in s.split('\n') if l.strip()]
out=[];bad=0
for i in it:
    if not i['title'].startswith('WikithonResponse:'): continue
    fn=f"{D}/raw/pages/{hashlib.md5((i['host']+i['title']).encode()).hexdigest()}.html"
    if not os.path.exists(fn): continue
    t=open(fn,encoding='utf-8',errors='ignore').read()
    m=re.search(r'id="mw-content-text"(.*?)(?:What do you think about this response|<div class="printfooter)',t,re.S)
    if not m: bad+=1; continue
    body=m.group(1).split('>',1)[1]
    wk=re.search(r'href="/(Wikithon:[^"]+)"',body)
    wk=urllib.parse.unquote(wk.group(1)).replace('_',' ').split(':',1)[1] if wk else None
    L=text(body)
    # drop header lines up to 'wikithon'
    try: k=next(j for j,l in enumerate(L) if l.endswith('wikithon')); L=L[k+1:]
    except StopIteration: pass
    rec={'id':hashlib.md5((i['host']+i['title']).encode()).hexdigest()[:10],'region':REG[i['host']],'host':i['host'],
         'title':urllib.parse.unquote(i['title'].split(':',1)[1]).replace('_',' '),'wikithon':wk,
         'source_url':'https://'+i['host']+'/'+i['title'].split('&')[0] if 'index.php' not in i['url'] else i['url'].split('&oldid')[0].replace('/w/index.php?title=','/'),
         'archived':f"https://web.archive.org/web/{i['ts']}/{i['url']}",'snapshot':i['ts']}
    buf=[];fields={}
    for l in L:
        mm=re.fullmatch(r'In (\w+)',l)
        if mm: fields[mm.group(1)]='\n'.join(buf).strip(); buf=[]; continue
        if l in('Affiliation','Age'): fields['_pending']=l; continue
        if fields.get('_pending'): fields[fields.pop('_pending').lower()]=l; continue
        buf.append(l)
    rec['affiliation']=fields.pop('affiliation',None); rec['age']=fields.pop('age',None)
    langs={k:v for k,v in fields.items() if not k.startswith('_')}
    local=[k for k in langs if k not in('Indonesian','English')]
    rec['local_language']=local[0] if local else None
    rec['text_local']=langs.get(local[0]) if local else None
    rec['text_id']=langs.get('Indonesian'); rec['text_en']=langs.get('English')
    v=re.search(r'vote__num-number">\s*(-?\d+)',t)
    rec['votes']=int(v.group(1)) if v else None
    out.append(rec)
json.dump(out,open(f'{D}/entries.json','w'),ensure_ascii=False,indent=1)
from collections import Counter
print(len(out),'bad',bad, Counter(r['wikithon'] for r in out).most_common(20), Counter(r['local_language'] for r in out), 'no en',sum(1 for r in out if not r['text_en']),'votes',Counter(r['votes'] for r in out).most_common(8))
