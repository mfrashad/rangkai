"""Model-agnostic JSON call. Default: Gemini API. Set LLM_BASE_URL (+LLM_MODEL) to any
OpenAI-compatible server, e.g. a local Ollama/llama.cpp running Gemma or Qwen."""
import json,os,time,urllib.request
def call(prompt, schema=None):
    base=os.environ.get('LLM_BASE_URL')
    for a in range(5):
        try:
            if base:
                body={'model':os.environ.get('LLM_MODEL','gemma3:12b'),'messages':[{'role':'user','content':prompt}],
                      'response_format':{'type':'json_object'},'temperature':0.2}
                req=urllib.request.Request(base.rstrip('/')+'/chat/completions',json.dumps(body).encode(),
                      {'Content-Type':'application/json','Authorization':'Bearer '+os.environ.get('LLM_API_KEY','local')})
                r=json.load(urllib.request.urlopen(req,timeout=300)); return json.loads(r['choices'][0]['message']['content'])
            model=os.environ.get('GEMINI_MODEL','gemini-2.5-flash')
            cfg={'responseMimeType':'application/json','temperature':0.2}
            if schema: cfg['responseSchema']=schema
            body={'contents':[{'parts':[{'text':prompt}]}],'generationConfig':cfg}
            req=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={os.environ["GEMINI_API_KEY"]}',
                  json.dumps(body).encode(),{'Content-Type':'application/json'})
            r=json.load(urllib.request.urlopen(req,timeout=300))
            return json.loads(r['candidates'][0]['content']['parts'][0]['text'])
        except Exception as e:
            print('llm retry',a,repr(e)[:120],flush=True); time.sleep(5*(a+1))
    raise RuntimeError('llm failed')
