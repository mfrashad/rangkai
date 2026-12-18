"""Step 2: per Wikithon, group tagged entries into shared priorities, then score them
by how many people raised them, how many votes they got, and how many languages/ages they span."""
import json,sys,os,collections
sys.path.insert(0,os.path.dirname(__file__)); from llm import call
D=sys.argv[1]
E={e['id']:e for e in json.load(open(f'{D}/entries.json'))}
T=json.load(open(f'{D}/tags.json'))
M=json.load(open(f'{D}/wikithon_meta.json')) if os.path.exists(f'{D}/wikithon_meta.json') else {}
R=json.load(open(f'{D}/relevance.json')) if os.path.exists(f'{D}/relevance.json') else {}
by=collections.defaultdict(list); off=collections.defaultdict(list)
for i,t in T.items():
    if i in E and E[i]['wikithon']:
        (by if R.get(i,{}).get('answers',True) else off)[(E[i]['region'],E[i]['wikithon'])].append(i)
S={'type':'OBJECT','properties':{
 'question_en':{'type':'STRING','description':'the Wikithon question in English'},
 'overview_en':{'type':'STRING','description':'2 sentences: what young people said overall, plain English'},
 'overview_id':{'type':'STRING','description':'same in natural Indonesian'},
 'priorities':{'type':'ARRAY','items':{'type':'OBJECT','properties':{
   'name_en':{'type':'STRING','description':'2-5 words'},'name_id':{'type':'STRING'},
   'description_en':{'type':'STRING','description':'one sentence'},
   'top_asks':{'type':'ARRAY','items':{'type':'STRING'},'description':'up to 4 most common concrete asks, max 10 words each'},
   'who_should_act':{'type':'STRING'},
   'entry_ids':{'type':'ARRAY','items':{'type':'STRING'}}},
   'required':['name_en','name_id','description_en','top_asks','who_should_act','entry_ids']}},
 'outliers':{'type':'ARRAY','items':{'type':'STRING'},'description':'ids of rare but notable, specific ideas worth an official reading'}},
 'required':['question_en','overview_en','overview_id','priorities','outliers']}
P="""Below are tagged entries from one Wikithon (a youth policy-idea contest) on a community wiki in Indonesia.
Group them into {k} shared priorities. Every entry id must appear in exactly one priority (put leftovers, jokes and test posts in one priority named exactly "Other ideas").
Name priorities by what young people want done, not by abstract topic. Be faithful; don't add ideas nobody wrote.
Wikithon: {w} ({r}). Question asked: {q}
Entries: {x}"""
out=[]
for (r,w),ids in sorted(by.items(),key=lambda x:-len(x[1])):
    if len(ids)<20: continue
    x=[{'id':i,**{k:T[i][k] for k in('theme','summary_en','asks','actor','kind','specificity')}} for i in ids]
    q=M.get(f'{r}|{w}',{}).get('Wikithon question en','')
    res=call(P.format(k='6-10' if len(ids)>150 else '4-8',w=w,r=r,q=q,x=json.dumps(x,ensure_ascii=False)),S)
    if q: res['question_en']=q; res['question_local']=M.get(f'{r}|{w}',{})
    res['outliers']=[i for i in res.get('outliers',[]) if i in ids][:8]
    seen=set()
    for p in res['priorities']:
        p['entry_ids']=[i for i in p['entry_ids'] if i in ids and i not in seen]; seen.update(p['entry_ids'])
    miss=[i for i in ids if i not in seen]
    oth=[p for p in res['priorities'] if p['name_en'].lower().startswith('other')]
    if miss and oth: oth[0]['entry_ids']+=miss; miss=[]
    if miss: res['priorities'].append({'name_en':'Other ideas','name_id':'Ide lainnya','description_en':'Entries that did not fit a shared priority.','top_asks':[],'who_should_act':'','entry_ids':miss})
    for p in res['priorities']:
        es=[E[i] for i in p['entry_ids']]
        p['n']=len(es); p['votes']=sum(max(0,e['votes'] or 0) for e in es)
        p['languages']=dict(collections.Counter(e['local_language'] or 'Indonesian only' for e in es))
        p['ages']=dict(collections.Counter(e['age'] or '?' for e in es))
        p['specific']=round(sum(T[e['id']]['specificity'] for e in es)/max(1,len(es)),2)
    res['priorities']=[p for p in res['priorities'] if p['n']]
    tot_n=sum(p['n'] for p in res['priorities']); tot_v=sum(p['votes'] for p in res['priorities']) or 1
    for p in res['priorities']:
        p['score']=round((0.6*p['n']/tot_n+0.4*p['votes']/tot_v) if any(q['votes'] for q in res['priorities']) else p['n']/tot_n,4)
    res['priorities'].sort(key=lambda p:(p['name_en'].lower().startswith('other'),-p['score']))
    ot=off.get((r,w),[]); res['off_topic']={'n':len(ot),'topics':collections.Counter(R[i]['topic'] for i in ot).most_common(6),'examples':ot[:6]}
    out.append({'region':r,'wikithon':w,'n':len(ids),'filed':len(ids)+len(ot),**res})
    print(r,w,len(ids),[p['name_en'] for p in res['priorities']],flush=True)
json.dump(out,open(f'{D}/wikithons.json','w'),ensure_ascii=False,indent=1)
