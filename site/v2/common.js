// Shared helpers for Rangkai views.
window.R = {
  esc: s => (s ?? '').toString().replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),
  data: null,
  async load() { if (!this.data) this.data = await (await fetch('../data.json')).json(); return this.data; },
  PAL: ['#b4532a','#2f6f62','#c99a2e','#5b6fb0','#8a4f8f','#6b8e3a','#c2645f','#3f8fa8','#9b9b9b'],
  isOther: n => !n || n.toLowerCase().startsWith('other'),
  nav(active) {
    const links = [['index.html','Overview'],['themes.html','Theme map'],['review.html','Jury console'],['wikithon.html','Wikithon page']];
    document.body.insertAdjacentHTML('afterbegin', `<nav class="top"><div class="wrap">
      <a class="brand" href="index.html">Rangkai<small>prototype</small></a>
      ${links.map(([h,t]) => `<a class="l ${h===active?'on':''}" href="${h}">${t}</a>`).join('')}
      <span class="sp"></span><a class="l" href="https://github.com/mfrashad/rangkai">GitHub</a></div></nav>`);
    document.body.insertAdjacentHTML('beforeend', '<div class="tip" id="tip"></div>');
  },
  tip(ev, html) { const t = document.getElementById('tip'); if (!html) { t.style.display='none'; return; }
    t.innerHTML = html; t.style.display = 'block';
    t.style.left = Math.min(ev.clientX + 14, innerWidth - 300) + 'px'; t.style.top = (ev.clientY + 14) + 'px'; },
  footer() { document.body.insertAdjacentHTML('beforeend', `<footer><div class="wrap">Rangkai is an independent prototype by Rashad, not made by or with BASAibu. Entries belong to their young writers on the BASAibu wikis, read from the wikis' public pages on 18 Dec 2026; each one links to its source. AI tags, groupings and scores are suggestions and can be wrong. Code: <a href="https://github.com/mfrashad/rangkai">MIT licence</a>.</div></footer>`); }
};
