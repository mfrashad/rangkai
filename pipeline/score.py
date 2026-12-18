"""Step 4: suggested scores on BASAibu's own Wikithon rubric (originality 25%, creativity & message 25%,
applicability & concreteness 50%). Suggestions for juries, never a ranking that replaces them."""
import json,sys,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); from llm import call
D=sys.argv[1]
E={e['id']:e for e in json.load(open(f'{D}/entries.json'))}; T=json.load(open(f'{D}/tags.json'))
R=json.load(open(f'{D}/relevance.json')); M=json.load(open(f'{D}/wikithon_meta.json'))
cache=f'{D}/scores.json'; SC=json.load(open(cache)) if os.path.exists(cache) else {}
S={'type':'ARRAY','items':{'type':'OBJECT','properties':{'id':{'type':'STRING'},
 'originality':{'type':'INTEGER','description':'1-5'},'creativity':{'type':'INTEGER','description':'1-5'},'applicability':{'type':'INTEGER','description':'1-5'},
 'reason':{'type':'STRING','description':'one short sentence on the main strength or gap, plain English'}},
 'required':['id','originality','creativity','applicability','reason']}}
RUB="""Rubric (BASAibu Wikithon): Originality & quality (25%): fresh, authentic idea with accurate information.
Creativity & strength of message (25%): unique, engaging, meaningful presentation.
Applicability & concreteness (50%): practical, clear, implementable, collaborative, sustainable.
Score each 1-5. Be strict: most entries are 2-3. Common ideas ("ban smoking", "hold seminars") are not original. Judge the idea, not the English quality."""
jobs=[]
for (r,w) in {(e['region'],e['wikithon']) for e in E.values() if e['wikithon']}:
    q=M.get(f'{r}|{w}',{}).get('Wikithon question en') or w
    ids=[i for i,e in E.items() if e['region']==r and e['wikithon']==w and i in T and R.get(i,{}).get('answers') and i not in SC]
    for k in range(0,len(ids),30): jobs.append((q,ids[k:k+30]))
def run(job):
    q,b=job
    x=[{'id':i,'original':(E[i]['text_local'] or '')[:1200],'english':(E[i]['text_en'] or E[i]['text_id'] or '')[:1200],'asks':T[i]['asks']} for i in b]
    return call(RUB+"\nWikithon question: "+q+"\nEntries: "+json.dumps(x,ensure_ascii=False),S)
with ThreadPoolExecutor(8) as ex:
    for res in ex.map(run,jobs):
        for s in res:
            s['total']=round(20*(0.25*s['originality']+0.25*s['creativity']+0.5*s['applicability']),1); SC[s['id']]=s
json.dump(SC,open(cache,'w'),ensure_ascii=False,indent=1); print('scored',len(SC))
