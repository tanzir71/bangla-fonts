(() => {
  'use strict';
  const $ = (q, el = document) => el.querySelector(q), $$ = (q, el = document) => [...el.querySelectorAll(q)];
  const narrow = matchMedia('(max-width: 639.98px)');
  const SQUARE = { chouko: 1000 / 52, bindu: 1000 / 60 };      // one square or dot is a whole pixel at multiples of these
  const LATIN = /[A-Za-z0-9]/, BANGLA = /[\u0980-\u09FF]/;
  const HINT = { bn: 'এখানে লিখুন', en: 'Type here' };

  /* What the visitor set, kept while the tab is open */
  const memory = {
    read() { try { return JSON.parse(sessionStorage.getItem('bangla-fonts')) || {}; } catch { return {}; } },
    write(change) { try { sessionStorage.setItem('bangla-fonts', JSON.stringify({ ...this.read(), ...change })); } catch { /* private window: nothing is kept */ } }
  };

  /* Full fonts load when they are needed. "ready" has the ones that can be shown at once */
  const ready = new Set(), coming = new Map(), id = (name, weight) => weight + ' ' + name;
  function load(name, weight) {
    const k = id(name, weight);
    if (!coming.has(k)) coming.set(k, document.fonts.load(`${weight} 40px "${name}"`).then(found => {
      if (!found.length) throw new Error(k + ' did not load');
      ready.add(k);
    }).catch(problem => { coming.delete(k); throw problem; }));
    return coming.get(k);
  }
  const nearest = (weights, wanted) => weights.reduce((a, b) => Math.abs(b - wanted) < Math.abs(a - wanted) ? b : a);
  const whole = (slug, size) => SQUARE[slug] ? Math.max(1, Math.round(size / SQUARE[slug])) * SQUARE[slug] : size;
  const say = text => { $('#status').textContent = text; };
  const chosen = name => $(`input[name="${name}"]:checked`);
  function choose(name, value) { const el = $$(`input[name="${name}"]`).find(i => i.value === String(value)); if (el) el.checked = true; return !!el; }
  function slide(input, text) {
    input.style.setProperty('--at', (input.value - input.min) / (input.max - input.min) * 100 + '%');
    input.nextElementSibling.textContent = text; input.setAttribute('aria-valuetext', text + ' pixels');
  }

  /* Keyboards that build a letter in steps must never see their text change under them */
  function typing(el, changed) {
    let composing = false;
    el.addEventListener('compositionstart', () => { composing = true; });
    el.addEventListener('compositionend', () => { composing = false; changed(false); });
    el.addEventListener('input', () => changed(composing));
  }

  /* Header */
  const menu = $('.menu'), nav = $('#nav');
  const open = yes => { nav.classList.toggle('open', yes); menu.setAttribute('aria-expanded', yes); };
  menu.addEventListener('click', () => open(menu.getAttribute('aria-expanded') !== 'true'));
  nav.addEventListener('click', () => open(false));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { open(false); menu.focus(); } });

  /* Copy */
  async function copy(button, text, shown) {
    try { await navigator.clipboard.writeText(text); }
    catch { shown.hidden = false; getSelection().selectAllChildren(shown); return; }
    button.dataset.label ??= button.textContent;
    button.style.minWidth = button.offsetWidth + 'px'; button.textContent = 'Copied'; say('Copied');
    clearTimeout(button.timer); button.timer = setTimeout(() => { button.textContent = button.dataset.label; button.style.minWidth = ''; say(''); }, 1500);
  }
  $$('[data-copy]').forEach(b => b.addEventListener('click', () => { const code = document.getElementById(b.dataset.copy); copy(b, code.textContent, code); }));

  if ($('#download')) landing();
  if ($('.tester')) typeface();

  function landing() {
    const input = $('#text'), size = $('#size'), list = $('#download'), own = $('#own'), one = $('#one'), note = $('#note'), cards = $('.cards'), rows = $('.rows');
    const START = input.defaultValue, WEIGHT = '600', wide = () => narrow.matches ? 24 : 38;
    const kept = memory.read(), state = { text: kept.text ?? null, size: kept.size ?? null, weight: kept.weight ?? WEIGHT, kind: kept.kind ?? 'All', letter: 0, own: null };

    const spots = $$('.sample, .letter').map(el => ({
      el, slug: el.dataset.slug, name: el.dataset.name, english: el.lang === 'en', cover: +el.dataset.cover,
      weights: el.dataset.weights.split(',').map(Number), letters: el.dataset.letters && [...el.dataset.letters], start: el.textContent, item: el.closest('[data-kind], .cell')
    }));

    /* The same sound in the other script, so that every cell can show the letter someone typed */
    const SOUND = { 'ক': 'k', 'খ': 'k', 'গ': 'g', 'ঘ': 'g', 'ঙ': 'n', 'চ': 'c', 'ছ': 'c', 'জ': 'j', 'ঝ': 'j', 'ঞ': 'n', 'ট': 't', 'ঠ': 't', 'ড': 'd', 'ঢ': 'd', 'ণ': 'n', 'ত': 't', 'থ': 't', 'দ': 'd', 'ধ': 'd', 'ন': 'n', 'প': 'p', 'ফ': 'f', 'ব': 'b', 'ভ': 'b', 'ম': 'm', 'য': 'j', 'র': 'r', 'ল': 'l', 'শ': 's', 'ষ': 's', 'স': 's', 'হ': 'h', '\u09DC': 'r', '\u09DD': 'r', '\u09DF': 'y', 'ৎ': 't', 'অ': 'o', 'আ': 'a', 'ই': 'i', 'ঈ': 'i', 'উ': 'u', 'ঊ': 'u', 'ঋ': 'r', 'এ': 'e', 'ঐ': 'o', 'ও': 'o', 'ঔ': 'o', '০': '0', '১': '1', '২': '2', '৩': '3', '৪': '4', '৫': '5', '৬': '6', '৭': '7', '৮': '8', '৯': '9' };
    const BACK = { q: 'ক', s: 'স', v: 'ভ', w: 'ও', x: 'ক্স', z: 'য', t: 'ত', d: 'দ', n: 'ন' };
    for (const [b, e] of Object.entries(SOUND)) BACK[e] ??= b;
    function pair(letter) {
      if (BANGLA.test(letter)) { const e = SOUND[letter.normalize('NFC')[0]] ?? SOUND[letter[0]]; return { bangla: letter, english: e }; }
      return { bangla: BACK[letter.toLowerCase()], english: letter };
    }

    /* What a spot should show now */
    function wanted(s) {
      const weight = nearest(s.weights, +state.weight); let text, empty = false;
      if (s.letters) {
        const typed = state.letter === 'own' && state.own ? pair(state.own) : null;
        text = (typed && (s.english ? typed.english : typed.bangla)) || s.letters[state.letter === 'own' ? 0 : state.letter];
        if (weight === s.cover && s.letters.includes(text)) return { text, weight, family: s.name + ' start' };
      } else {
        text = state.text ?? s.start;
        if (!text.trim()) { text = HINT[s.el.lang]; empty = true; }
        else if (s.english && BANGLA.test(text) && !LATIN.test(text)) text = s.start;          // Dolna has nothing to show for a Bangla line
        if (weight === s.cover && text === s.start) return { text, weight, family: s.name + ' start' };
      }
      return { text, weight, family: s.name, empty };
    }
    /* Shows it if the font is here, or keeps the old sample until it is */
    function paint(s) {
      const w = wanted(s); s.weight = w.weight;
      if (w.family === s.name && !ready.has(id(s.name, w.weight))) return false;
      if (s.el.textContent !== w.text) s.el.textContent = w.text;
      s.el.style.fontFamily = `"${w.family}", "${s.name}", ${s.english ? 'Janala, ' : ''}Geist, sans-serif`; s.el.style.fontWeight = w.weight;
      s.el.classList.toggle('empty', !!w.empty); return true;
    }

    /* The nearest to the screen first, a few at a time */
    let queue = [], busy = 0;
    const distance = s => { const r = s.el.getBoundingClientRect(); return r.width ? Math.abs((r.top + r.bottom) / 2 - innerHeight / 2) : Infinity; };
    function next() {
      while (busy < 4 && queue.length) {
        const s = queue.shift(), k = id(s.name, s.weight); if (ready.has(k)) { paint(s); continue; }
        busy++;
        load(s.name, s.weight).then(() => spots.filter(o => o.name === s.name).forEach(paint), () => {}).finally(() => { busy--; next(); });
      }
    }
    function refresh() {
      queue = spots.filter(s => !paint(s)).map(s => [distance(s), s]).sort((a, b) => a[0] - b[0]).map(p => p[1]); next();
      note.hidden = !(state.text && LATIN.test(state.text) && state.kind !== 'English');
    }
    function resize() {
      const n = state.size ?? wide(); size.value = n; slide(size, n);
      for (const s of spots) if (!s.letters) state.size === null ? s.el.style.removeProperty('--size') : s.el.style.setProperty('--size', whole(s.slug, n));
    }
    function filter() {
      let n = 0;
      for (const item of $$('[data-kind]', list)) { const on = state.kind === 'All' || item.dataset.kind === state.kind; item.hidden = !on; n += on; }
      for (const group of [cards, rows]) group.hidden = !$('[data-kind]:not([hidden])', group);
      cards.classList.toggle('some', state.kind !== 'All'); return n;
    }
    const keep = () => memory.write({ text: state.text, size: state.size, weight: state.weight, kind: state.kind });

    typing(input, () => { state.text = input.value === START ? null : input.value; refresh(); keep(); });
    size.addEventListener('input', () => { state.size = +size.value; resize(); keep(); });
    narrow.addEventListener('change', resize);
    $('.weights').addEventListener('change', () => { state.weight = chosen('weight').value; refresh(); keep(); });
    $('.kinds').addEventListener('change', () => {
      state.kind = chosen('kind').value; const n = filter(); say(n === 1 ? '1 typeface' : n + ' typefaces'); refresh(); keep();
      if (list.getBoundingClientRect().top < 0) list.scrollIntoView();
    });
    $('.reset').addEventListener('click', () => {
      Object.assign(state, { text: null, size: null, weight: WEIGHT, kind: 'All' });
      input.value = START; choose('weight', WEIGHT); choose('kind', 'All'); $('.row-2').scrollLeft = 0; say(filter() + ' typefaces'); resize(); refresh(); keep();
    });

    /* One letter */
    const CLUSTER = /(?:[\u0995-\u09B9\u09CE\u09DC-\u09DF]\u09BC?\u09CD\u200D?)*(?:[\u0985-\u09B9\u09CE\u09DC-\u09DF]\u09BC?\u09CD?[\u09BE-\u09CC\u09D7]*[\u0981-\u0983]*)|\S/gu;
    function letter() {
      const v = chosen('letter').value; state.letter = v === 'own' ? v : +v; own.parentElement.classList.toggle('typing', v === 'own'); one.hidden = v !== 'own'; refresh();
    }
    $('.compare .tabs').addEventListener('change', e => { if (e.target.name === 'letter') letter(); });
    own.addEventListener('click', e => { if (e.detail) { letter(); one.focus(); } });       // a real click, not an arrow key
    typing(one, composing => {
      const all = one.value.match(CLUSTER) || []; state.own = all.at(-1) || null; refresh();
      if (!composing && all.length > 1) one.value = state.own;
    });
    own.checked = false; choose('letter', 0);

    if (state.text !== null) input.value = state.text; else input.value = START;
    if (!choose('weight', state.weight)) state.weight = WEIGHT;
    if (!choose('kind', state.kind)) state.kind = 'All';
    filter(); resize(); refresh();
  }

  function typeface() {
    const page = $('.tester'), el = $('#write'), paper = $('.paper'), size = $('#size'), hint = $('.hint'), note = $('#note'), { slug, name, script } = page.dataset;
    const START = el.textContent, english = script === 'latn', step = SQUARE[slug], unit = step || 1, other = english ? BANGLA : LATIN;
    const kept = memory.read(), mine = kept.pages?.[slug] || {}, state = { size: mine.size ?? null, weight: mine.weight ?? page.dataset.cover };
    const weights = $$('input[name="weight"]').map(i => +i.value), read = () => el.innerText.replace(/\n$/, '');
    const keep = () => memory.write({ pages: { ...memory.read().pages, [slug]: { size: state.size, weight: state.weight } } });

    /* The size to begin with. On a phone, the largest that keeps every word on one line */
    function widest() {
      const text = read(); if (text === START && state.weight === page.dataset.cover) return +page.dataset.fit;
      const ruler = document.createElement('span'); ruler.style.cssText = `position:absolute;visibility:hidden;white-space:nowrap;font:${el.style.fontWeight} 100px ${el.style.fontFamily}`; paper.append(ruler);
      const w = Math.max(...text.split(/\s+/).map(word => { ruler.textContent = word; return ruler.offsetWidth / 100; }), .1); ruler.remove(); return w;
    }
    function begin() {
      if (!narrow.matches) return step ? Math.round(88 / step) * step : 88;
      const n = Math.min(48, (el.clientWidth - 32) / widest()); return step ? Math.max(1, Math.floor(n / step)) * step : Math.max(16, Math.floor(n));
    }
    if (step) { size.min = 1; size.max = Math.floor(200 / step); size.step = 1; }
    function resize() {
      const n = state.size ?? begin(); size.value = n / unit; slide(size, step ? n.toFixed(1) : n); paper.style.setProperty('--size', n + 'px');
    }
    function look(composing) {
      const text = el.innerText; hint.hidden = !!text.trim() || composing; note.hidden = !other.test(text);
      if (!composing) memory.write({ text: read() === START || !text.trim() ? null : read() });
    }
    async function restyle() {
      const w = state.weight; try { await load(name, w); } catch { return; }
      if (w === state.weight) el.style.fontWeight = hint.style.fontWeight = w;
    }

    if (el.contentEditable !== 'plaintext-only') {                             // older browsers: keep the text plain by hand
      el.contentEditable = 'true';
      const plain = data => document.execCommand('insertText', false, data.getData('text/plain'));
      el.addEventListener('paste', e => { e.preventDefault(); plain(e.clipboardData); });
      el.addEventListener('drop', e => { e.preventDefault(); plain(e.dataTransfer); });
    }
    if (!weights.includes(+state.weight)) state.weight = page.dataset.cover;
    choose('weight', state.weight);
    if (kept.text?.trim() && (!english || LATIN.test(kept.text))) el.textContent = kept.text;      // Dolna has nothing to show for a Bangla line
    note.hidden = !other.test(el.textContent);
    resize(); restyle().then(resize);
    typing(el, look);
    size.addEventListener('input', () => { state.size = size.value * unit; resize(); keep(); });
    addEventListener('resize', () => { if (state.size === null) resize(); });
    $('.bar').addEventListener('change', e => { if (e.target.name === 'weight') { state.weight = e.target.value; restyle(); keep(); } });

    /* Glyphs */
    const grid = $('.grid'), panel = $('.panel'), place = $('.panel-place'), sheet = $('.sheet'), big = $('.big'), button = $('#copy-letter'); let on;
    grid.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      on?.removeAttribute('aria-pressed'); on = b; b.setAttribute('aria-pressed', 'true');
      big.textContent = b.textContent; $('dt', panel).textContent = b.dataset.kind; const [says, code] = $$('dd', panel); says.textContent = b.dataset.says; code.textContent = b.dataset.code;
      if (place.offsetWidth) say(b.dataset.says); else { sheet.append(panel); sheet.showModal(); }
    });
    const home = () => { if (panel.parentElement !== place) place.append(panel); };
    sheet.addEventListener('close', home);
    sheet.addEventListener('click', e => { if (e.target === sheet) sheet.close(); });
    $('.close').addEventListener('click', () => sheet.close());
    matchMedia('(min-width: 1024px)').addEventListener('change', e => { if (e.matches && sheet.open) sheet.close(); });
    button.addEventListener('click', () => copy(button, big.textContent, big));
  }
})();
