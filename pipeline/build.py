"""Step 3: merge entries + tags + priorities into site/data.json for the static page."""
import json,sys,collections
D=sys.argv[1]; OUT=sys.argv[2]
E=json.load(open(f'{D}/entries.json')); T=json.load(open(f'{D}/tags.json')); W=json.load(open(f'{D}/wikithons.json'))
keep=('id','region','title','wikithon','source_url','archived','date','affiliation','age','local_language','text_local','text_id','text_en','votes')
used={i for w in W for p in w['priorities'] for i in p['entry_ids']}|{i for w in W for i in w.get('outliers',[])+w.get('off_topic',{}).get('examples',[])}
ents={e['id']:{**{k:e.get(k) for k in keep},**{k:v for k,v in T.get(e['id'],{}).items() if k!='id'}} for e in E if e['id'] in T and e['id'] in used}
data={'generated':__import__('datetime').date.today().isoformat(),
      'stats':{'entries':sum(w['filed'] for w in W),'wikithons':len(W),'regions':sorted({e['region'] for e in ents.values()}),
               'languages':dict(collections.Counter(e['local_language'] or 'Indonesian only' for e in ents.values()).most_common()),
               'translation_flags':sum(1 for e in ents.values() if e.get('translation_issue')),
               'off_topic_pct':round(100*sum(w['off_topic']['n'] for w in W)/max(1,sum(w['filed'] for w in W)))},
      'wikithons':W,'entries':ents}
json.dump(data,open(OUT,'w'),ensure_ascii=False)
print('wrote',OUT,len(ents),'entries',len(W),'wikithons')
