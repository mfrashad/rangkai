const LIMIT=800;(async()=>{const api=location.origin+'/w/api.php';
const j=async q=>(await fetch(api+'?format=json&formatversion=2&'+q)).json();
const si=await j('action=query&meta=siteinfo&siprop=namespaces');
const ns=Object.values(si.query.namespaces).filter(n=>/^Wikithon(Response)?$/i.test(n.name));
let out=[];for(const n of ns){let c={};do{const r=await j('action=query&generator=allpages&gapnamespace='+n.id+'&gaplimit=50&prop=revisions&rvprop=content|timestamp&rvslots=main'+Object.entries(c).map(([k,v])=>'&'+k+'='+encodeURIComponent(v)).join(''));
for(const p of (r.query?.pages||[])){const rv=p.revisions?.[0];out.push({host:location.host,title:p.title,ts:rv?.timestamp,wikitext:rv?.slots?.main?.content||''})}
c=r.continue||{};delete c.continue;console.log(n.name,out.length)}while(Object.keys(c).length)}
const q=out.filter(p=>!p.title.startsWith('WikithonResponse:')),r=out.filter(p=>p.title.startsWith('WikithonResponse:')).sort((a,b)=>(b.ts||'').localeCompare(a.ts||'')).slice(0,LIMIT);out=[...q,...r];
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(out)],{type:'application/json'}));a.download='wikithon_fast_'+location.host+'.json';a.click();console.log('DONE',out.length)})();
