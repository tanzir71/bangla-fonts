/* The poster library: carousel, wall, search and the choice of digits and paper */
(() => {
  'use strict';
  const $ = (q, el = document) => el.querySelector(q), $$ = (q, el = document) => [...el.querySelectorAll(q)];
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const memory = {
    read() { try { return JSON.parse(sessionStorage.getItem('bangla-posters')) || {}; } catch { return {}; } },
    write(change) { try { sessionStorage.setItem('bangla-posters', JSON.stringify({ ...this.read(), ...change })); } catch { /* private window: nothing is kept */ } }
  };

  /* Carousel. It scrolls without this too; the buttons only help */
  const track = $('.track');
  if (track) {
    const arrows = $$('[data-move]');
    const ends = () => { const most = track.scrollWidth - track.clientWidth - 2; arrows[0].disabled = track.scrollLeft < 2; arrows[1].disabled = track.scrollLeft > most; };
    for (const a of arrows) a.addEventListener('click', () => { const step = $('li', track).offsetWidth + 24; track.scrollBy({ left: a.dataset.move * step * Math.max(1, Math.floor(track.clientWidth / step) - 1), behavior: calm.matches ? 'auto' : 'smooth' }); });
    track.addEventListener('scroll', ends, { passive: true }); addEventListener('resize', ends); ends();
  }

  /* The wall, now and then */
  const slider = $('.walls input');
  if (slider) { const move = () => slider.parentElement.style.setProperty('--at', slider.value + '%'); slider.addEventListener('input', move); move(); }

  /* Digits and paper go into every link, digits into the pictures too. The empty wall has no number */
  const chosen = name => $(`input[name="${name}"]:checked`)?.value ?? '', choose = (name, value) => { const el = $$(`input[name="${name}"]`).find(i => i.value === value); if (el) el.checked = true; return !!el; };
  function apply() {
    const digits = chosen('digits'), paper = chosen('paper') || '-a3', end = slug => slug === 'empty-wall' ? '' : digits;
    for (const a of $$('[data-file]')) { const { file, type, root } = a.dataset; a.setAttribute('href', `${root}files/${type}/${file}${paper}${end(file)}.${type}`); }
    for (const i of $$('img[data-slug]')) { const src = `${i.dataset.root}preview/${i.dataset.slug}${end(i.dataset.slug)}.svg`; if (i.getAttribute('src') !== src) i.setAttribute('src', src); }
    for (const b of $$('.views button')) b.setAttribute('aria-pressed', b.dataset.digits === digits);
    memory.write({ digits, paper });
  }
  if ($('input[name="digits"]')) {
    const kept = memory.read(); if (kept.digits === undefined || !choose('digits', kept.digits)) choose('digits', ''); if (!choose('paper', kept.paper)) choose('paper', '-a3');
    for (const name of ['digits', 'paper']) for (const i of $$(`input[name="${name}"]`)) i.addEventListener('change', apply);
    for (const b of $$('.views button')) b.addEventListener('click', () => { choose('digits', b.dataset.digits); apply(); });
    apply();
  }

  /* Search and categories, kept in the address so that a result can be shared */
  const q = $('#q');
  if (q) {
    const clean = s => s.normalize('NFC').toLowerCase().replace(/[.,;:!?"'()-]+/g, ' ').trim(), items = $$('.item').map(el => ({ el, find: ' ' + clean(el.dataset.find), kind: el.dataset.kind })), total = items.length;
    const nothing = $('.nothing'), found = $('#found'), list = $('.items'), library = $('#library');
    function filter(write = true) {
      const words = clean(q.value).split(/\s+/).filter(Boolean), kind = chosen('kind') || 'All'; let n = 0;
      for (const i of items) { const on = (kind === 'All' || i.kind === kind) && words.every(w => i.find.includes(' ' + w) || (w.length > 3 && i.find.includes(w))); i.el.hidden = !on; n += on; }
      found.textContent = n === 1 ? '1 poster' : `${n} posters`; nothing.hidden = n > 0; list.hidden = !n;
      if (write) { const u = new URL(location); q.value.trim() ? u.searchParams.set('q', q.value.trim()) : u.searchParams.delete('q'); kind !== 'All' ? u.searchParams.set('kind', kind) : u.searchParams.delete('kind'); history.replaceState(null, '', u); }
    }
    const show = () => { if (library.getBoundingClientRect().top > innerHeight * .6) library.scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }); };
    const all = () => choose('kind', 'All');
    q.addEventListener('input', () => { if (q.value.trim()) all(); filter(); });
    q.form.addEventListener('submit', e => { e.preventDefault(); all(); filter(); show(); });
    for (const c of $$('[data-search]')) c.addEventListener('click', () => { q.value = c.dataset.search; all(); filter(); show(); });
    $('.kinds').addEventListener('change', () => { q.value = ''; filter(); });
    $('button', nothing).addEventListener('click', () => { q.value = ''; all(); filter(); q.focus(); });
    const start = new URLSearchParams(location.search); q.value = start.get('q') || ''; if (!choose('kind', start.get('kind') || 'All')) all();
    filter(false); if (found.textContent !== `${total} posters`) library.scrollIntoView();
  }
})();
