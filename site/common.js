// Shared helpers for Rangkai views (v4).
window.R = {
  esc: s => (s ?? '').toString().replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),
  data: null,
  async load() { if (!this.data) this.data = await (await fetch('data.json')).json(); return this.data; },
  PAL: ['#b4532a','#2f6f62','#c99a2e','#5b6fb0','#8a4f8f','#6b8e3a','#c2645f','#3f8fa8','#a0763c'],
  isOther: n => !n || n.toLowerCase().startsWith('other'),
  // an emoji for a priority, picked from its name
  icon(n) {
    if (/^other/i.test(n || '')) return '💬';
    const m = [[/gamif/i,'🎲'],[/mobile librar|cart/i,'🚚'],[/donat/i,'🎁'],[/digital literacy|offline|digital public|digital service/i,'💻'],[/habit|routine/i,'🗓️'],[/game|interactive/i,'🎲'],[/read|book|library|literacy/i,'📚'],[/teach|mentor|volunteer/i,'🧑‍🏫'],[/bully|violence/i,'🛑'],[/plastic|recycl|waste|clean|upcycl/i,'♻️'],
      [/festival|music|entertain/i,'🎉'],[/camp|adventure|eco/i,'🏕️'],[/scholar|financial aid/i,'🎓'],[/listen|emotional|empath/i,'👂'],[/election|electoral|leader/i,'🗳️'],
      [/law|polic|regulat/i,'⚖️'],[/network|soft skill|collaborat/i,'🤝'],[/folklore|culture|cultural/i,'🛕'],[/touris|wisata|visitor/i,'🏝️'],[/marri|nikah|merariq/i,'💍'],[/teacher|guru/i,'🧑‍🏫'],
      [/disab|inclus/i,'♿'],[/internet|tech|online/i,'💻'],
      [/corrupt|transparen|govern|budget/i,'⚖️'],[/transport|road|infra/i,'🚌'],[/parent|family/i,'👪'],[/language|heritage|tradition/i,'🛕'],[/smoke-free|area|zone/i,'🚭'],[/campaign|creative|art/i,'🎨'],[/school|peer|curricul/i,'🏫'],[/access|sale|restrict/i,'🛒'],
      [/app|reward|incentive|digital/i,'📱'],[/cessation|habit|personal|initiative/i,'💪'],[/village|adat|custom/i,'🛕'],
      [/tax|tobacco control|price/i,'💰'],[/training|skill|course/i,'🛠️'],[/job|intern|employ/i,'💼'],[/hub|community/i,'🤝'],
      [/mental|health/i,'🧠'],[/business|umkm|small/i,'🏪']];
    return (m.find(([r]) => r.test(n || '')) || [0,'💬'])[1];
  },
  // the emoji as a 3D picture (Microsoft Fluent Emoji, MIT)
  img(ch, cls = 'emo') { const hex = [...ch].map(c => c.codePointAt(0).toString(16)).filter(h => h !== 'fe0f').join('-');
    return `<img class="${cls}" src="emoji/${hex}.webp" alt="">`; },
  pic(n, cls) { return R.img(R.icon(n), cls); },
  short(w) { const R0 = {'Bali':'Bali','South Kalimantan':'Kalsel','West Nusa Tenggara':'NTB','South Sulawesi':'Sulsel'};
    const T = {'Ngirangin Lanjaran':'Smoking','NEET (Not in Education, Employment, or Training)':'NEET','Wikithon Pendidikan':'Education','Pariwisata Berkelanjutan':'Tourism',
      'Stop Perkawinan Anak':'Child marriage','Wikithon Partisipasi Publik 2026 : Suarata Masa depanta':'Public voice 2026','KEBEKERJAAN':'Jobs','PENDIDIKAN':'Back to school',
      'Kesehatan':'Mental health','Pemuda Bersuara Berdaya':'Election priorities'};
    return { region: R0[w.region] || w.region, topic: T[w.wikithon] || w.wikithon }; },
  // region switch + topic pills; calls onPick(wikithon)
  picker(el, W, cur, onPick) {
    const regs = [...new Set(W.map(w => w.region))], mine = W.filter(w => w.region===cur.region);
    el.className = 'pick';
    el.innerHTML = `<div class="seg">${regs.map(r => `<button class="${r===cur.region?'on':''}" data-preg="${R.esc(r)}">${R.esc(R.short({region:r}).region)}</button>`).join('')}</div>
      ${mine.length > 1 ? mine.map(w => `<button class="tp ${w===cur?'on':''}" data-pwk="${W.indexOf(w)}">${R.esc(R.short(w).topic)}</button>`).join('') : `<span class="note">${R.esc(R.short(cur).topic)}</span>`}`;
    el.onclick = ev => { const t = ev.target.closest('[data-preg],[data-pwk]'); if (!t) return;
      if (t.dataset.preg) { const ws = W.filter(w => w.region===t.dataset.preg).sort((a,b)=>b.filed-a.filed); onPick(ws[0]); } else onPick(W[+t.dataset.pwk]); };
  },
  colors(w) { const c = {}; w.priorities.forEach((p,i) => c[p.name_en] = R.isOther(p.name_en) ? '#b9b1a4' : R.PAL[i % R.PAL.length]); return c; },
  nav(active) {
    const L = [['index.html','Idea graph'],['jury.html','Jury desk'],['wikithon.html','Writer view']];
    document.body.insertAdjacentHTML('afterbegin', `<nav class="top"><div class="wrap">
      <a class="brand" href="index.html">${R.img('🧶')}Rangkai</a>
      ${L.map(([h,t]) => `<a class="l ${h===active?'on':''}" href="${h}">${t}</a>`).join('')}
      <span class="sp"></span><a class="l hide-m" href="https://github.com/mfrashad/rangkai">GitHub</a></div></nav>`);
    document.body.insertAdjacentHTML('beforeend', '<div class="tip" id="tip"></div>');
  },
  tip(ev, html) { const t = document.getElementById('tip'); if (!html) { t.style.display='none'; return; }
    t.innerHTML = html; t.style.display = 'block';
    t.style.left = Math.min(ev.clientX + 14, innerWidth - 300) + 'px'; t.style.top = (ev.clientY + 14) + 'px'; },
  footer() { document.body.insertAdjacentHTML('beforeend', `<footer><div class="wrap">Rangkai ("to weave together") is an independent, open-source prototype by Rashad, not made by or with BASAibu. Entries belong to their young writers on the BASAibu wikis, read from public pages on 18 Dec 2026; each links to its source. AI groupings and scores are suggestions. Emoji: Microsoft Fluent (MIT). <a href="https://github.com/mfrashad/rangkai">Code (MIT)</a> · older versions: <a href="v3/index.html">v3</a>, <a href="v2/index.html">v2</a>, <a href="v1.html">v1</a>.</div></footer>`); }
};
