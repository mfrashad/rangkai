"""Step 2b: the grouping call drops ids when a Wikithon has hundreds of entries.
Re-assign everything left in "Other ideas" to the best priority, in small batches."""
import json,sys,os,collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); from llm import call
D=sys.argv[1]
E={e['id']:e for e in json.load(open(f'{D}/entries.json'))}; T=json.load(open(f'{D}/tags.json')); W=json.load(open(f'{D}/wikithons.json'))
S={'type':'ARRAY','items':{'type':'OBJECT','properties':{'id':{'type':'STRING'},'priority':{'type':'INTEGER','description':'index of best priority, or -1 if none fits'}},'required':['id','priority']}}
for w in W:
    ps=w['priorities']; oth=[p for p in ps if p['name_en'].lower().startswith('other')]
    if not oth: continue
    oth=oth[0]; real=[p for p in ps if p is not oth]
    menu=[{'index':i,'name':p['name_en'],'description':p['description_en']} for i,p in enumerate(real)]
    ids=list(oth['entry_ids']); B=[ids[i:i+40] for i in range(0,len(ids),40)]
    def run(b):
        x=[{'id':i,'theme':T[i]['theme'],'summary':T[i]['summary_en'],'asks':T[i]['asks']} for i in b]
        return call("Assign each youth Wikithon entry to the single best-fitting priority by index, or -1 if it truly fits none (off-topic, test post, empty).\nWikithon question: "+w.get('question_en','')+"\nPriorities: "+json.dumps(menu)+"\nEntries: "+json.dumps(x,ensure_ascii=False),S)
    with ThreadPoolExecutor(8) as ex: res=[r for rs in ex.map(run,B) for r in rs]
    moved=0
    for r in res:
        if r['id'] in oth['entry_ids'] and 0<=r['priority']<len(real):
            real[r['priority']]['entry_ids'].append(r['id']); oth['entry_ids'].remove(r['id']); moved+=1
    for p in ps:
        es=[E[i] for i in p['entry_ids']]
        p['n']=len(es); p['languages']=dict(collections.Counter(e['local_language'] or 'Indonesian only' for e in es))
        p['ages']=dict(collections.Counter(e['age'] or '?' for e in es)); p['votes']=sum(max(0,e['votes'] or 0) for e in es)
    tot=sum(p['n'] for p in ps) or 1
    for p in ps: p['score']=round(p['n']/tot,4)
    w['priorities']=[p for p in ps if p['n']]; w['priorities'].sort(key=lambda p:(p['name_en'].lower().startswith('other'),-p['score']))
    print(w['wikithon'][:30],'moved',moved,[(p['name_en'],p['n']) for p in w['priorities']],flush=True)
json.dump(W,open(f'{D}/wikithons.json','w'),ensure_ascii=False,indent=1)
