"""Step 1b: does each entry actually answer its Wikithon's question? Many entries are filed under
the current Wikithon but answer an older prompt or are essays/tests."""
import json,sys,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); from llm import call
D=sys.argv[1]
E=json.load(open(f'{D}/entries.json')); T=json.load(open(f'{D}/tags.json'))
M=json.load(open(f'{D}/wikithon_meta.json')) if os.path.exists(f'{D}/wikithon_meta.json') else {}
cache=f'{D}/relevance.json'; R=json.load(open(cache)) if os.path.exists(cache) else {}
S={'type':'ARRAY','items':{'type':'OBJECT','properties':{'id':{'type':'STRING'},'answers':{'type':'BOOLEAN'},'topic_if_not':{'type':'STRING','description':'if it does not answer, 2-4 word topic it is actually about'}},'required':['id','answers','topic_if_not']}}
jobs=[]
for (r,w) in {(e['region'],e['wikithon']) for e in E if e['wikithon']}:
    q=M.get(f'{r}|{w}',{}).get('Wikithon question en') or w
    ids=[e['id'] for e in E if e['region']==r and e['wikithon']==w and e['id'] in T and e['id'] not in R]
    for i in range(0,len(ids),40): jobs.append((q,ids[i:i+40]))
def run(job):
    q,b=job
    x=[{'id':i,'summary':T[i]['summary_en'],'asks':T[i]['asks']} for i in b]
    return call("A youth Wikithon asked: \""+q+"\". For each entry, does it actually respond to this question (even loosely, e.g. any idea about the topic counts)? Mark false for entries about a different topic, personal essays, poems, cultural descriptions or tests.\nEntries: "+json.dumps(x,ensure_ascii=False),S)
with ThreadPoolExecutor(8) as ex:
    for res in ex.map(run,jobs):
        for r in res: R[r['id']]={'answers':r['answers'],'topic':r.get('topic_if_not','')}
json.dump(R,open(cache,'w'),ensure_ascii=False,indent=1)
import collections
c=collections.Counter((e['wikithon'],R.get(e['id'],{}).get('answers')) for e in E if e['wikithon'])
print(sorted(c.items(),key=lambda x:str(x)))
