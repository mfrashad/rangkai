// Shared helpers for Rangkai views (JomJelas-style v3).
window.R = {
  esc: s => (s ?? '').toString().replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),
  data: null,
  async load() { if (!this.data) this.data = await (await fetch('data.json')).json(); return this.data; },
  // brand colours, one per shared priority
  PAL: ['#d84039','#518bd6','#ff8933','#5c960a','#ef496c','#7f95e4','#379f65','#052e64','#b08a2e'],
  isOther: n => !n || n.toLowerCase().startsWith('other'),
  // an emoji for a priority, picked from its name
  icon(n) {
    const m = [[/smoke-free|area|zone/i,'🚭'],[/campaign|creative|art/i,'🎨'],[/school|peer|curricul/i,'🏫'],[/access|sale|restrict/i,'🛒'],
      [/app|reward|incentive|digital/i,'📱'],[/cessation|habit|personal|initiative/i,'💪'],[/village|tradition|adat|custom/i,'🛕'],
      [/tax|tobacco control|price/i,'💰'],[/training|skill/i,'🛠️'],[/job|intern|employ/i,'💼'],[/hub|community/i,'🤝'],
      [/mental|health/i,'🧠'],[/business|umkm|small/i,'🏪']];
    return (m.find(([r]) => r.test(n || '')) || [0,'💬'])[1];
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
  footer() { document.body.insertAdjacentHTML('beforeend', `<footer><div class="wrap"><b>Rangkai</b> ("to weave together") is an independent, open-source prototype by Rashad, not made by or with BASAibu. Entries belong to their young writers on the BASAibu wikis, read from public pages on 18 Dec 2026, and each one links to its source. AI tags, groupings and scores are suggestions and can be wrong. <a href="https://github.com/mfrashad/rangkai">Code (MIT)</a> · older versions: <a href="v2/index.html">v2</a>, <a href="v1.html">v1</a>.</div></footer>`); }
};
