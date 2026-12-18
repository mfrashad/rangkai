// Shared helpers for Rangkai views (JomJelas-style v3).
window.R = {
  esc: s => (s ?? '').toString().replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),
  data: null,
  async load() { if (!this.data) this.data = await (await fetch('../data.json')).json(); return this.data; },
  // brand colours, one per shared priority
  PAL: ['#d84039','#518bd6','#ff8933','#5c960a','#ef496c','#7f95e4','#379f65','#052e64','#b08a2e'],
  isOther: n => !n || n.toLowerCase().startsWith('other'),
  // an emoji for a priority, picked from its name
  icon(n) {
    if (/^other/i.test(n || '')) return '💬';
    const m = [[/mobile librar|cart/i,'🚚'],[/donat/i,'🎁'],[/digital literacy|offline|digital public|digital service/i,'💻'],[/habit|routine/i,'🗓️'],[/game|interactive/i,'🎲'],[/read|book|library|literacy/i,'📚'],[/teach|mentor|volunteer/i,'🧑‍🏫'],[/bully|violence/i,'🛑'],[/plastic|recycl|waste|clean|upcycl/i,'♻️'],
      [/festival|music|entertain/i,'🎉'],[/camp|adventure|eco/i,'🏕️'],[/scholar|financial aid/i,'🎓'],[/listen|emotional|empath/i,'👂'],[/election|electoral|leader/i,'🗳️'],
      [/law|polic|regulat/i,'⚖️'],[/network|soft skill|collaborat/i,'🤝'],[/folklore|culture|cultural/i,'🛕'],[/touris|wisata|visitor/i,'🏝️'],[/marri|nikah|merariq/i,'💍'],[/scholar|tuition|fee|cost of school/i,'🎓'],[/teacher|guru/i,'🧑‍🏫'],
      [/bully/i,'🛑'],[/disab|inclus/i,'♿'],[/waste|trash|environment|green|plastic|climate/i,'♻️'],[/internet|digital literacy|tech|online/i,'💻'],
      [/corrupt|transparen|govern|budget/i,'⚖️'],[/transport|road|infra/i,'🚌'],[/parent|family/i,'👪'],[/culture|language|heritage|tradition/i,'🛕'],[/smoke-free|area|zone/i,'🚭'],[/campaign|creative|art/i,'🎨'],[/school|peer|curricul/i,'🏫'],[/access|sale|restrict/i,'🛒'],
      [/app|reward|incentive|digital/i,'📱'],[/cessation|habit|personal|initiative/i,'💪'],[/village|tradition|adat|custom/i,'🛕'],
      [/tax|tobacco control|price/i,'💰'],[/training|skill/i,'🛠️'],[/job|intern|employ/i,'💼'],[/hub|community/i,'🤝'],
      [/mental|health/i,'🧠'],[/business|umkm|small/i,'🏪']];
    return (m.find(([r]) => r.test(n || '')) || [0,'💬'])[1];
  },
  short(w) { const R0 = {'Bali':'Bali','South Kalimantan':'Kalsel','West Nusa Tenggara':'NTB','South Sulawesi':'Sulsel'};
    const T = {'Ngirangin Lanjaran':'Smoking','NEET (Not in Education, Employment, or Training)':'NEET','Wikithon Pendidikan':'Education','Pariwisata Berkelanjutan':'Tourism',
      'Stop Perkawinan Anak':'Child marriage','Wikithon Partisipasi Publik 2026 : Suarata Masa depanta':'Public voice 2026','KEBEKERJAAN':'Jobs','PENDIDIKAN':'Back to school',
      'Kesehatan':'Mental health','Pemuda Bersuara Berdaya':'Election priorities'};
    return { region: R0[w.region] || w.region, topic: T[w.wikithon] || w.wikithon }; },
  // region switch + topic pills; calls onPick(wikithon)
  picker(el, W, cur, onPick) {
    const regs = [...new Set(W.map(w => w.region))];
    el.innerHTML = `<div class="seg">${regs.map(r => `<button class="${r===cur.region?'on':''}" data-preg="${R.esc(r)}">${R.esc(R.short({region:r,wikithon:''}).region)}</button>`).join('')}</div>
      <div class="topics">${W.filter(w => w.region===cur.region).map(w => `<span class="tag ${w===cur?'':'ghost'}" style="--c:var(--ink)" data-pwk="${W.indexOf(w)}">${R.esc(R.short(w).topic)} · ${w.filed}</span>`).join('')}</div>`;
    el.onclick = ev => { const t = ev.target.closest('[data-preg],[data-pwk]'); if (!t) return; ev.stopPropagation();
      if (t.dataset.preg) { const ws = W.filter(w => w.region===t.dataset.preg).sort((a,b)=>b.filed-a.filed); onPick(ws[0]); } else onPick(W[+t.dataset.pwk]); };
  },
  colors(w) { const c = {}; w.priorities.forEach((p,i) => c[p.name_en] = R.isOther(p.name_en) ? '#9b968c' : R.PAL[i % R.PAL.length]); return c; },
  nav(active) {
    const L = [['index.html','Home'],['wikithon.html','Writer view']];
    document.body.insertAdjacentHTML('afterbegin', `<nav class="top"><div class="wrap">
      <a class="brand" href="index.html"><i>🧶</i>Rangkai</a><span class="sp"></span>
      ${L.map(([h,t]) => `<a class="l hide-m ${h===active?'on':''}" href="${h}">${t}</a>`).join('')}
      <a class="l hide-m" href="https://github.com/mfrashad/rangkai">GitHub</a>
      <a class="btn sm" href="jury.html">Jury desk</a></div></nav>`);
    document.body.insertAdjacentHTML('beforeend', '<div class="peek" id="peek"></div>');
  },
  peek(ev, html) { const t = document.getElementById('peek'); if (!html) { t.style.display = 'none'; return; }
    t.innerHTML = html; t.style.display = 'block';
    const x = ev.clientX + 18, y = ev.clientY + 18;
    t.style.left = Math.min(x, innerWidth - 320) + 'px'; t.style.top = Math.min(y, innerHeight - t.offsetHeight - 10) + 'px'; },
  modal(html) { let m = document.getElementById('modal');
    if (!m) { document.body.insertAdjacentHTML('beforeend', '<div class="modal" id="modal"><div class="card"><button class="x" aria-label="Close">✕</button><div id="mbody"></div></div></div>');
      m = document.getElementById('modal'); m.onclick = e => { if (e.target === m || e.target.classList.contains('x')) R.modal(); };
      addEventListener('keydown', e => { if (e.key === 'Escape') R.modal(); }); }
    if (html == null) { m.classList.remove('on'); return; }
    document.getElementById('mbody').innerHTML = html; m.classList.add('on'); m.querySelector('.card').scrollTop = 0; },
  footer() { document.body.insertAdjacentHTML('beforeend', `<footer><div class="wrap"><b>Rangkai</b> ("to weave together") is an independent, open-source prototype by Rashad, not made by or with BASAibu. Entries belong to their young writers on the BASAibu wikis, read from public pages on 18 Dec 2026, and each one links to its source. AI tags, groupings and scores are suggestions and can be wrong. <a href="https://github.com/mfrashad/rangkai">Code (MIT)</a> · older versions: <a href="../v2/index.html">v2</a>, <a href="../v1.html">v1</a>.</div></footer>`); }
};
