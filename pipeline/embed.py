"""Embed every entry (title + English summary + asks) with Gemini embeddings. Cached per entry id.
Usage: python embed.py <site/data.json> <cache.json>"""
import json,os,sys,time,urllib.request
data=json.load(open(sys.argv[1])); out=sys.argv[2]
cache=json.load(open(out)) if os.path.exists(out) else {}
def text(e):
    asks=e.get('asks') or []
    return f"{e.get('title','')}. {e.get('sum_en') or e.get('en','')[:400]} {' '.join(asks) if isinstance(asks,list) else ''}"[:1500]
todo=[e for e in data['entries'] if e['id'] not in cache]
print('todo',len(todo),flush=True)
M='gemini-embedding-001'
for i in range(0,len(todo),100):
    b=todo[i:i+100]
    body={'requests':[{'model':'models/'+M,'content':{'parts':[{'text':text(e)}]},'taskType':'CLUSTERING','outputDimensionality':256} for e in b]}
    for a in range(5):
        try:
            req=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{M}:batchEmbedContents?key={os.environ["GEMINI_API_KEY"]}',json.dumps(body).encode(),{'Content-Type':'application/json'})
            r=json.load(urllib.request.urlopen(req,timeout=120)); break
        except Exception as ex:
            print('retry',a,repr(ex)[:150],flush=True); time.sleep(10*(a+1))
    else: raise SystemExit('failed')
    for e,v in zip(b,r['embeddings']): cache[e['id']]=[round(x,5) for x in v['values']]
    json.dump(cache,open(out,'w')); print(i+len(b),flush=True)
