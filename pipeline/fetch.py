import json,os,hashlib,time,urllib.request,urllib.error,sys,random
D=sys.argv[1]
it=[i for i in json.load(open(f'{D}/raw/targets.json'))]
random.seed(1); random.shuffle(it)
it.sort(key=lambda i: 0 if i['title'].startswith('Wikithon:') else 1)
K,N=int(sys.argv[2]),int(sys.argv[3]); it=it[K::N]
ok=fail=0;delay=2
for n,i in enumerate(it):
    fn=f"{D}/raw/pages/{hashlib.md5((i['host']+i['title']).encode()).hexdigest()}.html"
    if os.path.exists(fn) and os.path.getsize(fn)>5000: continue
    u=f"http://web.archive.org/web/{i['ts']}id_/{i['url']}"
    for a in range(5):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-fetch/1.0'}),timeout=60).read()
            open(fn,'wb').write(r); ok+=1; delay=max(2,delay*0.9); break
        except urllib.error.HTTPError as e:
            if e.code==404: print('404',n,flush=True); break
            print('err',n,repr(e)[:80],flush=True); delay=min(60,delay*2); time.sleep(delay)
        except Exception as e:
            print('err',n,repr(e)[:80],flush=True); delay=min(60,delay*2); time.sleep(delay)
    else: fail+=1
    if n%20==0: print(time.strftime('%T'),n,'ok',ok,'fail',fail,'delay',round(delay,1),flush=True)
    time.sleep(delay)
print('done ok',ok,'fail',fail)
