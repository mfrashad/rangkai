"""Step 1: tag every entry (theme, concrete asks, who should act, kind of idea)."""
import json,sys,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); from llm import call
D=sys.argv[1]
E=json.load(open(f'{D}/entries.json'))
cache=f'{D}/tags.json'; T=json.load(open(cache)) if os.path.exists(cache) else {}
todo=[e for e in E if e['id'] not in T and (e['text_en'] or e['text_id'] or e['text_local'])]
S={'type':'ARRAY','items':{'type':'OBJECT','properties':{
 'id':{'type':'STRING'},
 'theme':{'type':'STRING','description':'2-4 word English theme, generic and reusable, e.g. "Reusable bags", "Screen time limits"'},
 'summary_en':{'type':'STRING','description':'one plain sentence, max 20 words'},
 'summary_id':{'type':'STRING','description':'the same sentence in natural Indonesian'},
 'asks':{'type':'ARRAY','items':{'type':'STRING'},'description':'0-3 concrete actions proposed, each max 10 words, English'},
 'actor':{'type':'STRING','enum':['individuals','families','schools','community','local government','national government','businesses','mixed']},
 'kind':{'type':'STRING','enum':['personal habit','community action','policy ask','education/awareness','product/innovation','observation only']},
 'specificity':{'type':'INTEGER','description':'1 vague, 2 some detail, 3 concrete and actionable'},
 'original_language':{'type':'STRING','description':'language the "original" field is actually written in, e.g. Banjarese, Buginese, Makassarese, Indonesian, mixed, empty'},
 'translation_issue':{'type':'BOOLEAN','description':'true if the provided Indonesian/English translation misses or changes meaning of the local-language original'}},
 'required':['id','theme','summary_en','summary_id','asks','actor','kind','specificity','original_language','translation_issue']}}
P="""You help a youth civic platform in Indonesia read policy-idea entries written by young people in local languages
(Banjarese, Buginese, Makassarese, Sasak, Balinese) with community-provided Indonesian and English translations.
For each entry return the fields in the schema. Read the local-language original first; use translations only as help.
Do not judge or rewrite the writer's view; describe it faithfully. Entries:
"""
def run(batch):
    items=[{'id':e['id'],'wikithon_question':e['wikithon'],'title':e['title'],'local_language':e['local_language'],
            'original':(e['text_local'] or '')[:1500],'indonesian':(e['text_id'] or '')[:1500],'english':(e['text_en'] or '')[:1500]} for e in batch]
    return call(P+json.dumps(items,ensure_ascii=False),S)
B=[todo[i:i+20] for i in range(0,len(todo),20)]
with ThreadPoolExecutor(8) as ex:
    for res in ex.map(run,B):
        for r in res: T[r['id']]=r
        json.dump(T,open(cache,'w'),ensure_ascii=False,indent=1)
print('tagged',len(T),'of',len(E))
