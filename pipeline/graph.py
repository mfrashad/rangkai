"""kNN graph + 3D PCA per Wikithon from the embeddings. Usage: python graph.py <site/data.json> <emb.json> <site/graph.json>"""
import json,sys,numpy as np
data=json.load(open(sys.argv[1])); emb=json.load(open(sys.argv[2])); K=4
by={}
for e in data['entries']:
    if e['id'] in emb: by.setdefault(e['region']+'|'+e['wikithon'],[]).append(e['id'])
by['ALL']=[i for v in by.values() for i in v]
out={}
for k,ids in by.items():
    K=3 if k=='ALL' else 4; T=.72 if k=='ALL' else .6
    X=np.array([emb[i] for i in ids],dtype=float); X/=np.linalg.norm(X,axis=1,keepdims=True)
    C=X-X.mean(0); U,S,Vt=np.linalg.svd(C,full_matrices=False); P=C@Vt[:3].T; P/=np.abs(P).max(0)+1e-9
    sim=X@X.T; np.fill_diagonal(sim,-1); links=set()
    for a in range(len(ids)):
        for b in np.argsort(-sim[a])[:K]:
            if sim[a,b]>T: links.add((int(min(a,b)),int(max(a,b))))
    out[k]={'nodes':[[i,*[round(float(v),3) for v in p]] for i,p in zip(ids,P)],
            'links':[[a,b,round(float(sim[a,b]),3)] for a,b in sorted(links)]}
    print(k,len(ids),len(links))
json.dump(out,open(sys.argv[3],'w'),separators=(',',':'))
