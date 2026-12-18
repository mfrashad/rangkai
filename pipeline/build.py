"""Step 5: merge entries + tags + relevance + priorities + scores into site/data.json."""
import json,sys,os,collections,datetime
D=sys.argv[1]; OUT=sys.argv[2]
L=lambda n,d=None: json.load(open(f'{D}/{n}')) if os.path.exists(f'{D}/{n}') else d
E=L('entries.json'); T=L('tags.json',{}); W=L('wikithons.json',[]); R=L('relevance.json',{}); SC=L('scores.json',{}); M=L('wikithon_meta.json',{})
pri={}
for w in W:
    for p in w['priorities']:
        for i in p['entry_ids']: pri[i]=p['name_en']
shown={(w['region'],w['wikithon']) for w in W}
ents=[]
for e in E:
    if e['id'] not in T or (e['region'],e['wikithon']) not in shown: continue
    t=T[e['id']]; r=R.get(e['id'],{})
    ents.append({'id':e['id'],'region':e['region'],'wikithon':e['wikithon'],'title':e['title'],'date':e.get('date'),
      'aff':e.get('affiliation'),'lang':e.get('local_language'),'url':e.get('source_url'),
      'local':(e.get('text_local') or '')[:1400],'idn':(e.get('text_id') or '')[:1400],'en':(e.get('text_en') or '')[:1400],
      'theme':t['theme'],'sum_en':t['summary_en'],'sum_id':t['summary_id'],'asks':t['asks'],'actor':t['actor'],'kind':t['kind'],
      'spec':t['specificity'],'tx':t.get('translation_issue',False),'orig_lang':t.get('original_language'),
      'on':r.get('answers',True),'off_topic':r.get('topic') if not r.get('answers',True) else None,
      'priority':pri.get(e['id']) if r.get('answers',True) else None,'score':SC.get(e['id'])})
# near-duplicate detection inside each Wikithon (word 3-gram Jaccard >= 0.6)
import re
def sh(e):
    w=re.findall(r'\w+',(e['local'] or e['idn'] or e['en']).lower()); return {' '.join(w[i:i+3]) for i in range(max(1,len(w)-2))}
by=collections.defaultdict(list)
for e in ents: by[(e['region'],e['wikithon'])].append(e)
ndup=0
for grp in by.values():
    S=[(e,sh(e)) for e in grp]
    for i,(a,sa) in enumerate(S):
        if a.get('dup_of') or len(sa)<8: continue
        for b,sb in S[i+1:]:
            if b.get('dup_of') or len(sb)<8: continue
            j=len(sa&sb)/len(sa|sb)
            if j>=0.6: b['dup_of']=a['id']; ndup+=1
print('duplicates',ndup)
for w in W:
    q=M.get(f"{w['region']}|{w['wikithon']}",{})
    w['question_local']={k:v for k,v in q.items() if k.startswith('Wikithon question')}
    for k in('Judges','Prizes','Winner Category','Implementation'):
        for kk,vv in M.items():
            if kk.startswith(f"{w['region']}|{w['wikithon']}/Instructions/en") and vv.get(k): w.setdefault('rules',{})[k]=vv[k][:1500]
REGIONS=[{'name':'Bali','prov':'BALI','wiki':'BASAibu Wiki Bali','lang':'Balinese'},
 {'name':'South Kalimantan','prov':'KALIMANTAN SELATAN','wiki':'BASAibu Wiki Kalimantan','lang':'Banjarese'},
 {'name':'South Sulawesi','prov':'SULAWESI SELATAN','wiki':'BASAibu Wiki Sulsel','lang':'Makassarese'},
 {'name':'West Nusa Tenggara','prov':'NUSATENGGARA BARAT','wiki':'BASAibu Wiki NTB','lang':'Indonesian and Sasak'},
 {'name':'Java','prov':'JAWA TIMUR','wiki':'BASAibu Wiki Jawa (coming soon)','lang':'Javanese'}]
for r in REGIONS:
    es=[e for e in ents if e['region']==r['name']]
    r['entries']=len(es); r['on_topic']=sum(e['on'] for e in es)
    r['wikithons']=[w['wikithon'] for w in W if w['region']==r['name']]
    r['top']=[p for p,_ in collections.Counter(e['priority'] for e in es if e['priority'] and not e['priority'].lower().startswith('other')).most_common(3)]
data={'generated':datetime.date.today().isoformat(),'regions':REGIONS,'wikithons':W,'entries':ents,
 'stats':{'entries':len(ents),'on_topic':sum(e['on'] for e in ents),'wikithons':len(W),
  'languages':sorted({e['lang'] for e in ents if e['lang']}),'tx_flags':sum(e['tx'] for e in ents),
  'scored':sum(1 for e in ents if e['score']),'duplicates':sum(1 for e in ents if e.get('dup_of'))}}
json.dump(data,open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
print('wrote',OUT,len(ents),'entries',os.path.getsize(OUT)//1024,'KB')
